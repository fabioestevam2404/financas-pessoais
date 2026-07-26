from __future__ import annotations

from src.core.logging import get_logger
from src.domain.entities.entidades import Usuario
from src.domain.exceptions.financeiro import (
    CredenciaisInvalidasError,
    EmailJaCadastradoError,
)
from src.domain.repositories.interfaces import RepositorioUsuario
from src.infrastructure.security.jwt import (
    TipoToken,
    criar_access_token,
    criar_refresh_token,
    decodificar_token,
)
from src.infrastructure.security.password import gerar_hash_senha, verificar_senha

logger = get_logger(__name__)


class AuthService:
    def __init__(self, repo_usuario: RepositorioUsuario) -> None:
        self.repo_usuario = repo_usuario

    def registrar(self, nome: str, email: str, senha: str) -> Usuario:
        if self.repo_usuario.obter_por_email(email):
            raise EmailJaCadastradoError(email)

        usuario = Usuario(id=None, nome=nome, email=email, senha_hash=gerar_hash_senha(senha))
        criado = self.repo_usuario.criar(usuario)
        logger.info("usuario_registrado", usuario_id=criado.id)
        return criado

    def autenticar(self, email: str, senha: str) -> tuple[str, str]:
        usuario = self.repo_usuario.obter_por_email(email)
        if not usuario or not verificar_senha(senha, usuario.senha_hash):
            raise CredenciaisInvalidasError()

        access = criar_access_token(usuario.id)
        refresh = criar_refresh_token(usuario.id)
        logger.info("usuario_autenticado", usuario_id=usuario.id)
        return access, refresh

    def renovar_token(self, refresh_token: str) -> tuple[str, str]:
        usuario_id = decodificar_token(refresh_token, TipoToken.REFRESH)
        novo_access = criar_access_token(usuario_id)
        novo_refresh = criar_refresh_token(usuario_id)  # rotação de refresh token
        return novo_access, novo_refresh
