from fastapi import APIRouter

from . import auth, catalogo, dados, mesas, personagens

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(catalogo.router)
api_router.include_router(personagens.router)
api_router.include_router(mesas.router)
api_router.include_router(dados.router)

__all__ = ["api_router"]
