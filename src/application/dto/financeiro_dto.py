from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field

from src.domain.entities.entidades import FormaPagamento, TipoCategoria


# --------------------------- Categoria ---------------------------
class CategoriaRequest(BaseModel):
    nome: str = Field(min_length=2, max_length=80)
    tipo: TipoCategoria
    cor: str = "#6366F1"
    icone: str = "tag"


class CategoriaResponse(BaseModel):
    id: int
    nome: str
    tipo: TipoCategoria
    cor: str
    icone: str

    model_config = {"from_attributes": True}


# --------------------------- Receita ---------------------------
class ReceitaRequest(BaseModel):
    categoria_id: int
    valor: Decimal = Field(gt=0)
    data: date
    descricao: str = ""
    recorrente: bool = False


class ReceitaResponse(BaseModel):
    id: int
    categoria_id: int
    valor: Decimal
    data: date
    descricao: str
    recorrente: bool


# --------------------------- Despesa ---------------------------
class DespesaRequest(BaseModel):
    categoria_id: int
    valor: Decimal = Field(gt=0)
    data: date
    descricao: str = ""
    forma_pagamento: FormaPagamento
    recorrente: bool = False


class DespesaResponse(BaseModel):
    id: int
    categoria_id: int
    valor: Decimal
    data: date
    descricao: str
    forma_pagamento: FormaPagamento
    recorrente: bool


# --------------------------- Orçamento ---------------------------
class OrcamentoRequest(BaseModel):
    categoria_id: int
    valor_limite: Decimal = Field(gt=0)
    mes: int = Field(ge=1, le=12)
    ano: int = Field(ge=2000)


class OrcamentoResponse(BaseModel):
    id: int
    categoria_id: int
    valor_limite: Decimal
    mes: int
    ano: int
    total_gasto: Decimal
    percentual_consumido: float
    excedido: bool


# --------------------------- Meta ---------------------------
class MetaRequest(BaseModel):
    nome: str = Field(min_length=2, max_length=120)
    valor_alvo: Decimal = Field(gt=0)
    prazo: date


class AtualizarProgressoMetaRequest(BaseModel):
    valor_atual: Decimal = Field(ge=0)


class MetaResponse(BaseModel):
    id: int
    nome: str
    valor_alvo: Decimal
    valor_atual: Decimal
    prazo: date
    progresso_percentual: float
    concluida: bool


# --------------------------- Relatórios ---------------------------
class DashboardResponse(BaseModel):
    mes: int
    ano: int
    total_receitas: Decimal
    total_despesas: Decimal
    saldo: Decimal
    por_categoria: list[dict]
