from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from src.domain.models import PapelUsuario
from webapi.dependencies import autenticacao_service, obter_usuario_logado, templates

router = APIRouter()


@router.get("/login", response_class=HTMLResponse)
def login_form(request: Request):
    if obter_usuario_logado(request):
        return RedirectResponse(url="/user_page", status_code=303)
    return templates.TemplateResponse(request, "login.html", {})


@router.post("/login", response_class=HTMLResponse)
def login_submit(request: Request, username: str = Form(...), password: str = Form(...)):
    user = autenticacao_service.autenticar_usuario(username, password)
    if not user:
        return templates.TemplateResponse(
            request, "login.html", {"error": "Usuário ou senha inválidos."}, status_code=401
        )
    request.session.clear()
    request.session["user_id"] = user.id
    return RedirectResponse(url="/user_page", status_code=303)


@router.get("/register", response_class=HTMLResponse)
def register_form(request: Request):
    return templates.TemplateResponse(request, "register.html", {})


@router.post("/register", response_class=HTMLResponse)
def register_submit(request: Request, username: str = Form(...), password: str = Form(...), role: str = Form(...)):
    try:
        papel = PapelUsuario[role.upper()]
    except KeyError:
        return templates.TemplateResponse(request, "register.html", {"error": "Papel inválido."}, status_code=400)
    try:
        novo_usuario = autenticacao_service.registrar_usuario(username, password, papel)
    except ValueError as e:
        return templates.TemplateResponse(request, "register.html", {"error": str(e)}, status_code=400)

    request.session.clear()
    request.session["user_id"] = novo_usuario.id
    return RedirectResponse(url="/user_page", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=303)
