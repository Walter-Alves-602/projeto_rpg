"""Porta de saída: lista de perícias (somente leitura)."""
from abc import ABC, abstractmethod
from typing import List

from src.domain.models import Pericia


class PericiaRepositoryPort(ABC):
    """As 18 perícias do sistema, cada uma ligada à chave de um atributo (ex.: "destreza")."""

    @abstractmethod
    def listar(self) -> List[Pericia]:
        ...
