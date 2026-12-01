from typing import List, Optional

from src.domain.models import Classe
from src.domain.ports import ClasseRepositoryPort
from src.infrastructure.adapters.data_files.classes_data import _CLASSES_DATA


def _para_classe(nome: str, dados: dict) -> Classe:
    return Classe(
        nome=nome,
        dado_de_vida=dados.get("dado_de_vida", "1d8"),
        quantidade_de_pericias=dados.get("quantidade_de_pericias", 0),
        pericias_disponiveis=dados.get("pericias_disponiveis", []),
        testes_de_resistencia=dados.get("testes_de_resistencia", []),
        proficiencias_armas=dados.get("proficiencias_armas", []),
        proficiencias_armaduras=dados.get("proficiencias_armaduras", []),
        ferramentas=dados.get("ferramentas", []),
    )


class ClasseFileAdapter(ClasseRepositoryPort):
    """Adaptador de saída: traduz o formato do arquivo de dados para a entidade Classe."""

    def buscar_por_nome(self, nome: str) -> Optional[Classe]:
        dados = _CLASSES_DATA.get(nome)
        return _para_classe(nome, dados) if dados else None

    def listar(self) -> List[Classe]:
        return [_para_classe(nome, dados) for nome, dados in _CLASSES_DATA.items()]
