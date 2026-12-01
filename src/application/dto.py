"""
DTOs (Data Transfer Objects) de entrada e saída dos casos de uso.

São o contrato das portas de entrada: os adaptadores (API, CLI, testes) enviam e recebem
estes objetos e decidem como apresentá-los, sem conhecer repositórios nem o formato do banco.
Usamos `dataclass(frozen=True)` (e não Pydantic) porque aqui não há validação: só transporte.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional

from src.domain.models import Magia, Mesa, Moedas, Personagem, Usuario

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
    pontos_de_vida_temporarios: Optional[int] = None
    anotacoes: Optional[str] = None
    pontos_de_experiencia: Optional[int] = None
    pericias_escolhidas: Optional[List[str]] = None
    moedas: Optional[Moedas] = None        # valores exatos (correção); para ganho/gasto use alterar_moedas
    ajuste_ca: Optional[int] = None


# ---------------------------------------------------------------- saída


@dataclass(frozen=True)
class PericiaCalculada:
    """Perícia com o valor final já calculado para o personagem (mod. + proficiência)."""
    nome: str
    atributo: str
    proficiente: bool
    valor: int


@dataclass(frozen=True)
class HabilidadeDescrita:
    """Habilidade com descrição. `tipo` diz a origem: "racial" (catálogo) ou "extra" (do jogador)."""
    nome: str
    descricao: str
    tipo: Literal["racial", "extra"]


@dataclass(frozen=True)
class CaracteristicaDeClasse:
    nivel: int
    nome: str


@dataclass(frozen=True)
class EspacoDeMagia:
    """Situação dos espaços de um círculo: total (da classe/nível), usados e disponíveis."""
    circulo: int
    total: int
    usados: int
    disponiveis: int


@dataclass(frozen=True)
class Conjuracao:
    """Bloco de magia da ficha; só existe para classes conjuradoras."""
    atributo: str               # chave do atributo de conjuração (ex.: "inteligencia")
    cd_magia: int
    bonus_ataque_magico: int
    espacos: List[EspacoDeMagia]
    magias_conhecidas: List[Magia]


@dataclass(frozen=True)
class FichaPersonagem:
    """Personagem + todos os valores derivados que a ficha exibe."""
    personagem: Personagem
    modificadores: Dict[str, int]
    bonus_proficiencia: int
    classe_armadura: int                     # já considera armadura, escudo, Defesa sem Armadura e ajuste
    iniciativa: int
    peso_total_kg: float
    pericias: List[PericiaCalculada]
    valores_testes_de_resistencia: Dict[str, int]
    habilidades: List[HabilidadeDescrita]
    caracteristicas_de_classe: List[CaracteristicaDeClasse]
    xp_proximo_nivel: Optional[int]          # None no nível máximo
    conjuracao: Optional[Conjuracao]         # None para classes que não conjuram
    pode_editar: bool


@dataclass(frozen=True)
class ResultadoSubirNivel:
    """O app usa `pv_ganho` e `novas_caracteristicas` para mostrar um resumo da subida de nível."""
    ficha: FichaPersonagem
    pv_ganho: int
    rolagem: Optional[int]                   # valor do dado, quando o jogador escolheu rolar
    novas_caracteristicas: List[str]


@dataclass(frozen=True)
class PreviaSubirNivel:
    """O que acontece ao subir de nível, calculado SEM alterar o personagem (para a tela de confirmação)."""
    nivel_atual: int
    proximo_nivel: int
    dado_de_vida: str
    ganho_pv_media: int                      # valor fixo do livro (metade do dado + 1 + mod. CON)
    ganho_pv_rolagem_min: int                # faixa possível ao rolar o dado
    ganho_pv_rolagem_max: int
    pv_max_atual: int
    pv_max_com_media: int
    novas_caracteristicas: List[str]
    novos_espacos_de_magia: Dict[int, int]   # círculo -> espaços a mais em relação ao nível atual
    xp_atual: int
    xp_proximo_nivel: Optional[int]


@dataclass(frozen=True)
class ResumoMesa:
    """Item da lista de mesas: inclui os mestres (com nome) e contadores, para a tela "Minhas mesas"."""
    mesa: Mesa
    mestres: List[Usuario]
    quantidade_jogadores: int
    quantidade_personagens: int
    eh_mestre: bool


@dataclass(frozen=True)
class DetalhesMesa:
    """Mesa com os usuários e personagens já carregados; `eh_mestre` é relativo a quem consultou."""
    mesa: Mesa
    mestres: List[Usuario]
    jogadores: List[Usuario]
    personagens: List[Personagem]
    eh_mestre: bool
