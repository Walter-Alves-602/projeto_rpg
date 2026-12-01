"""Porta de saída: catálogo de classes (somente leitura)."""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Classe


class ClasseRepositoryPort(ABC):
    """Fonte das classes jogáveis. Devolve entidades `Classe`, nunca o formato bruto dos dados."""

    @abstractmethod
    def buscar_por_nome(self, nome: str) -> Optional[Classe]:
        """Busca pelo nome exato (ex.: "Mago"); None se não existir."""
        ...

    @abstractmethod
    def listar(self) -> List[Classe]:
        ...
