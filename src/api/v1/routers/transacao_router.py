from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from src.api.v1.dependencies import get_correlation_id, get_current_user
from src.application.dto.financeiro_dto import (
    DespesaRequest,
    DespesaResponse,
    ReceitaRequest,
    ReceitaResponse,
)
from src.application.services.transacao_service import TransacaoService
from src.domain.entities.entidades import Usuario
from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo
from src.infrastructure.db.repositories import (
    RepositorioAuditoriaSQL,
    RepositorioDespesaSQL,
    RepositorioOrcamentoSQL,
    RepositorioReceitaSQL,
)
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1", tags=["Receitas e Despesas"])


def _service(db: Session = Depends(get_db)) -> TransacaoService:
    return TransacaoService(
        RepositorioReceitaSQL(db),
        RepositorioDespesaSQL(db),
        RepositorioOrcamentoSQL(db),
        RepositorioAuditoriaSQL(db),
    )


# ------------------------------- Receitas -------------------------------
@router.get("/receitas", response_model=list[ReceitaResponse])
def listar_receitas(
    mes: int | None = None,
    ano: int | None = None,
    usuario: Usuario = Depends(get_current_user),
    service: TransacaoService = Depends(_service),
):
    periodo = Periodo(mes, ano) if mes and ano else None
    receitas = service.listar_receitas(usuario.id, periodo)
    return [
        ReceitaResponse(
            id=r.id,
            categoria_id=r.categoria_id,
            valor=r.valor.amount,
            data=r.data,
            descricao=r.descricao,
            recorrente=r.recorrente,
        )
        for r in receitas
    ]


@router.post("/receitas", response_model=ReceitaResponse, status_code=status.HTTP_201_CREATED)
def criar_receita(
    payload: ReceitaRequest,
    request: Request,
    usuario: Usuario = Depends(get_current_user),
    service: TransacaoService = Depends(_service),
    correlation_id: str = Depends(get_correlation_id),
):
    r = service.criar_receita(
        usuario.id,
        payload.categoria_id,
        Money(payload.valor),
        payload.data,
        payload.descricao,
        payload.recorrente,
        correlation_id,
        request.client.host,
    )
    return ReceitaResponse(
        id=r.id,
        categoria_id=r.categoria_id,
        valor=r.valor.amount,
        data=r.data,
        descricao=r.descricao,
        recorrente=r.recorrente,
    )


@router.delete("/receitas/{receita_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_receita(
    receita_id: int,
    usuario: Usuario = Depends(get_current_user),
    service: TransacaoService = Depends(_service),
):
    service.excluir_receita(receita_id, usuario.id)


# ------------------------------- Despesas -------------------------------
@router.get("/despesas", response_model=list[DespesaResponse])
def listar_despesas(
    mes: int | None = None,
    ano: int | None = None,
    usuario: Usuario = Depends(get_current_user),
    service: TransacaoService = Depends(_service),
):
    periodo = Periodo(mes, ano) if mes and ano else None
    despesas = service.listar_despesas(usuario.id, periodo)
    return [
        DespesaResponse(
            id=d.id,
            categoria_id=d.categoria_id,
            valor=d.valor.amount,
            data=d.data,
            descricao=d.descricao,
            forma_pagamento=d.forma_pagamento,
            recorrente=d.recorrente,
        )
        for d in despesas
    ]


@router.post("/despesas", response_model=DespesaResponse, status_code=status.HTTP_201_CREATED)
def criar_despesa(
    payload: DespesaRequest,
    request: Request,
    usuario: Usuario = Depends(get_current_user),
    service: TransacaoService = Depends(_service),
    correlation_id: str = Depends(get_correlation_id),
):
    d, _aviso_orcamento_excedido = service.criar_despesa(
        usuario.id,
        payload.categoria_id,
        Money(payload.valor),
        payload.data,
        payload.descricao,
        payload.forma_pagamento,
        payload.recorrente,
        correlation_id,
        request.client.host,
    )
    # `_aviso_orcamento_excedido`, se presente, dispararia notificação assíncrona
    # (BackgroundTasks) — omitido aqui por brevidade, ver RelatorioService/notifications.
    return DespesaResponse(
        id=d.id,
        categoria_id=d.categoria_id,
        valor=d.valor.amount,
        data=d.data,
        descricao=d.descricao,
        forma_pagamento=d.forma_pagamento,
        recorrente=d.recorrente,
    )


@router.delete("/despesas/{despesa_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir_despesa(
    despesa_id: int,
    usuario: Usuario = Depends(get_current_user),
    service: TransacaoService = Depends(_service),
):
    service.excluir_despesa(despesa_id, usuario.id)
