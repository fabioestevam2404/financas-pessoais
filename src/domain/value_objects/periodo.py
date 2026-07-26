from __future__ import annotations

from calendar import monthrange
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class Periodo:
    """Representa um período de referência mensal (mês/ano)."""

    mes: int
    ano: int

    def __post_init__(self) -> None:
        if not (1 <= self.mes <= 12):
            raise ValueError("Mês deve estar entre 1 e 12.")
        if self.ano < 2000:
            raise ValueError("Ano inválido.")

    @property
    def data_inicio(self) -> date:
        return date(self.ano, self.mes, 1)

    @property
    def data_fim(self) -> date:
        return date(self.ano, self.mes, monthrange(self.ano, self.mes)[1])

    def __str__(self) -> str:
        return f"{self.mes:02d}/{self.ano}"
