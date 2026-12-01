"""
Tradução entre objetos do núcleo (entidades/DTOs) e os schemas JSON da API.

Manter essa conversão explícita num só lugar permite mudar o domínio sem quebrar o
contrato com o app (e vice-versa).
"""
from dataclasses import asdict
from typing import Optional

from api.schemas import (CaracteristicaDeClasseOut, ClasseOut, ConjuracaoOut, EspacoDeMagiaOut, FichaOut,
                         HabilidadeOut, MagiaOut, MesaDetalheOut, MesaResumoOut, PericiaOut, PersonagemResumoOut,
                         PreviaSubirNivelOut, RacaOut, SubirNivelOut, UsuarioMesaOut)
from src.application.dto import (Conjuracao, DetalhesMesa, FichaPersonagem, PreviaSubirNivel, ResultadoSubirNivel,
                                 ResumoMesa)
from src.domain.models import Classe, Magia, Raca


def raca_out(raca: Raca) -> RacaOut:
    return RacaOut(
        nome=raca.nome,
        atributos=raca.bonus_atributos,  # no contrato JSON o campo se chama "atributos"
        deslocamento=raca.deslocamento,
        linguas=raca.linguas,
        habilidades_raciais=raca.habilidades_raciais,
    )


def classe_out(classe: Classe) -> ClasseOut:
    return ClasseOut(**classe.model_dump(exclude={"ferramentas"}))


def magia_out(magia: Magia) -> MagiaOut:
    return MagiaOut.model_validate(magia)


def _conjuracao_out(conjuracao: Optional[Conjuracao]) -> Optional[ConjuracaoOut]:
    if conjuracao is None:
        return None
    return ConjuracaoOut(
        atributo=conjuracao.atributo,
        cd_magia=conjuracao.cd_magia,
        bonus_ataque_magico=conjuracao.bonus_ataque_magico,
        espacos=[EspacoDeMagiaOut(**asdict(e)) for e in conjuracao.espacos],
        magias_conhecidas=[magia_out(m) for m in conjuracao.magias_conhecidas],
    )


def ficha_out(ficha: FichaPersonagem) -> FichaOut:
    return FichaOut(
        # Campos persistidos do personagem; os derivados vêm do DTO logo abaixo
        **ficha.personagem.model_dump(exclude={"habilidades_extras", "magias_conhecidas", "espacos_de_magia_usados"}),
        modificadores=ficha.modificadores,
        bonus_proficiencia=ficha.bonus_proficiencia,
        classe_armadura=ficha.classe_armadura,
        iniciativa=ficha.iniciativa,
        peso_total_kg=ficha.peso_total_kg,
        pericias=[PericiaOut(**asdict(p)) for p in ficha.pericias],
        valores_testes_de_resistencia=ficha.valores_testes_de_resistencia,
        habilidades=[HabilidadeOut(**asdict(h)) for h in ficha.habilidades],
        caracteristicas_de_classe=[CaracteristicaDeClasseOut(**asdict(c)) for c in ficha.caracteristicas_de_classe],
        xp_proximo_nivel=ficha.xp_proximo_nivel,
        conjuracao=_conjuracao_out(ficha.conjuracao),
        pode_editar=ficha.pode_editar,
    )


def previa_subir_nivel_out(previa: PreviaSubirNivel) -> PreviaSubirNivelOut:
    return PreviaSubirNivelOut(**asdict(previa))


def subir_nivel_out(resultado: ResultadoSubirNivel) -> SubirNivelOut:
    return SubirNivelOut(
        pv_ganho=resultado.pv_ganho,
        rolagem=resultado.rolagem,
        novas_caracteristicas=resultado.novas_caracteristicas,
        ficha=ficha_out(resultado.ficha),
    )


def mesa_resumo_out(resumo: ResumoMesa) -> MesaResumoOut:
    return MesaResumoOut(
        id=resumo.mesa.id,
        nome=resumo.mesa.nome,
        descricao=resumo.mesa.descricao,
        eh_mestre=resumo.eh_mestre,
        mestres=[UsuarioMesaOut(id=u.id, username=u.username) for u in resumo.mestres],
        quantidade_jogadores=resumo.quantidade_jogadores,
        quantidade_personagens=resumo.quantidade_personagens,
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
