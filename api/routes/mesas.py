"""Rotas das mesas de jogo. Todas exigem login; as regras de permissão ficam no caso de uso."""
from typing import List

from fastapi import APIRouter, Depends, Response, status

from api.dependencies import gerenciar_mesa_uc, usuario_atual
from api.mappers import mesa_detalhe_out
from api.schemas import (AdicionarPersonagemMesaIn, AdicionarUsuarioMesaIn, ErroOut, MesaCriarIn, MesaDetalheOut,
                         MesaResumoOut)
from src.domain.models import Usuario

router = APIRouter(
    prefix="/mesas",
    tags=["mesas"],
    responses={401: {"model": ErroOut}, 403: {"model": ErroOut}, 404: {"model": ErroOut}},
)


@router.get("", response_model=List[MesaResumoOut])
def listar_minhas_mesas(usuario: Usuario = Depends(usuario_atual)):
    """Mesas em que o usuário é mestre ou jogador."""
    return [
        MesaResumoOut(id=m.id, nome=m.nome, descricao=m.descricao, eh_mestre=m.eh_mestre(usuario.id))
        for m in gerenciar_mesa_uc.listar_mesas_do_usuario(usuario.id)
    ]


@router.post("", response_model=MesaDetalheOut, status_code=status.HTTP_201_CREATED)
def criar_mesa(dados: MesaCriarIn, usuario: Usuario = Depends(usuario_atual)):
    """Apenas usuários com papel de mestre podem criar mesas."""
    return mesa_detalhe_out(gerenciar_mesa_uc.criar_mesa(dados.nome, dados.descricao, usuario.id))


@router.get("/{mesa_id}", response_model=MesaDetalheOut)
def obter_mesa(mesa_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Detalhes da mesa. Só para membros."""
    return mesa_detalhe_out(gerenciar_mesa_uc.obter_detalhes_mesa(mesa_id, usuario.id))


@router.post("/{mesa_id}/usuarios", response_model=MesaDetalheOut, status_code=status.HTTP_201_CREATED)
def adicionar_usuario(mesa_id: str, dados: AdicionarUsuarioMesaIn, usuario: Usuario = Depends(usuario_atual)):
    """Adiciona um usuário pelo username. Só mestres da mesa."""
    return mesa_detalhe_out(gerenciar_mesa_uc.adicionar_usuario(mesa_id, dados.username, usuario.id, dados.papel))


@router.delete("/{mesa_id}/usuarios/{usuario_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_usuario(mesa_id: str, usuario_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Remove o usuário e os personagens dele da mesa."""
    gerenciar_mesa_uc.remover_usuario(mesa_id, usuario_id, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{mesa_id}/personagens", response_model=MesaDetalheOut, status_code=status.HTTP_201_CREATED)
def adicionar_personagem(mesa_id: str, dados: AdicionarPersonagemMesaIn, usuario: Usuario = Depends(usuario_atual)):
    """O dono adiciona o próprio personagem a uma mesa da qual participa."""
    return mesa_detalhe_out(gerenciar_mesa_uc.adicionar_personagem(mesa_id, dados.personagem_id, usuario.id))


@router.delete("/{mesa_id}/personagens/{personagem_id}", status_code=status.HTTP_204_NO_CONTENT)
def remover_personagem(mesa_id: str, personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Remove o personagem da mesa (não o exclui). Permitido ao dono ou a um mestre da mesa."""
    gerenciar_mesa_uc.remover_personagem(mesa_id, personagem_id, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
