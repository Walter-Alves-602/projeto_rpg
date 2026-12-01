"""
Raiz de composição (composition root).

Único lugar que conhece as implementações concretas: escolhe os adaptadores de saída
(SQLite, arquivos de dados, bcrypt) e os injeta nos casos de uso. As rotas só recebem
os casos de uso.
"""
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from api.security import obter_usuario_id_do_token
from src.application.use_cases import (AutenticacaoUseCase, CatalogoUseCase, GerenciarMesaUseCase,
                                       GerenciarPersonagemUseCase, RolarDadosUseCase)
from src.domain.models import Usuario
from src.infrastructure.adapters.data_files import (ClasseFileAdapter, HabilidadesRaciaisFileAdapter,
                                                    MagiasFileAdapter, PericiasFileAdapter, RacaFileAdapter)
from src.infrastructure.adapters.database import (SQLiteMesaRepository, SQLitePersonagemRepository,
                                                  SQLiteUsuarioRepository)
from src.infrastructure.adapters.security import BcryptHashSenha
from src.infrastructure.persistence import DatabaseManager

# ---------------------------------------------------------------- adaptadores de saída
_db = DatabaseManager()
_db.create_tables()

_usuarios = SQLiteUsuarioRepository(_db)
_mesas = SQLiteMesaRepository(_db)
_personagens = SQLitePersonagemRepository(_db)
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
