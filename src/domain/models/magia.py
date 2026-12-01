"""Entidade Magia: item do catálogo de magias."""
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class Magia(BaseModel):
    """
    Magia do catálogo (Livro do Jogador). É um dado de referência imutável:
    o personagem guarda só o NOME das magias que conhece (`Personagem.magias_conhecidas`).
    """
    model_config = ConfigDict(frozen=True)

    nome: str
    nivel: int = Field(ge=0, le=9, description="Círculo da magia; 0 = truque")
    escola: str
    tempo_conjuracao: str
    alcance: str
    componentes: List[str] = Field(default_factory=list)
    duracao: str
    descricao: str
    classes: List[str] = Field(default_factory=list)
    em_niveis_superiores: Optional[str] = None

    @property
    def eh_truque(self) -> bool:
        """Truques não gastam espaço de magia."""
        return self.nivel == 0
