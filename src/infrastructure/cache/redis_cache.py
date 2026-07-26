"""Cache Redis.

Usado para cachear dashboards/relatórios mensais (consultas custosas de
agregação). TTL curto (5-10min), invalidado ao criar/editar lançamento
do mês corrente.
"""

from __future__ import annotations

import json
from functools import lru_cache

import redis

from src.core.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()


@lru_cache
def get_redis_client() -> redis.Redis:
    return redis.from_url(settings.redis_url, decode_responses=True)


class CacheService:
    def __init__(self, client: redis.Redis | None = None) -> None:
        self.client = client or get_redis_client()

    def obter(self, chave: str) -> dict | None:
        try:
            valor = self.client.get(chave)
            return json.loads(valor) if valor else None
        except redis.RedisError as exc:
            logger.warning("cache_indisponivel_leitura", error=str(exc))
            return None

    def definir(self, chave: str, valor: dict, ttl_segundos: int = 300) -> None:
        try:
            self.client.set(chave, json.dumps(valor), ex=ttl_segundos)
        except redis.RedisError as exc:
            logger.warning("cache_indisponivel_escrita", error=str(exc))

    def invalidar(self, chave: str) -> None:
        try:
            self.client.delete(chave)
        except redis.RedisError as exc:
            logger.warning("cache_indisponivel_invalidacao", error=str(exc))

    def invalidar_prefixo(self, prefixo: str) -> None:
        try:
            for chave in self.client.scan_iter(f"{prefixo}*"):
                self.client.delete(chave)
        except redis.RedisError as exc:
            logger.warning("cache_indisponivel_invalidacao_prefixo", error=str(exc))


def chave_dashboard(usuario_id: int, mes: int, ano: int) -> str:
    return f"dashboard:{usuario_id}:{ano}-{mes:02d}"
