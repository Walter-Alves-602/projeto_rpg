"""Porta de saída para persistência de mesas e de quem/o que participa delas."""
from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.models import Mesa


class MesaRepositoryPort(ABC):
    """
    Além de salvar a mesa inteira (`salvar`), oferece operações pontuais de associação
    (`adicionar_*`/`remover_*`). Elas permitem ao adaptador atualizar só uma linha,
    sem regravar todas as listas da mesa.

    As operações de associação são idempotentes: adicionar algo que já existe, ou remover
    algo que não existe, não gera erro.

    As listas `mestres`, `jogadores` e `personagens` devolvidas preservam a ORDEM DE INSERÇÃO
    (o primeiro mestre é quem criou a mesa).
    """

    @abstractmethod
    def salvar(self, mesa: Mesa) -> None:
        """Grava a mesa e SUBSTITUI todas as suas associações (mestres, jogadores e personagens)."""
        ...

    @abstractmethod
    def buscar_por_id(self, mesa_id: str) -> Optional[Mesa]:
        """Mesa com as listas de mestres, jogadores e personagens preenchidas, ou None."""
        ...

    @abstractmethod
    def listar_por_usuario_id(self, usuario_id: str) -> List[Mesa]:
        """Mesas em que o usuário é mestre ou jogador."""
        ...

    @abstractmethod
    def adicionar_jogador(self, mesa_id: str, usuario_id: str) -> None:
        ...

    @abstractmethod
    def adicionar_mestre(self, mesa_id: str, usuario_id: str) -> None:
        ...

    @abstractmethod
    def remover_jogador(self, mesa_id: str, usuario_id: str) -> None:
        """Remove apenas se o usuário estiver na mesa como jogador."""
        ...

    @abstractmethod
    def remover_usuario(self, mesa_id: str, usuario_id: str) -> None:
        """Remove o usuário da mesa, seja ele mestre ou jogador."""
        ...

    @abstractmethod
    def adicionar_personagem(self, mesa_id: str, personagem_id: str) -> None:
        ...

    @abstractmethod
    def remover_personagem(self, mesa_id: str, personagem_id: str) -> None:
        ...
