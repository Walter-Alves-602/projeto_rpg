"""Adaptador de saída: persistência de usuários no PostgreSQL."""
from typing import List, Optional

from src.domain.models import PapelUsuario, Usuario
from src.domain.ports import UsuarioRepositoryPort
from src.infrastructure.persistence.postgres import PostgresDatabase


def _para_usuario(row: dict) -> Usuario:
    return Usuario(
        id=row["id"],
        username=row["username"],
        hashed_password=row["hashed_password"],
        papel=PapelUsuario(row["papel"]),
    )


class PostgresUsuarioRepository(UsuarioRepositoryPort):
    def __init__(self, db: PostgresDatabase):
        self._db = db

    def salvar(self, usuario: Usuario) -> None:
        with self._db.conexao() as conn:
            conn.execute(
                """INSERT INTO usuarios (id, username, hashed_password, papel)
                   VALUES (%(id)s, %(username)s, %(hashed_password)s, %(papel)s)
                   ON CONFLICT (id) DO UPDATE SET
                       username = EXCLUDED.username,
                       hashed_password = EXCLUDED.hashed_password,
                       papel = EXCLUDED.papel""",
                usuario.model_dump(mode="json"),
            )

    def buscar_por_id(self, usuario_id: str) -> Optional[Usuario]:
        with self._db.conexao() as conn:
            row = conn.execute("SELECT * FROM usuarios WHERE id = %s", (usuario_id,)).fetchone()
        return _para_usuario(row) if row else None

    def buscar_por_username(self, username: str) -> Optional[Usuario]:
        with self._db.conexao() as conn:
            row = conn.execute("SELECT * FROM usuarios WHERE username = %s", (username,)).fetchone()
        return _para_usuario(row) if row else None

    def buscar_por_mesa(self, mesa_id: str) -> List[Usuario]:
        with self._db.conexao() as conn:
            rows = conn.execute(
                """SELECT u.* FROM usuarios u
                   JOIN mesas_usuarios mu ON mu.usuario_id = u.id
                   WHERE mu.mesa_id = %s
                   ORDER BY mu.seq""",
                (mesa_id,),
            ).fetchall()
        return [_para_usuario(r) for r in rows]

    def excluir_usuario(self, username: str) -> None:
        # As associações com mesas são removidas pelo ON DELETE CASCADE do schema
        with self._db.conexao() as conn:
            conn.execute("DELETE FROM usuarios WHERE username = %s", (username,))
