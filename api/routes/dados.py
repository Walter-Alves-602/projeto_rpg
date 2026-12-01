from fastapi import APIRouter, HTTPException

from api.schemas import ErroOut, RolagemIn, RolagemOut
from src.domain.services import DiceRoller

router = APIRouter(prefix="/dados", tags=["dados"])

MAX_DADOS, MAX_LADOS = 100, 1000


@router.post("/rolar", response_model=RolagemOut, responses={422: {"model": ErroOut}})
def rolar(dados: RolagemIn):
    """Rola dados pela notação (ex.: `1d20+5`, `2d6`, `d8-1`) e devolve cada dado e o total."""
    try:
        num_dados, lados, _ = DiceRoller.parse_notation(dados.notacao)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    if num_dados > MAX_DADOS or lados > MAX_LADOS:
        raise HTTPException(status_code=422, detail=f"Máximo de {MAX_DADOS} dados de até {MAX_LADOS} lados.")
    resultado = DiceRoller.roll_detailed(dados.notacao)
    return RolagemOut(**vars(resultado))
