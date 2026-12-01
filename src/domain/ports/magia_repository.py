"""Porta de saída: catálogo de magias (somente leitura)."""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Magia


class MagiaRepositoryPort(ABC):
    """Catálogo de magias (somente leitura)."""

    @abstractmethod
    def buscar_por_nome(self, nome: str) -> Optional[Magia]:
        """Busca pelo nome exato (ex.: "Bola de Fogo"); None se não existir."""
        ...

    @abstractmethod
    def listar(self, classe: Optional[str] = None, nivel: Optional[int] = None) -> List[Magia]:
        """Lista magias, opcionalmente filtradas pela classe que pode aprendê-las e pelo círculo."""
        ...
