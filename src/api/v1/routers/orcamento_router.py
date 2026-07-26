from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.api.v1.dependencies import get_current_user
from src.application.dto.financeiro_dto import OrcamentoRequest, OrcamentoResponse
from src.application.services.orcamento_service import OrcamentoService
from src.domain.entities.entidades import Usuario
from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo
from src.infrastructure.db.repositories import RepositorioDespesaSQL, RepositorioOrcamentoSQL
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1/orcamentos", tags=["Orçamentos"])


def _service(db: Session = Depends(get_db)) -> OrcamentoService:
    return OrcamentoService(RepositorioOrcamentoSQL(db), RepositorioDespesaSQL(db))


@router.get("", response_model=list[OrcamentoResponse])
def listar(
    mes: int,
    ano: int,
    usuario: Usuario = Depends(get_current_user),
    service: OrcamentoService = Depends(_service),
):
    itens = service.listar_com_consumo(usuario.id, Periodo(mes, ano))
    return [
        OrcamentoResponse(
            id=item["orcamento"].id,
            categoria_id=item["orcamento"].categoria_id,
            valor_limite=item["orcamento"].valor_limite.amount,
            mes=item["orcamento"].periodo.mes,
            ano=item["orcamento"].periodo.ano,
            total_gasto=item["total_gasto"].amount,
            percentual_consumido=item["percentual_consumido"],
            excedido=item["excedido"],
        )
        for item in itens
    ]


@router.post("", response_model=OrcamentoResponse, status_code=status.HTTP_201_CREATED)
def criar(
    payload: OrcamentoRequest,
    usuario: Usuario = Depends(get_current_user),
    service: OrcamentoService = Depends(_service),
):
    orcamento = service.criar(
        usuario.id,
        payload.categoria_id,
        Money(payload.valor_limite),
        Periodo(payload.mes, payload.ano),
    )
    total_gasto = service.repo_despesa.total_por_categoria_periodo(
        usuario.id, orcamento.categoria_id, orcamento.periodo
    )
    return OrcamentoResponse(
        id=orcamento.id,
        categoria_id=orcamento.categoria_id,
        valor_limite=orcamento.valor_limite.amount,
        mes=orcamento.periodo.mes,
        ano=orcamento.periodo.ano,
        total_gasto=total_gasto.amount,
        percentual_consumido=orcamento.percentual_consumido(total_gasto),
        excedido=orcamento.excedeu(total_gasto),
    )
