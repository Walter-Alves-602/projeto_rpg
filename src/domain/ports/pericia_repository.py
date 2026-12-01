from abc import ABC, abstractmethod
from typing import List

from src.domain.models import Pericia


class PericiaRepositoryPort(ABC):
    @abstractmethod
    def listar(self) -> List[Pericia]:
        ...
