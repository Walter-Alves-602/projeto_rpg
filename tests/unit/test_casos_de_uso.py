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
        pid, jogador.id, AlteracoesPersonagem(pontos_de_vida_atual=99, pontos_de_experiencia=300)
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


# ------------------------------------------------------------------ sessão: nível, magias e descanso


def _mago(app, jogador_id, **extra):
    dados = dados_thorin(nome="Elminster", raca_nome="Humano", classe_nome="Mago", inteligencia=15, **extra)
    return app.personagens.criar_personagem(dados, jogador_id).personagem.id


def test_subir_nivel_pela_media_e_rolando(app, novo_usuario):
    jogador = novo_usuario()
    pid = app.personagens.criar_personagem(dados_thorin(), jogador.id).personagem.id  # guerreiro, CON 16

    resultado = app.personagens.subir_nivel(pid, jogador.id, "media")
    assert resultado.pv_ganho == 6 + 3 and resultado.rolagem is None
    assert resultado.ficha.personagem.nivel == 2
    assert resultado.ficha.personagem.pontos_de_vida_max == 13 + 9
    assert resultado.novas_caracteristicas == ["Surto de Ação (1 uso)"]
    assert resultado.ficha.xp_proximo_nivel == 900

    resultado = app.personagens.subir_nivel(pid, jogador.id, "rolagem")
    assert 1 <= resultado.rolagem <= 10 and resultado.pv_ganho == resultado.rolagem + 3
    assert any(c.nivel == 1 for c in resultado.ficha.caracteristicas_de_classe)


def test_ficha_de_nao_conjurador_nao_tem_bloco_de_magia(app, novo_usuario):
    jogador = novo_usuario()
    ficha = app.personagens.criar_personagem(dados_thorin(), jogador.id)
    assert ficha.conjuracao is None
    with pytest.raises(DadosInvalidos):
        app.personagens.aprender_magia(ficha.personagem.id, jogador.id, "Mísseis Mágicos")


def test_fluxo_de_magias(app, novo_usuario):
    jogador = novo_usuario()
    pid = _mago(app, jogador.id)

    ficha = app.personagens.obter_ficha(pid, jogador.id)
    assert ficha.conjuracao.atributo == "inteligencia"
    assert ficha.conjuracao.cd_magia == 8 + 2 + 3           # INT 16 (15 + 1 humano)
    assert [(e.circulo, e.total) for e in ficha.conjuracao.espacos] == [(1, 2)]

    app.personagens.aprender_magia(pid, jogador.id, "Mísseis Mágicos")
    app.personagens.aprender_magia(pid, jogador.id, "Ataque Certeiro")  # truque
    with pytest.raises(DadosInvalidos):
        app.personagens.aprender_magia(pid, jogador.id, "Bola de Fogo")  # 3º círculo no nível 1
    with pytest.raises(RecursoNaoEncontrado):
        app.personagens.aprender_magia(pid, jogador.id, "Magia Inventada")

    ficha = app.personagens.conjurar_magia(pid, jogador.id, "Ataque Certeiro")  # truque: não gasta
    assert ficha.conjuracao.espacos[0].disponiveis == 2
    app.personagens.conjurar_magia(pid, jogador.id, "Mísseis Mágicos")
    ficha = app.personagens.conjurar_magia(pid, jogador.id, "Mísseis Mágicos")
    assert ficha.conjuracao.espacos[0].disponiveis == 0
    with pytest.raises(DadosInvalidos):
        app.personagens.conjurar_magia(pid, jogador.id, "Mísseis Mágicos")
    with pytest.raises(DadosInvalidos):
        app.personagens.conjurar_magia(pid, jogador.id, "Bola de Fogo")  # não conhecida

    ficha = app.personagens.descansar(pid, jogador.id, "longo")
    assert ficha.conjuracao.espacos[0].disponiveis == 2
    assert [m.nome for m in ficha.conjuracao.magias_conhecidas] == ["Ataque Certeiro", "Mísseis Mágicos"]


def test_descanso_curto_recupera_espacos_so_do_bruxo(app, novo_usuario):
    jogador = novo_usuario()
    bruxo = app.personagens.criar_personagem(
        dados_thorin(nome="Bruxo", raca_nome="Humano", classe_nome="Bruxo"), jogador.id
    ).personagem.id
    mago = _mago(app, jogador.id)

    # Os dados de exemplo não têm magia de 1º círculo do Bruxo; marcamos o espaço como gasto direto no repositório
    for pid in (bruxo, mago):
        p = app.repo_personagens.buscar_por_id(pid)
        p.espacos_de_magia_usados = {1: 1}
        app.repo_personagens.salvar(p)

    ficha_bruxo = app.personagens.descansar(bruxo, jogador.id, "curto")
    ficha_mago = app.personagens.descansar(mago, jogador.id, "curto")
    assert [(e.circulo, e.total, e.disponiveis) for e in ficha_bruxo.conjuracao.espacos] == [(1, 1, 1)]
    assert [(e.circulo, e.total, e.disponiveis) for e in ficha_mago.conjuracao.espacos] == [(1, 2, 1)]


