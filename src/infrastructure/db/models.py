"""Modelos SQLAlchemy (ORM).

Estes modelos vivem em infrastructure, não em domain — o domain não
conhece SQLAlchemy (Dependency Inversion / Clean Architecture).
"""

from __future__ import annotations

import enum
from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Numeric,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class TipoCategoriaDB(str, enum.Enum):
    RECEITA = "RECEITA"
    DESPESA = "DESPESA"


class FormaPagamentoDB(str, enum.Enum):
    DINHEIRO = "DINHEIRO"
    DEBITO = "DEBITO"
    CREDITO = "CREDITO"
    PIX = "PIX"
    BOLETO = "BOLETO"


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(180), nullable=False, unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    categorias: Mapped[list[CategoriaModel]] = relationship(back_populates="usuario")


class CategoriaModel(Base):
    __tablename__ = "categorias"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=True
    )
    nome: Mapped[str] = mapped_column(String(80), nullable=False)
    tipo: Mapped[TipoCategoriaDB] = mapped_column(Enum(TipoCategoriaDB), nullable=False)
    cor: Mapped[str] = mapped_column(String(9), default="#6366F1")
    icone: Mapped[str] = mapped_column(String(40), default="tag")

    usuario: Mapped[UsuarioModel] = relationship(back_populates="categorias")


class ReceitaModel(Base):
    __tablename__ = "receitas"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), index=True
    )
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    valor: Mapped[Numeric] = mapped_column(Numeric(12, 2), nullable=False)
    data: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    descricao: Mapped[str] = mapped_column(String(255), default="")
    recorrente: Mapped[bool] = mapped_column(Boolean, default=False)


class DespesaModel(Base):
    __tablename__ = "despesas"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), index=True
    )
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    valor: Mapped[Numeric] = mapped_column(Numeric(12, 2), nullable=False)
    data: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    descricao: Mapped[str] = mapped_column(String(255), default="")
    forma_pagamento: Mapped[FormaPagamentoDB] = mapped_column(Enum(FormaPagamentoDB))
    recorrente: Mapped[bool] = mapped_column(Boolean, default=False)


class OrcamentoModel(Base):
    __tablename__ = "orcamentos"
    __table_args__ = (
        UniqueConstraint("usuario_id", "categoria_id", "mes", "ano", name="uq_orcamento_periodo"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), index=True
    )
    categoria_id: Mapped[int] = mapped_column(ForeignKey("categorias.id"))
    valor_limite: Mapped[Numeric] = mapped_column(Numeric(12, 2), nullable=False)
    mes: Mapped[int] = mapped_column(nullable=False)
    ano: Mapped[int] = mapped_column(nullable=False)
    version: Mapped[int] = mapped_column(default=1)  # optimistic lock


class MetaModel(Base):
    __tablename__ = "metas"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), index=True
    )
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    valor_alvo: Mapped[Numeric] = mapped_column(Numeric(12, 2), nullable=False)
    valor_atual: Mapped[Numeric] = mapped_column(Numeric(12, 2), default=0)
    prazo: Mapped[date] = mapped_column(Date, nullable=False)


class LogAuditoriaModel(Base):
    __tablename__ = "logs_auditoria"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    entidade: Mapped[str] = mapped_column(String(60))
    entidade_id: Mapped[int]
    acao: Mapped[str] = mapped_column(String(20))
    valores_antes: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    valores_depois: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    correlation_id: Mapped[str] = mapped_column(String(36))
    criado_em: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
