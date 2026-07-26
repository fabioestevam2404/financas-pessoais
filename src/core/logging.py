"""Logging estruturado (JSON) com structlog.

Regra do playbook: nunca logar senha, token, hash de senha ou CPF completo.
"""

from __future__ import annotations

import logging
import sys

import structlog

CAMPOS_SENSIVEIS = {"senha", "password", "senha_hash", "token", "access_token", "refresh_token"}


def _mascarar_campos_sensiveis(_logger, _method_name, event_dict):
    for campo in CAMPOS_SENSIVEIS:
        if campo in event_dict:
            event_dict[campo] = "***REDACTED***"
    return event_dict


def configurar_logging(debug: bool = False) -> None:
    nivel = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=nivel)

    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _mascarar_campos_sensiveis,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(nivel),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(nome: str):
    return structlog.get_logger(nome)
