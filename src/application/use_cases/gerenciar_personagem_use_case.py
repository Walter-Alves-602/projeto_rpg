"""
Caso de uso da ficha de personagem: criação, consulta e tudo que muda durante a sessão.

Padrão seguido por todas as operações de alteração:
    1. buscar o personagem e checar permissão (`_buscar_para_editar`);
    2. delegar a regra para a entidade (`personagem.alterar_pontos_de_vida(...)`);
    3. salvar e devolver a ficha completa já recalculada (`_salvar`).
"""
from typing import Any, Dict, List, Literal, Optional

from src.application.dto import (AlteracoesPersonagem, CaracteristicaDeClasse, Conjuracao, DadosNovoPersonagem,
                                 EspacoDeMagia, FichaPersonagem, HabilidadeDescrita, PericiaCalculada,
                                 PreviaSubirNivel, ResultadoSubirNivel)
from src.domain.exceptions import AcessoNegado, DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import ATRIBUTOS, Classe, ItemInventario, Magia, Personagem, TipoConjurador
from src.domain.models.atributos import ATRIBUTO_MAX, ATRIBUTO_MIN, NIVEL_MAX, NIVEL_MIN
from src.domain.models.progressao import xp_para_o_proximo_nivel
from src.domain.ports import (ClasseRepositoryPort, HabilidadesRaciaisRepositoryPort, MagiaRepositoryPort,
                              MesaRepositoryPort, PericiaRepositoryPort, PersonagemRepositoryPort,
                              RacaRepositoryPort)
from src.domain.services import DiceRoller

MetodoPV = Literal["media", "rolagem"]
TipoDescanso = Literal["curto", "longo"]


