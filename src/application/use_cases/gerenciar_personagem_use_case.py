from typing import Any, Dict, List, Optional

from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import Personagem
from src.domain.models.personagem import calcular_modificador
from src.domain.ports import (ClasseRepositoryPort, HabilidadesRaciaisRepositoryPort, MesaRepositoryPort,
                              PericiaRepositoryPort, PersonagemRepositoryPort, RacaRepositoryPort)
from src.domain.services import DiceRoller

ATRIBUTOS = ("forca", "destreza", "constituicao", "inteligencia", "sabedoria", "carisma")
NOMES_ATRIBUTOS = {
    "forca": "Força", "destreza": "Destreza", "constituicao": "Constituição",
    "inteligencia": "Inteligência", "sabedoria": "Sabedoria", "carisma": "Carisma",
}
# Campos que o dono pode alterar diretamente durante o jogo
CAMPOS_EDITAVEIS = {"nome", "pontos_de_vida_atual", "pontos_de_experiencia", "inventario", "pericias_escolhidas"}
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
        pericia_repository: Optional[PericiaRepositoryPort] = None,
    ):
        self.personagem_repository = personagem_repository
        self.raca_repository = raca_repository
        self.classe_repository = classe_repository
        self.habilidades_raciais_repository = habilidades_raciais_repository
        self.mesa_repository = mesa_repository
        self.pericia_repository = pericia_repository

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

    def _validar_pericias(self, classe_nome: str, pericias: List[str]) -> List[str]:
        """Garante que as perícias escolhidas existem na lista da classe e respeitam a quantidade."""
        pericias = list(dict.fromkeys(pericias))  # remove duplicadas mantendo a ordem
        classe = self.classe_repository.get_classe(classe_nome)
        disponiveis = classe.get("pericias_disponiveis", [])
        invalidas = [p for p in pericias if p not in disponiveis]
        if invalidas:
            raise DadosInvalidos(f"Perícias não disponíveis para {classe_nome}: {', '.join(invalidas)}.")
        quantidade = classe.get("quantidade_de_pericias")
        if quantidade is not None and len(pericias) > quantidade:
            raise DadosInvalidos(f"{classe_nome} pode escolher no máximo {quantidade} perícias.")
        return pericias

    def criar_personagem(self, dados_personagem: dict) -> Personagem:
        """
        Cria um novo personagem.

        `dados_personagem` deve trazer nome, jogador, raca_nome, classe_nome, nivel e os
        atributos BASE (sem bônus racial). Os bônus raciais são aplicados aqui.
        """
        nome = str(dados_personagem.get("nome", "")).strip()
        if not nome:
            raise DadosInvalidos("O nome do personagem é obrigatório.")

        raca = self.raca_repository.get_raca(dados_personagem["raca_nome"])
        if not raca:
            raise DadosInvalidos(f"Raça '{dados_personagem['raca_nome']}' não encontrada.")
        classe = self.classe_repository.get_classe(dados_personagem["classe_nome"])
        if not classe:
            raise DadosInvalidos(f"Classe '{dados_personagem['classe_nome']}' não encontrada.")

        nivel = int(dados_personagem.get("nivel", 1))
        if not NIVEL_MIN <= nivel <= NIVEL_MAX:
            raise DadosInvalidos(f"O nível deve estar entre {NIVEL_MIN} e {NIVEL_MAX}.")

        bonus_raciais = raca.get("atributos", {})
        atributos = {}
        for attr in ATRIBUTOS:
            base = int(dados_personagem.get(attr, 10))
            if not ATRIBUTO_MIN <= base <= ATRIBUTO_MAX:
                raise DadosInvalidos(f"O atributo '{attr}' deve estar entre {ATRIBUTO_MIN} e {ATRIBUTO_MAX}.")
            atributos[attr] = min(ATRIBUTO_MAX, base + bonus_raciais.get(attr, 0))

        pontos_de_vida_max = self.calcular_pontos_de_vida_max(
            classe.get("dado_de_vida", "1d8"), nivel, atributos["constituicao"]
        )

        pericias = self._validar_pericias(
            dados_personagem["classe_nome"], list(dados_personagem.get("pericias_escolhidas") or [])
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
            proficiencias_armas=list(classe.get("proficiencias_armas", [])),
            proficiencias_armaduras=list(classe.get("proficiencias_armaduras", [])),
            testes_de_resistencia=list(classe.get("testes_de_resistencia", [])),
            ferramentas=list(classe.get("ferramentas", [])),
            habilidades_raciais=list(raca.get("habilidades_raciais", [])),
            pericias_escolhidas=pericias,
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
            {
                "nome": nome,
                "descricao": self.habilidades_raciais_repository.get_habilidade_descricao(nome) or "",
                "tipo": "racial",
            }
            for nome in personagem.habilidades_raciais
        ]
        habilidades += [
            {"nome": h.get("nome", ""), "descricao": h.get("descricao", ""), "tipo": "extra"}
            for h in personagem.habilidades_extras
        ]
        return habilidades

    def calcular_pericias(self, personagem: Personagem) -> List[dict]:
        """Valor de cada perícia: mod. do atributo + bônus de proficiência se escolhida."""
        if not self.pericia_repository:
            return []
        mods = personagem.modificadores_atributo
        resultado = []
        for nome, atributo in sorted(self.pericia_repository.get_all().items()):
            proficiente = nome in personagem.pericias_escolhidas
            resultado.append({
                "nome": nome,
                "atributo": atributo,
                "proficiente": proficiente,
                "valor": mods[atributo] + (personagem.bonus_proficiencia if proficiente else 0),
            })
        return resultado

    def calcular_testes_de_resistencia(self, personagem: Personagem) -> Dict[str, int]:
        """Valor de cada teste de resistência, com proficiência nos listados pela classe."""
        mods = personagem.modificadores_atributo
        proficientes = set(personagem.testes_de_resistencia)
        return {
            attr: mods[attr] + (personagem.bonus_proficiencia if NOMES_ATRIBUTOS[attr] in proficientes else 0)
            for attr in ATRIBUTOS
        }

    def montar_ficha(self, personagem: Personagem) -> Dict[str, Any]:
        """Dados do personagem somados aos valores derivados que a ficha exibe."""
        return {
            **personagem.model_dump(),
            "modificadores": personagem.modificadores_atributo,
            "bonus_proficiencia": personagem.bonus_proficiencia,
            "classe_armadura": personagem.classe_armadura,
            "iniciativa": personagem.iniciativa,
            "pericias": self.calcular_pericias(personagem),
            "valores_testes_de_resistencia": self.calcular_testes_de_resistencia(personagem),
            "habilidades": self.obter_habilidades_com_descricao(personagem),
        }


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
        personagem = self._buscar_para_editar(personagem_id, usuario_id)

        nome_habilidade = nome_habilidade.strip()
        if not nome_habilidade:
            raise DadosInvalidos("O nome da habilidade é obrigatório.")
        if any(h.get("nome", "").lower() == nome_habilidade.lower() for h in personagem.habilidades_extras):
            raise DadosInvalidos("Habilidade extra já existe.")

        personagem.habilidades_extras.append({"nome": nome_habilidade, "descricao": descricao_habilidade.strip()})
        self.personagem_repository.salvar(personagem)
        return personagem

    def remover_habilidade_extra(self, personagem_id: str, nome_habilidade: str, usuario_id: str) -> Personagem:
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        restantes = [h for h in personagem.habilidades_extras if h.get("nome", "").lower() != nome_habilidade.lower()]
        if len(restantes) == len(personagem.habilidades_extras):
            raise RecursoNaoEncontrado("Habilidade extra não encontrada.")
        personagem.habilidades_extras = restantes
        self.personagem_repository.salvar(personagem)
        return personagem

    def atualizar_personagem(self, personagem_id: str, usuario_id: str, alteracoes: Dict[str, Any]) -> Personagem:
        """
        Atualização parcial dos campos usados durante o jogo (ver CAMPOS_EDITAVEIS).
        PV atual é limitado entre 0 e o máximo.
        """
        personagem = self._buscar_para_editar(personagem_id, usuario_id)

        desconhecidos = set(alteracoes) - CAMPOS_EDITAVEIS
        if desconhecidos:
            raise DadosInvalidos(f"Campos não editáveis: {', '.join(sorted(desconhecidos))}.")

        if "nome" in alteracoes:
            nome = str(alteracoes["nome"]).strip()
            if not nome:
                raise DadosInvalidos("O nome do personagem é obrigatório.")
            personagem.nome = nome
        if "pontos_de_vida_atual" in alteracoes:
            pv = int(alteracoes["pontos_de_vida_atual"])
            personagem.pontos_de_vida_atual = max(0, min(pv, personagem.pontos_de_vida_max))
        if "pontos_de_experiencia" in alteracoes:
            xp = int(alteracoes["pontos_de_experiencia"])
            if xp < 0:
                raise DadosInvalidos("Pontos de experiência não podem ser negativos.")
            personagem.pontos_de_experiencia = xp
        if "inventario" in alteracoes:
            personagem.inventario = [str(item).strip() for item in alteracoes["inventario"] if str(item).strip()]
        if "pericias_escolhidas" in alteracoes:
            personagem.pericias_escolhidas = self._validar_pericias(
                personagem.classe_nome, list(alteracoes["pericias_escolhidas"])
            )

        self.personagem_repository.salvar(personagem)
        return personagem

    def alterar_pontos_de_vida(self, personagem_id: str, usuario_id: str, delta: int) -> Personagem:
        """Aplica dano (delta negativo) ou cura (delta positivo), limitado entre 0 e o PV máximo."""
        personagem = self._buscar_para_editar(personagem_id, usuario_id)
        novo = personagem.pontos_de_vida_atual + delta
        personagem.pontos_de_vida_atual = max(0, min(novo, personagem.pontos_de_vida_max))
        self.personagem_repository.salvar(personagem)
        return personagem

    def _buscar_para_editar(self, personagem_id: str, usuario_id: str) -> Personagem:
        personagem = self.personagem_repository.buscar_por_id(personagem_id)
        if not personagem:
            raise RecursoNaoEncontrado("Personagem não encontrado.")
        if not self.pode_editar(personagem, usuario_id):
            raise PermissionError("Você não tem permissão para alterar este personagem.")
        return personagem
