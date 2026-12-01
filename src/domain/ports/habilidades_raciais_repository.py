from abc import ABC, abstractmethod
from typing import Optional


class HabilidadesRaciaisRepositoryPort(ABC):
    @abstractmethod
    def buscar_descricao(self, nome_habilidade: str) -> Optional[str]:
        """Descrição de uma habilidade racial, ou None se não existir."""
        ...
