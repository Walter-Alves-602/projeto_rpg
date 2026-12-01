"""Adaptador de saída: perícias a partir de `pericias_data.py`."""
from typing import List

from src.domain.models import Pericia
from src.domain.models.atributos import chave_do_atributo
from src.domain.ports import PericiaRepositoryPort
from src.infrastructure.adapters.data_files.pericias_data import PERICIAS


class PericiasFileAdapter(PericiaRepositoryPort):
    """Converte o nome exibido do atributo ("Destreza") na chave usada pelo domínio ("destreza")."""

    def listar(self) -> List[Pericia]:
        return [Pericia(nome=nome, atributo=chave_do_atributo(atributo)) for nome, atributo in PERICIAS.items()]
