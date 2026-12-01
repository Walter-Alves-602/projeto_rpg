"""
Adaptador de saída: persistência de personagens no SQLite.

Listas e dicionários do modelo (inventário, magias, habilidades extras...) são gravados
como texto JSON, o que evita tabelas auxiliares para dados que só são lidos junto com a ficha.
"""
import json
from typing import Any, Dict, List, Optional

from src.domain.models import Personagem
from src.domain.ports import PersonagemRepositoryPort
from src.infrastructure.persistence import DatabaseManager

# Campos gravados diretamente (tipos simples) e campos serializados em JSON
_CAMPOS_SIMPLES = [
    "id", "nome", "jogador", "raca_nome", "classe_nome", "nivel", "pontos_de_experiencia",
    "forca", "destreza", "constituicao", "inteligencia", "sabedoria", "carisma",
    "pontos_de_vida_max", "pontos_de_vida_atual", "pontos_de_vida_temporarios", "deslocamento", "anotacoes",
    "ajuste_ca",
]
_CAMPOS_JSON = [
    "habilidades_raciais", "habilidades_extras", "proficiencias_armas", "proficiencias_armaduras",
    "testes_de_resistencia", "pericias_escolhidas", "inventario", "linguas", "ferramentas",
    "magias_conhecidas", "espacos_de_magia_usados", "moedas",
]
_COLUNAS = _CAMPOS_SIMPLES + _CAMPOS_JSON


class SQLitePersonagemRepository(PersonagemRepositoryPort):
    def __init__(self, db_manager: DatabaseManager):
        self._db_manager = db_manager

    # ------------------------------------------------------------------ conversão linha <-> entidade

    @staticmethod
    def _row_to_personagem(row) -> Personagem:
        """Converte uma linha do banco em entidade. O Pydantic converte os dicts de volta em objetos."""
        dados: Dict[str, Any] = {campo: row[campo] for campo in _CAMPOS_SIMPLES}
        for campo in _CAMPOS_JSON:
            dados[campo] = json.loads(row[campo]) if row[campo] else None
        # Colunas JSON vazias (NULL) assumem o valor padrão do modelo
        return Personagem(**{k: v for k, v in dados.items() if v is not None})

    @staticmethod
    def _personagem_to_params(personagem: Personagem) -> tuple:
        dados = personagem.model_dump(mode="json")  # mode="json" converte objetos aninhados em dicts
        return tuple(
            json.dumps(dados[campo], ensure_ascii=False) if campo in _CAMPOS_JSON else dados[campo]
            for campo in _COLUNAS
        )

    # ------------------------------------------------------------------ porta

    def salvar(self, personagem: Personagem) -> None:
        """Insere ou substitui (upsert) o personagem inteiro."""
        placeholders = ", ".join("?" for _ in _COLUNAS)
        query = f"INSERT OR REPLACE INTO personagens ({', '.join(_COLUNAS)}) VALUES ({placeholders})"
        self._db_manager.execute_query(query, self._personagem_to_params(personagem))

    def buscar_por_id(self, personagem_id: str) -> Optional[Personagem]:
        row = self._db_manager.fetch_one("SELECT * FROM personagens WHERE id = ?", (personagem_id,))
        return self._row_to_personagem(row) if row else None

    def buscar_por_nome(self, nome: str) -> Optional[Personagem]:
        row = self._db_manager.fetch_one("SELECT * FROM personagens WHERE nome = ?", (nome,))
        return self._row_to_personagem(row) if row else None

    def listar_todos(self) -> List[Personagem]:
        return [self._row_to_personagem(row) for row in self._db_manager.fetch_all("SELECT * FROM personagens")]

    def listar_por_ids(self, personagem_ids: List[str]) -> List[Personagem]:
        if not personagem_ids:
            return []
        placeholders = ",".join("?" for _ in personagem_ids)
        rows = self._db_manager.fetch_all(f"SELECT * FROM personagens WHERE id IN ({placeholders})", personagem_ids)
        return [self._row_to_personagem(row) for row in rows]

    def listar_por_jogador(self, jogador_id: str) -> List[Personagem]:
        rows = self._db_manager.fetch_all("SELECT * FROM personagens WHERE jogador = ?", (jogador_id,))
        return [self._row_to_personagem(row) for row in rows]

    def listar_por_mesa(self, mesa_id: str) -> List[Personagem]:
        rows = self._db_manager.fetch_all(
            """SELECT p.* FROM personagens p
               JOIN mesas_personagens mp ON p.id = mp.personagem_id
               WHERE mp.mesa_id = ?
               ORDER BY mp.rowid""",
            (mesa_id,),
        )
        return [self._row_to_personagem(row) for row in rows]

    def deletar(self, personagem_id: str) -> None:
        """Remove o personagem e suas associações com mesas, numa única transação."""
        with self._db_manager.transaction() as cursor:
            cursor.execute("DELETE FROM mesas_personagens WHERE personagem_id = ?", (personagem_id,))
            cursor.execute("DELETE FROM personagens WHERE id = ?", (personagem_id,))
