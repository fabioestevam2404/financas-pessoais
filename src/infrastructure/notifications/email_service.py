"""Serviço de e-mail.

MVP: apenas loga o envio (stub). Trocar por SMTP real ou provedor
transacional (ex: SES, SendGrid) quando for para produção — documentar
essa decisão em um ADR.
"""

from __future__ import annotations

from src.core.logging import get_logger

logger = get_logger(__name__)


class EmailService:
    def enviar_recuperacao_senha(self, email: str, token: str) -> None:
        logger.info("email_recuperacao_senha_enviado", destinatario=email)
        # TODO: integrar provedor real de e-mail transacional

    def enviar_alerta_orcamento(self, email: str, categoria: str, percentual: float) -> None:
        logger.info(
            "email_alerta_orcamento_enviado",
            destinatario=email,
            categoria=categoria,
            percentual=percentual,
        )
