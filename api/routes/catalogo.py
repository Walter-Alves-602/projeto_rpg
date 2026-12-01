"""Dados de referência das regras (públicos, sem login) para montar telas de criação de personagem."""
from typing import List, Optional

from fastapi import APIRouter, Query

from api.dependencies import catalogo_uc
from api.mappers import classe_out, magia_out, raca_out
from api.schemas import ClasseOut, ErroOut, MagiaOut, PericiaCatalogoOut, RacaOut

router = APIRouter(prefix="/catalogo", tags=["catalogo"])


@router.get("/racas", response_model=List[RacaOut])
def listar_racas():
    """Raças com bônus de atributo, deslocamento, idiomas e habilidades."""
    return [raca_out(r) for r in catalogo_uc.listar_racas()]


@router.get("/classes", response_model=List[ClasseOut])
def listar_classes():
    """Classes com dado de vida, perícias, proficiências, conjuração e características por nível."""
    return [classe_out(c) for c in catalogo_uc.listar_classes()]


@router.get("/classes/{nome}", response_model=ClasseOut, responses={404: {"model": ErroOut}})
def obter_classe(nome: str):
    """Uma classe pelo nome exato (ex.: `Mago`)."""
    return classe_out(catalogo_uc.obter_classe(nome))


@router.get("/pericias", response_model=List[PericiaCatalogoOut])
def listar_pericias():
    """As 18 perícias e o atributo de cada uma."""
    return [PericiaCatalogoOut(nome=p.nome, atributo=p.atributo) for p in catalogo_uc.listar_pericias()]


@router.get("/magias", response_model=List[MagiaOut])
def listar_magias(
    classe: Optional[str] = Query(None, description="Só magias que esta classe pode aprender"),
    nivel: Optional[int] = Query(None, ge=0, le=9, description="Círculo; 0 = truques"),
):
    """Catálogo de magias, com filtros opcionais."""
    return [magia_out(m) for m in catalogo_uc.listar_magias(classe=classe, nivel=nivel)]


@router.get("/magias/{nome}", response_model=MagiaOut, responses={404: {"model": ErroOut}})
def obter_magia(nome: str):
    """Uma magia pelo nome exato (ex.: `Bola de Fogo`)."""
    return magia_out(catalogo_uc.obter_magia(nome))
