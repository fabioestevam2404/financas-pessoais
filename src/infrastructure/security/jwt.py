"""JWT: geração e validação de access_token e refresh_token."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from enum import Enum

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError

from src.core.config import get_settings
from src.domain.exceptions.financeiro import TokenInvalidoError

settings = get_settings()


class TipoToken(str, Enum):
    ACCESS = "access"
    REFRESH = "refresh"


def _criar_token(usuario_id: int, tipo: TipoToken, expira_em: timedelta) -> str:
    agora = datetime.now(UTC)
    payload = {
        "sub": str(usuario_id),
        "type": tipo.value,
        "iat": agora,
        "exp": agora + expira_em,
        "jti": str(uuid.uuid4()),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def criar_access_token(usuario_id: int) -> str:
    return _criar_token(
        usuario_id, TipoToken.ACCESS, timedelta(minutes=settings.access_token_expire_minutes)
    )


def criar_refresh_token(usuario_id: int) -> str:
    return _criar_token(
        usuario_id, TipoToken.REFRESH, timedelta(days=settings.refresh_token_expire_days)
    )


def decodificar_token(token: str, tipo_esperado: TipoToken) -> int:
    """Retorna o usuario_id contido no token, validando tipo e expiração."""
    try:
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
    except ExpiredSignatureError as exc:
        raise TokenInvalidoError("Token expirado.") from exc
    except InvalidTokenError as exc:
        raise TokenInvalidoError("Token inválido.") from exc

    if payload.get("type") != tipo_esperado.value:
        raise TokenInvalidoError(f"Token não é do tipo '{tipo_esperado.value}'.")

    return int(payload["sub"])
