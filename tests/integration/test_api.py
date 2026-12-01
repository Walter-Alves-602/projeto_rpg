from fastapi.testclient import TestClient

from api.main import app
from api.security import criar_token_acesso
from tests.integration.conftest import API, criar_personagem

# ------------------------------------------------------------------ autenticação


def test_registro_login_e_me(anonimo):
    r = anonimo.post(f"{API}/auth/register", json={"username": "frodo_api", "password": "senha123"})
    assert r.status_code == 201
    assert r.json()["usuario"]["papel"] == "jogador"

    r = anonimo.post(f"{API}/auth/login", json={"username": "frodo_api", "password": "senha123"})
    assert r.status_code == 200 and r.json()["token_type"] == "bearer"
    token = r.json()["access_token"]

    r = anonimo.get(f"{API}/usuarios/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200 and r.json()["username"] == "frodo_api"


def test_login_invalido_e_registro_duplicado(novo_cliente, anonimo):
    c = novo_cliente()
    r = anonimo.post(f"{API}/auth/login", json={"username": c.username, "password": "errada"})
    assert r.status_code == 401
    r = anonimo.post(f"{API}/auth/register", json={"username": c.username, "password": "senha123"})
    assert r.status_code == 400 and "já existe" in r.json()["detail"]


def test_validacao_de_entrada(anonimo):
    r = anonimo.post(f"{API}/auth/register", json={"username": "ab", "password": "123"})
    assert r.status_code == 422


def test_rotas_exigem_token(anonimo):
    for metodo, url in [("get", "/usuarios/me"), ("get", "/personagens"), ("post", "/personagens"),
                        ("get", "/mesas"), ("get", "/personagens/x")]:
        assert getattr(anonimo, metodo)(f"{API}{url}").status_code == 401, url


def test_token_invalido_ou_de_usuario_inexistente(anonimo):
    for token in ["lixo", criar_token_acesso("id-que-nao-existe")]:
        r = anonimo.get(f"{API}/usuarios/me", headers={"Authorization": f"Bearer {token}"})
        assert r.status_code == 401


# ------------------------------------------------------------------ catálogo e dados


def test_catalogo_publico(anonimo):
    racas = anonimo.get(f"{API}/catalogo/racas").json()
    assert any(r["nome"] == "Elfo" and r["atributos"]["destreza"] == 2 for r in racas)
    guerreiro = anonimo.get(f"{API}/catalogo/classes/Guerreiro").json()
    assert guerreiro["dado_de_vida"] == "1d10" and "Atletismo" in guerreiro["pericias_disponiveis"]
    assert anonimo.get(f"{API}/catalogo/classes/Inexistente").status_code == 404
    assert len(anonimo.get(f"{API}/catalogo/pericias").json()) == 18


def test_rolar_dados(anonimo):
    r = anonimo.post(f"{API}/dados/rolar", json={"notacao": "2d6+3"})
    corpo = r.json()
    assert r.status_code == 200 and len(corpo["rolagens"]) == 2
    assert corpo["total"] == sum(corpo["rolagens"]) + 3
    assert anonimo.post(f"{API}/dados/rolar", json={"notacao": "abc"}).status_code == 422
    # Formato inválido = 422 (schema); acima dos limites = 400 (regra de negócio do caso de uso)
    assert anonimo.post(f"{API}/dados/rolar", json={"notacao": "1000d6"}).status_code == 400


# ------------------------------------------------------------------ personagens


def test_criar_e_ler_ficha(novo_cliente):
    c = novo_cliente()
    ficha = criar_personagem(c, pericias_escolhidas=["Atletismo", "Percepção"])
    assert ficha["forca"] == 17 and ficha["modificadores"]["forca"] == 3   # bônus racial aplicado
    assert ficha["pontos_de_vida_max"] == 13 and ficha["pontos_de_vida_atual"] == 13
    assert ficha["proficiencias_armas"] == ["Armas simples", "Armas marciais"]
    atletismo = next(p for p in ficha["pericias"] if p["nome"] == "Atletismo")
    assert atletismo == {"nome": "Atletismo", "atributo": "forca", "proficiente": True, "valor": 5}
    assert ficha["valores_testes_de_resistencia"]["forca"] == 5
    assert ficha["valores_testes_de_resistencia"]["destreza"] == 1
    assert ficha["pode_editar"] is True

    assert c.get(f"{API}/personagens/{ficha['id']}").json()["nome"] == "Thorin"
    lista = c.get(f"{API}/personagens").json()
    assert [p["id"] for p in lista] == [ficha["id"]]


def test_criar_personagem_invalido(novo_cliente):
    c = novo_cliente()
    base = {"nome": "X", "raca_nome": "Elfo", "classe_nome": "Guerreiro"}
    assert c.post(f"{API}/personagens", json={**base, "raca_nome": "Orc Lunar"}).status_code == 400
    assert c.post(f"{API}/personagens", json={**base, "nivel": 25}).status_code == 422
    r = c.post(f"{API}/personagens", json={**base, "pericias_escolhidas": ["Arcanismo"]})
    assert r.status_code == 400 and "Arcanismo" in r.json()["detail"]
    r = c.post(f"{API}/personagens", json={**base, "pericias_escolhidas": ["Atletismo", "Acrobacia", "Intimidação"]})
    assert r.status_code == 400


def test_atualizar_ficha_durante_o_jogo(novo_cliente):
    c = novo_cliente()
    pid = criar_personagem(c)["id"]
    url = f"{API}/personagens/{pid}"

    ficha = c.patch(url, json={"pontos_de_experiencia": 300, "ajuste_ca": 1}).json()
    assert ficha["pontos_de_experiencia"] == 300 and ficha["ajuste_ca"] == 1
    # O inventário agora tem rotas próprias; enviá-lo no PATCH é recusado
    assert c.patch(url, json={"inventario": ["Corda"]}).status_code == 422

    assert c.post(f"{url}/pv", json={"delta": -5}).json()["pontos_de_vida_atual"] == 8
    assert c.post(f"{url}/pv", json={"delta": -50}).json()["pontos_de_vida_atual"] == 0
    assert c.post(f"{url}/pv", json={"delta": 99}).json()["pontos_de_vida_atual"] == 13
    assert c.patch(url, json={"pontos_de_vida_atual": 999}).json()["pontos_de_vida_atual"] == 13

    # Campos fora da lista editável são recusados
    assert c.patch(url, json={"forca": 30}).status_code == 422


def test_habilidades_extras(novo_cliente):
    c = novo_cliente()
    pid = criar_personagem(c)["id"]
    url = f"{API}/personagens/{pid}/habilidades"
    ficha = c.post(url, json={"nome": "Segundo Fôlego", "descricao": "Recupera PV"}).json()
    assert {"nome": "Segundo Fôlego", "descricao": "Recupera PV", "tipo": "extra"} in ficha["habilidades"]
    assert c.post(url, json={"nome": "segundo fôlego"}).status_code == 400
    ficha = c.delete(f"{url}/Segundo Fôlego").json()
    assert all(h["tipo"] != "extra" for h in ficha["habilidades"])
    assert c.delete(f"{url}/Segundo Fôlego").status_code == 404


def test_personagem_de_outro_usuario(novo_cliente):
    dono, outro = novo_cliente(), novo_cliente()
    pid = criar_personagem(dono)["id"]
    assert outro.get(f"{API}/personagens/{pid}").status_code == 403
    assert outro.patch(f"{API}/personagens/{pid}", json={"pontos_de_experiencia": 1}).status_code == 403
    assert outro.delete(f"{API}/personagens/{pid}").status_code == 403
    assert dono.delete(f"{API}/personagens/{pid}").status_code == 204
    assert dono.get(f"{API}/personagens/{pid}").status_code == 404


# ------------------------------------------------------------------ mesas


def test_fluxo_mesa(novo_cliente):
    mestre, jogador, estranho = novo_cliente("mestre"), novo_cliente(), novo_cliente()

    assert jogador.post(f"{API}/mesas", json={"nome": "x"}).status_code == 403
    mesa = mestre.post(f"{API}/mesas", json={"nome": "Mina Perdida", "descricao": "Phandelver"}).json()
    url = f"{API}/mesas/{mesa['id']}"
    assert mesa["eh_mestre"] is True and mesa["mestres"][0]["username"] == mestre.username

    assert estranho.get(url).status_code == 403
    assert mestre.post(f"{url}/usuarios", json={"username": "nao_existe"}).status_code == 400
    detalhe = mestre.post(f"{url}/usuarios", json={"username": jogador.username}).json()
    assert [u["username"] for u in detalhe["jogadores"]] == [jogador.username]
    assert mestre.post(f"{url}/usuarios", json={"username": jogador.username}).status_code == 400

    pid = criar_personagem(jogador, nome="Legolas", raca_nome="Elfo", classe_nome="Patrulheiro")["id"]
    assert mestre.post(f"{url}/personagens", json={"personagem_id": pid}).status_code == 403  # não é o dono
    detalhe = jogador.post(f"{url}/personagens", json={"personagem_id": pid}).json()
    assert [p["nome"] for p in detalhe["personagens"]] == ["Legolas"]
    assert [m["id"] for m in jogador.get(f"{API}/mesas").json()] == [mesa["id"]]

    # Mestre da mesa vê e pode editar a ficha do personagem da mesa
    ficha = mestre.get(f"{API}/personagens/{pid}").json()
    assert ficha["pode_editar"] is True
    assert mestre.post(f"{API}/personagens/{pid}/pv", json={"delta": -1}).status_code == 200

    assert jogador.delete(f"{url}/usuarios/{mestre.usuario_id}").status_code == 403
    assert mestre.delete(f"{url}/personagens/{pid}").status_code == 204
    assert mestre.get(url).json()["personagens"] == []

    assert mestre.delete(f"{url}/usuarios/{jogador.usuario_id}").status_code == 204
    assert jogador.get(url).status_code == 403


def test_mestre_de_outra_mesa_nao_gerencia(novo_cliente):
    dono, outro_mestre, jogador = novo_cliente("mestre"), novo_cliente("mestre"), novo_cliente()
    mesa_id = dono.post(f"{API}/mesas", json={"nome": "Mesa"}).json()["id"]
    dono.post(f"{API}/mesas/{mesa_id}/usuarios", json={"username": jogador.username})
    assert outro_mestre.delete(f"{API}/mesas/{mesa_id}/usuarios/{jogador.usuario_id}").status_code == 403
    assert outro_mestre.post(f"{API}/mesas/{mesa_id}/usuarios", json={"username": "x"}).status_code == 403


def test_openapi_disponivel():
    esquema = TestClient(app).get("/openapi.json").json()
    assert "/api/v1/personagens/{personagem_id}" in esquema["paths"]


# ------------------------------------------------------------------ sessão: magias, nível, descanso


def test_catalogo_de_magias(anonimo):
    magias = anonimo.get(f"{API}/catalogo/magias", params={"classe": "Mago"}).json()
    assert {m["nome"] for m in magias} >= {"Mísseis Mágicos", "Bola de Fogo"}
    truques = anonimo.get(f"{API}/catalogo/magias", params={"nivel": 0}).json()
    assert all(m["nivel"] == 0 for m in truques)
    assert anonimo.get(f"{API}/catalogo/magias/Bola de Fogo").json()["em_niveis_superiores"]
    assert anonimo.get(f"{API}/catalogo/magias/Inexistente").status_code == 404
    mago = anonimo.get(f"{API}/catalogo/classes/Mago").json()
    assert mago["tipo_conjurador"] == "completo" and mago["atributo_conjuracao"] == "inteligencia"


def test_magias_na_ficha(novo_cliente):
    c = novo_cliente()
    ficha = criar_personagem(c, nome="Elminster", raca_nome="Humano", classe_nome="Mago", inteligencia=15)
    url = f"{API}/personagens/{ficha['id']}"
    assert ficha["conjuracao"]["espacos"] == [{"circulo": 1, "total": 2, "usados": 0, "disponiveis": 2}]

    ficha = c.post(f"{url}/magias", json={"nome": "Mísseis Mágicos"}).json()
    assert [m["nome"] for m in ficha["conjuracao"]["magias_conhecidas"]] == ["Mísseis Mágicos"]
    assert c.post(f"{url}/magias", json={"nome": "Bola de Fogo"}).status_code == 400

    ficha = c.post(f"{url}/magias/conjurar", json={"nome": "Mísseis Mágicos"}).json()
    assert ficha["conjuracao"]["espacos"][0]["usados"] == 1
    assert c.post(f"{url}/magias/conjurar", json={"nome": "Mísseis Mágicos", "circulo": 2}).status_code == 400

    ficha = c.post(f"{url}/descanso", json={"tipo": "longo"}).json()
    assert ficha["conjuracao"]["espacos"][0]["usados"] == 0
    ficha = c.delete(f"{url}/magias/Mísseis Mágicos").json()
    assert ficha["conjuracao"]["magias_conhecidas"] == []

    guerreiro = criar_personagem(c)
    assert guerreiro["conjuracao"] is None


def test_subir_nivel_pv_temporario_e_anotacoes(novo_cliente):
    c = novo_cliente()
    pid = criar_personagem(c)["id"]
    url = f"{API}/personagens/{pid}"

    r = c.post(f"{url}/subir-nivel").json()  # sem corpo: método "media"
    assert r["pv_ganho"] == 9 and r["rolagem"] is None and r["ficha"]["nivel"] == 2
    r = c.post(f"{url}/subir-nivel", json={"metodo": "rolagem"}).json()
    assert 1 <= r["rolagem"] <= 10 and r["ficha"]["nivel"] == 3
    assert c.post(f"{url}/subir-nivel", json={"metodo": "magico"}).status_code == 422

    ficha = c.post(f"{url}/pv-temporario", json={"valor": 6}).json()
    assert ficha["pontos_de_vida_temporarios"] == 6
    ficha = c.post(f"{url}/pv", json={"delta": -4}).json()
    assert ficha["pontos_de_vida_temporarios"] == 2

    ficha = c.patch(url, json={"anotacoes": "O vilão é o prefeito."}).json()
    assert ficha["anotacoes"] == "O vilão é o prefeito."
    assert ficha["xp_proximo_nivel"] == 2_700


# ------------------------------------------------------------------ inventário, moedas, CA, prévia e mesas


def test_inventario_moedas_e_ca(novo_cliente):
    c = novo_cliente()
    ficha = criar_personagem(c)  # guerreiro, DES 12 (mod +1)
    url = f"{API}/personagens/{ficha['id']}"
    assert ficha["classe_armadura"] == 11 and ficha["inventario"] == [] and ficha["moedas"]["po"] == 0

    ficha = c.post(f"{url}/inventario", json={
        "nome": "Cota de Malha", "tipo": "armadura", "categoria_armadura": "pesada", "ca_base": 16,
        "equipado": True, "peso_kg": 27.5,
    }).json()
    ficha = c.post(f"{url}/inventario", json={"nome": "Escudo", "tipo": "escudo", "bonus_ca": 2, "equipado": True}).json()
    assert ficha["classe_armadura"] == 18 and ficha["peso_total_kg"] == 27.5

    escudo_id = next(i["id"] for i in ficha["inventario"] if i["nome"] == "Escudo")
    assert c.patch(f"{url}/inventario/{escudo_id}", json={"equipado": False}).json()["classe_armadura"] == 16
    assert c.post(f"{url}/inventario", json={"nome": "Outra", "tipo": "armadura", "categoria_armadura": "leve",
                                             "ca_base": 11, "equipado": True}).status_code == 400
    assert c.post(f"{url}/inventario", json={"nome": "Sem dados", "tipo": "armadura"}).status_code == 400
    assert c.patch(f"{url}/inventario/{escudo_id}", json={"quantidade": 0}).status_code == 422
    assert len(c.delete(f"{url}/inventario/{escudo_id}").json()["inventario"]) == 1
    assert c.delete(f"{url}/inventario/{escudo_id}").status_code == 404

    ficha = c.post(f"{url}/moedas", json={"po": 50, "pp": 7}).json()
    ficha = c.post(f"{url}/moedas", json={"po": -15}).json()
    assert (ficha["moedas"]["po"], ficha["moedas"]["pp"]) == (35, 7)
    assert c.post(f"{url}/moedas", json={"pl": -1}).status_code == 400
    assert c.patch(url, json={"moedas": {"po": 1}}).json()["moedas"] == {"pc": 0, "pp": 0, "pe": 0, "po": 1, "pl": 0}


def test_previa_subir_nivel(novo_cliente):
    c = novo_cliente()
    pid = criar_personagem(c)["id"]  # guerreiro nível 1, CON 16 (+3)
    previa = c.get(f"{API}/personagens/{pid}/subir-nivel/previa").json()
    assert previa["proximo_nivel"] == 2 and previa["ganho_pv_media"] == 6 + 3
    assert previa["novas_caracteristicas"] == ["Surto de Ação (1 uso)"]
    assert previa["novos_espacos_de_magia"] == {}
    assert c.get(f"{API}/personagens/{pid}").json()["nivel"] == 1


def test_lista_de_mesas_com_mestres(novo_cliente):
    mestre, jogador = novo_cliente("mestre"), novo_cliente()
    mesa = mestre.post(f"{API}/mesas", json={"nome": "Crônicas de Valen"}).json()
    mestre.post(f"{API}/mesas/{mesa['id']}/usuarios", json={"username": jogador.username})
    [resumo] = jogador.get(f"{API}/mesas").json()
    assert resumo["mestres"] == [{"id": mestre.usuario_id, "username": mestre.username}]
    assert (resumo["quantidade_jogadores"], resumo["quantidade_personagens"], resumo["eh_mestre"]) == (1, 0, False)
