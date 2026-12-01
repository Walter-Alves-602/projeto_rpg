"""Objeto de valor Pericia."""
from pydantic import BaseModel, ConfigDict


class Pericia(BaseModel):
    """Perícia de D&D 5e e a chave do atributo em que se baseia (ex.: Acrobacia -> destreza)."""
    model_config = ConfigDict(frozen=True)

    nome: str
    atributo: str
