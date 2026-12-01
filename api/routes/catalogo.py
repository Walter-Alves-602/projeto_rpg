"""Dados de referência das regras (públicos, sem login) para montar telas de criação de personagem."""
from typing import List

from fastapi import APIRouter, HTTPException

from api.dependencies import classe_repository, pericia_repository, raca_repository
from api.schemas import ClasseOut, PericiaCatalogoOut, RacaOut

router = APIRouter(prefix="/catalogo", tags=["catalogo"])


def _raca(nome: str) -> RacaOut:
    dados = raca_repository.get_raca(nome)
    return RacaOut(
        nome=nome,
        atributos=dados.get("atributos", {}),
        deslocamento=float(dados.get("deslocamento", 9)),
        linguas=dados.get("linguas", []),
        habilidades_raciais=dados.get("habilidades_raciais", []),
    )


def _classe(nome: str) -> ClasseOut:
    dados = classe_repository.get_classe(nome)
    return ClasseOut(
        nome=nome,
        dado_de_vida=dados.get("dado_de_vida", "1d8"),
        quantidade_de_pericias=dados.get("quantidade_de_pericias", 0),
        pericias_disponiveis=dados.get("pericias_disponiveis", []),
        testes_de_resistencia=dados.get("testes_de_resistencia", []),
        proficiencias_armas=dados.get("proficiencias_armas", []),
        proficiencias_armaduras=dados.get("proficiencias_armaduras", []),
    )


@router.get("/racas", response_model=List[RacaOut])
def listar_racas():
    return [_raca(nome) for nome in raca_repository.get_all_raca_names()]


@router.get("/classes", response_model=List[ClasseOut])
def listar_classes():
    return [_classe(nome) for nome in classe_repository.get_all_classe_names()]


@router.get("/classes/{nome}", response_model=ClasseOut)
def obter_classe(nome: str):
    if not classe_repository.get_classe(nome):
        raise HTTPException(status_code=404, detail="Classe não encontrada.")
    return _classe(nome)


@router.get("/pericias", response_model=List[PericiaCatalogoOut])
def listar_pericias():
    return [PericiaCatalogoOut(nome=n, atributo=a) for n, a in sorted(pericia_repository.get_all().items())]
