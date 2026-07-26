from __future__ import annotations

import uuid

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.domain.entities.entidades import Usuario
from src.domain.exceptions.financeiro import TokenInvalidoError
from src.infrastructure.db.repositories import RepositorioUsuarioSQL
from src.infrastructure.db.session import get_db
from src.infrastructure.security.jwt import TipoToken, decodificar_token

_bearer_scheme = HTTPBearer()


def get_correlation_id(x_correlation_id: str | None = Header(default=None)) -> str:
    return x_correlation_id or str(uuid.uuid4())


def get_current_user(
    request: Request,
    credenciais: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> Usuario:
    try:
        usuario_id = decodificar_token(credenciais.credentials, TipoToken.ACCESS)
    except TokenInvalidoError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc

    repo = RepositorioUsuarioSQL(db)
    usuario = repo.obter_por_id(usuario_id)
    if not usuario or not usuario.ativo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário inválido.")

    request.state.usuario_id = usuario.id
    return usuario
