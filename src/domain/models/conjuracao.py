"""
Regras de conjuração de D&D 5e: tabelas de espaços de magia por tipo de conjurador.

As tabelas ficam no domínio (e não num arquivo de dados acessado por porta) porque são
regras universais do sistema, iguais para qualquer campanha. Já "qual classe é de qual
tipo" é dado de cada classe e vem do repositório de classes.

Simplificações conscientes:
- não há limite de magias conhecidas/preparadas por classe (o jogador administra);
- subclasses conjuradoras (Cavaleiro Arcano, Trapaceiro Arcano) não são modeladas.
"""
from enum import Enum
from typing import Dict, List


class TipoConjurador(str, Enum):
    NENHUM = "nenhum"        # Bárbaro, Guerreiro, Ladino, Monge
    COMPLETO = "completo"    # Bardo, Clérigo, Druida, Feiticeiro, Mago
    MEIO = "meio"            # Paladino, Patrulheiro (começam a conjurar no 2º nível, sem truques)
    PACTO = "pacto"          # Bruxo: poucos espaços, todos do mesmo nível, recuperados em descanso curto


# Índice da lista = nível de personagem - 1. Cada item: quantidade de espaços do 1º ao 9º círculo.
_ESPACOS_COMPLETO: List[List[int]] = [
    [2], [3], [4, 2], [4, 3], [4, 3, 2], [4, 3, 3], [4, 3, 3, 1], [4, 3, 3, 2],
    [4, 3, 3, 3, 1], [4, 3, 3, 3, 2], [4, 3, 3, 3, 2, 1], [4, 3, 3, 3, 2, 1],
    [4, 3, 3, 3, 2, 1, 1], [4, 3, 3, 3, 2, 1, 1], [4, 3, 3, 3, 2, 1, 1, 1], [4, 3, 3, 3, 2, 1, 1, 1],
    [4, 3, 3, 3, 2, 1, 1, 1, 1], [4, 3, 3, 3, 3, 1, 1, 1, 1], [4, 3, 3, 3, 3, 2, 1, 1, 1],
    [4, 3, 3, 3, 3, 2, 2, 1, 1],
]

_ESPACOS_MEIO: List[List[int]] = [
    [], [2], [3], [3], [4, 2], [4, 2], [4, 3], [4, 3], [4, 3, 2], [4, 3, 2],
    [4, 3, 3], [4, 3, 3], [4, 3, 3, 1], [4, 3, 3, 1], [4, 3, 3, 2], [4, 3, 3, 2],
    [4, 3, 3, 3, 1], [4, 3, 3, 3, 1], [4, 3, 3, 3, 2], [4, 3, 3, 3, 2],
]

# Bruxo: (quantidade de espaços, círculo de todos eles) por nível
_ESPACOS_PACTO: List[tuple] = [
    (1, 1), (2, 1), (2, 2), (2, 2), (2, 3), (2, 3), (2, 4), (2, 4), (2, 5), (2, 5),
    (3, 5), (3, 5), (3, 5), (3, 5), (3, 5), (3, 5), (4, 5), (4, 5), (4, 5), (4, 5),
]


def espacos_de_magia(tipo: TipoConjurador, nivel: int) -> Dict[int, int]:
    """
    Espaços de magia máximos para o tipo de conjurador e nível de personagem.

    :return: {círculo: quantidade}. Ex.: Mago nível 3 -> {1: 4, 2: 2}. Vazio para não conjuradores.
    """
    if tipo == TipoConjurador.COMPLETO:
        linha = _ESPACOS_COMPLETO[nivel - 1]
    elif tipo == TipoConjurador.MEIO:
        linha = _ESPACOS_MEIO[nivel - 1]
    elif tipo == TipoConjurador.PACTO:
        quantidade, circulo = _ESPACOS_PACTO[nivel - 1]
        return {circulo: quantidade}
    else:
        return {}
    return {circulo: qtd for circulo, qtd in enumerate(linha, start=1)}


def conhece_truques(tipo: TipoConjurador) -> bool:
    """Meio-conjuradores (Paladino/Patrulheiro) não aprendem truques no Livro do Jogador."""
    return tipo in (TipoConjurador.COMPLETO, TipoConjurador.PACTO)
