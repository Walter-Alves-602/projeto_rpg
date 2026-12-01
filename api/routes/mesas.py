from typing import List

from fastapi import APIRouter, Depends, Response, status

from api.dependencies import gerenciar_mesa_uc, usuario_atual
from api.schemas import (AdicionarPersonagemMesaIn, AdicionarUsuarioMesaIn, ErroOut, MesaCriarIn, MesaDetalheOut,
                         MesaResumoOut, PersonagemResumoOut, UsuarioMesaOut)
from src.domain.models import Usuario

router = APIRouter(
    prefix="/mesas",
    tags=["mesas"],
    responses={401: {"model": ErroOut}, 403: {"model": ErroOut}, 404: {"model": ErroOut}},
)


def _detalhe(mesa_id: str, usuario: Usuario) -> MesaDetalheOut:
    d = gerenciar_mesa_uc.obter_detalhes_mesa(mesa_id, usuario.id)
    mesa = d["mesa"]
    return MesaDetalheOut(
        id=mesa.id,
        nome=mesa.nome,
        descricao=mesa.descricao,
        eh_mestre=d["eh_mestre"],
        mestres=[UsuarioMesaOut(id=u.id, username=u.username) for u in d["mestres"]],
        jogadores=[UsuarioMesaOut(id=u.id, username=u.username) for u in d["jogadores"]],
        personagens=[PersonagemResumoOut.model_validate(p) for p in d["personagens"]],
    )


@router.get("", response_model=List[MesaResumoOut])
def listar_minhas_mesas(usuario: Usuario = Depends(usuario_atual)):
    return [
        MesaResumoOut(id=m.id, nome=m.nome, descricao=m.descricao, eh_mestre=usuario.id in m.mestres)
        for m in gerenciar_mesa_uc.listar_mesas_do_usuario(usuario.id)
    ]


@router.post("", response_model=MesaDetalheOut, status_code=status.HTTP_201_CREATED)
def criar_mesa(dados: MesaCriarIn, usuario: Usuario = Depends(usuario_atual)):
    """Apenas usuários com papel de mestre podem criar mesas."""
    mesa = gerenciar_mesa_uc.criar_mesa(dados.nome, dados.descricao, usuario.id)
    return _detalhe(mesa.id, usuario)


@router.get("/{mesa_id}", response_model=MesaDetalheOut)
def obter_mesa(mesa_id: str, usuario: Usuario = Depends(usuario_atual)):
    return _detalhe(mesa_id, usuario)


@router.post("/{mesa_id}/usuarios", response_model=MesaDetalheOut, status_code=status.HTTP_201_CREATED)
def adicionar_usuario(mesa_id: str, dados: AdicionarUsuarioMesaIn, usuario: Usuario = Depends(usuario_atual)):
    gerenciar_mesa_uc.adicionar_usuario(mesa_id, dados.username, usuario.id, dados.papel)
    return _detalhe(mesa_id, usuario)


@router.delete("/{mesa_id}/usuarios/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_usuario(mesa_id: str, usuario_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Remove o usuário e os personagens dele da mesa."""
    gerenciar_mesa_uc.remover_usuario(mesa_id, usuario_id, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{mesa_id}/personagens", response_model=MesaDetalheOut, status_code=status.HTTP_201_CREATED)
def adicionar_personagem(mesa_id: str, dados: AdicionarPersonagemMesaIn, usuario: Usuario = Depends(usuario_atual)):
    gerenciar_mesa_uc.adicionar_personagem_a_mesa(mesa_id, dados.personagem_id, usuario.id)
    return _detalhe(mesa_id, usuario)


@router.delete("/{mesa_id}/personagens/{personagem_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_personagem(mesa_id: str, personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    gerenciar_mesa_uc.remover_personagem_da_mesa(mesa_id, personagem_id, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
