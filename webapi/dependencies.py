from pathlib import Path
from typing import Optional

from fastapi import Request
from fastapi.templating import Jinja2Templates

from src.application.use_cases import GerenciarMesaUseCase, GerenciarPersonagemUseCase
from src.domain.models import Usuario
from src.domain.services import AutenticacaoService
from src.infrastructure.adapters.data_files import ClasseFileAdapter, HabilidadesRaciaisFileAdapter, RacaFileAdapter
from src.infrastructure.adapters.database import (SQLiteMesaRepository, SQLitePersonagemRepository,
                                                  SQLiteUsuarioRepository)
from src.persistence import DatabaseManager

WEBAPI_DIR = Path(__file__).resolve().parent

db_manager = DatabaseManager()
db_manager.create_tables()

usuario_repository = SQLiteUsuarioRepository(db_manager)
mesa_repository = SQLiteMesaRepository(db_manager)
personagem_repository = SQLitePersonagemRepository(db_manager)
raca_repository = RacaFileAdapter()
classe_repository = ClasseFileAdapter()
habilidades_raciais_repository = HabilidadesRaciaisFileAdapter()

autenticacao_service = AutenticacaoService(usuario_repository)
gerenciar_mesa_uc = GerenciarMesaUseCase(mesa_repository, usuario_repository, personagem_repository)
gerenciar_personagem_uc = GerenciarPersonagemUseCase(
    personagem_repository, raca_repository, classe_repository, habilidades_raciais_repository, mesa_repository
)

templates = Jinja2Templates(directory=str(WEBAPI_DIR / "templates"))


class NaoAutenticado(Exception):
    """Lançada quando uma rota exige login e não há usuário válido na sessão."""


def obter_usuario_logado(request: Request) -> Optional[Usuario]:
    usuario_id = request.session.get("user_id")
    if not usuario_id:
        return None
    usuario = usuario_repository.buscar_por_id(usuario_id)
    if not usuario:
        request.session.clear()
    return usuario


def exigir_usuario(request: Request) -> Usuario:
    """Dependência do FastAPI: retorna o usuário logado ou redireciona para /login."""
    usuario = obter_usuario_logado(request)
    if not usuario:
        raise NaoAutenticado()
    return usuario
