from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Usuario


class UsuarioRepositoryPort(ABC):
    @abstractmethod
    def salvar(self, usuario: Usuario) -> None:
        ...

    @abstractmethod
    def buscar_por_username(self, username: str) -> Optional[Usuario]:
        ...

    @abstractmethod
    def buscar_por_mesa(self, mesa_id: str) -> List[Usuario]:
        """Retorna todos os usuários (mestres e jogadores) associados a uma mesa."""
        ...
    
    @abstractmethod
    def excluir_usuario(self, username: str) -> None:
        ...

    @abstractmethod
    def buscar_por_id(self, usuario_id: str) -> Optional[Usuario]:
        ...