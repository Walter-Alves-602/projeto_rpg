"""
Rotas da ficha de personagem. Todas exigem login (token Bearer).

Toda rota que altera a ficha devolve a ficha COMPLETA atualizada, para o app só
substituir o estado local, sem precisar fazer outro GET.
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, Response, status

from api.dependencies import gerenciar_personagem_uc, usuario_atual
from api.mappers import ficha_out, previa_subir_nivel_out, subir_nivel_out
from api.schemas import (AlterarMoedasIn, AlterarPVIn, AprenderMagiaIn, ConjurarMagiaIn, DescansoIn, ErroOut,
                         FichaOut, HabilidadeExtraIn, ItemInventarioAtualizarIn, ItemInventarioIn,
                         PersonagemAtualizarIn, PersonagemCriarIn, PersonagemResumoOut, PreviaSubirNivelOut,
                         PVTemporarioIn, SubirNivelIn, SubirNivelOut)
from src.application.dto import AlteracoesPersonagem, DadosNovoPersonagem
from src.domain.models import Moedas, Usuario

router = APIRouter(
    prefix="/personagens",
    tags=["personagens"],
    responses={401: {"model": ErroOut}, 403: {"model": ErroOut}, 404: {"model": ErroOut}},
)


@router.get("", response_model=List[PersonagemResumoOut])
def listar_meus_personagens(usuario: Usuario = Depends(usuario_atual)):
    """Resumo dos personagens do usuário."""
    return gerenciar_personagem_uc.listar_personagens_por_jogador(usuario.id)


@router.post("", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def criar_personagem(dados: PersonagemCriarIn, usuario: Usuario = Depends(usuario_atual)):
    """Atributos informados são os BASE; o servidor aplica os bônus raciais e calcula PV."""
    ficha = gerenciar_personagem_uc.criar_personagem(DadosNovoPersonagem(**dados.model_dump()), usuario.id)
    return ficha_out(ficha)


@router.get("/{personagem_id}", response_model=FichaOut)
def obter_ficha(personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Ficha completa com valores calculados. Dono ou membros de uma mesa em comum."""
    return ficha_out(gerenciar_personagem_uc.obter_ficha(personagem_id, usuario.id))


@router.patch("/{personagem_id}", response_model=FichaOut)
def atualizar_personagem(personagem_id: str, dados: PersonagemAtualizarIn, usuario: Usuario = Depends(usuario_atual)):
    """Atualização parcial: envie só os campos que mudaram. Campos fora da lista são recusados (422)."""
    campos = dados.model_dump(exclude_unset=True, exclude_none=True)
    if "moedas" in campos:
        campos["moedas"] = Moedas(**campos["moedas"])  # schema da API -> objeto de domínio
    alteracoes = AlteracoesPersonagem(**campos)
    return ficha_out(gerenciar_personagem_uc.atualizar_personagem(personagem_id, usuario.id, alteracoes))


@router.post("/{personagem_id}/pv", response_model=FichaOut)
def alterar_pontos_de_vida(personagem_id: str, dados: AlterarPVIn, usuario: Usuario = Depends(usuario_atual)):
    """Dano (delta negativo) ou cura (delta positivo), limitado entre 0 e o PV máximo."""
    return ficha_out(gerenciar_personagem_uc.alterar_pontos_de_vida(personagem_id, usuario.id, dados.delta))


@router.post("/{personagem_id}/pv-temporario", response_model=FichaOut)
def receber_pv_temporario(personagem_id: str, dados: PVTemporarioIn, usuario: Usuario = Depends(usuario_atual)):
    """Concede PV temporário. Não acumula: fica o maior entre o atual e o novo."""
    return ficha_out(gerenciar_personagem_uc.receber_pontos_de_vida_temporarios(personagem_id, usuario.id, dados.valor))


