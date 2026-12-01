from typing import List, Optional

from src.domain.exceptions import RecursoNaoEncontrado
from src.domain.models import Personagem
from src.domain.models.personagem import calcular_modificador
from src.domain.ports import (ClasseRepositoryPort, HabilidadesRaciaisRepositoryPort, MesaRepositoryPort,
                              PersonagemRepositoryPort, RacaRepositoryPort)
from src.domain.services import DiceRoller

ATRIBUTOS = ("forca", "destreza", "constituicao", "inteligencia", "sabedoria", "carisma")
NIVEL_MIN, NIVEL_MAX = 1, 20
ATRIBUTO_MIN, ATRIBUTO_MAX = 1, 30


class GerenciarPersonagemUseCase:
    def __init__(
        self,
        personagem_repository: PersonagemRepositoryPort,
        raca_repository: RacaRepositoryPort,
        classe_repository: ClasseRepositoryPort,
        habilidades_raciais_repository: HabilidadesRaciaisRepositoryPort,
        mesa_repository: Optional[MesaRepositoryPort] = None,
    ):
        self.personagem_repository = personagem_repository
        self.raca_repository = raca_repository
        self.classe_repository = classe_repository
        self.habilidades_raciais_repository = habilidades_raciais_repository
        self.mesa_repository = mesa_repository

    # ------------------------------------------------------------------ criação

    @staticmethod
    def calcular_pontos_de_vida_max(dado_de_vida: str, nivel: int, constituicao: int) -> int:
        """
        PV de D&D 5e com valor fixo por nível: máximo do dado no 1º nível e
        média arredondada para cima (metade + 1) nos demais, somando o mod. de Constituição em cada nível.
        Cada nível concede no mínimo 1 PV.
        """
        mod_con = calcular_modificador(constituicao)
        pv = max(1, DiceRoller.get_max_value(dado_de_vida) + mod_con)
        pv += sum(max(1, DiceRoller.get_average_value(dado_de_vida) + mod_con) for _ in range(nivel - 1))
        return pv

    def criar_personagem(self, dados_personagem: dict) -> Personagem:
        """
        Cria um novo personagem.

        `dados_personagem` deve trazer nome, jogador, raca_nome, classe_nome, nivel e os
        atributos BASE (sem bônus racial). Os bônus raciais são aplicados aqui.
        """
        nome = str(dados_personagem.get("nome", "")).strip()
        if not nome:
            raise ValueError("O nome do personagem é obrigatório.")

        raca = self.raca_repository.get_raca(dados_personagem["raca_nome"])
        if not raca:
            raise ValueError(f"Raça '{dados_personagem['raca_nome']}' não encontrada.")
        classe = self.classe_repository.get_classe(dados_personagem["classe_nome"])
        if not classe:
            raise ValueError(f"Classe '{dados_personagem['classe_nome']}' não encontrada.")

        nivel = int(dados_personagem.get("nivel", 1))
        if not NIVEL_MIN <= nivel <= NIVEL_MAX:
            raise ValueError(f"O nível deve estar entre {NIVEL_MIN} e {NIVEL_MAX}.")

        bonus_raciais = raca.get("atributos", {})
        atributos = {}
        for attr in ATRIBUTOS:
            base = int(dados_personagem.get(attr, 10))
            if not ATRIBUTO_MIN <= base <= ATRIBUTO_MAX:
                raise ValueError(f"O atributo '{attr}' deve estar entre {ATRIBUTO_MIN} e {ATRIBUTO_MAX}.")
            atributos[attr] = min(ATRIBUTO_MAX, base + bonus_raciais.get(attr, 0))

        pontos_de_vida_max = self.calcular_pontos_de_vida_max(
            classe.get("dado_de_vida", "1d8"), nivel, atributos["constituicao"]
        )

        novo_personagem = Personagem(
            nome=nome,
            jogador=dados_personagem["jogador"],
            raca_nome=dados_personagem["raca_nome"],
            classe_nome=dados_personagem["classe_nome"],
            nivel=nivel,
            **atributos,
            pontos_de_vida_max=pontos_de_vida_max,
            pontos_de_vida_atual=pontos_de_vida_max,
            deslocamento=float(raca.get("deslocamento", 9.0)),
            linguas=list(raca.get("linguas", [])),
            proficiencias_armas=list(classe.get("armas", [])),
            proficiencias_armaduras=list(classe.get("armaduras", [])),
            testes_de_resistencia=list(classe.get("testes_de_resistencia", [])),
            habilidades_raciais=list(raca.get("habilidades_raciais", [])),
        )

        self.personagem_repository.salvar(novo_personagem)
        return novo_personagem

    # ------------------------------------------------------------------ consulta

    def listar_personagens_por_jogador(self, jogador_id: str) -> List[Personagem]:
        """Lista todos os personagens pertencentes a um jogador específico."""
        return self.personagem_repository.listar_por_jogador(jogador_id)

    def buscar_personagem_por_id(self, personagem_id: str) -> Optional[Personagem]:
        return self.personagem_repository.buscar_por_id(personagem_id)

    def listar_personagens_por_mesa(self, mesa_id: str) -> List[Personagem]:
        return self.personagem_repository.listar_por_mesa(mesa_id)

    def obter_habilidades_com_descricao(self, personagem: Personagem) -> List[dict]:
        """Habilidades raciais (com descrição do catálogo) e extras (com descrição própria)."""
        habilidades = [
            {"nome": nome, "descricao": self.habilidades_raciais_repository.get_habilidade_descricao(nome) or ""}
            for nome in personagem.habilidades_raciais
        ]
        habilidades += [
            {"nome": h.get("nome", ""), "descricao": h.get("descricao", "")}
            for h in personagem.habilidades_extras
        ]
        return habilidades

    # ------------------------------------------------------------------ permissões

    def _mesas_com_personagem(self, personagem_id: str, usuario_id: str):
        if not self.mesa_repository:
            return []
        return [m for m in self.mesa_repository.listar_por_usuario_id(usuario_id) if personagem_id in m.personagens]

    def pode_visualizar(self, personagem: Personagem, usuario_id: str) -> bool:
        """O dono ou qualquer membro de uma mesa em que o personagem está."""
        return personagem.jogador == usuario_id or bool(self._mesas_com_personagem(personagem.id, usuario_id))

    def pode_editar(self, personagem: Personagem, usuario_id: str) -> bool:
        """O dono ou um mestre de uma mesa em que o personagem está."""
        if personagem.jogador == usuario_id:
            return True
        return any(usuario_id in m.mestres for m in self._mesas_com_personagem(personagem.id, usuario_id))

    def buscar_personagem_para_usuario(self, personagem_id: str, usuario_id: str) -> Personagem:
        personagem = self.personagem_repository.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")
        if not self.pode_visualizar(personagem, usuario_id):
            raise PermissionError("Você não tem permissão para ver este personagem.")
        return personagem

    # ------------------------------------------------------------------ alteração

    def deletar_personagem(self, personagem_id: str, usuario_id: str) -> None:
        personagem = self.personagem_repository.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")
        if personagem.jogador != usuario_id:
            raise PermissionError("Apenas o dono pode excluir o personagem.")
        self.personagem_repository.deletar(personagem_id)

    def adicionar_habilidade_extra(
        self, personagem_id: str, nome_habilidade: str, descricao_habilidade: str, usuario_id: str
    ) -> Personagem:
        """Adiciona uma nova habilidade extra a um personagem."""
        personagem = self.personagem_repository.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")
        if not self.pode_editar(personagem, usuario_id):
            raise PermissionError("Você não tem permissão para alterar este personagem.")

        nome_habilidade = nome_habilidade.strip()
        if not nome_habilidade:
            raise ValueError("O nome da habilidade é obrigatório.")
        if any(h.get("nome", "").lower() == nome_habilidade.lower() for h in personagem.habilidades_extras):
            raise ValueError("Habilidade extra já existe.")

        personagem.habilidades_extras.append({"nome": nome_habilidade, "descricao": descricao_habilidade.strip()})
        self.personagem_repository.salvar(personagem)
        return personagem
