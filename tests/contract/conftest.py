"""
Fixtures dos testes de contrato.

O fixture `repos` é PARAMETRIZADO: cada teste roda uma vez para cada implementação das
portas de persistência (memória, SQLite e PostgreSQL). Se todas passam no mesmo teste,
elas são intercambiáveis, e é isso que permite trocar o banco só na raiz de composição.

O PostgreSQL só é testado se TEST_DATABASE_URL estiver definida (ex.: no .env).
ATENÇÃO: as tabelas desse banco são esvaziadas a cada teste. Use um banco/branch exclusivo para testes.
"""
import os
from dataclasses import dataclass

import pytest

from src.domain.ports import MesaRepositoryPort, PersonagemRepositoryPort, UsuarioRepositoryPort
from src.infrastructure.adapters.database import (SQLiteMesaRepository, SQLitePersonagemRepository,
                                                  SQLiteUsuarioRepository)
from src.infrastructure.adapters.memory import (InMemoryMesaRepository, InMemoryPersonagemRepository,
                                                InMemoryUsuarioRepository)
from src.infrastructure.persistence import DatabaseManager

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL")


@dataclass
class Repos:
    usuarios: UsuarioRepositoryPort
    mesas: MesaRepositoryPort
    personagens: PersonagemRepositoryPort


@pytest.fixture(scope="session")
def postgres_db():
    """Uma conexão (pool) para a sessão inteira de testes, com as migrações aplicadas."""
    if not TEST_DATABASE_URL:
        pytest.skip("TEST_DATABASE_URL não definida: testes de PostgreSQL ignorados.")
    from src.infrastructure.persistence.postgres import PostgresDatabase

    db = PostgresDatabase(TEST_DATABASE_URL, tamanho_max_pool=2)
    db.aplicar_migracoes()
    yield db
    db.fechar()


def _memoria() -> Repos:
    mesas = InMemoryMesaRepository()
    return Repos(InMemoryUsuarioRepository(mesas), mesas, InMemoryPersonagemRepository(mesas))


def _sqlite(tmp_path) -> Repos:
    db = DatabaseManager(db_path=str(tmp_path / "contrato.db"))
    db.create_tables()
    return Repos(SQLiteUsuarioRepository(db), SQLiteMesaRepository(db), SQLitePersonagemRepository(db))


def _postgres(db) -> Repos:
    from src.infrastructure.adapters.postgres import (PostgresMesaRepository, PostgresPersonagemRepository,
                                                      PostgresUsuarioRepository)

    with db.conexao() as conn:
        conn.execute("TRUNCATE usuarios, mesas, personagens CASCADE")
    return Repos(PostgresUsuarioRepository(db), PostgresMesaRepository(db), PostgresPersonagemRepository(db))


@pytest.fixture(params=["memoria", "sqlite", "postgres"])
def repos(request, tmp_path) -> Repos:
    if request.param == "memoria":
        return _memoria()
    if request.param == "sqlite":
        return _sqlite(tmp_path)
    return _postgres(request.getfixturevalue("postgres_db"))
