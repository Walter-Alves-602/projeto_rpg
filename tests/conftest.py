import os
import tempfile
import uuid

import pytest

# O banco precisa ser definido ANTES de importar webapi (as dependências o criam na importação).
_TMP_DIR = tempfile.mkdtemp(prefix="rpg_tests_")
os.environ["RPG_DB_PATH"] = os.path.join(_TMP_DIR, "test.db")
os.environ.setdefault("SECRET_KEY", "chave-de-teste")

from fastapi.testclient import TestClient  # noqa: E402

from webapi.main import app  # noqa: E402


def _nome_unico(prefixo: str) -> str:
    return f"{prefixo}_{uuid.uuid4().hex[:8]}"


@pytest.fixture
def anonimo():
    return TestClient(app, follow_redirects=False)


@pytest.fixture
def novo_cliente():
    """Fábrica de clientes HTTP já registrados, cada um com seu próprio cookie de sessão."""
    def _criar(papel: str = "JOGADOR"):
        cliente = TestClient(app, follow_redirects=False)
        username = _nome_unico(papel.lower())
        r = cliente.post("/register", data={"username": username, "password": "senha123", "role": papel})
        assert r.status_code == 303, r.text
        cliente.username = username
        return cliente
    return _criar


def criar_personagem(cliente, nome="Thorin", raca="Anão da Montanha", classe="Guerreiro", **attrs):
    dados = {"nome": nome, "raca_nome": raca, "classe_nome": classe, "nivel": 1,
             "forca": 15, "destreza": 12, "constituicao": 14, "inteligencia": 8, "sabedoria": 10, "carisma": 10}
    dados.update(attrs)
    r = cliente.post("/criar_personagem", data=dados)
    assert r.status_code == 303, r.text
