"""
DTOs de saída dos casos de uso.

São o contrato das portas de entrada: os adaptadores (API, CLI, testes) recebem
estes objetos e decidem como apresentá-los, sem conhecer os repositórios.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional

from src.domain.models import Mesa, Personagem, Usuario

# ---------------------------------------------------------------- entrada


@dataclass(frozen=True)
class DadosNovoPersonagem:
    """Atributos BASE (sem bônus racial): o caso de uso aplica os bônus da raça."""
    nome: str
    raca_nome: str
    classe_nome: str
    nivel: int = 1
    forca: int = 10
    destreza: int = 10
    constituicao: int = 10
    inteligencia: int = 10
    sabedoria: int = 10
    carisma: int = 10
    pericias_escolhidas: List[str] = field(default_factory=list)


@dataclass(frozen=True)
class AlteracoesPersonagem:
    """Atualização parcial dos campos usados durante o jogo. None = não alterar."""
    nome: Optional[str] = None
    pontos_de_vida_atual: Optional[int] = None
    pontos_de_experiencia: Optional[int] = None
    inventario: Optional[List[str]] = None
    pericias_escolhidas: Optional[List[str]] = None


# ---------------------------------------------------------------- saída


@dataclass(frozen=True)
class PericiaCalculada:
    nome: str
    atributo: str
    proficiente: bool
    valor: int


@dataclass(frozen=True)
class HabilidadeDescrita:
    nome: str
    descricao: str
    tipo: Literal["racial", "extra"]


@dataclass(frozen=True)
class FichaPersonagem:
    """Personagem + todos os valores derivados que a ficha exibe."""
    personagem: Personagem
    modificadores: Dict[str, int]
    bonus_proficiencia: int
    classe_armadura: int
    iniciativa: int
    pericias: List[PericiaCalculada]
    valores_testes_de_resistencia: Dict[str, int]
    habilidades: List[HabilidadeDescrita]
    pode_editar: bool


@dataclass(frozen=True)
class DetalhesMesa:
    mesa: Mesa
    mestres: List[Usuario]
    jogadores: List[Usuario]
    personagens: List[Personagem]
    eh_mestre: bool
