"""Schemas de entrada e saída da API (contrato JSON com o app)."""
from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.domain.models import PapelUsuario

# ---------------------------------------------------------------- autenticação / usuário


class RegistroIn(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    password: str = Field(min_length=6, max_length=72)
    papel: PapelUsuario = PapelUsuario.JOGADOR


class LoginIn(BaseModel):
    username: str
    password: str


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    papel: PapelUsuario


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    usuario: UsuarioOut


# ---------------------------------------------------------------- catálogo


class RacaOut(BaseModel):
    nome: str
    atributos: Dict[str, int]
    deslocamento: float
    linguas: List[str]
    habilidades_raciais: List[str]


class ClasseOut(BaseModel):
    nome: str
    dado_de_vida: str
    quantidade_de_pericias: int
    pericias_disponiveis: List[str]
    testes_de_resistencia: List[str]
    proficiencias_armas: List[str]
    proficiencias_armaduras: List[str]


class PericiaCatalogoOut(BaseModel):
    nome: str
    atributo: str


# ---------------------------------------------------------------- personagem

_Atributo = Field(default=10, ge=1, le=30)


class PersonagemCriarIn(BaseModel):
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
    pontos_de_experiencia: Optional[int] = Field(default=None, ge=0)
    inventario: Optional[List[str]] = None
    pericias_escolhidas: Optional[List[str]] = None


class AlterarPVIn(BaseModel):
    """Positivo cura, negativo causa dano."""
    delta: int


class HabilidadeExtraIn(BaseModel):
    nome: str = Field(min_length=1, max_length=100)
    descricao: str = Field(default="", max_length=1000)


class PersonagemResumoOut(BaseModel):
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
    nome: str
    atributo: str
    proficiente: bool
    valor: int


class HabilidadeOut(BaseModel):
    nome: str
    descricao: str
    tipo: Literal["racial", "extra"]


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
    deslocamento: float
    bonus_proficiencia: int
    classe_armadura: int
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
    inventario: List[str]

    pode_editar: bool


# ---------------------------------------------------------------- mesa


class MesaCriarIn(BaseModel):
    nome: str = Field(min_length=1, max_length=60)
    descricao: str = Field(default="", max_length=300)


class MesaResumoOut(BaseModel):
    id: str
    nome: str
    descricao: str
    eh_mestre: bool


class UsuarioMesaOut(BaseModel):
    id: str
    username: str


class MesaDetalheOut(BaseModel):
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
    personagem_id: str


# ---------------------------------------------------------------- dados


class RolagemIn(BaseModel):
    notacao: str = Field(
        examples=["1d20+5", "2d6", "d8-1"], max_length=20, pattern=r"^\s*\d*\s*[dD]\s*\d+\s*([+-]\s*\d+)?\s*$"
    )


class RolagemOut(BaseModel):
    notacao: str
    rolagens: List[int]
    modificador: int
    total: int


class ErroOut(BaseModel):
    detail: str
