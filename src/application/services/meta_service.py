from __future__ import annotations

from datetime import date

from src.domain.entities.entidades import Meta
from src.domain.exceptions.financeiro import RecursoNaoEncontradoError
from src.domain.repositories.interfaces import RepositorioMeta
from src.domain.value_objects.money import Money


class MetaService:
    def __init__(self, repo: RepositorioMeta) -> None:
        self.repo = repo

    def listar(self, usuario_id: int) -> list[Meta]:
        return self.repo.listar(usuario_id)

    def criar(self, usuario_id: int, nome: str, valor_alvo: Money, prazo: date) -> Meta:
        meta = Meta(
            id=None,
            usuario_id=usuario_id,
            nome=nome,
            valor_alvo=valor_alvo,
            valor_atual=Money(0),
            prazo=prazo,
        )
        return self.repo.criar(meta)

    def atualizar_progresso(self, meta_id: int, usuario_id: int, valor_atual: Money) -> Meta:
        meta = self.repo.obter_por_id(meta_id, usuario_id)
        if not meta:
            raise RecursoNaoEncontradoError("Meta", meta_id)
        meta.valor_atual = valor_atual
        return self.repo.atualizar(meta)
