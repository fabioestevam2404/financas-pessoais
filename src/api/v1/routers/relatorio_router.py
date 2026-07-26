from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from src.api.v1.dependencies import get_current_user
from src.application.dto.financeiro_dto import DashboardResponse
from src.application.services.relatorio_service import RelatorioService
from src.domain.entities.entidades import Usuario
from src.domain.value_objects.periodo import Periodo
from src.infrastructure.db.repositories import (
    RepositorioCategoriaSQL,
    RepositorioDespesaSQL,
    RepositorioReceitaSQL,
)
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1/relatorios", tags=["Relatórios"])


def _service(db: Session = Depends(get_db)) -> RelatorioService:
    return RelatorioService(
        RepositorioReceitaSQL(db), RepositorioDespesaSQL(db), RepositorioCategoriaSQL(db)
    )


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(
    mes: int,
    ano: int,
    usuario: Usuario = Depends(get_current_user),
    service: RelatorioService = Depends(_service),
):
    return service.montar_dashboard(usuario.id, Periodo(mes, ano))


@router.get("/exportar")
def exportar(
    mes: int,
    ano: int,
    formato: str = Query(pattern="^(pdf|xlsx)$"),
    usuario: Usuario = Depends(get_current_user),
    service: RelatorioService = Depends(_service),
):
    periodo = Periodo(mes, ano)
    if formato == "pdf":
        conteudo = service.exportar_pdf(usuario.id, periodo)
        media_type = "application/pdf"
        nome_arquivo = f"relatorio-{mes:02d}-{ano}.pdf"
    else:
        conteudo = service.exportar_excel(usuario.id, periodo)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        nome_arquivo = f"relatorio-{mes:02d}-{ano}.xlsx"

    return Response(
        content=conteudo,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{nome_arquivo}"'},
    )
