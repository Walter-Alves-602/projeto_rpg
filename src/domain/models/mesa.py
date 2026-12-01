"""Entidade Mesa: um grupo de jogo, com seus mestres, jogadores e personagens."""
import uuid
from typing import List

from pydantic import BaseModel, Field


class Mesa(BaseModel):
    """
    Guarda apenas IDs (de usuários e personagens), não os objetos: cada um é carregado
    pelo seu próprio repositório quando necessário.
    """

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    descricao: str = ""
    mestres: List[str] = Field(default_factory=list)      # IDs de usuários
    jogadores: List[str] = Field(default_factory=list)    # IDs de usuários
    personagens: List[str] = Field(default_factory=list)  # IDs de personagens

    def eh_mestre(self, usuario_id: str) -> bool:
        return usuario_id in self.mestres

    def eh_membro(self, usuario_id: str) -> bool:
        return usuario_id in self.mestres or usuario_id in self.jogadores

    def contem_personagem(self, personagem_id: str) -> bool:
        return personagem_id in self.personagens
