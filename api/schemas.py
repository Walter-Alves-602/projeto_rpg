"""Schemas de entrada e saída da API (contrato JSON com o app)."""
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.domain.models import CategoriaArmadura, PapelUsuario, TipoItem

# ---------------------------------------------------------------- autenticação / usuário


class RegistroIn(BaseModel):
    """Dados para criar conta. `papel` define se o usuário poderá criar mesas (mestre)."""
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=6, max_length=72)
    papel: PapelUsuario = PapelUsuario.JOGADOR


class LoginIn(BaseModel):
    """Credenciais de login."""
    username: str
    password: str


class UsuarioOut(BaseModel):
    """Dados públicos do usuário (nunca inclui o hash da senha)."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    papel: PapelUsuario


class TokenOut(BaseModel):
    """Token de acesso. Envie em `Authorization: Bearer <access_token>`."""
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    usuario: UsuarioOut


# ---------------------------------------------------------------- catálogo


class RacaOut(BaseModel):
    """Raça do catálogo. `atributos` são os bônus raciais (ex.: {"destreza": 2})."""
    nome: str
    atributos: Dict[str, int]
    deslocamento: float
    linguas: List[str]
    habilidades_raciais: List[str]


class ClasseOut(BaseModel):
    """Classe do catálogo, com as regras usadas na criação e na subida de nível."""
    nome: str
    dado_de_vida: str
    quantidade_de_pericias: int
    pericias_disponiveis: List[str]
    testes_de_resistencia: List[str]
    proficiencias_armas: List[str]
    proficiencias_armaduras: List[str]
    tipo_conjurador: Literal["nenhum", "completo", "meio", "pacto"]
    atributo_conjuracao: Optional[str] = Field(description="Chave do atributo (ex.: 'inteligencia'); null se não conjura")
    habilidades_por_nivel: Dict[int, List[str]]


class MagiaOut(BaseModel):
    """Magia do catálogo."""
    model_config = ConfigDict(from_attributes=True)

    nome: str
    nivel: int = Field(description="Círculo; 0 = truque")
    escola: str
    tempo_conjuracao: str
    alcance: str
    componentes: List[str]
    duracao: str
    descricao: str
    classes: List[str]
    em_niveis_superiores: Optional[str]


class PericiaCatalogoOut(BaseModel):
    """Perícia e a chave do atributo em que se baseia."""
    nome: str
    atributo: str


# ---------------------------------------------------------------- personagem

_Atributo = Field(default=10, ge=1, le=30)


class PersonagemCriarIn(BaseModel):
    """Atributos BASE (antes do bônus racial). O servidor aplica os bônus e calcula o PV."""
    nome: str = Field(min_length=1, max_length=60)
    raca_nome: str
    classe_nome: str
    nivel: int = Field(default=1, ge=1, le=20)
    forca: int = _Atributo
    destreza: int = _Atributo
    constituicao: int = _Atributo
    inteligencia: int = _Atributo
    sabedoria: int = _Atributo
    carisma: int = _Atributo
    pericias_escolhidas: List[str] = Field(default_factory=list)


class PersonagemAtualizarIn(BaseModel):
    """Atualização parcial: envie apenas os campos que mudaram."""
    model_config = ConfigDict(extra="forbid")

    nome: Optional[str] = Field(default=None, min_length=1, max_length=60)
    pontos_de_vida_atual: Optional[int] = None
    pontos_de_vida_temporarios: Optional[int] = Field(default=None, ge=0, description="Define o valor exato (ex.: 0)")
    pontos_de_experiencia: Optional[int] = Field(default=None, ge=0)
    anotacoes: Optional[str] = Field(default=None, max_length=10_000)
    pericias_escolhidas: Optional[List[str]] = None
    moedas: Optional["MoedasSchema"] = Field(default=None, description="Valores exatos (correção manual)")
    ajuste_ca: Optional[int] = Field(default=None, ge=-10, le=10, description="Bônus/penalidade manual na CA")


class MoedasSchema(BaseModel):
    """Moedas: pc (cobre), pp (prata), pe (electro), po (ouro), pl (platina)."""
    pc: int = Field(default=0, ge=0)
    pp: int = Field(default=0, ge=0)
    pe: int = Field(default=0, ge=0)
    po: int = Field(default=0, ge=0)
    pl: int = Field(default=0, ge=0)


class AlterarMoedasIn(BaseModel):
    """Ganho (positivo) ou gasto (negativo) por tipo. Ex.: {"po": -15}. Falha se o saldo ficar negativo."""
    model_config = ConfigDict(extra="forbid")

    pc: int = 0
    pp: int = 0
    pe: int = 0
    po: int = 0
    pl: int = 0


class ItemInventarioIn(BaseModel):
    """
    Novo item. Armaduras exigem `categoria_armadura` e `ca_base`; escudos usam `bonus_ca`
    (normalmente 2). Só itens EQUIPADOS contam na CA.
    """
    nome: str = Field(min_length=1, max_length=100)
    quantidade: int = Field(default=1, ge=1)
    tipo: TipoItem = TipoItem.OUTRO
    descricao: str = Field(default="", max_length=1000)
    peso_kg: Optional[float] = Field(default=None, ge=0)
    equipado: bool = False
    categoria_armadura: Optional[CategoriaArmadura] = None
    ca_base: Optional[int] = Field(default=None, ge=0, le=30)
    bonus_ca: int = Field(default=0, ge=-5, le=10)


class ItemInventarioAtualizarIn(BaseModel):
    """Atualização parcial de um item: envie só o que mudou (ex.: {"equipado": true})."""
    model_config = ConfigDict(extra="forbid")

    nome: Optional[str] = Field(default=None, min_length=1, max_length=100)
    quantidade: Optional[int] = Field(default=None, ge=1)
    tipo: Optional[TipoItem] = None
    descricao: Optional[str] = Field(default=None, max_length=1000)
    peso_kg: Optional[float] = Field(default=None, ge=0)
    equipado: Optional[bool] = None
    categoria_armadura: Optional[CategoriaArmadura] = None
    ca_base: Optional[int] = Field(default=None, ge=0, le=30)
    bonus_ca: Optional[int] = Field(default=None, ge=-5, le=10)


class ItemInventarioOut(ItemInventarioIn):
    model_config = ConfigDict(from_attributes=True)

    id: str


class AlterarPVIn(BaseModel):
    """Positivo cura, negativo causa dano."""
    delta: int


class PVTemporarioIn(BaseModel):
    """PV temporário não acumula: se já houver, fica o maior valor."""
    valor: int = Field(ge=0)


class SubirNivelIn(BaseModel):
    metodo: Literal["media", "rolagem"] = Field(
        default="media", description="'media' usa o valor fixo do livro; 'rolagem' rola o dado de vida"
    )


class DescansoIn(BaseModel):
    tipo: Literal["curto", "longo"]


class AprenderMagiaIn(BaseModel):
    """Nome exato de uma magia do catálogo."""
    nome: str


class ConjurarMagiaIn(BaseModel):
    nome: str
    circulo: Optional[int] = Field(
        default=None, ge=1, le=9, description="Círculo do espaço gasto; padrão = círculo da magia"
    )


class HabilidadeExtraIn(BaseModel):
    """Habilidade personalizada (talento, item mágico, característica de subclasse...)."""
    nome: str = Field(min_length=1, max_length=100)
    descricao: str = Field(default="", max_length=1000)


class PersonagemResumoOut(BaseModel):
    """Resumo para listas (tela inicial, mesa)."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    nome: str
    jogador: str
    raca_nome: str
    classe_nome: str
    nivel: int
    pontos_de_vida_atual: int
    pontos_de_vida_max: int


