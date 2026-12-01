"""
Adaptadores de saída em memória.

Implementam as MESMAS portas que os repositórios SQLite. Servem para testes rápidos
dos casos de uso e mostram, na prática, que o núcleo não depende do banco de dados.
Guardam cópias profundas para imitar um banco real (alterar o objeto retornado não
altera o que está "persistido" até chamar `salvar`).
"""
from typing import Dict, List, Optional

from src.domain.models import Mesa, Personagem, Usuario
from src.domain.ports import MesaRepositoryPort, PersonagemRepositoryPort, UsuarioRepositoryPort


class InMemoryUsuarioRepository(UsuarioRepositoryPort):
    """
    Recebe o repositório de mesas porque `buscar_por_mesa` precisa saber quem participa
    da mesa (no SQLite isso é um JOIN entre tabelas).
    """

    def __init__(self, mesas: Optional["InMemoryMesaRepository"] = None):
        self._dados: Dict[str, Usuario] = {}
        self._mesas = mesas

    def salvar(self, usuario: Usuario) -> None:
        self._dados[usuario.id] = usuario.model_copy(deep=True)

    def buscar_por_id(self, usuario_id: str) -> Optional[Usuario]:
        u = self._dados.get(usuario_id)
        return u.model_copy(deep=True) if u else None

    def buscar_por_username(self, username: str) -> Optional[Usuario]:
        return next((u.model_copy(deep=True) for u in self._dados.values() if u.username == username), None)

    def buscar_por_mesa(self, mesa_id: str) -> List[Usuario]:
        mesa = self._mesas.buscar_por_id(mesa_id) if self._mesas else None
        if not mesa:
            return []
        return [self._dados[uid].model_copy(deep=True) for uid in mesa.mestres + mesa.jogadores if uid in self._dados]

    def excluir_usuario(self, username: str) -> None:
        self._dados = {k: u for k, u in self._dados.items() if u.username != username}


class InMemoryPersonagemRepository(PersonagemRepositoryPort):
    """Dicionário id -> Personagem."""

    def __init__(self):
        self._dados: Dict[str, Personagem] = {}

    def salvar(self, personagem: Personagem) -> None:
        self._dados[personagem.id] = personagem.model_copy(deep=True)

    def buscar_por_id(self, personagem_id: str) -> Optional[Personagem]:
        p = self._dados.get(personagem_id)
        return p.model_copy(deep=True) if p else None

    def buscar_por_nome(self, nome: str) -> Optional[Personagem]:
        return next((p.model_copy(deep=True) for p in self._dados.values() if p.nome == nome), None)

    def listar_todos(self) -> List[Personagem]:
        return [p.model_copy(deep=True) for p in self._dados.values()]

    def listar_por_ids(self, personagem_ids: List[str]) -> List[Personagem]:
        return [self._dados[i].model_copy(deep=True) for i in personagem_ids if i in self._dados]

    def listar_por_jogador(self, jogador_id: str) -> List[Personagem]:
        return [p.model_copy(deep=True) for p in self._dados.values() if p.jogador == jogador_id]

    def listar_por_mesa(self, mesa_id: str) -> List[Personagem]:
        raise NotImplementedError("Use InMemoryMesaRepository + listar_por_ids.")

    def deletar(self, personagem_id: str) -> None:
        self._dados.pop(personagem_id, None)


class InMemoryMesaRepository(MesaRepositoryPort):
    """Dicionário id -> Mesa."""

    def __init__(self):
        self._dados: Dict[str, Mesa] = {}

    def salvar(self, mesa: Mesa) -> None:
        self._dados[mesa.id] = mesa.model_copy(deep=True)

    def buscar_por_id(self, mesa_id: str) -> Optional[Mesa]:
        m = self._dados.get(mesa_id)
        return m.model_copy(deep=True) if m else None

    def listar_por_usuario_id(self, usuario_id: str) -> List[Mesa]:
        return [m.model_copy(deep=True) for m in self._dados.values() if m.eh_membro(usuario_id)]

    # As operações de associação alteram a mesa guardada internamente (não uma cópia).
    # Todas são idempotentes, como na porta: repetir a operação não muda nada nem gera erro.

    def adicionar_jogador(self, mesa_id: str, usuario_id: str) -> None:
        mesa = self._dados.get(mesa_id)
        if mesa and not mesa.eh_membro(usuario_id):
            mesa.jogadores.append(usuario_id)

    def adicionar_mestre(self, mesa_id: str, usuario_id: str) -> None:
        mesa = self._dados.get(mesa_id)
        if mesa and not mesa.eh_membro(usuario_id):
            mesa.mestres.append(usuario_id)

    def remover_jogador(self, mesa_id: str, usuario_id: str) -> None:
        mesa = self._dados.get(mesa_id)
        if mesa and usuario_id in mesa.jogadores:
            mesa.jogadores.remove(usuario_id)

    def remover_usuario(self, mesa_id: str, usuario_id: str) -> None:
        mesa = self._dados.get(mesa_id)
        if mesa:
            mesa.mestres = [u for u in mesa.mestres if u != usuario_id]
            mesa.jogadores = [u for u in mesa.jogadores if u != usuario_id]

    def adicionar_personagem(self, mesa_id: str, personagem_id: str) -> None:
        mesa = self._dados.get(mesa_id)
        if mesa and not mesa.contem_personagem(personagem_id):
            mesa.personagens.append(personagem_id)

    def remover_personagem(self, mesa_id: str, personagem_id: str) -> None:
        mesa = self._dados.get(mesa_id)
        if mesa and personagem_id in mesa.personagens:
            mesa.personagens.remove(personagem_id)
