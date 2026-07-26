from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.api.v1.dependencies import get_current_user
from src.application.dto.financeiro_dto import (
    AtualizarProgressoMetaRequest,
    MetaRequest,
    MetaResponse,
)
from src.application.services.meta_service import MetaService
from src.domain.entities.entidades import Usuario
from src.domain.value_objects.money import Money
from src.infrastructure.db.repositories import RepositorioMetaSQL
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1/metas", tags=["Metas"])


def _service(db: Session = Depends(get_db)) -> MetaService:
    return MetaService(RepositorioMetaSQL(db))


def _to_response(m) -> MetaResponse:
    return MetaResponse(
        id=m.id,
        nome=m.nome,
        valor_alvo=m.valor_alvo.amount,
        valor_atual=m.valor_atual.amount,
        prazo=m.prazo,
        progresso_percentual=m.progresso_percentual(),
        concluida=m.concluida(),
    )


@router.get("", response_model=list[MetaResponse])
def listar(usuario: Usuario = Depends(get_current_user), service: MetaService = Depends(_service)):
    return [_to_response(m) for m in service.listar(usuario.id)]


@router.post("", response_model=MetaResponse, status_code=status.HTTP_201_CREATED)
def criar(
    payload: MetaRequest,
    usuario: Usuario = Depends(get_current_user),
    service: MetaService = Depends(_service),
):
    m = service.criar(usuario.id, payload.nome, Money(payload.valor_alvo), payload.prazo)
    return _to_response(m)


@router.put("/{meta_id}/progresso", response_model=MetaResponse)
def atualizar_progresso(
    meta_id: int,
    payload: AtualizarProgressoMetaRequest,
    usuario: Usuario = Depends(get_current_user),
    service: MetaService = Depends(_service),
):
    m = service.atualizar_progresso(meta_id, usuario.id, Money(payload.valor_atual))
    return _to_response(m)
