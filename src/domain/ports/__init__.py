"""Portas de saída (driven ports): o que o núcleo precisa do mundo externo."""
from .arma_repository import ArmaRepositoryPort
from .classe_repository import ClasseRepositoryPort
from .habilidades_raciais_repository import HabilidadesRaciaisRepositoryPort
from .hash_senha import HashSenhaPort
from .magia_repository import MagiaRepositoryPort
from .mesa_repository import MesaRepositoryPort
from .pericia_repository import PericiaRepositoryPort
from .personagem_repository import PersonagemRepositoryPort
from .raca_repository import RacaRepositoryPort
from .usuario_repository import UsuarioRepositoryPort

__all__ = [
    "ArmaRepositoryPort",
    "ClasseRepositoryPort",
    "HabilidadesRaciaisRepositoryPort",
    "HashSenhaPort",
    "MagiaRepositoryPort",
    "MesaRepositoryPort",
    "PericiaRepositoryPort",
    "PersonagemRepositoryPort",
    "RacaRepositoryPort",
    "UsuarioRepositoryPort",
]
