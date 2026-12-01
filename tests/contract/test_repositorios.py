"""
Testes de contrato das portas de persistência.

Descrevem o comportamento que a PORTA promete (ver docstrings em src/domain/ports),
sem saber qual banco está por trás. Ver o fixture `repos` em conftest.py.
"""
from src.domain.models import (CategoriaArmadura, HabilidadeExtra, ItemInventario, Mesa, Moedas, PapelUsuario,
                               Personagem, TipoItem, Usuario)


def _usuario(username="frodo", papel=PapelUsuario.JOGADOR) -> Usuario:
    return Usuario(username=username, hashed_password="hash", papel=papel)


def _personagem(jogador_id: str, nome="Thorin", **extra) -> Personagem:
    dados = dict(nome=nome, jogador=jogador_id, raca_nome="Anão", classe_nome="Guerreiro",
                 forca=16, destreza=12, constituicao=14, inteligencia=8, sabedoria=10, carisma=10,
                 pontos_de_vida_max=12, pontos_de_vida_atual=12, deslocamento=7.5)
    dados.update(extra)
    return Personagem(**dados)


# ------------------------------------------------------------------ usuários


def test_usuario_salvar_e_buscar(repos):
    u = _usuario()
    repos.usuarios.salvar(u)
    assert repos.usuarios.buscar_por_id(u.id) == u
    assert repos.usuarios.buscar_por_username("frodo") == u
    assert repos.usuarios.buscar_por_id("inexistente") is None
    assert repos.usuarios.buscar_por_username("inexistente") is None


def test_usuario_salvar_atualiza(repos):
    u = _usuario()
    repos.usuarios.salvar(u)
    repos.usuarios.salvar(u.model_copy(update={"papel": PapelUsuario.MESTRE}))
    assert repos.usuarios.buscar_por_id(u.id).papel == PapelUsuario.MESTRE


def test_usuario_excluir_remove_das_mesas(repos):
    mestre, jogador = _usuario("gandalf", PapelUsuario.MESTRE), _usuario("pippin")
    for u in (mestre, jogador):
        repos.usuarios.salvar(u)
    mesa = Mesa(nome="M", mestres=[mestre.id], jogadores=[jogador.id])
    repos.mesas.salvar(mesa)

    # A porta não promete ordem para buscar_por_mesa: comparamos como conjunto
    assert {u.username for u in repos.usuarios.buscar_por_mesa(mesa.id)} == {"gandalf", "pippin"}
    repos.usuarios.excluir_usuario("pippin")
    repos.usuarios.excluir_usuario("nao-existe")  # não gera erro
    assert repos.usuarios.buscar_por_username("pippin") is None
    assert repos.mesas.buscar_por_id(mesa.id).jogadores == []


# ------------------------------------------------------------------ personagens


def test_personagem_ida_e_volta_preserva_todos_os_campos(repos):
    u = _usuario()
    repos.usuarios.salvar(u)
    p = _personagem(
        u.id,
        habilidades_extras=[HabilidadeExtra(nome="Fúria", descricao="+2 de dano")],
        inventario=[
            ItemInventario(nome="Cota de Malha", tipo=TipoItem.ARMADURA, categoria_armadura=CategoriaArmadura.PESADA,
                           ca_base=16, equipado=True, peso_kg=27.5),
            ItemInventario(nome="Poção de Cura", tipo=TipoItem.CONSUMIVEL, quantidade=3),
        ],
        moedas=Moedas(po=142, pp=35, pc=18),
        ajuste_ca=1,
        magias_conhecidas=["Mísseis Mágicos"],
        espacos_de_magia_usados={1: 2, 3: 1},
        pontos_de_vida_temporarios=4,
        anotacoes="Ação → reação ✓",  # texto com acentos e símbolos
    )
    repos.personagens.salvar(p)
    assert repos.personagens.buscar_por_id(p.id) == p


def test_personagem_salvar_atualiza(repos):
    u = _usuario()
    repos.usuarios.salvar(u)
    p = _personagem(u.id)
    repos.personagens.salvar(p)
    p.alterar_pontos_de_vida(-5)
    p.aprender_magia("Bênção")
    repos.personagens.salvar(p)
    salvo = repos.personagens.buscar_por_id(p.id)
    assert salvo.pontos_de_vida_atual == 7 and salvo.magias_conhecidas == ["Bênção"]
    assert len(repos.personagens.listar_todos()) == 1


