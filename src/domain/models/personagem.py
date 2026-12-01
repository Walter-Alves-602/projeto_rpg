import uuid
from typing import Dict, List

from pydantic import BaseModel, ConfigDict, Field

from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado
from src.domain.models.atributos import ATRIBUTOS, NOMES_ATRIBUTOS, calcular_modificador
from src.domain.models.pericia import Pericia


class HabilidadeExtra(BaseModel):
    """Habilidade personalizada adicionada pelo jogador (talentos, itens mágicos, características de classe...)."""
    model_config = ConfigDict(frozen=True)

    nome: str
    descricao: str = ""


class Personagem(BaseModel):
    """Entidade central: a ficha do personagem. Atributos já incluem os bônus raciais."""
    model_config = ConfigDict(validate_assignment=True)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    jogador: str
    raca_nome: str
    classe_nome: str
    nivel: int = 1
    pontos_de_experiencia: int = 0

    forca: int
    destreza: int
    constituicao: int
    inteligencia: int
    sabedoria: int
    carisma: int

    pontos_de_vida_max: int
    pontos_de_vida_atual: int
    deslocamento: float

    habilidades_raciais: List[str] = Field(default_factory=list)
    habilidades_extras: List[HabilidadeExtra] = Field(default_factory=list)
    proficiencias_armas: List[str] = Field(default_factory=list)
    proficiencias_armaduras: List[str] = Field(default_factory=list)
    testes_de_resistencia: List[str] = Field(default_factory=list)
    pericias_escolhidas: List[str] = Field(default_factory=list)
    inventario: List[str] = Field(default_factory=list)
    linguas: List[str] = Field(default_factory=list)
    ferramentas: List[str] = Field(default_factory=list)

    # ------------------------------------------------------------------ valores derivados

    @property
    def atributos(self) -> Dict[str, int]:
        return {attr: getattr(self, attr) for attr in ATRIBUTOS}

    @property
    def modificadores_atributo(self) -> Dict[str, int]:
        return {attr: calcular_modificador(valor) for attr, valor in self.atributos.items()}

    @property
    def bonus_proficiencia(self) -> int:
        """+2 no nível 1, +1 a cada 4 níveis."""
        return 2 + (self.nivel - 1) // 4

    @property
    def iniciativa(self) -> int:
        return calcular_modificador(self.destreza)

    @property
    def classe_armadura(self) -> int:
        """CA sem armadura (10 + mod. de Destreza). Armaduras ainda não são modeladas."""
        return 10 + calcular_modificador(self.destreza)

    def eh_proficiente_em(self, pericia: Pericia) -> bool:
        return pericia.nome in self.pericias_escolhidas

    def valor_pericia(self, pericia: Pericia) -> int:
        bonus = self.bonus_proficiencia if self.eh_proficiente_em(pericia) else 0
        return self.modificadores_atributo[pericia.atributo] + bonus

    def valor_teste_de_resistencia(self, atributo: str) -> int:
        proficiente = NOMES_ATRIBUTOS[atributo] in self.testes_de_resistencia
        return self.modificadores_atributo[atributo] + (self.bonus_proficiencia if proficiente else 0)

    # ------------------------------------------------------------------ comportamento

    def renomear(self, nome: str) -> None:
        nome = nome.strip()
        if not nome:
            raise DadosInvalidos("O nome do personagem é obrigatório.")
        self.nome = nome

    def definir_pontos_de_vida(self, valor: int) -> None:
        """Define o PV atual, limitado entre 0 e o máximo."""
        self.pontos_de_vida_atual = max(0, min(valor, self.pontos_de_vida_max))

    def alterar_pontos_de_vida(self, delta: int) -> None:
        """Delta negativo é dano; positivo é cura."""
        self.definir_pontos_de_vida(self.pontos_de_vida_atual + delta)

    def definir_experiencia(self, xp: int) -> None:
        if xp < 0:
            raise DadosInvalidos("Pontos de experiência não podem ser negativos.")
        self.pontos_de_experiencia = xp

    def definir_inventario(self, itens: List[str]) -> None:
        self.inventario = [item.strip() for item in itens if item.strip()]

    def adicionar_habilidade_extra(self, nome: str, descricao: str = "") -> None:
        nome = nome.strip()
        if not nome:
            raise DadosInvalidos("O nome da habilidade é obrigatório.")
        if any(h.nome.lower() == nome.lower() for h in self.habilidades_extras):
            raise DadosInvalidos("Habilidade extra já existe.")
        self.habilidades_extras = [*self.habilidades_extras, HabilidadeExtra(nome=nome, descricao=descricao.strip())]

    def remover_habilidade_extra(self, nome: str) -> None:
        restantes = [h for h in self.habilidades_extras if h.nome.lower() != nome.lower()]
        if len(restantes) == len(self.habilidades_extras):
            raise RecursoNaoEncontrado("Habilidade extra não encontrada.")
        self.habilidades_extras = restantes
