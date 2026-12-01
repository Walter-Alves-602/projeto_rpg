from typing import List

from fastapi import APIRouter, Depends, Response, status

from api.dependencies import gerenciar_personagem_uc, usuario_atual
from api.mappers import ficha_out
from api.schemas import (AlterarPVIn, ErroOut, FichaOut, HabilidadeExtraIn, PersonagemAtualizarIn,
                         PersonagemCriarIn, PersonagemResumoOut)
from src.application.dto import AlteracoesPersonagem, DadosNovoPersonagem
from src.domain.models import Usuario

router = APIRouter(
    prefix="/personagens",
    tags=["personagens"],
    responses={401: {"model": ErroOut}, 403: {"model": ErroOut}, 404: {"model": ErroOut}},
)


@router.get("", response_model=List[PersonagemResumoOut])
def listar_meus_personagens(usuario: Usuario = Depends(usuario_atual)):
    return gerenciar_personagem_uc.listar_personagens_por_jogador(usuario.id)


@router.post("", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def criar_personagem(dados: PersonagemCriarIn, usuario: Usuario = Depends(usuario_atual)):
    """Atributos informados são os BASE; o servidor aplica os bônus raciais e calcula PV."""
    ficha = gerenciar_personagem_uc.criar_personagem(DadosNovoPersonagem(**dados.model_dump()), usuario.id)
    return ficha_out(ficha)


@router.get("/{personagem_id}", response_model=FichaOut)
def obter_ficha(personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    return ficha_out(gerenciar_personagem_uc.obter_ficha(personagem_id, usuario.id))


@router.patch("/{personagem_id}", response_model=FichaOut)
def atualizar_personagem(personagem_id: str, dados: PersonagemAtualizarIn, usuario: Usuario = Depends(usuario_atual)):
    alteracoes = AlteracoesPersonagem(**dados.model_dump(exclude_unset=True, exclude_none=True))
    return ficha_out(gerenciar_personagem_uc.atualizar_personagem(personagem_id, usuario.id, alteracoes))


@router.post("/{personagem_id}/pv", response_model=FichaOut)
def alterar_pontos_de_vida(personagem_id: str, dados: AlterarPVIn, usuario: Usuario = Depends(usuario_atual)):
    """Dano (delta negativo) ou cura (delta positivo), limitado entre 0 e o PV máximo."""
    return ficha_out(gerenciar_personagem_uc.alterar_pontos_de_vida(personagem_id, usuario.id, dados.delta))


@router.delete("/{personagem_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_personagem(personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    gerenciar_personagem_uc.excluir_personagem(personagem_id, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{personagem_id}/habilidades", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def adicionar_habilidade_extra(
    personagem_id: str, dados: HabilidadeExtraIn, usuario: Usuario = Depends(usuario_atual)
):
    ficha = gerenciar_personagem_uc.adicionar_habilidade_extra(personagem_id, usuario.id, dados.nome, dados.descricao)
    return ficha_out(ficha)


@router.delete("/{personagem_id}/habilidades/{nome}", response_model=FichaOut)
def remover_habilidade_extra(personagem_id: str, nome: str, usuario: Usuario = Depends(usuario_atual)):
    return ficha_out(gerenciar_personagem_uc.remover_habilidade_extra(personagem_id, usuario.id, nome))
