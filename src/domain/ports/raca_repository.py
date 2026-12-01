from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Raca


class RacaRepositoryPort(ABC):
    @abstractmethod
    def buscar_por_nome(self, nome: str) -> Optional[Raca]:
        ...

    @abstractmethod
    def listar(self) -> List[Raca]:
        ...
