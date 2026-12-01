"""Rota de rolagem de dados avulsa (pública)."""
from dataclasses import asdict

from fastapi import APIRouter

from api.dependencies import rolar_dados_uc
from api.schemas import ErroOut, RolagemIn, RolagemOut

router = APIRouter(prefix="/dados", tags=["dados"])


@router.post("/rolar", response_model=RolagemOut, responses={400: {"model": ErroOut}})
def rolar(dados: RolagemIn):
    """Rola dados pela notação (ex.: `1d20+5`, `2d6`, `d8-1`) e devolve cada dado e o total."""
    return RolagemOut(**asdict(rolar_dados_uc.rolar(dados.notacao)))
