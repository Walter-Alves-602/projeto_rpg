"""Porta de saída para persistência de personagens."""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Personagem


class PersonagemRepositoryPort(ABC):
    """
    Armazenamento das fichas. Sempre grava e devolve o personagem INTEIRO: as alterações
    são feitas na entidade (que aplica as regras) e depois persistidas com `salvar`.
    """

    @abstractmethod
    def salvar(self, personagem: Personagem) -> None:
        """Insere ou substitui (upsert) pelo `id`."""
        ...

    @abstractmethod
    def buscar_por_id(self, personagem_id: str) -> Optional[Personagem]:
        ...

    @abstractmethod
    def buscar_por_nome(self, nome: str) -> Optional[Personagem]:
        """Primeiro personagem com esse nome exato. Nomes não são únicos."""
        ...

    @abstractmethod
    def listar_todos(self) -> List[Personagem]:
        ...

    @abstractmethod
    def listar_por_ids(self, personagem_ids: List[str]) -> List[Personagem]:
        """Ids inexistentes são ignorados. A ordem do retorno não é garantida."""
        ...

    @abstractmethod
    def listar_por_jogador(self, jogador_id: str) -> List[Personagem]:
        """Personagens cujo dono (`Personagem.jogador`) é o usuário informado."""
        ...

    @abstractmethod
    def listar_por_mesa(self, mesa_id: str) -> List[Personagem]:
        ...

    @abstractmethod
    def deletar(self, personagem_id: str) -> None:
        """Remove o personagem e também o tira de todas as mesas."""
        ...
