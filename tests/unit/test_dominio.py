"""Regras puras do domínio: nenhuma porta, nenhum adaptador."""
import pytest

from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import Classe, Mesa, Pericia, Personagem, Raca


def _personagem(**extra) -> Personagem:
    base = dict(nome="P", jogador="u1", raca_nome="Humano", classe_nome="Guerreiro", nivel=1,
                forca=16, destreza=14, constituicao=12, inteligencia=10, sabedoria=8, carisma=10,
                pontos_de_vida_max=12, pontos_de_vida_atual=12, deslocamento=9,
                testes_de_resistencia=["Força", "Constituição"], pericias_escolhidas=["Atletismo"])
    base.update(extra)
    return Personagem(**base)


def test_raca_aplica_bonus_com_teto():
    raca = Raca(nome="X", bonus_atributos={"forca": 2})
    assert raca.aplicar_bonus({"forca": 29, "destreza": 10}) == {"forca": 30, "destreza": 10}


@pytest.mark.parametrize("nivel,con,esperado", [
    (1, 14, 12),          # d10 + 2
    (3, 14, 12 + 8 + 8),  # (5+1) + 2 por nível extra
    (2, 1, 5 + 1),        # mod CON -5: 1º nível 10-5; 2º nível cai no mínimo de 1 PV
])
def test_classe_calcula_pv(nivel, con, esperado):
    assert Classe(nome="Guerreiro", dado_de_vida="1d10").pontos_de_vida_max(nivel, con) == esperado


def test_classe_valida_pericias():
    classe = Classe(nome="G", quantidade_de_pericias=2, pericias_disponiveis=["Atletismo", "Acrobacia", "Percepção"])
    assert classe.validar_pericias(["Atletismo", "Atletismo"]) == ["Atletismo"]
    with pytest.raises(DadosInvalidos):
        classe.validar_pericias(["Arcanismo"])
    with pytest.raises(DadosInvalidos):
        classe.validar_pericias(["Atletismo", "Acrobacia", "Percepção"])


def test_personagem_valores_derivados():
    p = _personagem(nivel=5)
    assert p.bonus_proficiencia == 3
    assert p.iniciativa == 2 and p.classe_armadura == 12
    assert p.valor_pericia(Pericia(nome="Atletismo", atributo="forca")) == 3 + 3
    assert p.valor_pericia(Pericia(nome="Furtividade", atributo="destreza")) == 2
    assert p.valor_teste_de_resistencia("forca") == 6
    assert p.valor_teste_de_resistencia("sabedoria") == -1


def test_personagem_pontos_de_vida_limitados():
    p = _personagem()
    p.alterar_pontos_de_vida(-20)
    assert p.pontos_de_vida_atual == 0
    p.alterar_pontos_de_vida(+50)
    assert p.pontos_de_vida_atual == 12


def test_personagem_habilidades_extras():
    p = _personagem()
    p.adicionar_habilidade_extra("Fúria", "Dano extra")
    with pytest.raises(DadosInvalidos):
        p.adicionar_habilidade_extra("fúria")
    p.remover_habilidade_extra("FÚRIA")
    with pytest.raises(RecursoNaoEncontrado):
        p.remover_habilidade_extra("Fúria")


def test_personagem_validacoes():
    p = _personagem()
    with pytest.raises(DadosInvalidos):
        p.renomear("  ")
    with pytest.raises(DadosInvalidos):
        p.definir_experiencia(-1)
    p.definir_inventario(["Corda", "  ", " Tocha "])
    assert p.inventario == ["Corda", "Tocha"]


def test_mesa_pertencimento():
    mesa = Mesa(nome="M", mestres=["m"], jogadores=["j"], personagens=["p"])
    assert mesa.eh_mestre("m") and not mesa.eh_mestre("j")
    assert mesa.eh_membro("j") and not mesa.eh_membro("x")
    assert mesa.contem_personagem("p")
