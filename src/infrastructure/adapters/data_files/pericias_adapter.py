import unicodedata
from typing import Dict

from src.domain.ports import PericiaRepositoryPort
from src.infrastructure.adapters.data_files.pericias_data import PERICIAS


def _chave_atributo(nome: str) -> str:
    """'Inteligência' -> 'inteligencia', 'Força' -> 'forca'."""
    sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode("ascii")
    return sem_acento.lower()


class PericiasFileAdapter(PericiaRepositoryPort):
    def get_all(self) -> Dict[str, str]:
        return {pericia: _chave_atributo(atributo) for pericia, atributo in PERICIAS.items()}
