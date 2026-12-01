from typing import List

from src.application.dto import (AlteracoesPersonagem, DadosNovoPersonagem, FichaPersonagem, HabilidadeDescrita,
                                 PericiaCalculada)
from src.domain.exceptions import AcessoNegado, DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import ATRIBUTOS, Personagem
from src.domain.models.atributos import ATRIBUTO_MAX, ATRIBUTO_MIN, NIVEL_MAX, NIVEL_MIN
from src.domain.ports import (ClasseRepositoryPort, HabilidadesRaciaisRepositoryPort, MesaRepositoryPort,
                              PericiaRepositoryPort, PersonagemRepositoryPort, RacaRepositoryPort)


class GerenciarPersonagemUseCase:
    def __init__(
        self,
        personagem_repository: PersonagemRepositoryPort,
        raca_repository: RacaRepositoryPort,
        classe_repository: ClasseRepositoryPort,
        habilidades_raciais_repository: HabilidadesRaciaisRepositoryPort,
        pericia_repository: PericiaRepositoryPort,
        mesa_repository: MesaRepositoryPort,
    ):
        self._personagens = personagem_repository
        self._racas = raca_repository
        self._classes = classe_repository
        self._habilidades_raciais = habilidades_raciais_repository
        self._pericias = pericia_repository
        self._mesas = mesa_repository

    # ------------------------------------------------------------------ criação

    def criar_personagem(self, dados: DadosNovoPersonagem, jogador_id: str) -> FichaPersonagem:
        nome = dados.nome.strip()
        if not nome:
            raise DadosInvalidos("O nome do personagem é obrigatório.")
        raca = self._racas.buscar_por_nome(dados.raca_nome)
        if not raca:
            raise DadosInvalidos(f"Raça '{dados.raca_nome}' não encontrada.")
        classe = self._classes.buscar_por_nome(dados.classe_nome)
        if not classe:
            raise DadosInvalidos(f"Classe '{dados.classe_nome}' não encontrada.")
        if not NIVEL_MIN <= dados.nivel <= NIVEL_MAX:
            raise DadosInvalidos(f"O nível deve estar entre {NIVEL_MIN} e {NIVEL_MAX}.")

        atributos_base = {attr: getattr(dados, attr) for attr in ATRIBUTOS}
        for attr, valor in atributos_base.items():
            if not ATRIBUTO_MIN <= valor <= ATRIBUTO_MAX:
                raise DadosInvalidos(f"O atributo '{attr}' deve estar entre {ATRIBUTO_MIN} e {ATRIBUTO_MAX}.")
        atributos = raca.aplicar_bonus(atributos_base)
        pv_max = classe.pontos_de_vida_max(dados.nivel, atributos["constituicao"])

        personagem = Personagem(
            nome=nome,
            jogador=jogador_id,
            raca_nome=raca.nome,
            classe_nome=classe.nome,
            nivel=dados.nivel,
            **atributos,
            pontos_de_vida_max=pv_max,
            pontos_de_vida_atual=pv_max,
            deslocamento=raca.deslocamento,
            linguas=list(raca.linguas),
            habilidades_raciais=list(raca.habilidades_raciais),
            proficiencias_armas=list(classe.proficiencias_armas),
            proficiencias_armaduras=list(classe.proficiencias_armaduras),
            testes_de_resistencia=list(classe.testes_de_resistencia),
            ferramentas=list(classe.ferramentas),
            pericias_escolhidas=classe.validar_pericias(list(dados.pericias_escolhidas)),
        )
        self._personagens.salvar(personagem)
        return self.montar_ficha(personagem, jogador_id)

    # ------------------------------------------------------------------ consulta

    def listar_personagens_por_jogador(self, jogador_id: str) -> List[Personagem]:
        return self._personagens.listar_por_jogador(jogador_id)

    def obter_ficha(self, personagem_id: str, usuario_id: str) -> FichaPersonagem:
        personagem = self._buscar(personagem_id)
        if not self._pode_visualizar(personagem, usuario_id):
            raise AcessoNegado("Você não tem permissão para ver este personagem.")
        return self.montar_ficha(personagem, usuario_id)

    def montar_ficha(self, personagem: Personagem, usuario_id: str) -> FichaPersonagem:
        pericias = [
            PericiaCalculada(
                nome=p.nome,
                atributo=p.atributo,
                proficiente=personagem.eh_proficiente_em(p),
                valor=personagem.valor_pericia(p),
            )
            for p in sorted(self._pericias.listar(), key=lambda p: p.nome)
        ]
        habilidades = [
            HabilidadeDescrita(nome, self._habilidades_raciais.buscar_descricao(nome) or "", "racial")
            for nome in personagem.habilidades_raciais
        ] + [HabilidadeDescrita(h.nome, h.descricao, "extra") for h in personagem.habilidades_extras]

        return FichaPersonagem(
            personagem=personagem,
            modificadores=personagem.modificadores_atributo,
            bonus_proficiencia=personagem.bonus_proficiencia,
            classe_armadura=personagem.classe_armadura,
            iniciativa=personagem.iniciativa,
            pericias=pericias,
            valores_testes_de_resistencia={a: personagem.valor_teste_de_resistencia(a) for a in ATRIBUTOS},
            habilidades=habilidades,
            pode_editar=self._pode_editar(personagem, usuario_id),
        )

    # ------------------------------------------------------------------ alteração

    def atualizar_personagem(
        self, personagem_id: str, usuario_id: str, alteracoes: AlteracoesPersonagem
    ) -> FichaPersonagem:
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        if alteracoes.nome is not None:
            personagem.renomear(alteracoes.nome)
        if alteracoes.pontos_de_vida_atual is not None:
            personagem.definir_pontos_de_vida(alteracoes.pontos_de_vida_atual)
        if alteracoes.pontos_de_experiencia is not None:
            personagem.definir_experiencia(alteracoes.pontos_de_experiencia)
        if alteracoes.inventario is not None:
            personagem.definir_inventario(alteracoes.inventario)
        if alteracoes.pericias_escolhidas is not None:
            classe = self._classes.buscar_por_nome(personagem.classe_nome)
            if not classe:
                raise DadosInvalidos(f"Classe '{personagem.classe_nome}' não encontrada.")
            personagem.pericias_escolhidas = classe.validar_pericias(alteracoes.pericias_escolhidas)
        return self._salvar(personagem, usuario_id)

    def alterar_pontos_de_vida(self, personagem_id: str, usuario_id: str, delta: int) -> FichaPersonagem:
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.alterar_pontos_de_vida(delta)
        return self._salvar(personagem, usuario_id)

    def adicionar_habilidade_extra(
        self, personagem_id: str, usuario_id: str, nome: str, descricao: str = ""
    ) -> FichaPersonagem:
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.adicionar_habilidade_extra(nome, descricao)
        return self._salvar(personagem, usuario_id)

    def remover_habilidade_extra(self, personagem_id: str, usuario_id: str, nome: str) -> FichaPersonagem:
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.remover_habilidade_extra(nome)
        return self._salvar(personagem, usuario_id)

    def excluir_personagem(self, personagem_id: str, usuario_id: str) -> None:
        personagem = self._buscar(personagem_id)
        if personagem.jogador != usuario_id:
            raise AcessoNegado("Apenas o dono pode excluir o personagem.")
        self._personagens.deletar(personagem_id)

    # ------------------------------------------------------------------ regras de acesso

    def _mesas_do_usuario_com(self, personagem: Personagem, usuario_id: str):
        return [m for m in self._mesas.listar_por_usuario_id(usuario_id) if m.contem_personagem(personagem.id)]

    def _pode_visualizar(self, personagem: Personagem, usuario_id: str) -> bool:
        """O dono ou qualquer membro de uma mesa em que o personagem está."""
        return personagem.jogador == usuario_id or bool(self._mesas_do_usuario_com(personagem, usuario_id))

    def _pode_editar(self, personagem: Personagem, usuario_id: str) -> bool:
        """O dono ou um mestre de uma mesa em que o personagem está."""
        if personagem.jogador == usuario_id:
            return True
        return any(m.eh_mestre(usuario_id) for m in self._mesas_do_usuario_com(personagem, usuario_id))

    # ------------------------------------------------------------------ auxiliares

    def _buscar(self, personagem_id: str) -> Personagem:
        personagem = self._personagens.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")
        return personagem

    def _buscar_para_editar(self, personagem_id: str, usuario_id: str) -> Personagem:
        personagem = self._buscar(personagem_id)
        if not self._pode_editar(personagem, usuario_id):
            raise AcessoNegado("Você não tem permissão para alterar este personagem.")
        return personagem

    def _salvar(self, personagem: Personagem, usuario_id: str) -> FichaPersonagem:
        self._personagens.salvar(personagem)
        return self.montar_ficha(personagem, usuario_id)
