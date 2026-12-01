"""
Aplicação FastAPI: adaptador de entrada HTTP do hexágono.

Monta as rotas, configura CORS e traduz as exceções de domínio para códigos HTTP,
de modo que os casos de uso nunca precisem conhecer HTTP.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.config import CORS_ORIGINS
from api.dependencies import ao_encerrar
from api.routes import api_router
from src.domain.exceptions import AcessoNegado, DadosInvalidos, RecursoNaoEncontrado


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    """Executa limpezas ao desligar o servidor (ex.: fechar conexões com o banco)."""
    yield
    for encerrar in ao_encerrar:
        encerrar()


app = FastAPI(
    lifespan=ciclo_de_vida,
    title="RPG - Ficha Digital D&D 5e",
    version="1.0.0",
    description="API para gerenciar personagens e mesas de D&D 5e. Autentique em `/api/v1/auth/login` "
                "e envie o token no cabeçalho `Authorization: Bearer <token>`.",
)

if CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=CORS_ORIGINS,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router)


# Adaptador de entrada traduz exceções de domínio em HTTP, no formato do FastAPI: {"detail": "..."}
@app.exception_handler(DadosInvalidos)
def dados_invalidos(request: Request, exc: DadosInvalidos):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(AcessoNegado)
def acesso_negado(request: Request, exc: AcessoNegado):
    return JSONResponse(status_code=403, content={"detail": str(exc) or "Permissão negada."})


@app.exception_handler(RecursoNaoEncontrado)
def nao_encontrado(request: Request, exc: RecursoNaoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(exc) or "Não encontrado."})


@app.get("/health", tags=["infra"])
def health():
    """Verificação simples de que o servidor está no ar (útil para hospedagem e monitoramento)."""
    return {"status": "ok"}
