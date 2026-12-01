"""
Casos de uso = portas de entrada (driving ports) do hexágono.

Cada classe expõe as operações que um adaptador de entrada (API REST, CLI, testes)
pode acionar. Elas dependem apenas do domínio e das portas de saída.
"""
from .autenticacao_use_case import AutenticacaoUseCase
from .catalogo_use_case import CatalogoUseCase
from .gerenciar_mesa_use_case import GerenciarMesaUseCase
from .gerenciar_personagem_use_case import GerenciarPersonagemUseCase
from .rolar_dados_use_case import RolarDadosUseCase

__all__ = [
    "AutenticacaoUseCase",
    "CatalogoUseCase",
    "GerenciarMesaUseCase",
    "GerenciarPersonagemUseCase",
    "RolarDadosUseCase",
]
