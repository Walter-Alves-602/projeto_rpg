"""Porta de saída para persistência de usuários."""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Usuario


class UsuarioRepositoryPort(ABC):
    """
    Contrato que qualquer armazenamento de usuários (SQLite, memória, outro banco) deve cumprir.
    Métodos `buscar_*` retornam None quando não encontram, em vez de lançar exceção:
    decidir se "não encontrado" é erro cabe ao caso de uso.
    """

    @abstractmethod
    def salvar(self, usuario: Usuario) -> None:
        """Insere ou atualiza (upsert) pelo `id`."""
        ...

    @abstractmethod
    def buscar_por_id(self, usuario_id: str) -> Optional[Usuario]:
        ...

    @abstractmethod
    def buscar_por_username(self, username: str) -> Optional[Usuario]:
        """Busca exata (diferencia maiúsculas de minúsculas)."""
        ...

    @abstractmethod
    def buscar_por_mesa(self, mesa_id: str) -> List[Usuario]:
        """Todos os usuários (mestres e jogadores) associados a uma mesa."""
        ...

    @abstractmethod
    def excluir_usuario(self, username: str) -> None:
        """Remove o usuário e suas associações com mesas. Não faz nada se ele não existir."""
        ...
