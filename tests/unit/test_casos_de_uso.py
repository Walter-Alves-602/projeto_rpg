"""Casos de uso rodando com adaptadores em memória (sem banco, sem HTTP)."""
import pytest

from tests.unit.conftest import dados_thorin
from src.application.dto import AlteracoesPersonagem
from src.domain.exceptions import AcessoNegado, DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import PapelUsuario

# ------------------------------------------------------------------ autenticação


def test_registro_e_login(app):
    usuario = app.auth.registrar(" frodo ", "senha123", PapelUsuario.JOGADOR)
    assert usuario.username == "frodo"
    assert usuario.hashed_password != "senha123"  # a senha passa pela porta de hash
    assert app.auth.autenticar("frodo", "senha123").id == usuario.id
    assert app.auth.autenticar("frodo", "errada") is None
    with pytest.raises(DadosInvalidos):
        app.auth.registrar("frodo", "outra", PapelUsuario.JOGADOR)
    with pytest.raises(DadosInvalidos):
        app.auth.registrar("sam", "x" * 73, PapelUsuario.JOGADOR)


# ------------------------------------------------------------------ catálogo e dados


def test_catalogo(app):
    assert any(r.nome == "Elfo" for r in app.catalogo.listar_racas())
    assert app.catalogo.obter_classe("Mago").dado_de_vida == "1d6"
    with pytest.raises(RecursoNaoEncontrado):
        app.catalogo.obter_classe("Inexistente")
    nomes = [p.nome for p in app.catalogo.listar_pericias()]
    assert nomes == sorted(nomes)


def test_rolar_dados(app):
    r = app.dados.rolar("3d6+2")
    assert len(r.rolagens) == 3 and r.total == sum(r.rolagens) + 2
    for invalida in ["abc", "101d6", "1d1001"]:
        with pytest.raises(DadosInvalidos):
            app.dados.rolar(invalida)


# ------------------------------------------------------------------ personagens


def test_criar_personagem_aplica_regras(app, novo_usuario):
    jogador = novo_usuario()
    ficha = app.personagens.criar_personagem(dados_thorin(pericias_escolhidas=["Atletismo"]), jogador.id)
    p = ficha.personagem
    assert (p.forca, p.constituicao) == (17, 16)          # bônus do Anão da Montanha
    assert p.pontos_de_vida_max == 13                     # d10 + mod CON 3
    assert p.proficiencias_armas == ["Armas simples", "Armas marciais"]
    assert next(x for x in ficha.pericias if x.nome == "Atletismo").valor == 5
    assert ficha.valores_testes_de_resistencia["constituicao"] == 5
    assert ficha.pode_editar
    assert [x.id for x in app.personagens.listar_personagens_por_jogador(jogador.id)] == [p.id]


@pytest.mark.parametrize("extra", [
    {"raca_nome": "Inexistente"}, {"classe_nome": "Inexistente"}, {"nivel": 21}, {"forca": 0},
    {"nome": "  "}, {"pericias_escolhidas": ["Arcanismo"]},
])
def test_criar_personagem_invalido(app, novo_usuario, extra):
    with pytest.raises(DadosInvalidos):
        app.personagens.criar_personagem(dados_thorin(**extra), novo_usuario().id)


def test_atualizar_ficha(app, novo_usuario):
    jogador = novo_usuario()
    pid = app.personagens.criar_personagem(dados_thorin(), jogador.id).personagem.id

    ficha = app.personagens.atualizar_personagem(
        pid, jogador.id, AlteracoesPersonagem(pontos_de_vida_atual=99, pontos_de_experiencia=300, inventario=["Machado"])
    )
    assert ficha.personagem.pontos_de_vida_atual == 13
    assert ficha.personagem.pontos_de_experiencia == 300
    assert app.personagens.alterar_pontos_de_vida(pid, jogador.id, -4).personagem.pontos_de_vida_atual == 9

    ficha = app.personagens.adicionar_habilidade_extra(pid, jogador.id, "Segundo Fôlego", "Recupera PV")
    assert any(h.tipo == "extra" and h.nome == "Segundo Fôlego" for h in ficha.habilidades)
    assert any(h.tipo == "racial" and h.descricao for h in ficha.habilidades)


def test_permissoes_de_personagem(app, novo_usuario):
    dono, outro = novo_usuario(), novo_usuario()
    pid = app.personagens.criar_personagem(dados_thorin(), dono.id).personagem.id
    with pytest.raises(AcessoNegado):
        app.personagens.obter_ficha(pid, outro.id)
    with pytest.raises(AcessoNegado):
        app.personagens.alterar_pontos_de_vida(pid, outro.id, -1)
    with pytest.raises(AcessoNegado):
        app.personagens.excluir_personagem(pid, outro.id)
    app.personagens.excluir_personagem(pid, dono.id)
    with pytest.raises(RecursoNaoEncontrado):
        app.personagens.obter_ficha(pid, dono.id)


# ------------------------------------------------------------------ mesas


def test_fluxo_de_mesa(app, novo_usuario):
    mestre, jogador, estranho = novo_usuario(PapelUsuario.MESTRE), novo_usuario(), novo_usuario()
    with pytest.raises(AcessoNegado):
        app.mesas.criar_mesa("X", "", jogador.id)

    mesa_id = app.mesas.criar_mesa("Mina Perdida", "", mestre.id).mesa.id
    detalhes = app.mesas.adicionar_usuario(mesa_id, jogador.username, mestre.id)
    assert [u.id for u in detalhes.jogadores] == [jogador.id]
    with pytest.raises(AcessoNegado):
        app.mesas.obter_detalhes_mesa(mesa_id, estranho.id)

    pid = app.personagens.criar_personagem(dados_thorin(), jogador.id).personagem.id
    with pytest.raises(AcessoNegado):
        app.mesas.adicionar_personagem(mesa_id, pid, mestre.id)  # não é o dono
    app.mesas.adicionar_personagem(mesa_id, pid, jogador.id)

    # Mestre da mesa passa a ver e editar a ficha; estranho continua sem acesso
    assert app.personagens.obter_ficha(pid, mestre.id).pode_editar
    with pytest.raises(AcessoNegado):
        app.personagens.obter_ficha(pid, estranho.id)

    # Remover o jogador tira também os personagens dele da mesa
    app.mesas.remover_usuario(mesa_id, jogador.id, mestre.id)
    assert app.mesas.obter_detalhes_mesa(mesa_id, mestre.id).personagens == []
    with pytest.raises(AcessoNegado):
        app.personagens.obter_ficha(pid, mestre.id)
