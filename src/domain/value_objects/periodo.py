from __future__ import annotations

from dataclasses import dataclass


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

    def __str__(self) -> str:
        return f"{self.mes:02d}/{self.ano}"
