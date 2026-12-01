"""Porta de saída: descrições das habilidades raciais (somente leitura)."""
from abc import ABC, abstractmethod
from typing import Optional


class HabilidadesRaciaisRepositoryPort(ABC):
    """A raça só guarda os NOMES das habilidades; o texto explicativo vem por esta porta."""

    @abstractmethod
    def buscar_descricao(self, nome_habilidade: str) -> Optional[str]:
        """Descrição de uma habilidade racial, ou None se não existir."""
        ...
