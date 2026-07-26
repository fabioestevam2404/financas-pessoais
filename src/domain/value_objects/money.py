"""Value Object para representação monetária.

Nunca usar float para dinheiro. Sempre Decimal, para evitar erros de
arredondamento em somas e percentuais.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal


class Money:
    """Representa um valor monetário imutável."""

    __slots__ = ("_amount",)

    def __init__(self, amount: Decimal | float | str) -> None:
        valor = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if valor < 0:
            raise ValueError("Valor monetário não pode ser negativo.")
        object.__setattr__(self, "_amount", valor)

    @property
    def amount(self) -> Decimal:
        return self._amount

    def __add__(self, other: Money) -> Money:
        return Money(self._amount + other._amount)

    def __sub__(self, other: Money) -> Money:
        return Money(self._amount - other._amount)

    def __gt__(self, other: Money) -> bool:
        return self._amount > other._amount

    def __ge__(self, other: Money) -> bool:
        return self._amount >= other._amount

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Money) and self._amount == other._amount

    def percentual_de(self, total: Money) -> float:
        """Retorna quanto `self` representa percentualmente de `total`."""
        if total.amount == 0:
            return 0.0
        return float((self._amount / total.amount) * 100)

    def __repr__(self) -> str:
        return f"Money({self._amount})"

    def __str__(self) -> str:
        return f"R$ {self._amount:.2f}"
