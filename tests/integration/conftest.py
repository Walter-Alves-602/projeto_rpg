import os
import tempfile
import uuid

import pytest

# O banco precisa ser definido ANTES de importar a API (as dependências o criam na importação).
# Padrão: SQLite temporário. Com API_TESTS_POSTGRES=1, a API inteira roda contra o banco
# de TESTE do Postgres (TEST_DATABASE_URL), cujas tabelas são esvaziadas antes dos testes.
_TMP_DIR = tempfile.mkdtemp(prefix="rpg_tests_")
os.environ["RPG_DB_PATH"] = os.path.join(_TMP_DIR, "test.db")
if os.environ.get("API_TESTS_POSTGRES") == "1" and os.environ.get("TEST_DATABASE_URL"):
    import psycopg

    os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
    with psycopg.connect(os.environ["DATABASE_URL"]) as _conn:
        _conn.execute(
            "DO $$ BEGIN IF to_regclass('usuarios') IS NOT NULL THEN "
            "TRUNCATE usuarios, mesas, personagens CASCADE; END IF; END $$"
        )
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
