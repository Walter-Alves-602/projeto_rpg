"""
Inventário e moedas do personagem.

Itens são digitados pelo jogador (não vêm de um catálogo). Armaduras e escudos carregam
os números necessários para o cálculo da CA, feito em `Personagem.classe_armadura`.
"""
import uuid
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from src.domain.exceptions import DadosInvalidos


class TipoItem(str, Enum):
    ARMA = "arma"
    ARMADURA = "armadura"
    ESCUDO = "escudo"
    CONSUMIVEL = "consumivel"   # poções, pergaminhos...
    FERRAMENTA = "ferramenta"
    EQUIPAMENTO = "equipamento" # corda, tocha, mochila...
    TESOURO = "tesouro"
    OUTRO = "outro"


class CategoriaArmadura(str, Enum):
    """Define quanto da Destreza soma na CA (Livro do Jogador, cap. 5)."""
    LEVE = "leve"       # CA base + mod. DES
    MEDIA = "media"     # CA base + mod. DES (máximo +2)
    PESADA = "pesada"   # CA base (DES não conta)


class ItemInventario(BaseModel):
    """
    Item da mochila. `id` identifica o item nas rotas (nomes podem se repetir).

    Campos de CA:
    - armadura: `categoria_armadura` e `ca_base` (ex.: Cota de Malha = pesada, 16);
    - escudo e itens mágicos (ex.: Anel de Proteção): `bonus_ca`, somado quando equipado.
    """
    model_config = ConfigDict(validate_assignment=True)

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    nome: str = Field(min_length=1)
    quantidade: int = Field(default=1, ge=1)
    tipo: TipoItem = TipoItem.OUTRO
    descricao: str = ""
    peso_kg: Optional[float] = Field(default=None, ge=0)
    equipado: bool = False
    categoria_armadura: Optional[CategoriaArmadura] = None
    ca_base: Optional[int] = Field(default=None, ge=0)
    bonus_ca: int = 0

    @model_validator(mode="after")
    def _validar_armadura(self) -> "ItemInventario":
        if self.tipo == TipoItem.ARMADURA and (self.categoria_armadura is None or self.ca_base is None):
            raise ValueError("Armaduras precisam de 'categoria_armadura' e 'ca_base'.")
        return self

    @property
    def peso_total_kg(self) -> float:
        return (self.peso_kg or 0) * self.quantidade


class Moedas(BaseModel):
    """Moedas de D&D 5e: cobre, prata, electro, ouro e platina. Nunca negativas."""
    model_config = ConfigDict(validate_assignment=True)

    pc: int = Field(default=0, ge=0)
    pp: int = Field(default=0, ge=0)
    pe: int = Field(default=0, ge=0)
    po: int = Field(default=0, ge=0)
    pl: int = Field(default=0, ge=0)

    def alterar(self, pc: int = 0, pp: int = 0, pe: int = 0, po: int = 0, pl: int = 0) -> "Moedas":
        """
        Devolve um NOVO objeto com os valores somados (positivo = ganho, negativo = gasto).
        Não faz troco automático entre moedas: gastar 5 PO exige ter 5 PO.
        """
        novos = {"pc": self.pc + pc, "pp": self.pp + pp, "pe": self.pe + pe, "po": self.po + po, "pl": self.pl + pl}
        faltando = [tipo.upper() for tipo, valor in novos.items() if valor < 0]
        if faltando:
            raise DadosInvalidos(f"Moedas insuficientes: {', '.join(faltando)}.")
        return Moedas(**novos)
