"""
Garante as regras de dependência da arquitetura hexagonal analisando os imports do código.

    api (adaptador de entrada) ──▶ application ──▶ domain ◀── infrastructure (adaptadores de saída)

Se alguém importar, por exemplo, o SQLite dentro do domínio, este teste falha.
"""
import ast
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[2]

# camada -> prefixos de módulos que ela NÃO pode importar
PROIBIDOS = {
    "src/domain": [
        "src.application", "src.infrastructure", "api",
        "fastapi", "starlette", "sqlite3", "psycopg", "psycopg_pool", "bcrypt", "jwt",
    ],
    "src/application": [
        "src.infrastructure", "api",
        "fastapi", "starlette", "sqlite3", "psycopg", "psycopg_pool", "bcrypt", "jwt",
    ],
    "src/infrastructure": ["src.application", "api", "fastapi", "starlette"],
}


def _imports(arquivo: Path):
    arvore = ast.parse(arquivo.read_text(encoding="utf-8"))
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            for alias in no.names:
                yield alias.name
        elif isinstance(no, ast.ImportFrom) and no.module and no.level == 0:
            yield no.module


def _violacoes(camada: str):
    for arquivo in sorted((RAIZ / camada).rglob("*.py")):
        for modulo in _imports(arquivo):
            for proibido in PROIBIDOS[camada]:
                if modulo == proibido or modulo.startswith(proibido + "."):
                    yield f"{arquivo.relative_to(RAIZ)} importa {modulo}"


@pytest.mark.parametrize("camada", list(PROIBIDOS))
def test_regras_de_dependencia(camada):
    violacoes = list(_violacoes(camada))
    assert not violacoes, "Violações da arquitetura:\n" + "\n".join(violacoes)


def test_api_so_usa_casos_de_uso_e_nao_adaptadores_de_saida():
    """As rotas (adaptador de entrada) não podem falar direto com repositórios ou serviços de infraestrutura."""
    violacoes = [
        f"{arquivo.relative_to(RAIZ)} importa {modulo}"
        for arquivo in sorted((RAIZ / "api" / "routes").rglob("*.py"))
        for modulo in _imports(arquivo)
        if modulo.startswith(("src.infrastructure", "src.domain.ports", "src.domain.services"))
    ]
    assert not violacoes, "\n".join(violacoes)
