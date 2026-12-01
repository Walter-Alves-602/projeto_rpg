"""Entidade Raca: dado de referência com os bônus e traços raciais."""
from typing import Dict, List

from pydantic import BaseModel, ConfigDict, Field

from src.domain.models.atributos import ATRIBUTO_MAX


class Raca(BaseModel):
    """Imutável (`frozen=True`): raças vêm do catálogo e não mudam durante o jogo."""
    model_config = ConfigDict(frozen=True)

    nome: str
    bonus_atributos: Dict[str, int] = Field(default_factory=dict)
    deslocamento: float = 9.0
    linguas: List[str] = Field(default_factory=list)
    habilidades_raciais: List[str] = Field(default_factory=list)

    def aplicar_bonus(self, atributos_base: Dict[str, int]) -> Dict[str, int]:
        """Soma os bônus raciais aos atributos base, respeitando o máximo de D&D 5e."""
        return {
            attr: min(ATRIBUTO_MAX, valor + self.bonus_atributos.get(attr, 0))
            for attr, valor in atributos_base.items()
        }