def test_pv_temporario_e_anotacoes(app, novo_usuario):
    jogador = novo_usuario()
    pid = app.personagens.criar_personagem(dados_thorin(), jogador.id).personagem.id
    app.personagens.receber_pontos_de_vida_temporarios(pid, jogador.id, 5)
    ficha = app.personagens.alterar_pontos_de_vida(pid, jogador.id, -7)
    assert (ficha.personagem.pontos_de_vida_temporarios, ficha.personagem.pontos_de_vida_atual) == (0, 11)

    ficha = app.personagens.atualizar_personagem(
        pid, jogador.id, AlteracoesPersonagem(anotacoes="Pista: o anel é falso", pontos_de_vida_temporarios=4)
    )
    assert ficha.personagem.anotacoes == "Pista: o anel é falso"
    assert ficha.personagem.pontos_de_vida_temporarios == 4


# ------------------------------------------------------------------ inventário, moedas, prévia e mesas


def test_inventario_e_ca_pela_classe(app, novo_usuario):
    jogador = novo_usuario()
    # Bárbaro humano: CON 14 + 1 = 15 (mod. +2) e DES 12 + 1 = 13 (mod. +1)
    pid = app.personagens.criar_personagem(
        dados_thorin(raca_nome="Humano", classe_nome="Bárbaro", destreza=12, constituicao=14), jogador.id
    ).personagem.id
    ficha = app.personagens.obter_ficha(pid, jogador.id)
    assert ficha.classe_armadura == 10 + 1 + 2  # Defesa sem Armadura do Bárbaro

    ficha = app.personagens.adicionar_item(pid, jogador.id, {
        "nome": "Brunea", "tipo": "armadura", "categoria_armadura": "media", "ca_base": 14,
        "equipado": True, "peso_kg": 22.5,
    })
    assert ficha.classe_armadura == 14 + 1
    assert ficha.peso_total_kg == 22.5

    brunea = ficha.personagem.inventario[0]
    ficha = app.personagens.atualizar_item(pid, jogador.id, brunea.id, {"equipado": False})
    assert ficha.classe_armadura == 13
    ficha = app.personagens.remover_item(pid, jogador.id, brunea.id)
    assert ficha.personagem.inventario == []

    with pytest.raises(DadosInvalidos):
        app.personagens.adicionar_item(pid, jogador.id, {"nome": "Cota", "tipo": "armadura"})


def test_moedas_pelo_caso_de_uso(app, novo_usuario):
    jogador = novo_usuario()
    pid = app.personagens.criar_personagem(dados_thorin(), jogador.id).personagem.id
    ficha = app.personagens.alterar_moedas(pid, jogador.id, {"po": 20, "pp": 4})
    assert (ficha.personagem.moedas.po, ficha.personagem.moedas.pp) == (20, 4)
    with pytest.raises(DadosInvalidos):
        app.personagens.alterar_moedas(pid, jogador.id, {"pl": -1})


def test_previa_subir_nivel_nao_altera_o_personagem(app, novo_usuario):
    jogador = novo_usuario()
    pid = _mago(app, jogador.id)  # Mago nível 1, CON 14 (+1 humano = 15, mod +2)

    previa = app.personagens.previa_subir_nivel(pid, jogador.id)
    assert (previa.nivel_atual, previa.proximo_nivel, previa.dado_de_vida) == (1, 2, "1d6")
    assert previa.ganho_pv_media == 4 + 2
    assert (previa.ganho_pv_rolagem_min, previa.ganho_pv_rolagem_max) == (1 + 2, 6 + 2)
    assert previa.pv_max_com_media == previa.pv_max_atual + 6
    assert previa.novas_caracteristicas == ["Tradição Arcana (escolha)"]
    assert previa.novos_espacos_de_magia == {1: 1}       # nível 2 do Mago: 3 espaços de 1º círculo (eram 2)
    assert previa.xp_proximo_nivel == 300

    assert app.personagens.obter_ficha(pid, jogador.id).personagem.nivel == 1  # nada foi salvo
    resultado = app.personagens.subir_nivel(pid, jogador.id, "media")
    assert resultado.pv_ganho == previa.ganho_pv_media

    outro = novo_usuario()
    with pytest.raises(AcessoNegado):
        app.personagens.previa_subir_nivel(pid, outro.id)


def test_lista_de_mesas_traz_mestres_e_contadores(app, novo_usuario):
    mestre, jogador = novo_usuario(PapelUsuario.MESTRE), novo_usuario()
    mesa_id = app.mesas.criar_mesa("Crônicas de Valen", "", mestre.id).mesa.id
    app.mesas.adicionar_usuario(mesa_id, jogador.username, mestre.id)
    pid = app.personagens.criar_personagem(dados_thorin(), jogador.id).personagem.id
    app.mesas.adicionar_personagem(mesa_id, pid, jogador.id)

    [resumo] = app.mesas.listar_mesas_do_usuario(jogador.id)
    assert [m.username for m in resumo.mestres] == [mestre.username]
    assert (resumo.quantidade_jogadores, resumo.quantidade_personagens, resumo.eh_mestre) == (1, 1, False)
    assert app.mesas.listar_mesas_do_usuario(mestre.id)[0].eh_mestre
