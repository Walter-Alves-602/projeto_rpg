"""
Raiz de composição (composition root).

Único lugar que conhece as implementações concretas: escolhe os adaptadores de saída
(banco de dados, arquivos de dados, bcrypt) e os injeta nos casos de uso. As rotas só
recebem os casos de uso.

Troca de banco sem mudar o núcleo:
- DATABASE_URL definida  -> PostgreSQL (produção, ex.: Neon);
- DATABASE_URL ausente   -> SQLite local (desenvolvimento).
"""
import logging
import os
from typing import Callable, List, Optional, Tuple

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from api.security import obter_usuario_id_do_token
from src.application.use_cases import (AutenticacaoUseCase, CatalogoUseCase, GerenciarMesaUseCase,
                                       GerenciarPersonagemUseCase, RolarDadosUseCase)
from src.domain.models import Usuario
from src.infrastructure.adapters.data_files import (ClasseFileAdapter, HabilidadesRaciaisFileAdapter,
                                                    MagiasFileAdapter, PericiasFileAdapter, RacaFileAdapter)
from src.domain.ports import MesaRepositoryPort, PersonagemRepositoryPort, UsuarioRepositoryPort
from src.infrastructure.adapters.security import BcryptHashSenha

logger = logging.getLogger(__name__)

# Funções a chamar no desligamento da aplicação (ex.: fechar o pool do Postgres)
ao_encerrar: List[Callable[[], None]] = []

_Repos = Tuple[UsuarioRepositoryPort, MesaRepositoryPort, PersonagemRepositoryPort]


def _repositorios_postgres(url: str) -> _Repos:
    # Imports locais: o psycopg só é carregado quando o Postgres é realmente usado
    from src.infrastructure.adapters.postgres import (PostgresMesaRepository, PostgresPersonagemRepository,
                                                      PostgresUsuarioRepository)
    from src.infrastructure.persistence.postgres import PostgresDatabase

    db = PostgresDatabase(url, tamanho_max_pool=int(os.environ.get("DB_POOL_MAX", "5")))
    aplicadas = db.aplicar_migracoes()
    if aplicadas:
        logger.info("Migrações aplicadas: %s", ", ".join(aplicadas))
    ao_encerrar.append(db.fechar)
    return PostgresUsuarioRepository(db), PostgresMesaRepository(db), PostgresPersonagemRepository(db)


def _repositorios_sqlite() -> _Repos:
    from src.infrastructure.adapters.database import (SQLiteMesaRepository, SQLitePersonagemRepository,
                                                      SQLiteUsuarioRepository)
    from src.infrastructure.persistence import DatabaseManager

    db = DatabaseManager()
    db.create_tables()
    return SQLiteUsuarioRepository(db), SQLiteMesaRepository(db), SQLitePersonagemRepository(db)


# ---------------------------------------------------------------- adaptadores de saída
_database_url = os.environ.get("DATABASE_URL")
_usuarios, _mesas, _personagens = (
    _repositorios_postgres(_database_url) if _database_url else _repositorios_sqlite()
)
logger.info("Banco de dados: %s", "PostgreSQL" if _database_url else "SQLite (local)")

_racas = RacaFileAdapter()
_classes = ClasseFileAdapter()
_pericias = PericiasFileAdapter()
_magias = MagiasFileAdapter()
_habilidades_raciais = HabilidadesRaciaisFileAdapter()

# ---------------------------------------------------------------- casos de uso (portas de entrada)
autenticacao_uc = AutenticacaoUseCase(_usuarios, BcryptHashSenha())
catalogo_uc = CatalogoUseCase(_racas, _classes, _pericias, _magias)
rolar_dados_uc = RolarDadosUseCase()
gerenciar_mesa_uc = GerenciarMesaUseCase(_mesas, _usuarios, _personagens)
gerenciar_personagem_uc = GerenciarPersonagemUseCase(
    _personagens, _racas, _classes, _habilidades_raciais, _pericias, _magias, _mesas
)

# ---------------------------------------------------------------- autenticação HTTP
_bearer = HTTPBearer(auto_error=False, description="Token obtido em POST /api/v1/auth/login")


def usuario_atual(credenciais: Optional[HTTPAuthorizationCredentials] = Depends(_bearer)) -> Usuario:
    """Dependência: valida o token Bearer e devolve o usuário autenticado (401 caso contrário)."""
    usuario_id = obter_usuario_id_do_token(credenciais.credentials) if credenciais else None
    usuario = autenticacao_uc.buscar_usuario(usuario_id) if usuario_id else None
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario
