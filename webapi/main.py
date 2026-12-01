import logging
import os
import secrets

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from src.domain.exceptions import RecursoNaoEncontrado
from webapi.dependencies import WEBAPI_DIR, NaoAutenticado
from webapi.routes import auth_router, criar_personagem_router, mesa_router, personagem_router, user_router
from webapi.routes.utils import pagina_erro

logger = logging.getLogger(__name__)

SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    SECRET_KEY = secrets.token_urlsafe(32)
    logger.warning("SECRET_KEY não definida: usando uma chave temporária (as sessões serão perdidas ao reiniciar).")

app = FastAPI(title="Gerenciador de Personagens D&D")
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="session",
    max_age=60 * 60 * 24,
    same_site="lax",
    https_only=os.environ.get("SESSION_HTTPS_ONLY", "false").lower() == "true",
)
app.mount("/static", StaticFiles(directory=str(WEBAPI_DIR / "static")), name="static")

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(mesa_router)
app.include_router(personagem_router)
app.include_router(criar_personagem_router)


@app.exception_handler(NaoAutenticado)
def redirecionar_para_login(request: Request, exc: NaoAutenticado):
    return RedirectResponse(url="/login", status_code=303)


@app.exception_handler(PermissionError)
def permissao_negada(request: Request, exc: PermissionError) -> HTMLResponse:
    return pagina_erro(str(exc) or "Permissão negada.", 403)


@app.exception_handler(RecursoNaoEncontrado)
def nao_encontrado(request: Request, exc: RecursoNaoEncontrado) -> HTMLResponse:
    return pagina_erro(str(exc) or "Não encontrado.", 404)


@app.get("/")
def raiz():
    return RedirectResponse(url="/user_page", status_code=303)
