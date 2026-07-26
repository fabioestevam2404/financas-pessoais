"""Entidades de domínio.

São dataclasses puras — não conhecem SQLAlchemy, FastAPI ou Pydantic.
A conversão para/de modelos ORM e schemas de API acontece nas camadas
de infrastructure e application, respectivamente (Dependency Inversion).
"""

from __future__ import annotations

import enum
from dataclasses import dataclass, field
from datetime import date, datetime

from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo


class TipoCategoria(str, enum.Enum):
    RECEITA = "RECEITA"
    DESPESA = "DESPESA"


class FormaPagamento(str, enum.Enum):
    DINHEIRO = "DINHEIRO"
    DEBITO = "DEBITO"
    CREDITO = "CREDITO"
    PIX = "PIX"
    BOLETO = "BOLETO"


@dataclass(slots=True)
class Usuario:
    id: int | None
    nome: str
    email: str
    senha_hash: str
    criado_em: datetime | None = None
    ativo: bool = True


@dataclass(slots=True)
class Categoria:
    id: int | None
    nome: str
    tipo: TipoCategoria
    usuario_id: int | None  # None => categoria padrão do sistema
    cor: str = "#6366F1"
    icone: str = "tag"


@dataclass(slots=True)
class Receita:
    id: int | None
    usuario_id: int
    categoria_id: int
    valor: Money
    data: date
    descricao: str
    recorrente: bool = False


@dataclass(slots=True)
class Despesa:
    id: int | None
    usuario_id: int
    categoria_id: int
    valor: Money
    data: date
    descricao: str
    forma_pagamento: FormaPagamento
    recorrente: bool = False


@dataclass(slots=True)
class Orcamento:
    id: int | None
    usuario_id: int
    categoria_id: int
    valor_limite: Money
    periodo: Periodo
    version: int = 1  # optimistic lock

    def percentual_consumido(self, total_gasto: Money) -> float:
        return total_gasto.percentual_de(self.valor_limite)

    def excedeu(self, total_gasto: Money) -> bool:
        return total_gasto >= self.valor_limite


@dataclass(slots=True)
class Meta:
    id: int | None
    usuario_id: int
    nome: str
    valor_alvo: Money
    valor_atual: Money
    prazo: date

    def progresso_percentual(self) -> float:
        return self.valor_atual.percentual_de(self.valor_alvo)

    def concluida(self) -> bool:
        return self.valor_atual >= self.valor_alvo


@dataclass(slots=True)
class LogAuditoria:
    id: int | None
    usuario_id: int
    entidade: str
    entidade_id: int
    acao: str  # CREATE, UPDATE, DELETE
    valores_antes: dict | None
    valores_depois: dict | None
    ip: str | None
    correlation_id: str
    criado_em: datetime = field(default_factory=datetime.utcnow)
