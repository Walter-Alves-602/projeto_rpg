"""Dados de referência das regras (públicos, sem login) para montar telas de criação de personagem."""
from typing import List

from fastapi import APIRouter

from api.dependencies import catalogo_uc
from api.mappers import classe_out, raca_out
from api.schemas import ClasseOut, ErroOut, PericiaCatalogoOut, RacaOut

router = APIRouter(prefix="/catalogo", tags=["catalogo"])


@router.get("/racas", response_model=List[RacaOut])
def listar_racas():
    return [raca_out(r) for r in catalogo_uc.listar_racas()]


@router.get("/classes", response_model=List[ClasseOut])
def listar_classes():
    return [classe_out(c) for c in catalogo_uc.listar_classes()]


@router.get("/classes/{nome}", response_model=ClasseOut, responses={404: {"model": ErroOut}})
def obter_classe(nome: str):
    return classe_out(catalogo_uc.obter_classe(nome))


@router.get("/pericias", response_model=List[PericiaCatalogoOut])
def listar_pericias():
    return [PericiaCatalogoOut(nome=p.nome, atributo=p.atributo) for p in catalogo_uc.listar_pericias()]
