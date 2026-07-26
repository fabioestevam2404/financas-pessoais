from __future__ import annotations

from src.domain.entities.entidades import Orcamento
from src.domain.exceptions.financeiro import OrcamentoDuplicadoError, RecursoNaoEncontradoError
from src.domain.repositories.interfaces import RepositorioDespesa, RepositorioOrcamento
from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo


class OrcamentoService:
    def __init__(self, repo: RepositorioOrcamento, repo_despesa: RepositorioDespesa) -> None:
        self.repo = repo
        self.repo_despesa = repo_despesa

    def criar(
        self, usuario_id: int, categoria_id: int, valor_limite: Money, periodo: Periodo
    ) -> Orcamento:
        existente = self.repo.obter_por_categoria_periodo(usuario_id, categoria_id, periodo)
        if existente:
            raise OrcamentoDuplicadoError(categoria=str(categoria_id), periodo=str(periodo))

        orcamento = Orcamento(
            id=None,
            usuario_id=usuario_id,
            categoria_id=categoria_id,
            valor_limite=valor_limite,
            periodo=periodo,
        )
        return self.repo.criar(orcamento)

    def atualizar(
        self, orcamento_id: int, usuario_id: int, valor_limite: Money, periodo: Periodo
    ) -> Orcamento:
        orcamento = self.repo.obter_por_categoria_periodo(usuario_id, orcamento_id, periodo)
        if not orcamento:
            raise RecursoNaoEncontradoError("Orcamento", orcamento_id)
        orcamento.valor_limite = valor_limite
        return self.repo.atualizar(orcamento)

    def listar_com_consumo(self, usuario_id: int, periodo: Periodo) -> list[dict]:
        orcamentos = self.repo.listar(usuario_id, periodo)
        resultado = []
        for o in orcamentos:
            total_gasto = self.repo_despesa.total_por_categoria_periodo(
                usuario_id, o.categoria_id, periodo
            )
            resultado.append(
                {
                    "orcamento": o,
                    "total_gasto": total_gasto,
                    "percentual_consumido": o.percentual_consumido(total_gasto),
                    "excedido": o.excedeu(total_gasto),
                }
            )
        return resultado
