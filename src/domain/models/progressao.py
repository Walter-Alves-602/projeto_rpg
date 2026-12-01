"""
Tabela de progressão por experiência (Livro do Jogador, cap. 1).

Subir de nível é uma ação explícita do jogador (POST .../subir-nivel), e não algo
automático ao atingir o XP. Assim a ficha também serve para mesas que usam
"progressão por marco" (o mestre decide quando todos sobem), comum em jogos ao vivo.
"""
from typing import Dict, Optional

from src.domain.models.atributos import NIVEL_MAX

# nível -> XP mínimo para estar nele
XP_POR_NIVEL: Dict[int, int] = {
    1: 0, 2: 300, 3: 900, 4: 2_700, 5: 6_500,
    6: 14_000, 7: 23_000, 8: 34_000, 9: 48_000, 10: 64_000,
    11: 85_000, 12: 100_000, 13: 120_000, 14: 140_000, 15: 165_000,
    16: 195_000, 17: 225_000, 18: 265_000, 19: 305_000, 20: 355_000,
}


def xp_para_o_proximo_nivel(nivel: int) -> Optional[int]:
    """XP necessário para o próximo nível, ou None se já estiver no nível máximo."""
    return XP_POR_NIVEL[nivel + 1] if nivel < NIVEL_MAX else None
