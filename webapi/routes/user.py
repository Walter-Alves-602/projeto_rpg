from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from src.domain.models import Usuario
from webapi.dependencies import exigir_usuario, gerenciar_mesa_uc, gerenciar_personagem_uc, templates, usuario_repository

router = APIRouter()


@router.get("/user_page", response_class=HTMLResponse)
def user_page(request: Request, usuario: Usuario = Depends(exigir_usuario)):
    mesas = []
    for m in gerenciar_mesa_uc.listar_mesas_do_usuario(usuario.id):
        criador = usuario_repository.buscar_por_id(m.mestres[0]) if m.mestres else None
        mesas.append({
            "id": m.id,
            "nome": m.nome,
            "descricao": m.descricao,
            "criador": criador.username if criador else "-",
        })
    personagens = [
        {"id": p.id, "nome": p.nome, "nivel": p.nivel, "raca": p.raca_nome, "classe": p.classe_nome}
        for p in gerenciar_personagem_uc.listar_personagens_por_jogador(usuario.id)
    ]
    return templates.TemplateResponse(
        request,
        "user_page.html",
        {"username": usuario.username, "papel": usuario.papel.value, "mesas": mesas, "personagens": personagens},
    )
