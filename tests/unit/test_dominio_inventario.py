"""Regras de inventário, moedas e classe de armadura (CA)."""
import pytest

from src.domain.exceptions import DadosInvalidos, RecursoNaoEncontrado
from src.domain.models import CategoriaArmadura, ItemInventario, Moedas, Personagem, TipoItem


def _personagem(**extra) -> Personagem:
    # DES 14 (+2), CON 16 (+3), SAB 14 (+2)
    base = dict(nome="P", jogador="u1", raca_nome="Humano", classe_nome="Guerreiro",
                forca=16, destreza=14, constituicao=16, inteligencia=10, sabedoria=14, carisma=10,
                pontos_de_vida_max=12, pontos_de_vida_atual=12, deslocamento=9)
    base.update(extra)
    return Personagem(**base)


def _armadura(categoria, ca_base, equipado=True, nome="Armadura"):
    return ItemInventario(nome=nome, tipo=TipoItem.ARMADURA, categoria_armadura=categoria,
                          ca_base=ca_base, equipado=equipado)


ESCUDO = dict(nome="Escudo", tipo=TipoItem.ESCUDO, bonus_ca=2, equipado=True)


# ------------------------------------------------------------------ classe de armadura


@pytest.mark.parametrize("categoria,ca_base,destreza,esperado", [
    (CategoriaArmadura.LEVE, 11, 18, 11 + 4),    # couro: DES inteira
    (CategoriaArmadura.MEDIA, 14, 18, 14 + 2),   # meia-armadura: DES limitada a +2
    (CategoriaArmadura.MEDIA, 14, 12, 14 + 1),
    (CategoriaArmadura.PESADA, 16, 18, 16),      # cota de malha: DES não conta
])
def test_ca_por_categoria_de_armadura(categoria, ca_base, destreza, esperado):
    p = _personagem(destreza=destreza)
    p.adicionar_item(_armadura(categoria, ca_base))
    assert p.classe_armadura() == esperado


def test_ca_soma_escudo_bonus_magico_e_ajuste():
    p = _personagem()
    p.adicionar_item(_armadura(CategoriaArmadura.PESADA, 16))
    p.adicionar_item(ItemInventario(**ESCUDO))
    p.adicionar_item(ItemInventario(nome="Anel de Proteção", tipo=TipoItem.EQUIPAMENTO, bonus_ca=1, equipado=True))
    p.definir_ajuste_ca(-1)
    assert p.classe_armadura() == 16 + 2 + 1 - 1


def test_itens_nao_equipados_nao_contam():
    p = _personagem()
    p.adicionar_item(_armadura(CategoriaArmadura.PESADA, 18, equipado=False))
    p.adicionar_item(ItemInventario(**{**ESCUDO, "equipado": False}))
    assert p.classe_armadura() == 10 + 2


def test_defesa_sem_armadura():
    barbaro = _personagem()
    assert barbaro.classe_armadura("constituicao") == 10 + 2 + 3
    barbaro.adicionar_item(ItemInventario(**ESCUDO))
    assert barbaro.classe_armadura("constituicao", defesa_sem_armadura_com_escudo=True) == 10 + 2 + 3 + 2

    monge = _personagem()
    assert monge.classe_armadura("sabedoria", defesa_sem_armadura_com_escudo=False) == 10 + 2 + 2
    monge.adicionar_item(ItemInventario(**ESCUDO))  # monge com escudo perde a Defesa sem Armadura
    assert monge.classe_armadura("sabedoria", defesa_sem_armadura_com_escudo=False) == 10 + 2 + 2 - 2 + 2

    vestindo_armadura = _personagem()
    vestindo_armadura.adicionar_item(_armadura(CategoriaArmadura.LEVE, 11))
    assert vestindo_armadura.classe_armadura("constituicao") == 11 + 2  # armadura substitui a defesa


# ------------------------------------------------------------------ inventário


def test_apenas_uma_armadura_e_um_escudo_equipados():
    p = _personagem()
    p.adicionar_item(_armadura(CategoriaArmadura.LEVE, 11, nome="Couro"))
    with pytest.raises(DadosInvalidos):
        p.adicionar_item(_armadura(CategoriaArmadura.PESADA, 16, nome="Cota"))
    cota = p.adicionar_item(_armadura(CategoriaArmadura.PESADA, 16, equipado=False, nome="Cota"))
    with pytest.raises(DadosInvalidos):
        p.atualizar_item(cota.id, equipado=True)

    couro = next(i for i in p.inventario if i.nome == "Couro")
    p.atualizar_item(couro.id, equipado=False)
    p.atualizar_item(cota.id, equipado=True)
    assert p.classe_armadura() == 16


def test_atualizar_e_remover_item():
    p = _personagem()
    pocao = p.adicionar_item(ItemInventario(nome="Poção de Cura", tipo=TipoItem.CONSUMIVEL, quantidade=2, peso_kg=0.25))
    p.adicionar_item(ItemInventario(nome="Corda", peso_kg=5))
    assert p.peso_total_kg == 0.5 + 5

    p.atualizar_item(pocao.id, quantidade=1)
    assert p.inventario[0].quantidade == 1 and p.inventario[0].id == pocao.id
    with pytest.raises(DadosInvalidos):
        p.atualizar_item(pocao.id, quantidade=0)          # inválido: nada muda
    with pytest.raises(DadosInvalidos):
        p.atualizar_item(pocao.id, id="outro")
    assert p.inventario[0].quantidade == 1

    p.remover_item(pocao.id)
    assert [i.nome for i in p.inventario] == ["Corda"]
    with pytest.raises(RecursoNaoEncontrado):
        p.remover_item(pocao.id)


def test_armadura_exige_dados_de_ca():
    with pytest.raises(ValueError):
        ItemInventario(nome="Cota", tipo=TipoItem.ARMADURA)


def test_inventario_no_formato_antigo_e_convertido():
    p = _personagem(inventario=["Corda", "Tocha"])
    assert [i.nome for i in p.inventario] == ["Corda", "Tocha"]
    assert all(i.tipo == TipoItem.OUTRO and i.quantidade == 1 for i in p.inventario)


# ------------------------------------------------------------------ moedas


def test_moedas_ganho_e_gasto():
    p = _personagem()
    p.alterar_moedas(po=10, pp=5)
    p.alterar_moedas(po=-3)
    assert (p.moedas.po, p.moedas.pp) == (7, 5)
    with pytest.raises(DadosInvalidos, match="PO"):
        p.alterar_moedas(po=-8)
    assert p.moedas.po == 7  # gasto recusado não altera nada

    p.definir_moedas(Moedas(pl=1))
    assert p.moedas == Moedas(pl=1)
