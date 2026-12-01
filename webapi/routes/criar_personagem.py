from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from src.domain.models import Usuario
from webapi.dependencies import classe_repository, exigir_usuario, gerenciar_personagem_uc, raca_repository, templates

router = APIRouter()


def _render_form(request: Request, erro: str = None, status_code: int = 200):
    return templates.TemplateResponse(
        request,
        "criar_personagem.html",
        {
            "erro": erro,
            "racas": raca_repository.get_all_raca_names(),
            "classes": classe_repository.get_all_classe_names(),
        },
        status_code=status_code,
    )


@router.get("/criar_personagem", response_class=HTMLResponse)
def criar_personagem_form(request: Request, usuario: Usuario = Depends(exigir_usuario)):
    return _render_form(request)


@router.post("/criar_personagem", response_class=HTMLResponse)
def criar_personagem_submit(
    request: Request,
    usuario: Usuario = Depends(exigir_usuario),
    nome: str = Form(..., max_length=60),
    raca_nome: str = Form(...),
    classe_nome: str = Form(...),
    nivel: int = Form(1),
    forca: int = Form(10),
    destreza: int = Form(10),
    constituicao: int = Form(10),
    inteligencia: int = Form(10),
    sabedoria: int = Form(10),
    carisma: int = Form(10),
):
    dados = {
        "nome": nome,
        "jogador": usuario.id,
        "raca_nome": raca_nome,
        "classe_nome": classe_nome,
        "nivel": nivel,
        # Atributos base: os bônus raciais são aplicados pelo caso de uso
        "forca": forca,
        "destreza": destreza,
        "constituicao": constituicao,
        "inteligencia": inteligencia,
        "sabedoria": sabedoria,
        "carisma": carisma,
    }
    try:
        gerenciar_personagem_uc.criar_personagem(dados)
    except ValueError as e:
        return _render_form(request, erro=str(e), status_code=400)
    return RedirectResponse(url="/user_page", status_code=303)
