from __future__ import annotations

from src.domain.entities.entidades import Categoria, TipoCategoria
from src.domain.exceptions.financeiro import RecursoNaoEncontradoError
from src.domain.repositories.interfaces import RepositorioCategoria


class CategoriaService:
    def __init__(self, repo: RepositorioCategoria) -> None:
        self.repo = repo

    def listar(self, usuario_id: int) -> list[Categoria]:
        return self.repo.listar(usuario_id)

    def criar(
        self, usuario_id: int, nome: str, tipo: TipoCategoria, cor: str, icone: str
    ) -> Categoria:
        categoria = Categoria(
            id=None, nome=nome, tipo=tipo, usuario_id=usuario_id, cor=cor, icone=icone
        )
        return self.repo.criar(categoria)

    def atualizar(
        self, categoria_id: int, usuario_id: int, nome: str, cor: str, icone: str
    ) -> Categoria:
        existente = self.repo.obter_por_id(categoria_id, usuario_id)
        if not existente:
            raise RecursoNaoEncontradoError("Categoria", categoria_id)
        existente.nome, existente.cor, existente.icone = nome, cor, icone
        return self.repo.atualizar(existente)

    def excluir(self, categoria_id: int, usuario_id: int) -> None:
        self.repo.excluir(categoria_id, usuario_id)
