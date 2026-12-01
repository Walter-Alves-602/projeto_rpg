"""
Testes de unidade do núcleo (domínio + casos de uso).

Usam os adaptadores EM MEMÓRIA no lugar do SQLite e um hash falso no lugar do bcrypt:
o mesmo código dos casos de uso roda sem banco e sem HTTP, o que demonstra o
desacoplamento da arquitetura hexagonal.
"""
from dataclasses import dataclass

import pytest

from src.application.dto import DadosNovoPersonagem
from src.application.use_cases import (AutenticacaoUseCase, CatalogoUseCase, GerenciarMesaUseCase,
                                       GerenciarPersonagemUseCase, RolarDadosUseCase)
from src.domain.models import PapelUsuario
from src.domain.ports import HashSenhaPort
from src.infrastructure.adapters.data_files import (ClasseFileAdapter, HabilidadesRaciaisFileAdapter,
                                                    MagiasFileAdapter, PericiasFileAdapter, RacaFileAdapter)
from src.infrastructure.adapters.memory import (InMemoryMesaRepository, InMemoryPersonagemRepository,
                                                InMemoryUsuarioRepository)


class HashFalso(HashSenhaPort):
    """Dublê de teste: troca o bcrypt (lento) por uma transformação trivial."""

    def gerar_hash(self, senha: str) -> str:
        return f"hash::{senha}"

    def verificar(self, senha: str, hash_senha: str) -> bool:
        return hash_senha == f"hash::{senha}"


@dataclass
class App:
    auth: AutenticacaoUseCase
    catalogo: CatalogoUseCase
    dados: RolarDadosUseCase
    mesas: GerenciarMesaUseCase
    personagens: GerenciarPersonagemUseCase
    # Acesso direto ao repositório em memória, para preparar cenários difíceis de montar pela API pública
    repo_personagens: InMemoryPersonagemRepository


@pytest.fixture
def app() -> App:
    """Monta os casos de uso com adaptadores em memória (uma 'raiz de composição' de teste)."""
    mesas = InMemoryMesaRepository()
    usuarios = InMemoryUsuarioRepository(mesas)
    personagens = InMemoryPersonagemRepository(mesas)
    racas, classes, pericias = RacaFileAdapter(), ClasseFileAdapter(), PericiasFileAdapter()
    magias = MagiasFileAdapter()
    return App(
        auth=AutenticacaoUseCase(usuarios, HashFalso()),
        catalogo=CatalogoUseCase(racas, classes, pericias, magias),
        dados=RolarDadosUseCase(),
        mesas=GerenciarMesaUseCase(mesas, usuarios, personagens),
        personagens=GerenciarPersonagemUseCase(
            personagens, racas, classes, HabilidadesRaciaisFileAdapter(), pericias, magias, mesas
        ),
        repo_personagens=personagens,
    )


@pytest.fixture
def novo_usuario(app):
    contador = iter(range(1000))

    def _criar(papel: PapelUsuario = PapelUsuario.JOGADOR):
        return app.auth.registrar(f"{papel.value}{next(contador)}", "senha123", papel)
    return _criar


def dados_thorin(**extra) -> DadosNovoPersonagem:
    base = dict(nome="Thorin", raca_nome="Anão da Montanha", classe_nome="Guerreiro", nivel=1,
                forca=15, destreza=12, constituicao=14, inteligencia=8, sabedoria=10, carisma=10)
    base.update(extra)
    return DadosNovoPersonagem(**base)
