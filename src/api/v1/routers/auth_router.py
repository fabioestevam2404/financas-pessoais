from fastapi import APIRouter, Depends, Request, status
from sqlalchemy.orm import Session

from src.application.dto.auth_dto import (
    LoginRequest,
    RefreshRequest,
    RegistrarUsuarioRequest,
    TokenResponse,
    UsuarioResponse,
)
from src.application.services.auth_service import AuthService
from src.core.config import get_settings
from src.core.rate_limit import limiter
from src.infrastructure.db.repositories import RepositorioUsuarioSQL
from src.infrastructure.db.session import get_db

router = APIRouter(prefix="/api/v1/auth", tags=["Autenticação"])
settings = get_settings()


def _service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(RepositorioUsuarioSQL(db))


@router.post("/registrar", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
def registrar(payload: RegistrarUsuarioRequest, service: AuthService = Depends(_service)):
    usuario = service.registrar(payload.nome, payload.email, payload.senha)
    return UsuarioResponse(id=usuario.id, nome=usuario.nome, email=usuario.email)


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.rate_limit_login)
def login(request: Request, payload: LoginRequest, service: AuthService = Depends(_service)):
    access, refresh = service.autenticar(payload.email, payload.senha)
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest, service: AuthService = Depends(_service)):
    access, refresh_token = service.renovar_token(payload.refresh_token)
    return TokenResponse(access_token=access, refresh_token=refresh_token)
