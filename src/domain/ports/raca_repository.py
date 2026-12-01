"""Porta de saída: catálogo de raças (somente leitura)."""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Raca


class RacaRepositoryPort(ABC):
    """Fonte das raças jogáveis. Devolve entidades `Raca`, nunca o formato bruto dos dados."""

    @abstractmethod
    def buscar_por_nome(self, nome: str) -> Optional[Raca]:
        """Busca pelo nome exato (ex.: "Anão da Montanha"); None se não existir."""
        ...

    @abstractmethod
    def listar(self) -> List[Raca]:
        ...
