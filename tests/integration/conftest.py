import os
import tempfile
import uuid

import pytest

# O banco precisa ser definido ANTES de importar a API (as dependências o criam na importação).
_TMP_DIR = tempfile.mkdtemp(prefix="rpg_tests_")
os.environ["RPG_DB_PATH"] = os.path.join(_TMP_DIR, "test.db")
os.environ.setdefault("SECRET_KEY", "chave-de-teste-com-pelo-menos-32-bytes!!")

from fastapi.testclient import TestClient  # noqa: E402

from api.main import app  # noqa: E402

API = "/api/v1"


@pytest.fixture
def anonimo():
    return TestClient(app)


@pytest.fixture
def novo_cliente():
    """Fábrica de clientes já registrados, cada um com seu token no cabeçalho Authorization."""
    def _criar(papel: str = "jogador"):
        cliente = TestClient(app)
        username = f"{papel}_{uuid.uuid4().hex[:8]}"
        r = cliente.post(f"{API}/auth/register", json={"username": username, "password": "senha123", "papel": papel})
        assert r.status_code == 201, r.text
        corpo = r.json()
        cliente.headers["Authorization"] = f"Bearer {corpo['access_token']}"
        cliente.username = username
        cliente.usuario_id = corpo["usuario"]["id"]
        return cliente
    return _criar


def criar_personagem(cliente, **extra) -> dict:
    dados = {"nome": "Thorin", "raca_nome": "Anão da Montanha", "classe_nome": "Guerreiro", "nivel": 1,
             "forca": 15, "destreza": 12, "constituicao": 14, "inteligencia": 8, "sabedoria": 10, "carisma": 10}
    dados.update(extra)
    r = cliente.post(f"{API}/personagens", json=dados)
    assert r.status_code == 201, r.text
    return r.json()