class PericiaOut(BaseModel):
    """Perícia com o valor final para o personagem (mod. + proficiência, se houver)."""
    nome: str
    atributo: str
    proficiente: bool
    valor: int


class HabilidadeOut(BaseModel):
    """`tipo`: "racial" (do catálogo) ou "extra" (adicionada pelo jogador)."""
    nome: str
    descricao: str
    tipo: Literal["racial", "extra"]


class CaracteristicaDeClasseOut(BaseModel):
    nivel: int
    nome: str


class EspacoDeMagiaOut(BaseModel):
    """Espaços de um círculo de magia: total, usados e disponíveis."""
    circulo: int
    total: int
    usados: int
    disponiveis: int


class ConjuracaoOut(BaseModel):
    """Bloco de magia da ficha: CD, bônus de ataque, espaços e magias conhecidas."""
    atributo: str
    cd_magia: int
    bonus_ataque_magico: int
    espacos: List[EspacoDeMagiaOut]
    magias_conhecidas: List[MagiaOut]


class FichaOut(BaseModel):
    """Ficha completa: dados salvos + valores derivados calculados pelo servidor."""
    id: str
    nome: str
    jogador: str
    raca_nome: str
    classe_nome: str
    nivel: int
    pontos_de_experiencia: int

    forca: int
    destreza: int
    constituicao: int
    inteligencia: int
    sabedoria: int
    carisma: int
    modificadores: Dict[str, int]

    pontos_de_vida_max: int
    pontos_de_vida_atual: int
    pontos_de_vida_temporarios: int
    deslocamento: float
    bonus_proficiencia: int
    classe_armadura: int = Field(description="Já considera armadura, escudo, Defesa sem Armadura e ajuste_ca")
    ajuste_ca: int
    iniciativa: int

    pericias: List[PericiaOut]
    pericias_escolhidas: List[str]
    testes_de_resistencia: List[str]
    valores_testes_de_resistencia: Dict[str, int]
    habilidades: List[HabilidadeOut]
    proficiencias_armas: List[str]
    proficiencias_armaduras: List[str]
    ferramentas: List[str]
    linguas: List[str]
    inventario: List[ItemInventarioOut]
    peso_total_kg: float
    moedas: MoedasSchema
    anotacoes: str

    caracteristicas_de_classe: List[CaracteristicaDeClasseOut]
    xp_proximo_nivel: Optional[int] = Field(description="null no nível máximo")
    conjuracao: Optional[ConjuracaoOut] = Field(description="null para classes que não conjuram")

    pode_editar: bool


