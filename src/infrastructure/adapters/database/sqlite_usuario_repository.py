"""Adaptador de saída: persistência de usuários no SQLite."""
from typing import List, Optional

from src.domain.models import PapelUsuario, Usuario
from src.domain.ports import UsuarioRepositoryPort
from src.infrastructure.persistence import DatabaseManager


class SQLiteUsuarioRepository(UsuarioRepositoryPort):
    """O `username` tem restrição UNIQUE no banco; a verificação amigável é feita antes, no caso de uso."""

    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def salvar(self, usuario: Usuario) -> None:
        query = "INSERT OR REPLACE INTO usuarios (id, username, hashed_password, papel) VALUES (?, ?, ?, ?)"
        params = (usuario.id, usuario.username, usuario.hashed_password, usuario.papel.value)
        self.db_manager.execute_query(query, params)

    @staticmethod
    def _row_to_usuario(row) -> Usuario:
        return Usuario(
            id=row["id"],
            username=row["username"],
            hashed_password=row["hashed_password"],
            papel=PapelUsuario(row["papel"]),
        )

    def buscar_por_username(self, username: str) -> Optional[Usuario]:
        query = "SELECT id, username, hashed_password, papel FROM usuarios WHERE username = ?"
        row = self.db_manager.fetch_one(query, (username,))
        return self._row_to_usuario(row) if row else None

    def buscar_por_id(self, usuario_id: str) -> Optional[Usuario]:
        query = "SELECT id, username, hashed_password, papel FROM usuarios WHERE id = ?"
        row = self.db_manager.fetch_one(query, (usuario_id,))
        return self._row_to_usuario(row) if row else None

    def buscar_por_mesa(self, mesa_id: str) -> List[Usuario]:
        query = """
            SELECT u.id, u.username, u.hashed_password, u.papel
            FROM usuarios u
            JOIN mesas_usuarios mu ON mu.usuario_id = u.id
            WHERE mu.mesa_id = ?
            ORDER BY mu.rowid
        """
        rows = self.db_manager.fetch_all(query, (mesa_id,))
        return [self._row_to_usuario(row) for row in rows]

    def excluir_usuario(self, username: str) -> None:
        usuario = self.buscar_por_username(username)
        if not usuario:
            return
        with self.db_manager.transaction() as cursor:
            cursor.execute("DELETE FROM mesas_usuarios WHERE usuario_id = ?", (usuario.id,))
            cursor.execute("DELETE FROM usuarios WHERE id = ?", (usuario.id,))
