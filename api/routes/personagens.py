from typing import List

from fastapi import APIRouter, Depends, Response, status

from api.dependencies import gerenciar_personagem_uc, usuario_atual
from api.schemas import (AlterarPVIn, ErroOut, FichaOut, HabilidadeExtraIn, PersonagemAtualizarIn,
                         PersonagemCriarIn, PersonagemResumoOut)
from src.domain.models import Personagem, Usuario

router = APIRouter(
    prefix="/personagens",
    tags=["personagens"],
    responses={401: {"model": ErroOut}, 403: {"model": ErroOut}, 404: {"model": ErroOut}},
)


def _ficha(personagem: Personagem, usuario: Usuario) -> FichaOut:
    return FichaOut(
        **gerenciar_personagem_uc.montar_ficha(personagem),
        pode_editar=gerenciar_personagem_uc.pode_editar(personagem, usuario.id),
    )


@router.get("", response_model=List[PersonagemResumoOut])
def listar_meus_personagens(usuario: Usuario = Depends(usuario_atual)):
    return gerenciar_personagem_uc.listar_personagens_por_jogador(usuario.id)


@router.post("", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def criar_personagem(dados: PersonagemCriarIn, usuario: Usuario = Depends(usuario_atual)):
    """Atributos informados são os BASE; o servidor aplica os bônus raciais e calcula PV."""
    personagem = gerenciar_personagem_uc.criar_personagem({**dados.model_dump(), "jogador": usuario.id})
    return _ficha(personagem, usuario)


@router.get("/{personagem_id}", response_model=FichaOut)
def obter_ficha(personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    personagem = gerenciar_personagem_uc.buscar_personagem_para_usuario(personagem_id, usuario.id)
    return _ficha(personagem, usuario)


@router.patch("/{personagem_id}", response_model=FichaOut)
def atualizar_personagem(personagem_id: str, dados: PersonagemAtualizarIn, usuario: Usuario = Depends(usuario_atual)):
    alteracoes = dados.model_dump(exclude_unset=True, exclude_none=True)
    personagem = gerenciar_personagem_uc.atualizar_personagem(personagem_id, usuario.id, alteracoes)
    return _ficha(personagem, usuario)


@router.post("/{personagem_id}/pv", response_model=FichaOut)
def alterar_pontos_de_vida(personagem_id: str, dados: AlterarPVIn, usuario: Usuario = Depends(usuario_atual)):
    """Dano (delta negativo) ou cura (delta positivo), limitado entre 0 e o PV máximo."""
    personagem = gerenciar_personagem_uc.alterar_pontos_de_vida(personagem_id, usuario.id, dados.delta)
    return _ficha(personagem, usuario)


@router.delete("/{personagem_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_personagem(personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    gerenciar_personagem_uc.deletar_personagem(personagem_id, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{personagem_id}/habilidades", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def adicionar_habilidade_extra(
    personagem_id: str, dados: HabilidadeExtraIn, usuario: Usuario = Depends(usuario_atual)
):
    personagem = gerenciar_personagem_uc.adicionar_habilidade_extra(
        personagem_id, dados.nome, dados.descricao, usuario.id
    )
    return _ficha(personagem, usuario)


@router.delete("/{personagem_id}/habilidades/{nome}", response_model=FichaOut)
def remover_habilidade_extra(personagem_id: str, nome: str, usuario: Usuario = Depends(usuario_atual)):
    personagem = gerenciar_personagem_uc.remover_habilidade_extra(personagem_id, nome, usuario.id)
    return _ficha(personagem, usuario)
