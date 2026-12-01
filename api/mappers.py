"""Tradução entre objetos do núcleo (entidades/DTOs) e os schemas JSON da API."""
from dataclasses import asdict

from api.schemas import (ClasseOut, FichaOut, HabilidadeOut, MesaDetalheOut, PericiaOut, PersonagemResumoOut,
                         RacaOut, UsuarioMesaOut)
from src.application.dto import DetalhesMesa, FichaPersonagem
from src.domain.models import Classe, Raca


def raca_out(raca: Raca) -> RacaOut:
    return RacaOut(
        nome=raca.nome,
        atributos=raca.bonus_atributos,
        deslocamento=raca.deslocamento,
        linguas=raca.linguas,
        habilidades_raciais=raca.habilidades_raciais,
    )


def classe_out(classe: Classe) -> ClasseOut:
    return ClasseOut(**classe.model_dump(exclude={"ferramentas"}))


def ficha_out(ficha: FichaPersonagem) -> FichaOut:
    return FichaOut(
        **ficha.personagem.model_dump(exclude={"habilidades_extras"}),
        modificadores=ficha.modificadores,
        bonus_proficiencia=ficha.bonus_proficiencia,
        classe_armadura=ficha.classe_armadura,
        iniciativa=ficha.iniciativa,
        pericias=[PericiaOut(**asdict(p)) for p in ficha.pericias],
        valores_testes_de_resistencia=ficha.valores_testes_de_resistencia,
        habilidades=[HabilidadeOut(**asdict(h)) for h in ficha.habilidades],
        pode_editar=ficha.pode_editar,
    )


def mesa_detalhe_out(detalhes: DetalhesMesa) -> MesaDetalheOut:
    return MesaDetalheOut(
        id=detalhes.mesa.id,
        nome=detalhes.mesa.nome,
        descricao=detalhes.mesa.descricao,
        eh_mestre=detalhes.eh_mestre,
        mestres=[UsuarioMesaOut(id=u.id, username=u.username) for u in detalhes.mestres],
        jogadores=[UsuarioMesaOut(id=u.id, username=u.username) for u in detalhes.jogadores],
        personagens=[PersonagemResumoOut.model_validate(p) for p in detalhes.personagens],
    )
