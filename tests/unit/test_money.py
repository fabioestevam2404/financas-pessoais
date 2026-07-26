from decimal import Decimal

import pytest

from src.domain.value_objects.money import Money


def test_money_arredonda_para_duas_casas():
    assert Money("10.005").amount in (Decimal("10.00"), Decimal("10.01"))


def test_money_nao_aceita_negativo():
    with pytest.raises(ValueError):
        Money(-1)


def test_money_soma():
    assert (Money(10) + Money(5)).amount == 15


def test_money_subtracao():
    assert (Money(10) - Money(4)).amount == 6


def test_money_percentual_de():
    assert Money(50).percentual_de(Money(200)) == 25.0


def test_money_percentual_de_total_zero_retorna_zero():
    assert Money(50).percentual_de(Money(0)) == 0.0


def test_money_comparacao():
    assert Money(100) >= Money(100)
    assert Money(101) > Money(100)
