import uuid
from typing import Dict, List

from pydantic import BaseModel, ConfigDict, Field

class Personagem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    jogador: str
    raca_nome: str
    classe_nome: str
    nivel: int = 1
    pontos_de_experiencia: int = 0

    # Atributos base (após modificadores de raça já aplicados pelo Use Case)
    forca: int
    destreza: int
    constituicao: int
    inteligencia: int
    sabedoria: int
    carisma: int


    # Atributos derivados
    pontos_de_vida_max: int
    pontos_de_vida_atual: int
    deslocamento: float

    # Listas de proficiências, habilidades, etc.
    habilidades_raciais: List[str] = Field(default_factory=list)
    habilidades_extras: List[dict] = Field(default_factory=list)
    proficiencias_armas: List[str] = Field(default_factory=list)
    proficiencias_armaduras: List[str] = Field(default_factory=list)
    testes_de_resistencia: List[str] = Field(default_factory=list)
    pericias_escolhidas: List[str] = Field(default_factory=list)
    inventario: List[str] = Field(default_factory=list)
    linguas: List[str] = Field(default_factory=list)
    ferramentas: List[str] = Field(default_factory=list)

    @property
    def atributos(self) -> Dict[str, int]:
        return {
            "forca": self.forca, "destreza": self.destreza, "constituicao": self.constituicao,
            "inteligencia": self.inteligencia, "sabedoria": self.sabedoria, "carisma": self.carisma
        }

    @property
    def modificadores_atributo(self) -> Dict[str, int]:
        return {attr: calcular_modificador(valor) for attr, valor in self.atributos.items()}

    @property
    def bonus_proficiencia(self) -> int:
        """Bônus de proficiência de D&D 5e: +2 no nível 1, +1 a cada 4 níveis."""
        return 2 + (self.nivel - 1) // 4

    @property
    def iniciativa(self) -> int:
        return calcular_modificador(self.destreza)

    @property
    def classe_armadura(self) -> int:
        """CA sem armadura (10 + mod. de Destreza). Armaduras ainda não são modeladas."""
        return 10 + calcular_modificador(self.destreza)


def calcular_modificador(valor: int) -> int:
    return (valor - 10) // 2
