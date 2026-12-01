import pytest

from src.domain.services import DiceRoller


@pytest.mark.parametrize("notacao,esperado", [
    ("1d8", (1, 8, 0)),
    ("d20", (1, 20, 0)),
    ("2d6+3", (2, 6, 3)),
    ("1d8-1", (1, 8, -1)),
    (" 3D4 + 2 ", (3, 4, 2)),
])
def test_parse_notation(notacao, esperado):
    assert DiceRoller.parse_notation(notacao) == esperado


@pytest.mark.parametrize("notacao", ["", "abc", "2d", "d", "2d6+", "2d6+1+1", "-1d8", "0d6", "1d0"])
def test_parse_notation_invalida(notacao):
    with pytest.raises(ValueError):
        DiceRoller.parse_notation(notacao)


def test_roll_respeita_limites():
    for _ in range(200):
        assert 5 <= DiceRoller.roll("2d6+3") <= 15
        assert 1 <= DiceRoller.roll(20) <= 20
        assert 3 <= DiceRoller.roll(6, 3) <= 18


def test_roll_parametros_invalidos():
    with pytest.raises(ValueError):
        DiceRoller.roll(0)


def test_valores_max_e_medio():
    assert DiceRoller.get_max_value("2d6+1") == 13
    assert DiceRoller.get_average_value("1d8") == 5
    assert DiceRoller.get_average_value("1d12") == 7
