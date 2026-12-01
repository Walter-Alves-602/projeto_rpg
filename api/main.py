from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.config import CORS_ORIGINS
from api.routes import api_router
from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado

app = FastAPI(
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


# Erros de domínio viram respostas JSON no mesmo formato do FastAPI: {"detail": "..."}
@app.exception_handler(DadosInvalidos)
def dados_invalidos(request: Request, exc: DadosInvalidos):
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(PermissionError)
def permissao_negada(request: Request, exc: PermissionError):
    return JSONResponse(status_code=403, content={"detail": str(exc) or "Permissão negada."})


@app.exception_handler(RecursoNaoEncontrado)
def nao_encontrado(request: Request, exc: RecursoNaoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(exc) or "Não encontrado."})


@app.get("/health", tags=["infra"])
def health():
    return {"status": "ok"}
