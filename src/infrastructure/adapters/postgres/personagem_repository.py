"""
Adaptador de saída: persistência de personagens no PostgreSQL.

Listas e dicionários da ficha ficam em colunas JSONB. Na gravação, `Jsonb(...)` diz ao
psycopg para enviar o valor como JSON; na leitura, o psycopg já devolve list/dict do Python.
"""
from typing import List, Optional

from psycopg.types.json import Jsonb

from src.domain.models import Personagem
from src.domain.ports import PersonagemRepositoryPort
from src.infrastructure.persistence.postgres import PostgresDatabase

_CAMPOS_JSON = {
    "habilidades_raciais", "habilidades_extras", "proficiencias_armas", "proficiencias_armaduras",
    "testes_de_resistencia", "pericias_escolhidas", "inventario", "linguas", "ferramentas",
    "magias_conhecidas", "espacos_de_magia_usados", "moedas",
}
# Ordem fixa das colunas, derivada do próprio modelo: um campo novo na entidade exige
# apenas a coluna correspondente numa nova migração.
_COLUNAS = list(Personagem.model_fields)

_SQL_UPSERT = (
    f"INSERT INTO personagens ({', '.join(_COLUNAS)}) "
    f"VALUES ({', '.join(f'%({c})s' for c in _COLUNAS)}) "
    f"ON CONFLICT (id) DO UPDATE SET "
    + ", ".join(f"{c} = EXCLUDED.{c}" for c in _COLUNAS if c != "id")
)


def _para_parametros(personagem: Personagem) -> dict:
    dados = personagem.model_dump(mode="json")
    return {c: Jsonb(v) if c in _CAMPOS_JSON else v for c, v in dados.items()}


class PostgresPersonagemRepository(PersonagemRepositoryPort):
    def __init__(self, db: PostgresDatabase):
        self._db = db

    def _consultar(self, sql: str, params=()) -> List[Personagem]:
        with self._db.conexao() as conn:
            rows = conn.execute(sql, params).fetchall()
        # O Pydantic converte as chaves de `espacos_de_magia_usados` ("1") de volta para int
        return [Personagem(**row) for row in rows]

    def salvar(self, personagem: Personagem) -> None:
        with self._db.conexao() as conn:
            conn.execute(_SQL_UPSERT, _para_parametros(personagem))

    def buscar_por_id(self, personagem_id: str) -> Optional[Personagem]:
        resultado = self._consultar("SELECT * FROM personagens WHERE id = %s", (personagem_id,))
        return resultado[0] if resultado else None

    def buscar_por_nome(self, nome: str) -> Optional[Personagem]:
        resultado = self._consultar("SELECT * FROM personagens WHERE nome = %s LIMIT 1", (nome,))
        return resultado[0] if resultado else None

    def listar_todos(self) -> List[Personagem]:
        return self._consultar("SELECT * FROM personagens ORDER BY nome")

    def listar_por_ids(self, personagem_ids: List[str]) -> List[Personagem]:
        if not personagem_ids:
            return []
        # `= ANY(%s)` recebe a lista inteira como um array do Postgres
        return self._consultar("SELECT * FROM personagens WHERE id = ANY(%s)", (list(personagem_ids),))

    def listar_por_jogador(self, jogador_id: str) -> List[Personagem]:
        return self._consultar("SELECT * FROM personagens WHERE jogador = %s ORDER BY nome", (jogador_id,))

    def listar_por_mesa(self, mesa_id: str) -> List[Personagem]:
        return self._consultar(
            """SELECT p.* FROM personagens p
               JOIN mesas_personagens mp ON mp.personagem_id = p.id
               WHERE mp.mesa_id = %s
               ORDER BY mp.seq""",
            (mesa_id,),
        )

    def deletar(self, personagem_id: str) -> None:
        # Associações com mesas são removidas pelo ON DELETE CASCADE do schema
        with self._db.conexao() as conn:
            conn.execute("DELETE FROM personagens WHERE id = %s", (personagem_id,))
