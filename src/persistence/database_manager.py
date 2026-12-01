import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator, Optional


class DatabaseManager:
    def __init__(self, db_name: str = "rpg_characters.db", db_path: Optional[str] = None):
        """
        :param db_name: nome do arquivo do banco, criado ao lado deste módulo.
        :param db_path: caminho completo do banco (tem prioridade sobre db_name).
                        Também pode ser definido pela variável de ambiente RPG_DB_PATH.
        """
        self.db_path = db_path or os.environ.get("RPG_DB_PATH") or os.path.join(os.path.dirname(__file__), db_name)

    def connect(self) -> sqlite3.Connection:
        """Estabelece e retorna uma conexão com o banco de dados."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Cursor]:
        """Executa vários comandos numa única transação (commit no fim, rollback em erro)."""
        conn = self.connect()
        try:
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def create_tables(self) -> None:
        """Cria as tabelas necessárias no banco de dados, se ainda não existirem."""
        with self.transaction() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id TEXT PRIMARY KEY,
                    username TEXT NOT NULL UNIQUE,
                    hashed_password TEXT NOT NULL,
                    papel TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS personagens (
                    id TEXT PRIMARY KEY,
                    nome TEXT NOT NULL,
                    jogador TEXT NOT NULL,
                    raca_nome TEXT NOT NULL,
                    classe_nome TEXT NOT NULL,
                    nivel INTEGER NOT NULL,
                    pontos_de_experiencia INTEGER NOT NULL,
                    forca INTEGER NOT NULL,
                    destreza INTEGER NOT NULL,
                    constituicao INTEGER NOT NULL,
                    inteligencia INTEGER NOT NULL,
                    sabedoria INTEGER NOT NULL,
                    carisma INTEGER NOT NULL,
                    pontos_de_vida_max INTEGER NOT NULL,
                    pontos_de_vida_atual INTEGER NOT NULL,
                    deslocamento REAL NOT NULL,
                    habilidades_raciais TEXT,
                    habilidades_extras TEXT,
                    proficiencias_armas TEXT,
                    proficiencias_armaduras TEXT,
                    testes_de_resistencia TEXT,
                    pericias_escolhidas TEXT,
                    inventario TEXT,
                    linguas TEXT,
                    ferramentas TEXT
                )
            """)
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_personagens_jogador ON personagens(jogador)")

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS mesas (
                    id TEXT PRIMARY KEY,
                    nome TEXT NOT NULL,
                    descricao TEXT
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS mesas_usuarios (
                    mesa_id TEXT NOT NULL,
                    usuario_id TEXT NOT NULL,
                    papel TEXT NOT NULL, -- 'mestre' ou 'jogador'
                    PRIMARY KEY (mesa_id, usuario_id),
                    FOREIGN KEY (mesa_id) REFERENCES mesas(id),
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS mesas_personagens (
                    mesa_id TEXT NOT NULL,
                    personagem_id TEXT NOT NULL,
                    PRIMARY KEY (mesa_id, personagem_id),
                    FOREIGN KEY (mesa_id) REFERENCES mesas(id),
                    FOREIGN KEY (personagem_id) REFERENCES personagens(id)
                )
            """)

    def close(self, conn: sqlite3.Connection) -> None:
        """Fecha a conexão com o banco de dados."""
        conn.close()

    def fetch_one(self, query, params=None):
        conn = self.connect()
        try:
            return conn.execute(query, params or ()).fetchone()
        finally:
            conn.close()

    def fetch_all(self, query, params=None):
        conn = self.connect()
        try:
            return conn.execute(query, params or ()).fetchall()
        finally:
            conn.close()

    def execute_query(self, query, params=None) -> None:
        with self.transaction() as cursor:
            cursor.execute(query, params or ())
