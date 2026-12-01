from typing import List, Optional

from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import Mesa, PapelUsuario, Personagem
from src.domain.ports import MesaRepositoryPort, PersonagemRepositoryPort, UsuarioRepositoryPort


class GerenciarMesaUseCase:
    def __init__(
        self,
        mesa_repository: MesaRepositoryPort,
        usuario_repository: UsuarioRepositoryPort,
        personagem_repository: PersonagemRepositoryPort
    ):
        self.mesa_repository = mesa_repository
        self.usuario_repository = usuario_repository
        self.personagem_repository = personagem_repository

    # ------------------------------------------------------------------ helpers

    def _buscar_mesa(self, mesa_id: str) -> Mesa:
        mesa = self.mesa_repository.buscar_por_id(mesa_id)
        if not mesa:
            raise RecursoNaoEncontrado("Mesa não encontrada.")
        return mesa

    @staticmethod
    def _exigir_mestre(mesa: Mesa, usuario_id: str, mensagem: str) -> None:
        if usuario_id not in mesa.mestres:
            raise PermissionError(mensagem)

    @staticmethod
    def _exigir_membro(mesa: Mesa, usuario_id: str) -> None:
        if usuario_id not in mesa.mestres and usuario_id not in mesa.jogadores:
            raise PermissionError("Você não faz parte desta mesa.")

    # ------------------------------------------------------------------ casos de uso

    def criar_mesa(self, nome: str, descricao: str, mestre_id: str) -> Mesa:
        """Cria uma nova mesa e define o criador como o primeiro mestre."""
        mestre = self.usuario_repository.buscar_por_id(mestre_id)
        if not mestre or mestre.papel != PapelUsuario.MESTRE:
            raise PermissionError("Apenas usuários com o papel de 'mestre' podem criar mesas.")
        nome = nome.strip()
        if not nome:
            raise DadosInvalidos("O nome da mesa é obrigatório.")

        nova_mesa = Mesa(nome=nome, descricao=descricao.strip(), mestres=[mestre_id])
        self.mesa_repository.salvar(nova_mesa)
        return nova_mesa

    def adicionar_usuario(
        self, mesa_id: str, username_adicionar: str, mestre_id: str, papel: Optional[PapelUsuario] = None
    ) -> None:
        """
        Adiciona um usuário a uma mesa. Só mestres da mesa podem fazer isso.
        Se `papel` não for informado, usa o papel global do usuário.
        """
        mesa = self._buscar_mesa(mesa_id)
        self._exigir_mestre(mesa, mestre_id, "Apenas mestres da mesa podem adicionar novos usuários.")

        usuario_a_adicionar = self.usuario_repository.buscar_por_username(username_adicionar.strip())
        if not usuario_a_adicionar:
            raise DadosInvalidos(f'Usuário "{username_adicionar}" não encontrado.')
        if usuario_a_adicionar.id in mesa.mestres or usuario_a_adicionar.id in mesa.jogadores:
            raise DadosInvalidos(f'Usuário "{username_adicionar}" já faz parte da mesa.')

        papel = papel or usuario_a_adicionar.papel
        if papel == PapelUsuario.MESTRE:
            self.mesa_repository.adicionar_mestre(mesa_id, usuario_a_adicionar.id)
        else:
            self.mesa_repository.adicionar_jogador(mesa_id, usuario_a_adicionar.id)

    def remover_usuario(self, mesa_id: str, usuario_remover_id: str, mestre_id: str) -> None:
        """Remove um usuário (e os personagens dele) da mesa. Só mestres da mesa podem fazer isso."""
        mesa = self._buscar_mesa(mesa_id)
        self._exigir_mestre(mesa, mestre_id, "Apenas mestres da mesa podem remover usuários.")
        if usuario_remover_id == mestre_id:
            raise DadosInvalidos("Você não pode remover a si mesmo da mesa.")
        if usuario_remover_id not in mesa.mestres and usuario_remover_id not in mesa.jogadores:
            raise DadosInvalidos("Usuário não faz parte desta mesa.")

        mesa.mestres = [u for u in mesa.mestres if u != usuario_remover_id]
        mesa.jogadores = [u for u in mesa.jogadores if u != usuario_remover_id]
        personagens_do_usuario = {
            p.id for p in self.personagem_repository.listar_por_ids(mesa.personagens) if p.jogador == usuario_remover_id
        }
        mesa.personagens = [p for p in mesa.personagens if p not in personagens_do_usuario]
        self.mesa_repository.salvar(mesa)

    def adicionar_personagem_a_mesa(self, mesa_id: str, personagem_id: str, usuario_id: str) -> None:
        """Adiciona um personagem a uma mesa, validando se o usuário é o dono e membro da mesa."""
        mesa = self._buscar_mesa(mesa_id)
        personagem = self.personagem_repository.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")

        self._exigir_membro(mesa, usuario_id)
        if personagem.jogador != usuario_id:
            raise PermissionError("Você não é o dono deste personagem.")

        self.mesa_repository.adicionar_personagem(mesa_id, personagem.id)

    def remover_personagem_da_mesa(self, mesa_id: str, personagem_id: str, usuario_id: str) -> None:
        """Remove um personagem da mesa. Permitido ao dono do personagem ou a um mestre da mesa."""
        mesa = self._buscar_mesa(mesa_id)
        personagem = self.personagem_repository.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")
        if usuario_id not in mesa.mestres and personagem.jogador != usuario_id:
            raise PermissionError("Apenas o dono do personagem ou um mestre da mesa pode removê-lo.")

        self.mesa_repository.remover_personagem(mesa_id, personagem_id)

    def listar_mesas_do_usuario(self, usuario_id: str) -> List[Mesa]:
        """Retorna todas as mesas associadas a um usuário."""
        return self.mesa_repository.listar_por_usuario_id(usuario_id)

    def listar_personagens_da_mesa(self, mesa_id: str, usuario_id: str) -> List[Personagem]:
        """Mestres da mesa veem todos os personagens; jogadores veem apenas os seus."""
        mesa = self._buscar_mesa(mesa_id)
        self._exigir_membro(mesa, usuario_id)

        todos_personagens_da_mesa = self.personagem_repository.listar_por_ids(mesa.personagens)
        if usuario_id in mesa.mestres:
            return todos_personagens_da_mesa
        return [p for p in todos_personagens_da_mesa if p.jogador == usuario_id]

    def obter_detalhes_mesa(self, mesa_id: str, usuario_id: str) -> dict:
        """Tudo o que a página da mesa precisa, já validando que o usuário é membro."""
        mesa = self._buscar_mesa(mesa_id)
        self._exigir_membro(mesa, usuario_id)

        usuarios = {u.id: u for u in self.usuario_repository.buscar_por_mesa(mesa_id)}
        personagens = self.personagem_repository.listar_por_ids(mesa.personagens)
        personagens_disponiveis = [
            p for p in self.personagem_repository.listar_por_jogador(usuario_id) if p.id not in mesa.personagens
        ]
        return {
            "mesa": mesa,
            "mestres": [usuarios[uid] for uid in mesa.mestres if uid in usuarios],
            "jogadores": [usuarios[uid] for uid in mesa.jogadores if uid in usuarios],
            "personagens": personagens,
            "personagens_disponiveis": personagens_disponiveis,
            "eh_mestre": usuario_id in mesa.mestres,
        }

    def buscar_mesa_por_id(self, mesa_id: str) -> Optional[Mesa]:
        """Busca uma mesa específica pelo seu ID."""
        return self.mesa_repository.buscar_por_id(mesa_id)
