"""Entidade Usuario: conta de acesso ao sistema."""
import uuid
from enum import Enum

from pydantic import BaseModel, Field


class PapelUsuario(str, Enum):
    """
    Papel GLOBAL da conta. Só quem é MESTRE pode criar mesas.
    Dentro de cada mesa, o papel é definido separadamente (ver `Mesa.mestres`/`Mesa.jogadores`).
    """
    JOGADOR = "jogador"
    MESTRE = "mestre"


class Usuario(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    username: str
    hashed_password: str  # nunca a senha em texto puro; gerado pela HashSenhaPort
    papel: PapelUsuario
