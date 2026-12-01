"""Atributos de D&D 5e e regras básicas sobre eles."""
from typing import Dict

# Chaves usadas em todo o domínio
ATRIBUTOS = ("forca", "destreza", "constituicao", "inteligencia", "sabedoria", "carisma")

# Nome exibido de cada atributo (como aparece nos dados de classes e perícias)
NOMES_ATRIBUTOS: Dict[str, str] = {
    "forca": "Força",
    "destreza": "Destreza",
    "constituicao": "Constituição",
    "inteligencia": "Inteligência",
    "sabedoria": "Sabedoria",
    "carisma": "Carisma",
}

ATRIBUTO_MIN, ATRIBUTO_MAX = 1, 30
NIVEL_MIN, NIVEL_MAX = 1, 20


def calcular_modificador(valor: int) -> int:
    return (valor - 10) // 2


def chave_do_atributo(nome_exibido: str) -> str:
    """'Força' -> 'forca'. Lança ValueError se o nome não for um atributo."""
    for chave, nome in NOMES_ATRIBUTOS.items():
        if nome == nome_exibido:
            return chave
    raise ValueError(f"Atributo desconhecido: {nome_exibido}")
