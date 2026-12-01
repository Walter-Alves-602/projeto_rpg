"""Modelos de armas. Preparados para o futuro inventário; ainda não usados pelos casos de uso."""
from typing import List, Optional


class Arma:
    """Arma do Livro do Jogador. `dano` usa notação de dados (ex.: "1d8")."""

    def __init__(
        self, nome: str, custo: str, dano: str, tipo_dano: str, peso: float, propriedades: Optional[List[str]] = None, marcial: bool = False
    ):
        self.nome = nome
        self.custo = custo
        self.dano = dano
        self.tipo_dano = tipo_dano
        self.peso = peso
        self.propriedades = propriedades if propriedades else []
        self.marcial = marcial

    def __str__(self):
        return f"{self.nome} ({self.dano} {self.tipo_dano})"


class ArmaCorpoACorpo(Arma):
    """Arma de combate corpo a corpo (espadas, machados...)."""

    def __init__(
        self, nome: str, custo: str, dano: str, tipo_dano: str, peso: float, propriedades: Optional[List[str]] = None, marcial: bool = False
    ):
        super().__init__(nome, custo, dano, tipo_dano, peso, propriedades, marcial)


class ArmaDeAtaqueDistancia(Arma):
    """Arma de ataque à distância; `alcance` no formato do livro (ex.: "24/96")."""

    def __init__(
        self,
        nome: str,
        custo: str,
        dano: str,
        tipo_dano: str,
        peso: float,
        alcance: str,
        municao: Optional[str] = None,
        propriedades: Optional[List[str]] = None,
        marcial: bool = False,
    ):
        super().__init__(nome, custo, dano, tipo_dano, peso, propriedades, marcial)
        self.alcance = alcance
        self.municao = municao
