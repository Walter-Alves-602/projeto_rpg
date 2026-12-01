"""Porta de saída: catálogo de armas (somente leitura). Ainda não usada por nenhum caso de uso."""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Arma


class ArmaRepositoryPort(ABC):
    """Preparada para o futuro inventário de armas e ataques."""

    @abstractmethod
    def get_by_name(self, nome: str) -> Optional[Arma]:
        """Busca uma arma pelo nome."""
        pass

    @abstractmethod
    def get_all(self) -> List[Arma]:
        """Retorna uma lista de todas as armas."""
        pass