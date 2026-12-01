from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from src.domain.models import Usuario
from webapi.dependencies import exigir_usuario, gerenciar_mesa_uc, templates
from webapi.routes.utils import pagina_erro

router = APIRouter()


def _render_mesa(request: Request, mesa_id: str, usuario: Usuario, erro: Optional[str] = None, status_code: int = 200):
    detalhes = gerenciar_mesa_uc.obter_detalhes_mesa(mesa_id, usuario.id)
    contexto = {
        **detalhes,
        "usuario_id": usuario.id,
        "erro": erro,
        # Dono do personagem ou mestre da mesa podem removê-lo
        "removiveis": {
            p.id for p in detalhes["personagens"] if detalhes["eh_mestre"] or p.jogador == usuario.id
        },
    }
    return templates.TemplateResponse(request, "mesa_page.html", contexto, status_code=status_code)


def _voltar_para_mesa(mesa_id: str) -> RedirectResponse:
    return RedirectResponse(url=f"/mesa/{mesa_id}", status_code=303)


@router.post("/mesa")
def criar_mesa(
    usuario: Usuario = Depends(exigir_usuario),
    nome: str = Form(..., max_length=60),
    descricao: str = Form("", max_length=300),
):
    try:
        mesa = gerenciar_mesa_uc.criar_mesa(nome, descricao, usuario.id)
    except ValueError as e:
        return pagina_erro(str(e), 400)
    return _voltar_para_mesa(mesa.id)


@router.get("/mesa/{mesa_id}", response_class=HTMLResponse)
def mesa_page(request: Request, mesa_id: str, usuario: Usuario = Depends(exigir_usuario)):
    return _render_mesa(request, mesa_id, usuario)


@router.post("/mesa/{mesa_id}/adicionar_personagem")
def adicionar_personagem_mesa(
    request: Request, mesa_id: str, personagem_id: str = Form(...), usuario: Usuario = Depends(exigir_usuario)
):
    gerenciar_mesa_uc.adicionar_personagem_a_mesa(mesa_id, personagem_id, usuario.id)
    return _voltar_para_mesa(mesa_id)


@router.post("/mesa/{mesa_id}/adicionar_usuario", response_class=HTMLResponse)
def adicionar_usuario_mesa(
    request: Request, mesa_id: str, username: str = Form(...), usuario: Usuario = Depends(exigir_usuario)
):
    try:
        gerenciar_mesa_uc.adicionar_usuario(mesa_id, username, usuario.id)
    except ValueError as e:
        return _render_mesa(request, mesa_id, usuario, erro=str(e), status_code=400)
    return _voltar_para_mesa(mesa_id)


@router.post("/mesa/{mesa_id}/remover_usuario/{usuario_remover_id}")
def remover_usuario_mesa(
    request: Request, mesa_id: str, usuario_remover_id: str, usuario: Usuario = Depends(exigir_usuario)
):
    try:
        gerenciar_mesa_uc.remover_usuario(mesa_id, usuario_remover_id, usuario.id)
    except ValueError as e:
        return _render_mesa(request, mesa_id, usuario, erro=str(e), status_code=400)
    return _voltar_para_mesa(mesa_id)


@router.post("/mesa/{mesa_id}/remover_personagem/{personagem_id}")
def remover_personagem_mesa(
    request: Request, mesa_id: str, personagem_id: str, usuario: Usuario = Depends(exigir_usuario)
):
    gerenciar_mesa_uc.remover_personagem_da_mesa(mesa_id, personagem_id, usuario.id)
    return _voltar_para_mesa(mesa_id)
