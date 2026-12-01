"""
Infraestrutura PostgreSQL: pool de conexões e aplicação das migrações.

Usado apenas pelos adaptadores em `adapters/postgres`. Pensado para Postgres gerenciado
e "serverless" (ex.: Neon), que pode suspender o servidor quando ocioso e encerrar conexões.
"""
import logging
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, List

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

logger = logging.getLogger(__name__)

PASTA_MIGRACOES = Path(__file__).parent / "migrations"

# Número arbitrário que identifica o lock de migração (pg_advisory_xact_lock).
# Garante que, se duas instâncias da API subirem juntas, só uma aplica as migrações.
_LOCK_MIGRACOES = 7_202_611


class PostgresDatabase:
    """
    Mantém um pool de conexões reutilizáveis: abrir uma conexão nova com um banco
    remoto (TLS + autenticação) a cada consulta seria lento.
    """

    def __init__(self, url: str, tamanho_max_pool: int = 5):
        """
        :param url: connection string, ex.: postgresql://usuario:senha@host/banco?sslmode=require
        """
        self._pool = ConnectionPool(
            url,
            min_size=1,
            max_size=tamanho_max_pool,
            kwargs={
                "row_factory": dict_row,     # linhas como dict: row["nome"]
                # Desliga "prepared statements" automáticos, incompatíveis com poolers
                # em modo transação (PgBouncer, usado pelo endpoint "pooled" do Neon).
                "prepare_threshold": None,
            },
            # Testa a conexão antes de entregá-la: o Neon encerra conexões ociosas
            check=ConnectionPool.check_connection,
            open=True,
            name="rpg",
        )

    @contextmanager
    def conexao(self) -> Iterator[psycopg.Connection]:
        """
        Empresta uma conexão do pool dentro de uma transação:
        commit automático ao sair do `with`, rollback se ocorrer exceção.
        """
        with self._pool.connection() as conn:
            yield conn

    def fechar(self) -> None:
        """Fecha todas as conexões do pool (chamar ao encerrar a aplicação)."""
        self._pool.close()

    # ------------------------------------------------------------------ migrações

    def aplicar_migracoes(self) -> List[str]:
        """
        Executa, em ordem, os arquivos `migrations/*.sql` ainda não aplicados.

        :return: nomes das migrações aplicadas nesta chamada (vazio se o banco já estava atualizado).
        """
        aplicadas_agora = []
        with self.conexao() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS schema_migrations (
                       versao TEXT PRIMARY KEY,
                       aplicada_em TIMESTAMPTZ NOT NULL DEFAULT now()
                   )"""
            )
            conn.execute("SELECT pg_advisory_xact_lock(%s)", (_LOCK_MIGRACOES,))
            ja_aplicadas = {r["versao"] for r in conn.execute("SELECT versao FROM schema_migrations")}

            for arquivo in sorted(PASTA_MIGRACOES.glob("*.sql")):
                if arquivo.name in ja_aplicadas:
                    continue
                logger.info("Aplicando migração %s", arquivo.name)
                # Sem parâmetros, o psycopg aceita vários comandos SQL na mesma chamada
                conn.execute(arquivo.read_text(encoding="utf-8"))
                conn.execute("INSERT INTO schema_migrations (versao) VALUES (%s)", (arquivo.name,))
                aplicadas_agora.append(arquivo.name)
        return aplicadas_agora
