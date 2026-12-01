from typing import List

from src.domain.models import Pericia
from src.domain.models.atributos import chave_do_atributo
from src.domain.ports import PericiaRepositoryPort
from src.infrastructure.adapters.data_files.pericias_data import PERICIAS


class PericiasFileAdapter(PericiaRepositoryPort):
    def listar(self) -> List[Pericia]:
        return [Pericia(nome=nome, atributo=chave_do_atributo(atributo)) for nome, atributo in PERICIAS.items()]
