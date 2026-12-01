from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Classe


class ClasseRepositoryPort(ABC):
    @abstractmethod
    def buscar_por_nome(self, nome: str) -> Optional[Classe]:
        ...

    @abstractmethod
    def listar(self) -> List[Classe]:
        ...
