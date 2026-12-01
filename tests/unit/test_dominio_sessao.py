"""Regras de domínio usadas durante a sessão: PV temporário, nível, magias e descanso."""
import pytest

from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import Classe, Magia, Personagem, TipoConjurador
from src.domain.models.conjuracao import espacos_de_magia
from src.domain.models.progressao import xp_para_o_proximo_nivel


def _personagem(**extra) -> Personagem:
    base = dict(nome="P", jogador="u1", raca_nome="Humano", classe_nome="Mago", nivel=1,
                forca=10, destreza=14, constituicao=12, inteligencia=16, sabedoria=10, carisma=10,
                pontos_de_vida_max=20, pontos_de_vida_atual=20, deslocamento=9)
    base.update(extra)
    return Personagem(**base)


def _magia(nome="Mísseis Mágicos", nivel=1, classes=("Mago",)) -> Magia:
    return Magia(nome=nome, nivel=nivel, escola="Evocação", tempo_conjuracao="1 ação", alcance="36 m",
                 duracao="Instantânea", descricao="...", classes=list(classes))


MAGO = Classe(nome="Mago", dado_de_vida="1d6", tipo_conjurador=TipoConjurador.COMPLETO,
              atributo_conjuracao="inteligencia", habilidades_por_nivel={2: ["Tradição Arcana"]})
PALADINO = Classe(nome="Paladino", dado_de_vida="1d10", tipo_conjurador=TipoConjurador.MEIO,
                  atributo_conjuracao="carisma")
GUERREIRO = Classe(nome="Guerreiro", dado_de_vida="1d10")


# ------------------------------------------------------------------ PV temporário


def test_dano_consome_pv_temporario_primeiro():
    p = _personagem()
    p.receber_pontos_de_vida_temporarios(5)
    p.alterar_pontos_de_vida(-3)
    assert (p.pontos_de_vida_temporarios, p.pontos_de_vida_atual) == (2, 20)
    p.alterar_pontos_de_vida(-7)          # 2 do temporário + 5 do atual
    assert (p.pontos_de_vida_temporarios, p.pontos_de_vida_atual) == (0, 15)


def test_pv_temporario_nao_acumula_e_cura_nao_restaura():
    p = _personagem(pontos_de_vida_atual=10)
    p.receber_pontos_de_vida_temporarios(8)
    p.receber_pontos_de_vida_temporarios(5)  # menor: ignorado
    assert p.pontos_de_vida_temporarios == 8
    p.alterar_pontos_de_vida(+4)
    assert (p.pontos_de_vida_temporarios, p.pontos_de_vida_atual) == (8, 14)
    with pytest.raises(DadosInvalidos):
        p.receber_pontos_de_vida_temporarios(-1)


# ------------------------------------------------------------------ progressão


def test_ganho_de_pv_por_nivel():
    assert MAGO.ganho_de_pv_por_nivel(constituicao=12) == 4 + 1           # média do d6 + mod 1
    assert MAGO.ganho_de_pv_por_nivel(constituicao=12, rolagem=6) == 7
    assert MAGO.ganho_de_pv_por_nivel(constituicao=1, rolagem=1) == 1     # mínimo 1


def test_subir_nivel():
    p = _personagem(pontos_de_vida_atual=10)
    p.subir_nivel(5)
    assert (p.nivel, p.pontos_de_vida_max, p.pontos_de_vida_atual) == (2, 25, 15)
    with pytest.raises(DadosInvalidos):
        _personagem(nivel=20).subir_nivel(5)


def test_xp_para_o_proximo_nivel():
    assert xp_para_o_proximo_nivel(1) == 300
    assert xp_para_o_proximo_nivel(19) == 355_000
    assert xp_para_o_proximo_nivel(20) is None


def test_caracteristicas_de_classe():
    assert MAGO.caracteristicas_no_nivel(2) == ["Tradição Arcana"]
    assert MAGO.caracteristicas_no_nivel(3) == []


# ------------------------------------------------------------------ conjuração


@pytest.mark.parametrize("tipo,nivel,esperado", [
    (TipoConjurador.COMPLETO, 1, {1: 2}),
    (TipoConjurador.COMPLETO, 5, {1: 4, 2: 3, 3: 2}),
    (TipoConjurador.COMPLETO, 20, {1: 4, 2: 3, 3: 3, 4: 3, 5: 3, 6: 2, 7: 2, 8: 1, 9: 1}),
    (TipoConjurador.MEIO, 1, {}),
    (TipoConjurador.MEIO, 5, {1: 4, 2: 2}),
    (TipoConjurador.PACTO, 1, {1: 1}),
    (TipoConjurador.PACTO, 11, {5: 3}),
    (TipoConjurador.NENHUM, 10, {}),
])
def test_tabela_de_espacos(tipo, nivel, esperado):
    assert espacos_de_magia(tipo, nivel) == esperado


def test_cd_e_ataque_magico():
    p = _personagem()  # INT 16 (+3), proficiência +2
    assert p.cd_de_magia("inteligencia") == 13
    assert p.bonus_ataque_magico("inteligencia") == 5


def test_classe_valida_magia():
    MAGO.validar_magia(_magia(), nivel=1)
    MAGO.validar_magia(_magia("Truque", nivel=0), nivel=1)
    with pytest.raises(DadosInvalidos, match="círculo"):
        MAGO.validar_magia(_magia("Bola de Fogo", nivel=3), nivel=4)   # 3º círculo só no 5º nível
    with pytest.raises(DadosInvalidos, match="lista"):
        MAGO.validar_magia(_magia(classes=["Clérigo"]), nivel=1)
    with pytest.raises(DadosInvalidos, match="truques"):
        PALADINO.validar_magia(_magia("Truque", nivel=0, classes=["Paladino"]), nivel=5)
    with pytest.raises(DadosInvalidos, match="não conjura"):
        GUERREIRO.validar_magia(_magia(classes=["Guerreiro"]), nivel=5)


def test_aprender_e_esquecer_magia():
    p = _personagem()
    p.aprender_magia("Mísseis Mágicos")
    with pytest.raises(DadosInvalidos):
        p.aprender_magia("Mísseis Mágicos")
    p.esquecer_magia("Mísseis Mágicos")
    with pytest.raises(RecursoNaoEncontrado):
        p.esquecer_magia("Mísseis Mágicos")


def test_gastar_e_recuperar_espacos():
    p = _personagem(pontos_de_vida_atual=5, pontos_de_vida_temporarios=3)
    maximos = {1: 2}
    p.gastar_espaco_de_magia(1, maximos)
    p.gastar_espaco_de_magia(1, maximos)
    assert p.espacos_disponiveis(maximos) == {1: 0}
    with pytest.raises(DadosInvalidos, match="descanso"):
        p.gastar_espaco_de_magia(1, maximos)
    with pytest.raises(DadosInvalidos):
        p.gastar_espaco_de_magia(2, maximos)

    p.descanso_curto(recupera_espacos_de_magia=False)
    assert p.espacos_disponiveis(maximos) == {1: 0}
    p.descanso_longo()
    assert p.espacos_disponiveis(maximos) == {1: 2}
    assert (p.pontos_de_vida_atual, p.pontos_de_vida_temporarios) == (20, 0)


def test_anotacoes():
    p = _personagem()
    p.definir_anotacoes("Devemos 50 PO ao taverneiro.")
    assert p.anotacoes.startswith("Devemos")
    with pytest.raises(DadosInvalidos):
        p.definir_anotacoes("x" * 10_001)
