"""Serviço de domínio para rolagem de dados com a notação de RPG (ex.: "2d6+3")."""
import re
from dataclasses import dataclass
from random import randint
from typing import List, Tuple, Union


@dataclass(frozen=True)
class ResultadoRolagem:
    """Resultado detalhado: o app mostra cada dado, não só o total."""
    notacao: str
    rolagens: List[int]
    modificador: int
    total: int


# NdM, NdM+X, NdM-X, dM (N assume 1). Espaços são ignorados.
_NOTACAO_REGEX = re.compile(r"^(\d*)d(\d+)([+-]\d+)?$", re.IGNORECASE)


class DiceRoller:
    """
    Métodos estáticos e sem estado. Usa `random.randint`, suficiente para um jogo
    (não é um gerador criptográfico, nem precisa ser).
    """
    @staticmethod
    def parse_notation(dice_notation: str) -> Tuple[int, int, int]:
        """
        Interpreta uma notação de dados ('2d6+3', 'd20', '1d8-1').

        :return: tupla (num_dice, num_sides, mod).
        :raises ValueError: se a notação for inválida.
        """
        match = _NOTACAO_REGEX.match(dice_notation.replace(" ", ""))
        if not match:
            raise ValueError(f"Notação de dados inválida: '{dice_notation}'. Use o formato 'NdM', 'NdM+X' ou 'NdM-X'.")
        num_dice = int(match.group(1)) if match.group(1) else 1
        num_sides = int(match.group(2))
        mod = int(match.group(3)) if match.group(3) else 0
        if num_dice < 1 or num_sides < 1:
            raise ValueError("O número de dados e de lados deve ser pelo menos 1.")
        return num_dice, num_sides, mod

    @staticmethod
    def roll_by_params(num_sides: int, num_dice: int = 1, mod: int = 0) -> int:
        """
        Rola `num_dice` dados de `num_sides` lados e soma `mod`.

        Exemplo: roll_by_params(6, 2, 3) rola 2d6+3.
        """
        if num_sides < 1 or num_dice < 1:
            raise ValueError("O número de dados e de lados deve ser pelo menos 1.")
        return sum(randint(1, num_sides) for _ in range(num_dice)) + mod

    @staticmethod
    def roll_by_notation(dice_notation: str) -> int:
        """Rola dados a partir de uma notação como '2d6+3'."""
        num_dice, num_sides, mod = DiceRoller.parse_notation(dice_notation)
        return DiceRoller.roll_by_params(num_sides, num_dice, mod)

    @staticmethod
    def roll_detailed(dice_notation: str) -> "ResultadoRolagem":
        """Rola a notação e devolve cada dado individualmente, além do total."""
        num_dice, num_sides, mod = DiceRoller.parse_notation(dice_notation)
        rolagens = [randint(1, num_sides) for _ in range(num_dice)]
        return ResultadoRolagem(
            notacao=f"{num_dice}d{num_sides}{mod:+d}" if mod else f"{num_dice}d{num_sides}",
            rolagens=rolagens,
            modificador=mod,
            total=sum(rolagens) + mod,
        )

    @staticmethod
    def roll(arg1: Union[int, str], num_dice: int = 1, mod: int = 0) -> int:
        """
        Rola dados a partir de parâmetros ou de uma notação.

        roll(6, 2, 3) == rolagem de 2d6+3; roll("2d6+3") idem.
        """
        if isinstance(arg1, str):
            return DiceRoller.roll_by_notation(arg1)
        return DiceRoller.roll_by_params(arg1, num_dice, mod)

    @staticmethod
    def get_max_value(dice_notation: str) -> int:
        """Valor máximo possível de uma notação (ex.: '2d6+1' -> 13)."""
        num_dice, num_sides, mod = DiceRoller.parse_notation(dice_notation)
        return num_dice * num_sides + mod

    @staticmethod
    def get_average_value(dice_notation: str) -> int:
        """
        Valor fixo por nível usado em D&D 5e para pontos de vida: metade do dado + 1
        (ex.: '1d8' -> 5, '1d12' -> 7), multiplicado pelo número de dados, mais o modificador.
        """
        num_dice, num_sides, mod = DiceRoller.parse_notation(dice_notation)
        return num_dice * (num_sides // 2 + 1) + mod
