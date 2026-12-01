"""Adaptador de saída: classes a partir de `classes_data.py`."""
from typing import List, Optional

from src.domain.models import Classe, TipoConjurador
from src.domain.models.atributos import chave_do_atributo
from src.domain.ports import ClasseRepositoryPort
from src.infrastructure.adapters.data_files.classes_data import _CLASSES_DATA


def _para_classe(nome: str, dados: dict) -> Classe:
    """Traduz o dicionário do arquivo de dados para a entidade. Classes sem "conjuracao" não conjuram."""
    conjuracao = dados.get("conjuracao") or {}
    defesa = dados.get("defesa_sem_armadura") or {}
    return Classe(
        nome=nome,
        dado_de_vida=dados.get("dado_de_vida", "1d8"),
        quantidade_de_pericias=dados.get("quantidade_de_pericias", 0),
        pericias_disponiveis=dados.get("pericias_disponiveis", []),
        testes_de_resistencia=dados.get("testes_de_resistencia", []),
        proficiencias_armas=dados.get("proficiencias_armas", []),
        proficiencias_armaduras=dados.get("proficiencias_armaduras", []),
        ferramentas=dados.get("ferramentas", []),
        habilidades_por_nivel=dados.get("habilidades_por_nivel", {}),
        tipo_conjurador=TipoConjurador(conjuracao.get("tipo", TipoConjurador.NENHUM.value)),
        atributo_conjuracao=chave_do_atributo(conjuracao["atributo"]) if conjuracao else None,
        defesa_sem_armadura=chave_do_atributo(defesa["atributo"]) if defesa else None,
        defesa_sem_armadura_com_escudo=defesa.get("com_escudo", True),
    )


class ClasseFileAdapter(ClasseRepositoryPort):
    """Adaptador de saída: traduz o formato do arquivo de dados para a entidade Classe."""

    def buscar_por_nome(self, nome: str) -> Optional[Classe]:
        dados = _CLASSES_DATA.get(nome)
        return _para_classe(nome, dados) if dados else None

    def listar(self) -> List[Classe]:
        return [_para_classe(nome, dados) for nome, dados in _CLASSES_DATA.items()]
