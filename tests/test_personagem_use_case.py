import pytest

from src.application.use_cases import GerenciarPersonagemUseCase
from src.infrastructure.adapters.data_files import ClasseFileAdapter, HabilidadesRaciaisFileAdapter, RacaFileAdapter
from src.infrastructure.adapters.database import SQLitePersonagemRepository
from src.persistence import DatabaseManager


@pytest.fixture
def uc(tmp_path):
    db = DatabaseManager(db_path=str(tmp_path / "uc.db"))
    db.create_tables()
    return GerenciarPersonagemUseCase(
        SQLitePersonagemRepository(db), RacaFileAdapter(), ClasseFileAdapter(), HabilidadesRaciaisFileAdapter()
    )


def _dados(**extra):
    dados = {"nome": "Thorin", "jogador": "u1", "raca_nome": "Anão da Montanha", "classe_nome": "Guerreiro",
             "nivel": 1, "forca": 15, "destreza": 12, "constituicao": 14,
             "inteligencia": 8, "sabedoria": 10, "carisma": 10}
    dados.update(extra)
    return dados


def test_aplica_bonus_racial_e_calcula_pv(uc):
    p = uc.criar_personagem(_dados())
    assert p.forca == 17 and p.constituicao == 16  # +2/+2 do Anão da Montanha
    assert p.pontos_de_vida_max == 10 + 3  # d10 do guerreiro + mod. CON
    assert p.deslocamento == 7.5


def test_pv_considera_nivel(uc):
    p = uc.criar_personagem(_dados(nivel=3))
    # nível 1: 10+3; níveis 2 e 3: (5+1)+3 cada
    assert p.pontos_de_vida_max == 13 + 9 + 9


def test_pv_minimo_por_nivel():
    # CON 1 (mod -5): cada nível ainda concede pelo menos 1 PV
    assert GerenciarPersonagemUseCase.calcular_pontos_de_vida_max("1d6", 2, 1) == 1 + 1


@pytest.mark.parametrize("extra", [
    {"raca_nome": "Inexistente"}, {"classe_nome": "Inexistente"}, {"nivel": 0}, {"nivel": 21},
    {"forca": 0}, {"nome": "   "},
])
def test_dados_invalidos(uc, extra):
    with pytest.raises(ValueError):
        uc.criar_personagem(_dados(**extra))


def test_habilidade_extra(uc):
    p = uc.criar_personagem(_dados())
    uc.adicionar_habilidade_extra(p.id, "Fúria", "desc", "u1")
    with pytest.raises(ValueError):
        uc.adicionar_habilidade_extra(p.id, "fúria", "dup", "u1")
    with pytest.raises(PermissionError):
        uc.adicionar_habilidade_extra(p.id, "Outra", "x", "intruso")
    habilidades = uc.obter_habilidades_com_descricao(uc.buscar_personagem_por_id(p.id))
    assert {"nome": "Fúria", "descricao": "desc", "tipo": "extra"} in habilidades
    assert all(isinstance(h["descricao"], str) for h in habilidades)


def test_listar_por_jogador(uc):
    uc.criar_personagem(_dados())
    uc.criar_personagem(_dados(jogador="u2"))
    assert [p.jogador for p in uc.listar_personagens_por_jogador("u1")] == ["u1"]