class GerenciarPersonagemUseCase:
    """
    Recebe todas as portas de que precisa no construtor (injeção de dependência): em produção
    são os adaptadores SQLite/arquivos; nos testes de unidade, os adaptadores em memória.
    """

    def __init__(
        self,
        personagem_repository: PersonagemRepositoryPort,
        raca_repository: RacaRepositoryPort,
        classe_repository: ClasseRepositoryPort,
        habilidades_raciais_repository: HabilidadesRaciaisRepositoryPort,
        pericia_repository: PericiaRepositoryPort,
        magia_repository: MagiaRepositoryPort,
        mesa_repository: MesaRepositoryPort,
    ):
        self._personagens = personagem_repository
        self._racas = raca_repository
        self._classes = classe_repository
        self._habilidades_raciais = habilidades_raciais_repository
        self._pericias = pericia_repository
        self._magias = magia_repository
        self._mesas = mesa_repository  # usado apenas para as regras de permissão

    # ------------------------------------------------------------------ criação

    def criar_personagem(self, dados: DadosNovoPersonagem, jogador_id: str) -> FichaPersonagem:
        """
        Cria o personagem a partir dos atributos BASE: aplica os bônus da raça, calcula o PV
        pelo nível e copia as proficiências da classe.
        """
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
        """Personagens do usuário (resumo para a tela inicial do app)."""
        return self._personagens.listar_por_jogador(jogador_id)

    def obter_ficha(self, personagem_id: str, usuario_id: str) -> FichaPersonagem:
        """Ficha completa. Permitido ao dono e aos membros de uma mesa em que o personagem está."""
        personagem = self._buscar(personagem_id)
        if not self._pode_visualizar(personagem, usuario_id):
            raise AcessoNegado("Você não tem permissão para ver este personagem.")
        return self.montar_ficha(personagem, usuario_id)

    def montar_ficha(self, personagem: Personagem, usuario_id: str) -> FichaPersonagem:
        """Calcula todos os valores derivados da ficha. `usuario_id` define o campo `pode_editar`."""
        classe = self._classes.buscar_por_nome(personagem.classe_nome)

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

        caracteristicas = [
            CaracteristicaDeClasse(nivel, nome)
            for nivel in range(1, personagem.nivel + 1)
            for nome in (classe.caracteristicas_no_nivel(nivel) if classe else [])
        ]

        return FichaPersonagem(
            personagem=personagem,
            modificadores=personagem.modificadores_atributo,
            bonus_proficiencia=personagem.bonus_proficiencia,
            classe_armadura=personagem.classe_armadura(
                classe.defesa_sem_armadura if classe else None,
                classe.defesa_sem_armadura_com_escudo if classe else True,
            ),
            iniciativa=personagem.iniciativa,
            peso_total_kg=personagem.peso_total_kg,
            pericias=pericias,
            valores_testes_de_resistencia={a: personagem.valor_teste_de_resistencia(a) for a in ATRIBUTOS},
            habilidades=habilidades,
            caracteristicas_de_classe=caracteristicas,
            xp_proximo_nivel=xp_para_o_proximo_nivel(personagem.nivel),
            conjuracao=self._montar_conjuracao(personagem, classe),
            pode_editar=self._pode_editar(personagem, usuario_id),
        )

    def _montar_conjuracao(self, personagem: Personagem, classe: Optional[Classe]) -> Optional[Conjuracao]:
        if not classe or not classe.eh_conjurador:
            return None
        maximos = classe.espacos_de_magia(personagem.nivel)
        disponiveis = personagem.espacos_disponiveis(maximos)
        magias = [m for m in (self._magias.buscar_por_nome(n) for n in personagem.magias_conhecidas) if m]
        return Conjuracao(
            atributo=classe.atributo_conjuracao,
            cd_magia=personagem.cd_de_magia(classe.atributo_conjuracao),
            bonus_ataque_magico=personagem.bonus_ataque_magico(classe.atributo_conjuracao),
            espacos=[
                EspacoDeMagia(circulo=c, total=total, usados=total - disponiveis[c], disponiveis=disponiveis[c])
                for c, total in sorted(maximos.items())
            ],
            magias_conhecidas=sorted(magias, key=lambda m: (m.nivel, m.nome)),
        )

    # ------------------------------------------------------------------ alterações da ficha

    def atualizar_personagem(
        self, personagem_id: str, usuario_id: str, alteracoes: AlteracoesPersonagem
    ) -> FichaPersonagem:
        """Aplica apenas os campos preenchidos (diferentes de None) em `alteracoes`."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        if alteracoes.nome is not None:
            personagem.renomear(alteracoes.nome)
        if alteracoes.pontos_de_vida_atual is not None:
            personagem.definir_pontos_de_vida(alteracoes.pontos_de_vida_atual)
        if alteracoes.pontos_de_vida_temporarios is not None:
            personagem.definir_pontos_de_vida_temporarios(alteracoes.pontos_de_vida_temporarios)
        if alteracoes.pontos_de_experiencia is not None:
            personagem.definir_experiencia(alteracoes.pontos_de_experiencia)
        if alteracoes.moedas is not None:
            personagem.definir_moedas(alteracoes.moedas)
        if alteracoes.ajuste_ca is not None:
            personagem.definir_ajuste_ca(alteracoes.ajuste_ca)
        if alteracoes.anotacoes is not None:
            personagem.definir_anotacoes(alteracoes.anotacoes)
        if alteracoes.pericias_escolhidas is not None:
            classe = self._buscar_classe(personagem)
            personagem.pericias_escolhidas = classe.validar_pericias(alteracoes.pericias_escolhidas)
        return self._salvar(personagem, usuario_id)

    def alterar_pontos_de_vida(self, personagem_id: str, usuario_id: str, delta: int) -> FichaPersonagem:
        """Dano (delta < 0, consome PV temporário primeiro) ou cura (delta > 0)."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.alterar_pontos_de_vida(delta)
        return self._salvar(personagem, usuario_id)

    def receber_pontos_de_vida_temporarios(self, personagem_id: str, usuario_id: str, valor: int) -> FichaPersonagem:
        """Concede PV temporário; se já houver, fica o maior valor (não acumula)."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.receber_pontos_de_vida_temporarios(valor)
        return self._salvar(personagem, usuario_id)

    def previa_subir_nivel(self, personagem_id: str, usuario_id: str) -> PreviaSubirNivel:
        """
        Calcula o resultado de subir de nível sem salvar nada, para o app mostrar antes de confirmar.
        Exige permissão de edição, pois é o primeiro passo de uma alteração.
        """
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        classe = self._buscar_classe(personagem)
        if personagem.nivel >= NIVEL_MAX:
            raise DadosInvalidos(f"O personagem já está no nível máximo ({NIVEL_MAX}).")

        proximo = personagem.nivel + 1
        media = classe.ganho_de_pv_por_nivel(personagem.constituicao)
        lados = DiceRoller.parse_notation(classe.dado_de_vida)[1]
        espacos_atuais = classe.espacos_de_magia(personagem.nivel)
        espacos_proximos = classe.espacos_de_magia(proximo)
        return PreviaSubirNivel(
            nivel_atual=personagem.nivel,
            proximo_nivel=proximo,
            dado_de_vida=classe.dado_de_vida,
            ganho_pv_media=media,
            ganho_pv_rolagem_min=classe.ganho_de_pv_por_nivel(personagem.constituicao, rolagem=1),
            ganho_pv_rolagem_max=classe.ganho_de_pv_por_nivel(personagem.constituicao, rolagem=lados),
            pv_max_atual=personagem.pontos_de_vida_max,
            pv_max_com_media=personagem.pontos_de_vida_max + media,
            novas_caracteristicas=classe.caracteristicas_no_nivel(proximo),
            novos_espacos_de_magia={
                c: qtd - espacos_atuais.get(c, 0)
                for c, qtd in espacos_proximos.items()
                if qtd > espacos_atuais.get(c, 0)
            },
            xp_atual=personagem.pontos_de_experiencia,
            xp_proximo_nivel=xp_para_o_proximo_nivel(personagem.nivel),
        )

    def subir_nivel(self, personagem_id: str, usuario_id: str, metodo: MetodoPV = "media") -> ResultadoSubirNivel:
        """
        Sobe um nível. O ganho de PV usa o valor fixo do livro ("media") ou rola o dado
        de vida da classe ("rolagem"); em ambos soma o mod. de Constituição.
        """
        if metodo not in ("media", "rolagem"):
            raise DadosInvalidos("Método de PV inválido: use 'media' ou 'rolagem'.")
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        classe = self._buscar_classe(personagem)

        rolagem = DiceRoller.roll(classe.dado_de_vida) if metodo == "rolagem" else None
        ganho = classe.ganho_de_pv_por_nivel(personagem.constituicao, rolagem)
        personagem.subir_nivel(ganho)

        return ResultadoSubirNivel(
            ficha=self._salvar(personagem, usuario_id),
            pv_ganho=ganho,
            rolagem=rolagem,
            novas_caracteristicas=classe.caracteristicas_no_nivel(personagem.nivel),
        )

    def descansar(self, personagem_id: str, usuario_id: str, tipo: TipoDescanso) -> FichaPersonagem:
        """Descanso curto (recupera espaços de pacto do Bruxo) ou longo (PV e todos os espaços)."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        if tipo == "longo":
            personagem.descanso_longo()
        elif tipo == "curto":
            classe = self._buscar_classe(personagem)
            personagem.descanso_curto(recupera_espacos_de_magia=classe.tipo_conjurador == TipoConjurador.PACTO)
        else:
            raise DadosInvalidos("Tipo de descanso inválido: use 'curto' ou 'longo'.")
        return self._salvar(personagem, usuario_id)

    # ------------------------------------------------------------------ inventário e moedas

    def adicionar_item(self, personagem_id: str, usuario_id: str, dados: Dict[str, Any]) -> FichaPersonagem:
        """`dados` tem os campos de ItemInventario (sem `id`, que é gerado aqui)."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        try:
            item = ItemInventario(**{k: v for k, v in dados.items() if k != "id"})
        except ValueError as e:  # validação do Pydantic (ex.: armadura sem ca_base)
            raise DadosInvalidos(f"Item inválido: {e}") from e
        personagem.adicionar_item(item)
        return self._salvar(personagem, usuario_id)

    def atualizar_item(
        self, personagem_id: str, usuario_id: str, item_id: str, alteracoes: Dict[str, Any]
    ) -> FichaPersonagem:
        """Atualização parcial de um item (ex.: {"equipado": true} ou {"quantidade": 1})."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.atualizar_item(item_id, **alteracoes)
        return self._salvar(personagem, usuario_id)

    def remover_item(self, personagem_id: str, usuario_id: str, item_id: str) -> FichaPersonagem:
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.remover_item(item_id)
        return self._salvar(personagem, usuario_id)

    def alterar_moedas(self, personagem_id: str, usuario_id: str, deltas: Dict[str, int]) -> FichaPersonagem:
        """Ganho/gasto por tipo de moeda (ex.: {"po": -15, "pp": 3}). Falha se faltar dinheiro."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.alterar_moedas(**deltas)
        return self._salvar(personagem, usuario_id)

    # ------------------------------------------------------------------ habilidades extras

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

    # ------------------------------------------------------------------ magias

    def aprender_magia(self, personagem_id: str, usuario_id: str, nome_magia: str) -> FichaPersonagem:
        """A Classe valida se a magia é da sua lista e de um círculo que o personagem já conjura."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        magia = self._buscar_magia(nome_magia)
        self._buscar_classe(personagem).validar_magia(magia, personagem.nivel)
        personagem.aprender_magia(magia.nome)
        return self._salvar(personagem, usuario_id)

    def esquecer_magia(self, personagem_id: str, usuario_id: str, nome_magia: str) -> FichaPersonagem:
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        personagem.esquecer_magia(nome_magia)
        return self._salvar(personagem, usuario_id)

    def conjurar_magia(
        self, personagem_id: str, usuario_id: str, nome_magia: str, circulo: Optional[int] = None
    ) -> FichaPersonagem:
        """
        Conjura uma magia conhecida gastando um espaço.

        :param circulo: círculo do espaço usado. Padrão: o círculo da própria magia. Pode ser maior
                        (conjurar "em nível superior"), nunca menor. Truques não gastam espaço.
        """
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        if not personagem.conhece_magia(nome_magia):
            raise DadosInvalidos(f"'{nome_magia}' não está entre as magias conhecidas.")
        magia = self._buscar_magia(nome_magia)
        if magia.eh_truque:
            return self.montar_ficha(personagem, usuario_id)  # nada a gastar

        circulo = circulo or magia.nivel
        if circulo < magia.nivel:
            raise DadosInvalidos(f"'{magia.nome}' exige um espaço de pelo menos {magia.nivel}º círculo.")
        classe = self._buscar_classe(personagem)
        personagem.gastar_espaco_de_magia(circulo, classe.espacos_de_magia(personagem.nivel))
        return self._salvar(personagem, usuario_id)

    # ------------------------------------------------------------------ exclusão

    def excluir_personagem(self, personagem_id: str, usuario_id: str) -> None:
        """Só o dono exclui (mestres podem editar, mas não apagar o personagem de outro)."""
        personagem = self._buscar(personagem_id)
        if personagem.jogador != usuario_id:
            raise AcessoNegado("Apenas o dono pode excluir o personagem.")
        self._personagens.deletar(personagem_id)

    # ------------------------------------------------------------------ regras de acesso

    def _mesas_do_usuario_com(self, personagem: Personagem, usuario_id: str):
        """Mesas das quais o usuário participa e que contêm o personagem."""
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

    def _buscar_classe(self, personagem: Personagem) -> Classe:
        classe = self._classes.buscar_por_nome(personagem.classe_nome)
        if not classe:
            raise DadosInvalidos(f"Classe '{personagem.classe_nome}' não encontrada.")
        return classe

    def _buscar_magia(self, nome: str) -> Magia:
        magia = self._magias.buscar_por_nome(nome)
        if not magia:
            raise RecursoNaoEncontrado(f"Magia '{nome}' não encontrada.")
        return magia

    def _salvar(self, personagem: Personagem, usuario_id: str) -> FichaPersonagem:
        """Persiste e devolve a ficha recalculada (o app sempre recebe o estado atualizado)."""
        self._personagens.salvar(personagem)
        return self.montar_ficha(personagem, usuario_id)
