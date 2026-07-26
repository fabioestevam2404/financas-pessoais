from datetime import date

from src.domain.entities.entidades import Meta, Orcamento
from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo


class TestOrcamento:
    def test_percentual_consumido(self):
        orcamento = Orcamento(
            id=1,
            usuario_id=1,
            categoria_id=1,
            valor_limite=Money(1000),
            periodo=Periodo(1, 2026),
        )
        assert orcamento.percentual_consumido(Money(500)) == 50.0

    def test_nao_excedeu_quando_abaixo_do_limite(self):
        orcamento = Orcamento(
            id=1,
            usuario_id=1,
            categoria_id=1,
            valor_limite=Money(1000),
            periodo=Periodo(1, 2026),
        )
        assert orcamento.excedeu(Money(999)) is False

    def test_excedeu_quando_igual_ou_acima_do_limite(self):
        orcamento = Orcamento(
            id=1,
            usuario_id=1,
            categoria_id=1,
            valor_limite=Money(1000),
            periodo=Periodo(1, 2026),
        )
        assert orcamento.excedeu(Money(1000)) is True
        assert orcamento.excedeu(Money(1200)) is True


class TestMeta:
    def test_progresso_percentual(self):
        meta = Meta(
            id=1,
            usuario_id=1,
            nome="Viagem",
            valor_alvo=Money(5000),
            valor_atual=Money(2500),
            prazo=date(2026, 12, 31),
        )
        assert meta.progresso_percentual() == 50.0

    def test_meta_nao_concluida(self):
        meta = Meta(
            id=1,
            usuario_id=1,
            nome="Viagem",
            valor_alvo=Money(5000),
            valor_atual=Money(2500),
            prazo=date(2026, 12, 31),
        )
        assert meta.concluida() is False

    def test_meta_concluida(self):
        meta = Meta(
            id=1,
            usuario_id=1,
            nome="Viagem",
            valor_alvo=Money(5000),
            valor_atual=Money(5000),
            prazo=date(2026, 12, 31),
        )
        assert meta.concluida() is True


class TestPeriodo:
    def test_periodo_valido(self):
        p = Periodo(6, 2026)
        assert str(p) == "06/2026"

    def test_periodo_mes_invalido(self):
        import pytest

        with pytest.raises(ValueError):
            Periodo(13, 2026)
