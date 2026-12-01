import re

from fastapi.testclient import TestClient

from conftest import criar_personagem
from webapi.main import app


def _ids_personagens(cliente):
    return re.findall(r'href="/personagem/([0-9a-f-]+)"', cliente.get("/user_page").text)


def _criar_mesa(cliente_mestre, nome="Mesa"):
    r = cliente_mestre.post("/mesa", data={"nome": nome, "descricao": "desc"})
    assert r.status_code == 303, r.text
    return r.headers["location"].rsplit("/", 1)[-1]


def test_rotas_exigem_login(anonimo):
    for url in ["/user_page", "/criar_personagem", "/personagem/x", "/mesa/x"]:
        r = anonimo.get(url)
        assert r.status_code == 303 and r.headers["location"] == "/login", url
    r = anonimo.post("/personagem/x/adicionar_habilidade_extra", data={"nome": "a", "descricao": "b"})
    assert r.status_code == 303


def test_cookie_forjado_nao_autentica(novo_cliente):
    vitima = novo_cliente()
    criar_personagem(vitima)
    pid = _ids_personagens(vitima)[0]
    atacante = TestClient(app, follow_redirects=False, cookies={"user_id": "qualquer", "session": "forjado"})
    assert atacante.get(f"/personagem/{pid}").status_code == 303


def test_login_e_logout(novo_cliente):
    c = novo_cliente()
    c.get("/logout")
    assert c.get("/user_page").status_code == 303
    r = c.post("/login", data={"username": c.username, "password": "errada"})
    assert r.status_code == 401 and "inválidos" in r.text
    assert c.post("/login", data={"username": c.username, "password": "senha123"}).status_code == 303
    assert c.get("/user_page").status_code == 200


def test_registro_duplicado(novo_cliente, anonimo):
    c = novo_cliente()
    r = anonimo.post("/register", data={"username": c.username, "password": "x" * 6, "role": "JOGADOR"})
    assert r.status_code == 400 and "já existe" in r.text


def test_ficha_mostra_dados_reais(novo_cliente):
    c = novo_cliente()
    criar_personagem(c)
    pid = _ids_personagens(c)[0]
    html = c.get(f"/personagem/{pid}").text
    assert 'value="13" readonly' in html  # PV atual/máximo
    assert "Atletismo" in html            # perícias calculadas


def test_ficha_alheia_e_negada(novo_cliente):
    dono, outro = novo_cliente(), novo_cliente()
    criar_personagem(dono)
    pid = _ids_personagens(dono)[0]
    assert outro.get(f"/personagem/{pid}").status_code == 403
    r = outro.post(f"/personagem/{pid}/adicionar_habilidade_extra", data={"nome": "hack", "descricao": "x"})
    assert r.status_code == 403


def test_habilidade_extra(novo_cliente):
    c = novo_cliente()
    criar_personagem(c)
    pid = _ids_personagens(c)[0]
    url = f"/personagem/{pid}/adicionar_habilidade_extra"
    assert c.post(url, data={"nome": "Golpe", "descricao": "forte"}).status_code == 200
    assert c.post(url, data={"nome": "Golpe", "descricao": "forte"}).status_code == 400
    assert "Golpe" in c.get(f"/personagem/{pid}").text


def test_rolar_dado(anonimo):
    assert 1 <= anonimo.get("/rolar_dado?lados=20").json()["resultado"] <= 20
    assert anonimo.get("/rolar_dado?lados=0").status_code == 422


def test_fluxo_mesa(novo_cliente):
    mestre, jogador, estranho = novo_cliente("MESTRE"), novo_cliente(), novo_cliente()
    mesa_id = _criar_mesa(mestre)

    # Jogador comum não cria mesa
    assert jogador.post("/mesa", data={"nome": "x"}).status_code == 403
    # Não-membros não veem a mesa
    assert estranho.get(f"/mesa/{mesa_id}").status_code == 403

    assert mestre.post(f"/mesa/{mesa_id}/adicionar_usuario", data={"username": jogador.username}).status_code == 303
    r = mestre.post(f"/mesa/{mesa_id}/adicionar_usuario", data={"username": "nao_existe"})
    assert r.status_code == 400 and "não encontrado" in r.text

    criar_personagem(jogador, nome="Legolas", raca="Elfo", classe="Patrulheiro")
    pid = _ids_personagens(jogador)[0]
    assert jogador.post(f"/mesa/{mesa_id}/adicionar_personagem", data={"personagem_id": pid}).status_code == 303
    assert "Legolas" in mestre.get(f"/mesa/{mesa_id}").text
    # Mestre da mesa pode ver a ficha do personagem que está na mesa
    assert mestre.get(f"/personagem/{pid}").status_code == 200

    # Jogador não remove usuários; remoções por GET não existem mais
    assert jogador.post(f"/mesa/{mesa_id}/remover_usuario/x").status_code == 403
    assert mestre.get(f"/mesa/{mesa_id}/remover_personagem/{pid}").status_code == 405
    assert mestre.post(f"/mesa/{mesa_id}/remover_personagem/{pid}").status_code == 303
    assert "Legolas" not in mestre.get(f"/mesa/{mesa_id}").text


def test_mestre_de_outra_mesa_nao_remove_usuarios(novo_cliente):
    dono, outro_mestre, jogador = novo_cliente("MESTRE"), novo_cliente("MESTRE"), novo_cliente()
    mesa_id = _criar_mesa(dono)
    dono.post(f"/mesa/{mesa_id}/adicionar_usuario", data={"username": jogador.username})
    jogador_id = re.search(r'remover_usuario/([0-9a-f-]+)"', dono.get(f"/mesa/{mesa_id}").text).group(1)
    assert outro_mestre.post(f"/mesa/{mesa_id}/remover_usuario/{jogador_id}").status_code == 403
    assert dono.post(f"/mesa/{mesa_id}/remover_usuario/{jogador_id}").status_code == 303
    assert jogador.get(f"/mesa/{mesa_id}").status_code == 403
