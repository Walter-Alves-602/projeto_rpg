from typing import List

from pydantic import BaseModel, ConfigDict, Field

from src.domain.exceptions import DadosInvalidos
from src.domain.models.atributos import calcular_modificador
from src.domain.services.dice_roller import DiceRoller


class Classe(BaseModel):
    model_config = ConfigDict(frozen=True)

    nome: str
    dado_de_vida: str = "1d8"
    quantidade_de_pericias: int = 0
    pericias_disponiveis: List[str] = Field(default_factory=list)
    testes_de_resistencia: List[str] = Field(default_factory=list)
    proficiencias_armas: List[str] = Field(default_factory=list)
    proficiencias_armaduras: List[str] = Field(default_factory=list)
    ferramentas: List[str] = Field(default_factory=list)

    def pontos_de_vida_max(self, nivel: int, constituicao: int) -> int:
        """
        PV com valor fixo por nível (D&D 5e): máximo do dado no 1º nível e
        metade do dado + 1 nos demais, somando o mod. de Constituição em cada nível.
        Cada nível concede no mínimo 1 PV.
        """
        mod_con = calcular_modificador(constituicao)
        pv = max(1, DiceRoller.get_max_value(self.dado_de_vida) + mod_con)
        pv += (nivel - 1) * max(1, DiceRoller.get_average_value(self.dado_de_vida) + mod_con)
        return pv

    def validar_pericias(self, pericias: List[str]) -> List[str]:
        """Garante que as perícias estão na lista da classe e respeitam a quantidade. Remove duplicadas."""
        pericias = list(dict.fromkeys(pericias))
        invalidas = [p for p in pericias if p not in self.pericias_disponiveis]
        if invalidas:
            raise DadosInvalidos(f"Perícias não disponíveis para {self.nome}: {', '.join(invalidas)}.")
        if len(pericias) > self.quantidade_de_pericias:
            raise DadosInvalidos(f"{self.nome} pode escolher no máximo {self.quantidade_de_pericias} perícias.")
        return pericias
