"""Caso de uso de rolagem de dados avulsa (fora da ficha)."""
from src.domain.exceptions import DadosInvalidos
from src.domain.services import DiceRoller, ResultadoRolagem

MAX_DADOS, MAX_LADOS = 100, 1000


class RolarDadosUseCase:
    """Envolve o `DiceRoller` com limites de uso e converte erros de notação em `DadosInvalidos`."""

    def rolar(self, notacao: str) -> ResultadoRolagem:
        """Rola dados pela notação (ex.: '1d20+5'), com limites para evitar abuso."""
        try:
            num_dados, lados, _ = DiceRoller.parse_notation(notacao)
        except ValueError as e:
            raise DadosInvalidos(str(e)) from e
        if num_dados > MAX_DADOS or lados > MAX_LADOS:
            raise DadosInvalidos(f"Máximo de {MAX_DADOS} dados de até {MAX_LADOS} lados.")
        return DiceRoller.roll_detailed(notacao)
