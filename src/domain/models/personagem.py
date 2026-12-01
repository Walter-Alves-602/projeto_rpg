"""
Entidade Personagem: a ficha digital.

Concentra as regras que dependem só dos dados do próprio personagem (PV, magias conhecidas,
espaços gastos, descansos...). Regras que dependem de OUTROS objetos, como "quantos espaços
de magia este nível dá" (vem da Classe) ou "quem pode editar" (vem das Mesas), recebem esses
dados por parâmetro ou ficam nos casos de uso.
"""
import uuid
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado
from src.domain.models.atributos import ATRIBUTOS, NIVEL_MAX, NOMES_ATRIBUTOS, calcular_modificador
from src.domain.models.inventario import CategoriaArmadura, ItemInventario, Moedas, TipoItem
from src.domain.models.pericia import Pericia

TAMANHO_MAX_ANOTACOES = 10_000


class HabilidadeExtra(BaseModel):
    """Habilidade personalizada adicionada pelo jogador (talentos, itens mágicos, características de subclasse...)."""
    model_config = ConfigDict(frozen=True)

    nome: str
    descricao: str = ""


class Personagem(BaseModel):
    """
    Ficha do personagem. Os atributos já incluem os bônus raciais (aplicados na criação).

    `validate_assignment=True` faz o Pydantic validar também as atribuições feitas pelos
    métodos abaixo, e não só a criação do objeto.
    """
    model_config = ConfigDict(validate_assignment=True)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str
    jogador: str  # id do usuário dono
    raca_nome: str
    classe_nome: str
    nivel: int = 1
    pontos_de_experiencia: int = 0

    forca: int
    destreza: int
    constituicao: int
    inteligencia: int
    sabedoria: int
    carisma: int

    pontos_de_vida_max: int
    pontos_de_vida_atual: int
    pontos_de_vida_temporarios: int = 0
    deslocamento: float

    habilidades_raciais: List[str] = Field(default_factory=list)
    habilidades_extras: List[HabilidadeExtra] = Field(default_factory=list)
    proficiencias_armas: List[str] = Field(default_factory=list)
    proficiencias_armaduras: List[str] = Field(default_factory=list)
    testes_de_resistencia: List[str] = Field(default_factory=list)  # nomes exibidos: "Força", "Carisma"...
    pericias_escolhidas: List[str] = Field(default_factory=list)
    inventario: List[ItemInventario] = Field(default_factory=list)
    moedas: Moedas = Field(default_factory=Moedas)
    ajuste_ca: int = 0  # bônus/penalidade manual na CA (magias, talentos, itens não modelados)
    linguas: List[str] = Field(default_factory=list)
    ferramentas: List[str] = Field(default_factory=list)

    magias_conhecidas: List[str] = Field(default_factory=list)  # nomes das magias do catálogo
    # círculo -> espaços já gastos desde o último descanso (o MÁXIMO vem da Classe)
    espacos_de_magia_usados: Dict[int, int] = Field(default_factory=dict)
    anotacoes: str = ""

    @field_validator("inventario", mode="before")
    @classmethod
    def _converter_inventario_antigo(cls, valor: Any) -> Any:
        """Compatibilidade: versões antigas guardavam o inventário como lista de nomes (strings)."""
        if isinstance(valor, list):
            return [{"nome": item} if isinstance(item, str) else item for item in valor]
        return valor

    # ------------------------------------------------------------------ valores derivados

    @property
    def atributos(self) -> Dict[str, int]:
        return {attr: getattr(self, attr) for attr in ATRIBUTOS}

    @property
    def modificadores_atributo(self) -> Dict[str, int]:
        return {attr: calcular_modificador(valor) for attr, valor in self.atributos.items()}

    @property
    def bonus_proficiencia(self) -> int:
        """+2 no nível 1, +1 a cada 4 níveis (+6 no 17º)."""
        return 2 + (self.nivel - 1) // 4

    @property
    def iniciativa(self) -> int:
        return calcular_modificador(self.destreza)

    def classe_armadura(
        self, defesa_sem_armadura: Optional[str] = None, defesa_sem_armadura_com_escudo: bool = True
    ) -> int:
        """
        CA pelas regras do Livro do Jogador, usando os itens EQUIPADOS:

        - com armadura: leve = base + DES; média = base + DES (máx. +2); pesada = base;
        - sem armadura: 10 + DES, ou a Defesa sem Armadura da classe, que soma mais um atributo
          (`defesa_sem_armadura`, ex.: "constituicao" no Bárbaro, "sabedoria" no Monge);
        - depois soma o `bonus_ca` dos itens equipados (escudo, Anel de Proteção...) e o `ajuste_ca`.

        Os parâmetros vêm da Classe, que o caso de uso conhece; a entidade não acessa repositórios.
        """
        mod_des = calcular_modificador(self.destreza)
        armadura = next((i for i in self._equipados() if i.tipo == TipoItem.ARMADURA), None)
        tem_escudo = any(i.tipo == TipoItem.ESCUDO for i in self._equipados())

        if armadura:
            if armadura.categoria_armadura == CategoriaArmadura.LEVE:
                base = armadura.ca_base + mod_des
            elif armadura.categoria_armadura == CategoriaArmadura.MEDIA:
                base = armadura.ca_base + min(mod_des, 2)
            else:
                base = armadura.ca_base
        elif defesa_sem_armadura and (defesa_sem_armadura_com_escudo or not tem_escudo):
            base = 10 + mod_des + calcular_modificador(getattr(self, defesa_sem_armadura))
        else:
            base = 10 + mod_des

        return base + sum(i.bonus_ca for i in self._equipados()) + self.ajuste_ca

    @property
    def peso_total_kg(self) -> float:
        return round(sum(i.peso_total_kg for i in self.inventario), 2)

    def _equipados(self) -> List[ItemInventario]:
        return [i for i in self.inventario if i.equipado]

    def eh_proficiente_em(self, pericia: Pericia) -> bool:
        return pericia.nome in self.pericias_escolhidas

    def valor_pericia(self, pericia: Pericia) -> int:
        """Mod. do atributo da perícia + bônus de proficiência, se o personagem for proficiente."""
        bonus = self.bonus_proficiencia if self.eh_proficiente_em(pericia) else 0
        return self.modificadores_atributo[pericia.atributo] + bonus

    def valor_teste_de_resistencia(self, atributo: str) -> int:
        """`atributo` é a chave ("forca"); a proficiência vem da classe, que usa o nome exibido ("Força")."""
        proficiente = NOMES_ATRIBUTOS[atributo] in self.testes_de_resistencia
        return self.modificadores_atributo[atributo] + (self.bonus_proficiencia if proficiente else 0)

    def cd_de_magia(self, atributo_conjuracao: str) -> int:
        """Classe de dificuldade para resistir às magias do personagem: 8 + proficiência + mod."""
        return 8 + self.bonus_ataque_magico(atributo_conjuracao)

    def bonus_ataque_magico(self, atributo_conjuracao: str) -> int:
        """Bônus nas jogadas de ataque com magia: proficiência + mod. do atributo de conjuração."""
        return self.bonus_proficiencia + self.modificadores_atributo[atributo_conjuracao]

    # ------------------------------------------------------------------ dados básicos

    def renomear(self, nome: str) -> None:
        nome = nome.strip()
        if not nome:
            raise DadosInvalidos("O nome do personagem é obrigatório.")
        self.nome = nome

    def definir_experiencia(self, xp: int) -> None:
        if xp < 0:
            raise DadosInvalidos("Pontos de experiência não podem ser negativos.")
        self.pontos_de_experiencia = xp

    def definir_ajuste_ca(self, ajuste: int) -> None:
        self.ajuste_ca = ajuste

    def definir_anotacoes(self, texto: str) -> None:
        if len(texto) > TAMANHO_MAX_ANOTACOES:
            raise DadosInvalidos(f"Anotações podem ter no máximo {TAMANHO_MAX_ANOTACOES} caracteres.")
        self.anotacoes = texto

    # ------------------------------------------------------------------ pontos de vida

    def definir_pontos_de_vida(self, valor: int) -> None:
        """Define o PV atual diretamente (correção manual), limitado entre 0 e o máximo."""
        self.pontos_de_vida_atual = max(0, min(valor, self.pontos_de_vida_max))

    def alterar_pontos_de_vida(self, delta: int) -> None:
        """
        Delta negativo é dano; positivo é cura.

        Regras de PV temporário (LdJ cap. 9): o dano é tirado primeiro do PV temporário
        e só o que sobrar sai do PV atual. Cura não restaura PV temporário.
        """
        if delta < 0:
            dano = -delta
            absorvido = min(dano, self.pontos_de_vida_temporarios)
            self.pontos_de_vida_temporarios -= absorvido
            delta = -(dano - absorvido)
        self.definir_pontos_de_vida(self.pontos_de_vida_atual + delta)

    def receber_pontos_de_vida_temporarios(self, valor: int) -> None:
        """PV temporário não acumula: fica o MAIOR entre o atual e o novo valor."""
        if valor < 0:
            raise DadosInvalidos("PV temporário não pode ser negativo.")
        self.pontos_de_vida_temporarios = max(self.pontos_de_vida_temporarios, valor)

    def definir_pontos_de_vida_temporarios(self, valor: int) -> None:
        """Define o PV temporário diretamente (ex.: zerar quando o efeito termina)."""
        if valor < 0:
            raise DadosInvalidos("PV temporário não pode ser negativo.")
        self.pontos_de_vida_temporarios = valor

    # ------------------------------------------------------------------ progressão

    def subir_nivel(self, ganho_de_pv: int) -> None:
        """
        Avança um nível. O ganho de PV é calculado pela Classe (média ou rolagem) e somado
        tanto ao máximo quanto ao atual, como no livro.
        """
        if self.nivel >= NIVEL_MAX:
            raise DadosInvalidos(f"O personagem já está no nível máximo ({NIVEL_MAX}).")
        self.nivel += 1
        self.pontos_de_vida_max += ganho_de_pv
        self.pontos_de_vida_atual += ganho_de_pv

    # ------------------------------------------------------------------ inventário e moedas

    def adicionar_item(self, item: ItemInventario) -> ItemInventario:
        """Adiciona à mochila. Se o item vier equipado, aplica a mesma regra de equipamento."""
        self._validar_equipamento(item)
        self.inventario = [*self.inventario, item]
        return item

    def atualizar_item(self, item_id: str, **alteracoes: Any) -> ItemInventario:
        """
        Altera campos de um item (quantidade, equipado, descrição...).
        Monta um item novo e validado em vez de mexer no atual: se a validação falhar, nada muda.
        """
        atual = self._buscar_item(item_id)
        if "id" in alteracoes:
            raise DadosInvalidos("O id do item não pode ser alterado.")
        try:
            novo = ItemInventario(**{**atual.model_dump(), **alteracoes})
        except ValueError as e:  # erros de validação do Pydantic herdam de ValueError
            raise DadosInvalidos(f"Item inválido: {e}") from e
        self._validar_equipamento(novo, ignorar_id=item_id)
        self.inventario = [novo if i.id == item_id else i for i in self.inventario]
        return novo

    def remover_item(self, item_id: str) -> None:
        self._buscar_item(item_id)
        self.inventario = [i for i in self.inventario if i.id != item_id]

    def _buscar_item(self, item_id: str) -> ItemInventario:
        item = next((i for i in self.inventario if i.id == item_id), None)
        if not item:
            raise RecursoNaoEncontrado("Item não encontrado no inventário.")
        return item

    def _validar_equipamento(self, item: ItemInventario, ignorar_id: Optional[str] = None) -> None:
        """Só pode haver UMA armadura e UM escudo equipados ao mesmo tempo."""
        if not item.equipado or item.tipo not in (TipoItem.ARMADURA, TipoItem.ESCUDO):
            return
        if any(i.equipado and i.tipo == item.tipo and i.id != ignorar_id for i in self.inventario):
            raise DadosInvalidos(f"Já há um item do tipo '{item.tipo.value}' equipado. Desequipe-o primeiro.")

    def alterar_moedas(self, **deltas: int) -> None:
        """Ganho (positivo) ou gasto (negativo) por tipo de moeda: pc, pp, pe, po, pl."""
        self.moedas = self.moedas.alterar(**deltas)

    def definir_moedas(self, moedas: Moedas) -> None:
        """Define os valores exatos (correção manual)."""
        self.moedas = moedas

    # ------------------------------------------------------------------ habilidades extras

    def adicionar_habilidade_extra(self, nome: str, descricao: str = "") -> None:
        nome = nome.strip()
        if not nome:
            raise DadosInvalidos("O nome da habilidade é obrigatório.")
        if any(h.nome.lower() == nome.lower() for h in self.habilidades_extras):
            raise DadosInvalidos("Habilidade extra já existe.")
        # Cria uma nova lista em vez de usar .append(): assim o validate_assignment é acionado
        self.habilidades_extras = [*self.habilidades_extras, HabilidadeExtra(nome=nome, descricao=descricao.strip())]

    def remover_habilidade_extra(self, nome: str) -> None:
        restantes = [h for h in self.habilidades_extras if h.nome.lower() != nome.lower()]
        if len(restantes) == len(self.habilidades_extras):
            raise RecursoNaoEncontrado("Habilidade extra não encontrada.")
        self.habilidades_extras = restantes

    # ------------------------------------------------------------------ magias

    def aprender_magia(self, nome_magia: str) -> None:
        """Adiciona a magia às conhecidas. Se ela pode ser aprendida é validado antes pela Classe."""
        if nome_magia in self.magias_conhecidas:
            raise DadosInvalidos(f"'{nome_magia}' já é conhecida.")
        self.magias_conhecidas = [*self.magias_conhecidas, nome_magia]

    def esquecer_magia(self, nome_magia: str) -> None:
        if nome_magia not in self.magias_conhecidas:
            raise RecursoNaoEncontrado(f"'{nome_magia}' não está entre as magias conhecidas.")
        self.magias_conhecidas = [m for m in self.magias_conhecidas if m != nome_magia]

    def conhece_magia(self, nome_magia: str) -> bool:
        return nome_magia in self.magias_conhecidas

    def espacos_disponiveis(self, maximos: Dict[int, int]) -> Dict[int, int]:
        """Espaços restantes por círculo, dado o máximo da classe/nível (`Classe.espacos_de_magia`)."""
        return {c: max(0, total - self.espacos_de_magia_usados.get(c, 0)) for c, total in maximos.items()}

    def gastar_espaco_de_magia(self, circulo: int, maximos: Dict[int, int]) -> None:
        """
        Consome um espaço do círculo informado.

        :param maximos: espaços máximos por círculo para a classe e nível atuais.
        :raises DadosInvalidos: se o personagem não tem espaços desse círculo ou já gastou todos.
        """
        if circulo not in maximos:
            raise DadosInvalidos(f"O personagem não possui espaços de magia de {circulo}º círculo.")
        if self.espacos_disponiveis(maximos)[circulo] == 0:
            raise DadosInvalidos(f"Não há espaços de {circulo}º círculo disponíveis. Faça um descanso.")
        usados = dict(self.espacos_de_magia_usados)
        usados[circulo] = usados.get(circulo, 0) + 1
        self.espacos_de_magia_usados = usados

    def recuperar_espacos_de_magia(self) -> None:
        self.espacos_de_magia_usados = {}

    # ------------------------------------------------------------------ descanso

    def descanso_curto(self, recupera_espacos_de_magia: bool) -> None:
        """
        Descanso curto (1 hora). Só recupera espaços de magia quando a classe permite
        (Magia de Pacto do Bruxo); quem decide é o caso de uso, que conhece a Classe.
        """
        if recupera_espacos_de_magia:
            self.recuperar_espacos_de_magia()

    def descanso_longo(self) -> None:
        """
        Descanso longo (8 horas): recupera todo o PV e todos os espaços de magia.
        PV temporário termina. (Dados de vida não são modelados.)
        """
        self.pontos_de_vida_atual = self.pontos_de_vida_max
        self.pontos_de_vida_temporarios = 0
        self.recuperar_espacos_de_magia()
