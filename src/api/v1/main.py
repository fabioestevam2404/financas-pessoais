from __future__ import annotations

import uuid

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from src.api.v1.routers import (
    auth_router,
    categoria_router,
    meta_router,
    orcamento_router,
    relatorio_router,
    transacao_router,
)
from src.core.config import get_settings
from src.core.logging import configurar_logging, get_logger
from src.core.rate_limit import limiter
from src.domain.exceptions.financeiro import (
    CategoriaInvalidaError,
    CredenciaisInvalidasError,
    DomainError,
    EmailJaCadastradoError,
    OrcamentoDuplicadoError,
    RecursoNaoEncontradoError,
    TokenInvalidoError,
)

settings = get_settings()
configurar_logging(debug=settings.debug)
logger = get_logger(__name__)


app = FastAPI(
    title=settings.app_name,
    description=(
        "API REST para gestão financeira pessoal — receitas, despesas, "
        "categorias, orçamentos, metas e relatórios (PDF/Excel)."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def middleware_correlation_id(request: Request, call_next):
    correlation_id = request.headers.get("X-Correlation-Id", str(uuid.uuid4()))
    request.state.correlation_id = correlation_id
    response = await call_next(request)
    response.headers["X-Correlation-Id"] = correlation_id
    return response


# --------------------------- Exception Handlers ---------------------------
_MAPA_STATUS = {
    RecursoNaoEncontradoError: status.HTTP_404_NOT_FOUND,
    CredenciaisInvalidasError: status.HTTP_401_UNAUTHORIZED,
    TokenInvalidoError: status.HTTP_401_UNAUTHORIZED,
    OrcamentoDuplicadoError: status.HTTP_409_CONFLICT,
    EmailJaCadastradoError: status.HTTP_409_CONFLICT,
    CategoriaInvalidaError: status.HTTP_422_UNPROCESSABLE_ENTITY,
}


@app.exception_handler(DomainError)
async def domain_error_handler(request: Request, exc: DomainError):
    status_code = _MAPA_STATUS.get(type(exc), status.HTTP_400_BAD_REQUEST)
    logger.warning(
        "domain_error",
        tipo=type(exc).__name__,
        detalhe=str(exc),
        correlation_id=getattr(request.state, "correlation_id", None),
    )
    return JSONResponse(status_code=status_code, content={"detail": str(exc)})


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.error(
        "erro_nao_tratado",
        error=str(exc),
        correlation_id=getattr(request.state, "correlation_id", None),
        exc_info=True,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Erro interno do servidor."},
    )


# --------------------------------- Routers ---------------------------------
app.include_router(auth_router.router)
app.include_router(categoria_router.router)
app.include_router(transacao_router.router)
app.include_router(orcamento_router.router)
app.include_router(meta_router.router)
app.include_router(relatorio_router.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "app": settings.app_name, "environment": settings.environment}
