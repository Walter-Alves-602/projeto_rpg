"""
Adaptador de saída: persistência de mesas no PostgreSQL.

Mesmo modelo de tabelas do SQLite (`mesas`, `mesas_usuarios`, `mesas_personagens`).
As consultas evitam o problema "N+1": a listagem carrega todas as mesas e todas as
associações em 3 consultas, em vez de 3 consultas POR mesa (cada ida ao banco remoto custa caro).
"""
from typing import Dict, List, Optional

from src.domain.models import Mesa
from src.domain.ports import MesaRepositoryPort
from src.infrastructure.persistence.postgres import PostgresDatabase


class PostgresMesaRepository(MesaRepositoryPort):
    """As associações usam `ON CONFLICT DO NOTHING` / DELETE, ficando idempotentes como pede a porta."""

    def __init__(self, db: PostgresDatabase):
        self._db = db

    # ------------------------------------------------------------------ leitura

    def _carregar(self, mesa_ids: List[str]) -> List[Mesa]:
        """Monta as entidades Mesa (com associações) para os ids informados, na mesma ordem."""
        if not mesa_ids:
            return []
        with self._db.conexao() as conn:
            mesas = conn.execute("SELECT * FROM mesas WHERE id = ANY(%s)", (mesa_ids,)).fetchall()
            usuarios = conn.execute(
                "SELECT mesa_id, usuario_id, papel FROM mesas_usuarios WHERE mesa_id = ANY(%s) ORDER BY seq",
                (mesa_ids,),
            ).fetchall()
            personagens = conn.execute(
                "SELECT mesa_id, personagem_id FROM mesas_personagens WHERE mesa_id = ANY(%s) ORDER BY seq",
                (mesa_ids,),
            ).fetchall()

        por_id: Dict[str, Mesa] = {
            m["id"]: Mesa(id=m["id"], nome=m["nome"], descricao=m["descricao"]) for m in mesas
        }
        for u in usuarios:
            lista = por_id[u["mesa_id"]].mestres if u["papel"] == "mestre" else por_id[u["mesa_id"]].jogadores
            lista.append(u["usuario_id"])
        for p in personagens:
            por_id[p["mesa_id"]].personagens.append(p["personagem_id"])
        return [por_id[i] for i in mesa_ids if i in por_id]

    def buscar_por_id(self, mesa_id: str) -> Optional[Mesa]:
        resultado = self._carregar([mesa_id])
        return resultado[0] if resultado else None

    def listar_por_usuario_id(self, usuario_id: str) -> List[Mesa]:
        with self._db.conexao() as conn:
            rows = conn.execute(
                "SELECT mesa_id FROM mesas_usuarios WHERE usuario_id = %s ORDER BY seq", (usuario_id,)
            ).fetchall()
        return self._carregar([r["mesa_id"] for r in rows])

    # ------------------------------------------------------------------ escrita

    def salvar(self, mesa: Mesa) -> None:
        """Grava a mesa e substitui todas as associações numa única transação."""
        with self._db.conexao() as conn:
            conn.execute(
                """INSERT INTO mesas (id, nome, descricao) VALUES (%s, %s, %s)
                   ON CONFLICT (id) DO UPDATE SET nome = EXCLUDED.nome, descricao = EXCLUDED.descricao""",
                (mesa.id, mesa.nome, mesa.descricao),
            )
            conn.execute("DELETE FROM mesas_usuarios WHERE mesa_id = %s", (mesa.id,))
            conn.execute("DELETE FROM mesas_personagens WHERE mesa_id = %s", (mesa.id,))
            with conn.cursor() as cur:
                # Mestres primeiro: se um id estiver nas duas listas, prevalece o papel de mestre
                cur.executemany(
                    "INSERT INTO mesas_usuarios (mesa_id, usuario_id, papel) VALUES (%s, %s, %s) "
                    "ON CONFLICT DO NOTHING",
                    [(mesa.id, u, "mestre") for u in mesa.mestres] + [(mesa.id, u, "jogador") for u in mesa.jogadores],
                )
                cur.executemany(
                    "INSERT INTO mesas_personagens (mesa_id, personagem_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
                    [(mesa.id, p) for p in mesa.personagens],
                )

    def _executar(self, sql: str, params: tuple) -> None:
        with self._db.conexao() as conn:
            conn.execute(sql, params)

    def adicionar_jogador(self, mesa_id: str, usuario_id: str) -> None:
        self._executar(
            "INSERT INTO mesas_usuarios (mesa_id, usuario_id, papel) VALUES (%s, %s, 'jogador') ON CONFLICT DO NOTHING",
            (mesa_id, usuario_id),
        )

    def adicionar_mestre(self, mesa_id: str, usuario_id: str) -> None:
        self._executar(
            "INSERT INTO mesas_usuarios (mesa_id, usuario_id, papel) VALUES (%s, %s, 'mestre') ON CONFLICT DO NOTHING",
            (mesa_id, usuario_id),
        )

    def remover_jogador(self, mesa_id: str, usuario_id: str) -> None:
        self._executar(
            "DELETE FROM mesas_usuarios WHERE mesa_id = %s AND usuario_id = %s AND papel = 'jogador'",
            (mesa_id, usuario_id),
        )

    def remover_usuario(self, mesa_id: str, usuario_id: str) -> None:
        self._executar("DELETE FROM mesas_usuarios WHERE mesa_id = %s AND usuario_id = %s", (mesa_id, usuario_id))

    def adicionar_personagem(self, mesa_id: str, personagem_id: str) -> None:
        self._executar(
            "INSERT INTO mesas_personagens (mesa_id, personagem_id) VALUES (%s, %s) ON CONFLICT DO NOTHING",
            (mesa_id, personagem_id),
        )

    def remover_personagem(self, mesa_id: str, personagem_id: str) -> None:
        self._executar(
            "DELETE FROM mesas_personagens WHERE mesa_id = %s AND personagem_id = %s", (mesa_id, personagem_id)
        )
