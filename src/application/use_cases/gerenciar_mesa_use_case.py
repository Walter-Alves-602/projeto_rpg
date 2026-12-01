"""
Caso de uso das mesas de jogo: criação, participantes e personagens.

Regras de permissão:
- criar mesa: usuário com papel global de mestre;
- ver a mesa: membros (mestres e jogadores);
- adicionar/remover usuários: mestres DAQUELA mesa;
- adicionar personagem: o dono, sendo membro; remover: o dono ou um mestre da mesa.
"""
from typing import List, Optional

from src.application.dto import DetalhesMesa, ResumoMesa
from src.domain.exceptions import AcessoNegado, DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import Mesa, PapelUsuario, Personagem
from src.domain.ports import MesaRepositoryPort, PersonagemRepositoryPort, UsuarioRepositoryPort


class GerenciarMesaUseCase:
    """Operações que mudam a mesa devolvem `DetalhesMesa` atualizado; remoções não devolvem nada."""

    def __init__(
        self,
        mesa_repository: MesaRepositoryPort,
        usuario_repository: UsuarioRepositoryPort,
        personagem_repository: PersonagemRepositoryPort,
    ):
        self._mesas = mesa_repository
        self._usuarios = usuario_repository
        self._personagens = personagem_repository

    # ------------------------------------------------------------------ auxiliares

    def _buscar_mesa(self, mesa_id: str) -> Mesa:
        mesa = self._mesas.buscar_por_id(mesa_id)
        if not mesa:
            raise RecursoNaoEncontrado("Mesa não encontrada.")
        return mesa

    def _buscar_personagem(self, personagem_id: str) -> Personagem:
        personagem = self._personagens.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")
        return personagem

    @staticmethod
    def _exigir_mestre(mesa: Mesa, usuario_id: str, mensagem: str) -> None:
        if not mesa.eh_mestre(usuario_id):
            raise AcessoNegado(mensagem)

    @staticmethod
    def _exigir_membro(mesa: Mesa, usuario_id: str) -> None:
        if not mesa.eh_membro(usuario_id):
            raise AcessoNegado("Você não faz parte desta mesa.")

    # ------------------------------------------------------------------ casos de uso

    def criar_mesa(self, nome: str, descricao: str, mestre_id: str) -> DetalhesMesa:
        """Cria uma mesa; o criador vira o primeiro mestre. Exige papel global de mestre."""
        mestre = self._usuarios.buscar_por_id(mestre_id)
        if not mestre or mestre.papel != PapelUsuario.MESTRE:
            raise AcessoNegado("Apenas usuários com o papel de 'mestre' podem criar mesas.")
        nome = nome.strip()
        if not nome:
            raise DadosInvalidos("O nome da mesa é obrigatório.")

        mesa = Mesa(nome=nome, descricao=descricao.strip(), mestres=[mestre_id])
        self._mesas.salvar(mesa)
        return self.obter_detalhes_mesa(mesa.id, mestre_id)

    def listar_mesas_do_usuario(self, usuario_id: str) -> List[ResumoMesa]:
        """Mesas em que o usuário participa (como mestre ou jogador), com os nomes dos mestres."""
        resumos = []
        for mesa in self._mesas.listar_por_usuario_id(usuario_id):
            usuarios = {u.id: u for u in self._usuarios.buscar_por_mesa(mesa.id)}
            resumos.append(ResumoMesa(
                mesa=mesa,
                mestres=[usuarios[uid] for uid in mesa.mestres if uid in usuarios],
                quantidade_jogadores=len(mesa.jogadores),
                quantidade_personagens=len(mesa.personagens),
                eh_mestre=mesa.eh_mestre(usuario_id),
            ))
        return resumos

    def obter_detalhes_mesa(self, mesa_id: str, usuario_id: str) -> DetalhesMesa:
        """Carrega usuários e personagens da mesa. Só membros podem consultar."""
        mesa = self._buscar_mesa(mesa_id)
        self._exigir_membro(mesa, usuario_id)

        usuarios = {u.id: u for u in self._usuarios.buscar_por_mesa(mesa_id)}
        return DetalhesMesa(
            mesa=mesa,
            mestres=[usuarios[uid] for uid in mesa.mestres if uid in usuarios],
            jogadores=[usuarios[uid] for uid in mesa.jogadores if uid in usuarios],
            personagens=self._personagens.listar_por_ids(mesa.personagens),
            eh_mestre=mesa.eh_mestre(usuario_id),
        )

    def adicionar_usuario(
        self, mesa_id: str, username: str, mestre_id: str, papel: Optional[PapelUsuario] = None
    ) -> DetalhesMesa:
        """Só mestres da mesa adicionam usuários. Sem `papel`, usa o papel global do usuário."""
        mesa = self._buscar_mesa(mesa_id)
        self._exigir_mestre(mesa, mestre_id, "Apenas mestres da mesa podem adicionar novos usuários.")

        usuario = self._usuarios.buscar_por_username(username.strip())
        if not usuario:
            raise DadosInvalidos(f'Usuário "{username}" não encontrado.')
        if mesa.eh_membro(usuario.id):
            raise DadosInvalidos(f'Usuário "{username}" já faz parte da mesa.')

        if (papel or usuario.papel) == PapelUsuario.MESTRE:
            self._mesas.adicionar_mestre(mesa_id, usuario.id)
        else:
            self._mesas.adicionar_jogador(mesa_id, usuario.id)
        return self.obter_detalhes_mesa(mesa_id, mestre_id)

    def remover_usuario(self, mesa_id: str, usuario_remover_id: str, mestre_id: str) -> None:
        """Remove um usuário e os personagens dele da mesa. Só mestres da mesa podem fazer isso."""
        mesa = self._buscar_mesa(mesa_id)
        self._exigir_mestre(mesa, mestre_id, "Apenas mestres da mesa podem remover usuários.")
        if usuario_remover_id == mestre_id:
            raise DadosInvalidos("Você não pode remover a si mesmo da mesa.")
        if not mesa.eh_membro(usuario_remover_id):
            raise DadosInvalidos("Usuário não faz parte desta mesa.")

        mesa.mestres = [u for u in mesa.mestres if u != usuario_remover_id]
        mesa.jogadores = [u for u in mesa.jogadores if u != usuario_remover_id]
        do_usuario = {p.id for p in self._personagens.listar_por_ids(mesa.personagens) if p.jogador == usuario_remover_id}
        mesa.personagens = [p for p in mesa.personagens if p not in do_usuario]
        self._mesas.salvar(mesa)

    def adicionar_personagem(self, mesa_id: str, personagem_id: str, usuario_id: str) -> DetalhesMesa:
        """O dono do personagem, sendo membro da mesa, o adiciona."""
        mesa = self._buscar_mesa(mesa_id)
        personagem = self._buscar_personagem(personagem_id)
        self._exigir_membro(mesa, usuario_id)
        if personagem.jogador != usuario_id:
            raise AcessoNegado("Você não é o dono deste personagem.")

        self._mesas.adicionar_personagem(mesa_id, personagem.id)
        return self.obter_detalhes_mesa(mesa_id, usuario_id)

    def remover_personagem(self, mesa_id: str, personagem_id: str, usuario_id: str) -> None:
        """Permitido ao dono do personagem ou a um mestre da mesa."""
        mesa = self._buscar_mesa(mesa_id)
        personagem = self._buscar_personagem(personagem_id)
        if not mesa.eh_mestre(usuario_id) and personagem.jogador != usuario_id:
            raise AcessoNegado("Apenas o dono do personagem ou um mestre da mesa pode removê-lo.")

        self._mesas.remover_personagem(mesa_id, personagem_id)
