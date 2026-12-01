"""Adaptadores de saída que leem os dados estáticos das regras (Livro do Jogador)."""
from .armas_adapter import ArmaFileAdapter
from .classes_adapter import ClasseFileAdapter
from .habilidades_raciais_file_adapter import HabilidadesRaciaisFileAdapter
from .magias_adapter import MagiasFileAdapter
from .pericias_adapter import PericiasFileAdapter
from .racas_adapter import RacaFileAdapter

__all__ = [
    "ArmaFileAdapter",
    "ClasseFileAdapter",
    "HabilidadesRaciaisFileAdapter",
    "MagiasFileAdapter",
    "PericiasFileAdapter",
    "RacaFileAdapter",
]