@router.get("/{personagem_id}/subir-nivel/previa", response_model=PreviaSubirNivelOut)
def previa_subir_nivel(personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Mostra o que muda ao subir de nível (PV, características, espaços de magia) sem salvar nada."""
    return previa_subir_nivel_out(gerenciar_personagem_uc.previa_subir_nivel(personagem_id, usuario.id))


@router.post("/{personagem_id}/subir-nivel", response_model=SubirNivelOut)
def subir_nivel(
    personagem_id: str, dados: Optional[SubirNivelIn] = None, usuario: Usuario = Depends(usuario_atual)
):
    """Sobe um nível e informa o PV ganho e as novas características. Sem corpo, usa o método 'media'."""
    metodo = dados.metodo if dados else "media"
    return subir_nivel_out(gerenciar_personagem_uc.subir_nivel(personagem_id, usuario.id, metodo))


@router.post("/{personagem_id}/descanso", response_model=FichaOut)
def descansar(personagem_id: str, dados: DescansoIn, usuario: Usuario = Depends(usuario_atual)):
    """Curto: recupera espaços de pacto (Bruxo). Longo: recupera PV e todos os espaços, zera PV temporário."""
    return ficha_out(gerenciar_personagem_uc.descansar(personagem_id, usuario.id, dados.tipo))


@router.post("/{personagem_id}/magias", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def aprender_magia(personagem_id: str, dados: AprenderMagiaIn, usuario: Usuario = Depends(usuario_atual)):
    """A magia precisa estar na lista da classe e ser de um círculo que o personagem já conjura."""
    return ficha_out(gerenciar_personagem_uc.aprender_magia(personagem_id, usuario.id, dados.nome))


@router.delete("/{personagem_id}/magias/{nome}", response_model=FichaOut)
def esquecer_magia(personagem_id: str, nome: str, usuario: Usuario = Depends(usuario_atual)):
    """Remove a magia das conhecidas."""
    return ficha_out(gerenciar_personagem_uc.esquecer_magia(personagem_id, usuario.id, nome))


@router.post("/{personagem_id}/magias/conjurar", response_model=FichaOut)
def conjurar_magia(personagem_id: str, dados: ConjurarMagiaIn, usuario: Usuario = Depends(usuario_atual)):
    """Gasta um espaço do círculo informado (ou do círculo da magia). Truques não gastam espaço."""
    return ficha_out(gerenciar_personagem_uc.conjurar_magia(personagem_id, usuario.id, dados.nome, dados.circulo))


@router.post("/{personagem_id}/inventario", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def adicionar_item(personagem_id: str, dados: ItemInventarioIn, usuario: Usuario = Depends(usuario_atual)):
    """Adiciona um item à mochila. Só uma armadura e um escudo podem estar equipados ao mesmo tempo."""
    return ficha_out(gerenciar_personagem_uc.adicionar_item(personagem_id, usuario.id, dados.model_dump()))


@router.patch("/{personagem_id}/inventario/{item_id}", response_model=FichaOut)
def atualizar_item(
    personagem_id: str, item_id: str, dados: ItemInventarioAtualizarIn, usuario: Usuario = Depends(usuario_atual)
):
    """Atualiza um item (ex.: equipar/desequipar, mudar quantidade). A CA é recalculada na ficha devolvida."""
    alteracoes = dados.model_dump(exclude_unset=True)
    return ficha_out(gerenciar_personagem_uc.atualizar_item(personagem_id, usuario.id, item_id, alteracoes))


@router.delete("/{personagem_id}/inventario/{item_id}", response_model=FichaOut)
def remover_item(personagem_id: str, item_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Remove o item da mochila."""
    return ficha_out(gerenciar_personagem_uc.remover_item(personagem_id, usuario.id, item_id))


@router.post("/{personagem_id}/moedas", response_model=FichaOut)
def alterar_moedas(personagem_id: str, dados: AlterarMoedasIn, usuario: Usuario = Depends(usuario_atual)):
    """Ganho ou gasto de moedas (ex.: {"po": -15}). Responde 400 se faltar dinheiro."""
    deltas = {tipo: valor for tipo, valor in dados.model_dump().items() if valor}
    return ficha_out(gerenciar_personagem_uc.alterar_moedas(personagem_id, usuario.id, deltas))


@router.delete("/{personagem_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_personagem(personagem_id: str, usuario: Usuario = Depends(usuario_atual)):
    """Exclui definitivamente. Só o dono."""
    gerenciar_personagem_uc.excluir_personagem(personagem_id, usuario.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{personagem_id}/habilidades", response_model=FichaOut, status_code=status.HTTP_201_CREATED)
def adicionar_habilidade_extra(
    personagem_id: str, dados: HabilidadeExtraIn, usuario: Usuario = Depends(usuario_atual)
):
    """Adiciona uma habilidade personalizada (talento, item mágico...)."""
    ficha = gerenciar_personagem_uc.adicionar_habilidade_extra(personagem_id, usuario.id, dados.nome, dados.descricao)
    return ficha_out(ficha)


@router.delete("/{personagem_id}/habilidades/{nome}", response_model=FichaOut)
def remover_habilidade_extra(personagem_id: str, nome: str, usuario: Usuario = Depends(usuario_atual)):
    """Remove uma habilidade extra pelo nome (sem diferenciar maiúsculas)."""
    return ficha_out(gerenciar_personagem_uc.remover_habilidade_extra(personagem_id, usuario.id, nome))