class PreviaSubirNivelOut(BaseModel):
    """Resultado de subir de nível calculado sem salvar, para a tela de confirmação."""
    nivel_atual: int
    proximo_nivel: int
    dado_de_vida: str
    ganho_pv_media: int
    ganho_pv_rolagem_min: int
    ganho_pv_rolagem_max: int
    pv_max_atual: int
    pv_max_com_media: int
    novas_caracteristicas: List[str]
    novos_espacos_de_magia: Dict[int, int] = Field(description="Círculo -> espaços a mais")
    xp_atual: int
    xp_proximo_nivel: Optional[int]


class SubirNivelOut(BaseModel):
    """Resumo da subida de nível e a ficha atualizada."""
    pv_ganho: int
    rolagem: Optional[int] = Field(description="Valor do dado de vida, quando o método foi 'rolagem'")
    novas_caracteristicas: List[str]
    ficha: FichaOut


# ---------------------------------------------------------------- mesa


class MesaCriarIn(BaseModel):
    """Dados da nova mesa; o criador vira o primeiro mestre."""
    nome: str = Field(min_length=1, max_length=60)
    descricao: str = Field(default="", max_length=300)


class UsuarioMesaOut(BaseModel):
    id: str
    username: str


class MesaResumoOut(BaseModel):
    """Mesa na listagem; `eh_mestre` é relativo ao usuário logado."""
    id: str
    nome: str
    descricao: str
    eh_mestre: bool
    mestres: List[UsuarioMesaOut]
    quantidade_jogadores: int
    quantidade_personagens: int


class MesaDetalheOut(BaseModel):
    """Mesa com participantes e personagens."""
    id: str
    nome: str
    descricao: str
    eh_mestre: bool
    mestres: List[UsuarioMesaOut]
    jogadores: List[UsuarioMesaOut]
    personagens: List[PersonagemResumoOut]


class AdicionarUsuarioMesaIn(BaseModel):
    username: str
    papel: Optional[PapelUsuario] = Field(
        default=None, description="Papel na mesa; se omitido, usa o papel do usuário."
    )


class AdicionarPersonagemMesaIn(BaseModel):
    """Personagem do próprio usuário a ser colocado na mesa."""
    personagem_id: str


# ---------------------------------------------------------------- dados


class RolagemIn(BaseModel):
    """Notação de dados: `NdM`, `NdM+X` ou `NdM-X` (ex.: `1d20+5`)."""
    notacao: str = Field(
        examples=["1d20+5", "2d6", "d8-1"], max_length=20, pattern=r"^\s*\d*\s*[dD]\s*\d+\s*([+-]\s*\d+)?\s*$"
    )


class RolagemOut(BaseModel):
    """Cada dado rolado, o modificador e o total."""
    notacao: str
    rolagens: List[int]
    modificador: int
    total: int


class ErroOut(BaseModel):
    """Formato padrão de erro da API."""
    detail: str


PersonagemAtualizarIn.model_rebuild()
