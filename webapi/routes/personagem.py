import unicodedata

from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse

from src.domain.models import Personagem, Usuario
from src.domain.services import DiceRoller
from src.infrastructure.adapters.data_files.pericias_data import PERICIAS
from webapi.dependencies import exigir_usuario, gerenciar_personagem_uc, templates

router = APIRouter()


def _chave_atributo(nome: str) -> str:
    """'Inteligência' -> 'inteligencia', 'Força' -> 'forca'."""
    sem_acento = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode("ascii")
    return sem_acento.lower()


def _calcular_pericias(personagem: Personagem) -> list:
    mods = personagem.modificadores_atributo
    pericias = []
    for nome, atributo in sorted(PERICIAS.items()):
        proficiente = nome in personagem.pericias_escolhidas
        valor = mods[_chave_atributo(atributo)] + (personagem.bonus_proficiencia if proficiente else 0)
        pericias.append({"nome": nome, "valor": f"{valor:+d}", "proficiente": proficiente})
    return pericias


@router.get("/personagem/{personagem_id}", response_class=HTMLResponse)
def exibir_personagem(request: Request, personagem_id: str, usuario: Usuario = Depends(exigir_usuario)):
    personagem = gerenciar_personagem_uc.buscar_personagem_para_usuario(personagem_id, usuario.id)
    ficha = {
        "id": personagem.id,
        "nome": personagem.nome,
        "classe_nome": personagem.classe_nome,
        "nivel": personagem.nivel,
        "raca_nome": personagem.raca_nome,
        "bonus_proficiencia": personagem.bonus_proficiencia,
        **personagem.atributos,
        "pericias": _calcular_pericias(personagem),
        "pv_atual": personagem.pontos_de_vida_atual,
        "pv_max": personagem.pontos_de_vida_max,
        "ca": personagem.classe_armadura,
        "iniciativa": f"{personagem.iniciativa:+d}",
        "deslocamento": personagem.deslocamento,
        "magias": [],  # Ainda não há magias associadas ao personagem no modelo
        "inventario": personagem.inventario,
        "xp": personagem.pontos_de_experiencia,
        "habilidades": gerenciar_personagem_uc.obter_habilidades_com_descricao(personagem),
        "pode_editar": gerenciar_personagem_uc.pode_editar(personagem, usuario.id),
    }
    return templates.TemplateResponse(request, "personagem_page.html", {"personagem": ficha})


@router.get("/rolar_dado")
def rolar_dado_endpoint(lados: int = Query(..., ge=1, le=1000), quantidade: int = Query(1, ge=1, le=100)):
    resultado = DiceRoller.roll(lados, quantidade)
    return JSONResponse(content={"resultado": resultado})


@router.post("/personagem/{personagem_id}/adicionar_habilidade_extra")
def adicionar_habilidade_extra(
    personagem_id: str,
    usuario: Usuario = Depends(exigir_usuario),
    nome: str = Form(..., max_length=100),
    descricao: str = Form("", max_length=1000),
):
    try:
        gerenciar_personagem_uc.adicionar_habilidade_extra(personagem_id, nome, descricao, usuario.id)
    except ValueError as e:
        return JSONResponse(content={"erro": str(e)}, status_code=400)
    return JSONResponse(content={"msg": "Habilidade extra adicionada com sucesso."})
