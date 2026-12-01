from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from api.security import obter_usuario_id_do_token
from src.application.use_cases import GerenciarMesaUseCase, GerenciarPersonagemUseCase
from src.domain.models import Usuario
from src.domain.services import AutenticacaoService
from src.infrastructure.adapters.data_files import (ClasseFileAdapter, HabilidadesRaciaisFileAdapter,
                                                    PericiasFileAdapter, RacaFileAdapter)
from src.infrastructure.adapters.database import (SQLiteMesaRepository, SQLitePersonagemRepository,
                                                  SQLiteUsuarioRepository)
from src.persistence import DatabaseManager

db_manager = DatabaseManager()
db_manager.create_tables()

usuario_repository = SQLiteUsuarioRepository(db_manager)
mesa_repository = SQLiteMesaRepository(db_manager)
personagem_repository = SQLitePersonagemRepository(db_manager)
raca_repository = RacaFileAdapter()
classe_repository = ClasseFileAdapter()
habilidades_raciais_repository = HabilidadesRaciaisFileAdapter()
pericia_repository = PericiasFileAdapter()

autenticacao_service = AutenticacaoService(usuario_repository)
gerenciar_mesa_uc = GerenciarMesaUseCase(mesa_repository, usuario_repository, personagem_repository)
gerenciar_personagem_uc = GerenciarPersonagemUseCase(
    personagem_repository,
    raca_repository,
    classe_repository,
    habilidades_raciais_repository,
    mesa_repository,
    pericia_repository,
)

_bearer = HTTPBearer(auto_error=False, description="Token obtido em POST /api/v1/auth/login")


def usuario_atual(credenciais: Optional[HTTPAuthorizationCredentials] = Depends(_bearer)) -> Usuario:
    """Dependência: valida o token Bearer e devolve o usuário autenticado (401 caso contrário)."""
    usuario_id = obter_usuario_id_do_token(credenciais.credentials) if credenciais else None
    usuario = usuario_repository.buscar_por_id(usuario_id) if usuario_id else None
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return usuario
