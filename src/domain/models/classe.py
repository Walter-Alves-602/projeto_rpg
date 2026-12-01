"""Entidade Classe: dado de referência que concentra as regras dependentes da classe."""
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.domain.exceptions import DadosInvalidos
from src.domain.models.atributos import calcular_modificador
from src.domain.models.conjuracao import TipoConjurador, conhece_truques, espacos_de_magia
from src.domain.models.magia import Magia
from src.domain.services.dice_roller import DiceRoller


class Classe(BaseModel):
    """
    Classe de personagem (Guerreiro, Mago...). Dado de referência imutável, carregado
    do catálogo, que concentra as regras que dependem da classe: PV, perícias e conjuração.
    """
    model_config = ConfigDict(frozen=True)

    nome: str
    dado_de_vida: str = "1d8"
    quantidade_de_pericias: int = 0
    pericias_disponiveis: List[str] = Field(default_factory=list)
    testes_de_resistencia: List[str] = Field(default_factory=list)
    proficiencias_armas: List[str] = Field(default_factory=list)
    proficiencias_armaduras: List[str] = Field(default_factory=list)
    ferramentas: List[str] = Field(default_factory=list)
    # nível -> características ganhas naquele nível (ex.: {1: ["Fúria", ...], 2: [...]})
    habilidades_por_nivel: Dict[int, List[str]] = Field(default_factory=dict)
    tipo_conjurador: TipoConjurador = TipoConjurador.NENHUM
    # Chave do atributo de conjuração (ex.: "inteligencia" para o Mago); None para não conjuradores
    atributo_conjuracao: Optional[str] = None
    # Defesa sem Armadura: atributo somado à CA quando o personagem não usa armadura
    # (Bárbaro: "constituicao"; Monge: "sabedoria"). None para as demais classes.
    defesa_sem_armadura: Optional[str] = None
    # O Bárbaro mantém a Defesa sem Armadura usando escudo; o Monge perde
    defesa_sem_armadura_com_escudo: bool = True

    # ------------------------------------------------------------------ pontos de vida

    def ganho_de_pv_por_nivel(self, constituicao: int, rolagem: Optional[int] = None) -> int:
        """
        PV ganho ao subir um nível (do 2º em diante).

        :param rolagem: resultado do dado de vida, se o jogador escolheu rolar.
                        Sem rolagem, usa o valor fixo do livro (metade do dado + 1).
        :return: ganho somado ao mod. de Constituição, nunca menor que 1.
        """
        base = rolagem if rolagem is not None else DiceRoller.get_average_value(self.dado_de_vida)
        return max(1, base + calcular_modificador(constituicao))

    def pontos_de_vida_max(self, nivel: int, constituicao: int) -> int:
        """
        PV máximo usando valor fixo: máximo do dado no 1º nível e o valor
        de `ganho_de_pv_por_nivel` em cada nível seguinte.
        """
        primeiro_nivel = max(1, DiceRoller.get_max_value(self.dado_de_vida) + calcular_modificador(constituicao))
        return primeiro_nivel + (nivel - 1) * self.ganho_de_pv_por_nivel(constituicao)

    # ------------------------------------------------------------------ perícias e características

    def validar_pericias(self, pericias: List[str]) -> List[str]:
        """Garante que as perícias estão na lista da classe e respeitam a quantidade. Remove duplicadas."""
        pericias = list(dict.fromkeys(pericias))
        invalidas = [p for p in pericias if p not in self.pericias_disponiveis]
        if invalidas:
            raise DadosInvalidos(f"Perícias não disponíveis para {self.nome}: {', '.join(invalidas)}.")
        if len(pericias) > self.quantidade_de_pericias:
            raise DadosInvalidos(f"{self.nome} pode escolher no máximo {self.quantidade_de_pericias} perícias.")
        return pericias

    def caracteristicas_no_nivel(self, nivel: int) -> List[str]:
        """Características de classe ganhas exatamente neste nível."""
        return list(self.habilidades_por_nivel.get(nivel, []))

    # ------------------------------------------------------------------ conjuração

    @property
    def eh_conjurador(self) -> bool:
        return self.tipo_conjurador != TipoConjurador.NENHUM

    def espacos_de_magia(self, nivel: int) -> Dict[int, int]:
        """Espaços máximos por círculo neste nível de personagem (ver `conjuracao.espacos_de_magia`)."""
        return espacos_de_magia(self.tipo_conjurador, nivel)

    def validar_magia(self, magia: Magia, nivel: int) -> None:
        """
        Verifica se um personagem desta classe, neste nível, pode aprender a magia:
        a magia precisa ser da lista da classe e de um círculo que ele já consegue conjurar.
        """
        if not self.eh_conjurador:
            raise DadosInvalidos(f"{self.nome} não conjura magias.")
        if self.nome not in magia.classes:
            raise DadosInvalidos(f"'{magia.nome}' não está na lista de magias de {self.nome}.")
        if magia.eh_truque:
            if not conhece_truques(self.tipo_conjurador):
                raise DadosInvalidos(f"{self.nome} não aprende truques.")
            return
        circulo_maximo = max(self.espacos_de_magia(nivel), default=0)
        if magia.nivel > circulo_maximo:
            raise DadosInvalidos(
                f"'{magia.nome}' é de {magia.nivel}º círculo; no nível {nivel} {self.nome} conjura até o {circulo_maximo}º."
            )
