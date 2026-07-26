from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.api.v1.dependencies import get_current_user
from src.application.dto.financeiro_dto import CategoriaRequest, CategoriaResponse
from src.application.services.categoria_service import CategoriaService
from src.domain.entities.entidades import Usuario
from src.infrastructure.db.repositories import RepositorioCategoriaSQL
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1/categorias", tags=["Categorias"])


def _service(db: Session = Depends(get_db)) -> CategoriaService:
    return CategoriaService(RepositorioCategoriaSQL(db))


@router.get("", response_model=list[CategoriaResponse])
def listar(
    usuario: Usuario = Depends(get_current_user), service: CategoriaService = Depends(_service)
):
    return service.listar(usuario.id)


@router.post("", response_model=CategoriaResponse, status_code=status.HTTP_201_CREATED)
def criar(
    payload: CategoriaRequest,
    usuario: Usuario = Depends(get_current_user),
    service: CategoriaService = Depends(_service),
):
    return service.criar(usuario.id, payload.nome, payload.tipo, payload.cor, payload.icone)


@router.put("/{categoria_id}", response_model=CategoriaResponse)
def atualizar(
    categoria_id: int,
    payload: CategoriaRequest,
    usuario: Usuario = Depends(get_current_user),
    service: CategoriaService = Depends(_service),
):
    return service.atualizar(categoria_id, usuario.id, payload.nome, payload.cor, payload.icone)


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def excluir(
    categoria_id: int,
    usuario: Usuario = Depends(get_current_user),
    service: CategoriaService = Depends(_service),
):
    service.excluir(categoria_id, usuario.id)
