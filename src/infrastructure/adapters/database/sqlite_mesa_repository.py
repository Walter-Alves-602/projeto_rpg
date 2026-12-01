"""
Adaptador de saída: persistência de mesas no SQLite.

Uma mesa ocupa três tabelas: `mesas` (dados básicos), `mesas_usuarios` (quem participa
e com qual papel) e `mesas_personagens` (quais personagens estão nela).
"""
from typing import List, Optional

from src.domain.models import Mesa
from src.domain.ports import MesaRepositoryPort
from src.infrastructure.persistence import DatabaseManager


class SQLiteMesaRepository(MesaRepositoryPort):
    """Os métodos de associação usam INSERT OR IGNORE / DELETE, tornando-os idempotentes."""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def salvar(self, mesa: Mesa) -> None:
        """Salva a mesa e suas associações numa única transação."""
        with self.db_manager.transaction() as cursor:
            cursor.execute(
                "INSERT OR REPLACE INTO mesas (id, nome, descricao) VALUES (?, ?, ?)",
                (mesa.id, mesa.nome, mesa.descricao),
            )
            cursor.execute("DELETE FROM mesas_usuarios WHERE mesa_id = ?", (mesa.id,))
            # Mestres primeiro: se um id aparecer nas duas listas, prevalece o papel de mestre
            for mestre_id in mesa.mestres:
                cursor.execute(
                    "INSERT OR IGNORE INTO mesas_usuarios (mesa_id, usuario_id, papel) VALUES (?, ?, 'mestre')",
                    (mesa.id, mestre_id),
                )
            for jogador_id in mesa.jogadores:
                cursor.execute(
                    "INSERT OR IGNORE INTO mesas_usuarios (mesa_id, usuario_id, papel) VALUES (?, ?, 'jogador')",
                    (mesa.id, jogador_id),
                )
            cursor.execute("DELETE FROM mesas_personagens WHERE mesa_id = ?", (mesa.id,))
            for personagem_id in mesa.personagens:
                cursor.execute(
                    "INSERT OR IGNORE INTO mesas_personagens (mesa_id, personagem_id) VALUES (?, ?)",
                    (mesa.id, personagem_id),
                )

    def buscar_por_id(self, mesa_id: str) -> Optional[Mesa]:
        query = "SELECT * FROM mesas WHERE id = ?"
        row = self.db_manager.fetch_one(query, (mesa_id,))
        if not row:
            return None

        usuarios = self.db_manager.fetch_all(
            # ORDER BY rowid preserva a ordem de inserção (sem ele, o SQLite segue o índice da PK)
            "SELECT usuario_id, papel FROM mesas_usuarios WHERE mesa_id = ? ORDER BY rowid", (mesa_id,)
        )
        personagens = self.db_manager.fetch_all(
            "SELECT personagem_id FROM mesas_personagens WHERE mesa_id = ? ORDER BY rowid", (mesa_id,)
        )
        return Mesa(
            id=row["id"],
            nome=row["nome"],
            descricao=row["descricao"] or "",
            mestres=[u["usuario_id"] for u in usuarios if u["papel"] == "mestre"],
            jogadores=[u["usuario_id"] for u in usuarios if u["papel"] == "jogador"],
            personagens=[p["personagem_id"] for p in personagens],
        )

    def listar_por_usuario_id(self, usuario_id: str) -> List[Mesa]:
        query = """
            SELECT DISTINCT m.id FROM mesas m
            JOIN mesas_usuarios mu ON m.id = mu.mesa_id
            WHERE mu.usuario_id = ?
        """
        rows = self.db_manager.fetch_all(query, (usuario_id,))
        mesas = (self.buscar_por_id(row["id"]) for row in rows)
        return [mesa for mesa in mesas if mesa is not None]

    def adicionar_jogador(self, mesa_id: str, usuario_id: str) -> None:
        query = "INSERT OR IGNORE INTO mesas_usuarios (mesa_id, usuario_id, papel) VALUES (?, ?, ?)"
        self.db_manager.execute_query(query, (mesa_id, usuario_id, "jogador"))

    def remover_jogador(self, mesa_id: str, usuario_id: str) -> None:
        query = "DELETE FROM mesas_usuarios WHERE mesa_id = ? AND usuario_id = ? AND papel = 'jogador'"
        self.db_manager.execute_query(query, (mesa_id, usuario_id))

    def remover_usuario(self, mesa_id: str, usuario_id: str) -> None:
        query = "DELETE FROM mesas_usuarios WHERE mesa_id = ? AND usuario_id = ?"
        self.db_manager.execute_query(query, (mesa_id, usuario_id))

    def adicionar_mestre(self, mesa_id: str, usuario_id: str) -> None:
        query = "INSERT OR IGNORE INTO mesas_usuarios (mesa_id, usuario_id, papel) VALUES (?, ?, ?)"
        self.db_manager.execute_query(query, (mesa_id, usuario_id, "mestre"))

    def adicionar_personagem(self, mesa_id: str, personagem_id: str) -> None:
        query = "INSERT OR IGNORE INTO mesas_personagens (mesa_id, personagem_id) VALUES (?, ?)"
        self.db_manager.execute_query(query, (mesa_id, personagem_id))

    def remover_personagem(self, mesa_id: str, personagem_id: str) -> None:
        query = "DELETE FROM mesas_personagens WHERE mesa_id = ? AND personagem_id = ?"
        self.db_manager.execute_query(query, (mesa_id, personagem_id))