def test_personagem_listagens(repos):
    a, b = _usuario("a"), _usuario("b")
    for u in (a, b):
        repos.usuarios.salvar(u)
    p1, p2, p3 = _personagem(a.id, "P1"), _personagem(a.id, "P2"), _personagem(b.id, "P3")
    for p in (p1, p2, p3):
        repos.personagens.salvar(p)

    assert {p.id for p in repos.personagens.listar_por_jogador(a.id)} == {p1.id, p2.id}
    assert {p.id for p in repos.personagens.listar_por_ids([p1.id, p3.id, "inexistente"])} == {p1.id, p3.id}
    assert repos.personagens.listar_por_ids([]) == []
    assert repos.personagens.buscar_por_nome("P3").id == p3.id


def test_personagem_deletar_remove_das_mesas(repos):
    u = _usuario()
    repos.usuarios.salvar(u)
    p = _personagem(u.id)
    repos.personagens.salvar(p)
    mesa = Mesa(nome="M", jogadores=[u.id], personagens=[p.id])
    repos.mesas.salvar(mesa)
    assert [x.id for x in repos.personagens.listar_por_mesa(mesa.id)] == [p.id]

    repos.personagens.deletar(p.id)
    assert repos.personagens.buscar_por_id(p.id) is None
    assert repos.mesas.buscar_por_id(mesa.id).personagens == []


# ------------------------------------------------------------------ mesas


def _cenario_mesa(repos):
    mestre, j1, j2 = _usuario("mestre", PapelUsuario.MESTRE), _usuario("j1"), _usuario("j2")
    for u in (mestre, j1, j2):
        repos.usuarios.salvar(u)
    p = _personagem(j1.id)
    repos.personagens.salvar(p)
    mesa = Mesa(nome="Mina Perdida", descricao="Phandelver", mestres=[mestre.id], jogadores=[j1.id])
    repos.mesas.salvar(mesa)
    return mesa, mestre, j1, j2, p


def test_mesa_salvar_e_buscar(repos):
    mesa, mestre, j1, _, _ = _cenario_mesa(repos)
    salva = repos.mesas.buscar_por_id(mesa.id)
    assert salva == mesa
    assert repos.mesas.buscar_por_id("inexistente") is None


def test_mesa_associacoes_sao_idempotentes(repos):
    mesa, mestre, j1, j2, p = _cenario_mesa(repos)
    for _ in range(2):
        repos.mesas.adicionar_jogador(mesa.id, j2.id)
        repos.mesas.adicionar_personagem(mesa.id, p.id)
    salva = repos.mesas.buscar_por_id(mesa.id)
    assert salva.jogadores == [j1.id, j2.id]
    assert salva.personagens == [p.id]

    for _ in range(2):
        repos.mesas.remover_personagem(mesa.id, p.id)
    assert repos.mesas.buscar_por_id(mesa.id).personagens == []


def test_mesa_remover_jogador_nao_remove_mestre(repos):
    mesa, mestre, j1, _, _ = _cenario_mesa(repos)
    repos.mesas.remover_jogador(mesa.id, mestre.id)
    assert repos.mesas.buscar_por_id(mesa.id).mestres == [mestre.id]
    repos.mesas.remover_jogador(mesa.id, j1.id)
    repos.mesas.remover_usuario(mesa.id, mestre.id)
    salva = repos.mesas.buscar_por_id(mesa.id)
    assert salva.mestres == [] and salva.jogadores == []


def test_mesa_adicionar_mestre_e_listar_por_usuario(repos):
    mesa, mestre, j1, j2, _ = _cenario_mesa(repos)
    outra = Mesa(nome="Outra", mestres=[j2.id])
    repos.mesas.salvar(outra)
    repos.mesas.adicionar_mestre(mesa.id, j2.id)

    assert repos.mesas.buscar_por_id(mesa.id).mestres == [mestre.id, j2.id]
    assert {m.id for m in repos.mesas.listar_por_usuario_id(j2.id)} == {mesa.id, outra.id}
    assert repos.mesas.listar_por_usuario_id("ninguem") == []


def test_mesa_salvar_substitui_associacoes(repos):
    mesa, mestre, j1, j2, p = _cenario_mesa(repos)
    mesa.jogadores = [j2.id]
    mesa.personagens = [p.id]
    mesa.nome = "Renomeada"
    repos.mesas.salvar(mesa)
    salva = repos.mesas.buscar_por_id(mesa.id)
    assert (salva.nome, salva.jogadores, salva.personagens) == ("Renomeada", [j2.id], [p.id])
