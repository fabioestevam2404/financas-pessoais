from __future__ import annotations

from datetime import date

from src.core.logging import get_logger
from src.domain.entities.entidades import (
    Despesa,
    FormaPagamento,
    LogAuditoria,
    Receita,
)
from src.domain.exceptions.financeiro import (
    OrcamentoExcedidoError,
    RecursoNaoEncontradoError,
)
from src.domain.repositories.interfaces import (
    RepositorioAuditoria,
    RepositorioDespesa,
    RepositorioOrcamento,
    RepositorioReceita,
)
from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo
from src.infrastructure.cache.redis_cache import CacheService, chave_dashboard

logger = get_logger(__name__)


class TransacaoService:
    """Regras de negócio para receitas e despesas.

    Responsabilidade única: apenas lançamentos financeiros. Cálculo de
    orçamento fica isolado, consultado aqui apenas para validação.
    """

    def __init__(
        self,
        repo_receita: RepositorioReceita,
        repo_despesa: RepositorioDespesa,
        repo_orcamento: RepositorioOrcamento,
        repo_auditoria: RepositorioAuditoria,
        cache: CacheService | None = None,
    ) -> None:
        self.repo_receita = repo_receita
        self.repo_despesa = repo_despesa
        self.repo_orcamento = repo_orcamento
        self.repo_auditoria = repo_auditoria
        self.cache = cache or CacheService()

    # ------------------------------ Receitas ------------------------------
    def criar_receita(
        self,
        usuario_id: int,
        categoria_id: int,
        valor: Money,
        data_lanc: date,
        descricao: str,
        recorrente: bool,
        correlation_id: str,
        ip: str | None,
    ) -> Receita:
        receita = Receita(
            id=None,
            usuario_id=usuario_id,
            categoria_id=categoria_id,
            valor=valor,
            data=data_lanc,
            descricao=descricao,
            recorrente=recorrente,
        )
        criada = self.repo_receita.criar(receita)
        self._registrar_auditoria(
            usuario_id,
            "Receita",
            criada.id,
            "CREATE",
            None,
            {"valor": str(valor.amount), "categoria_id": categoria_id},
            ip,
            correlation_id,
        )
        self._invalidar_dashboard(usuario_id, data_lanc)
        return criada

    def listar_receitas(self, usuario_id: int, periodo: Periodo | None) -> list[Receita]:
        return self.repo_receita.listar(usuario_id, periodo)

    def excluir_receita(self, receita_id: int, usuario_id: int) -> None:
        receita = self.repo_receita.obter_por_id(receita_id, usuario_id)
        if not receita:
            raise RecursoNaoEncontradoError("Receita", receita_id)
        self.repo_receita.excluir(receita_id, usuario_id)
        self._invalidar_dashboard(usuario_id, receita.data)

    # ------------------------------ Despesas ------------------------------
    def criar_despesa(
        self,
        usuario_id: int,
        categoria_id: int,
        valor: Money,
        data_lanc: date,
        descricao: str,
        forma_pagamento: FormaPagamento,
        recorrente: bool,
        correlation_id: str,
        ip: str | None,
    ) -> tuple[Despesa, OrcamentoExcedidoError | None]:
        """Cria a despesa e retorna também um possível aviso de orçamento
        excedido (não bloqueia a criação — é uma regra de alerta, não uma
        proibição, conforme decidido no planejamento)."""
        despesa = Despesa(
            id=None,
            usuario_id=usuario_id,
            categoria_id=categoria_id,
            valor=valor,
            data=data_lanc,
            descricao=descricao,
            forma_pagamento=forma_pagamento,
            recorrente=recorrente,
        )
        criada = self.repo_despesa.criar(despesa)
        self._registrar_auditoria(
            usuario_id,
            "Despesa",
            criada.id,
            "CREATE",
            None,
            {"valor": str(valor.amount), "categoria_id": categoria_id},
            ip,
            correlation_id,
        )
        self._invalidar_dashboard(usuario_id, data_lanc)

        aviso = self._verificar_orcamento(usuario_id, categoria_id, data_lanc)
        return criada, aviso

    def listar_despesas(self, usuario_id: int, periodo: Periodo | None) -> list[Despesa]:
        return self.repo_despesa.listar(usuario_id, periodo)

    def excluir_despesa(self, despesa_id: int, usuario_id: int) -> None:
        despesa = self.repo_despesa.obter_por_id(despesa_id, usuario_id)
        if not despesa:
            raise RecursoNaoEncontradoError("Despesa", despesa_id)
        self.repo_despesa.excluir(despesa_id, usuario_id)
        self._invalidar_dashboard(usuario_id, despesa.data)

    # ------------------------------ Auxiliares ------------------------------
    def _verificar_orcamento(
        self, usuario_id: int, categoria_id: int, data_lanc: date
    ) -> OrcamentoExcedidoError | None:
        periodo = Periodo(data_lanc.month, data_lanc.year)
        orcamento = self.repo_orcamento.obter_por_categoria_periodo(
            usuario_id, categoria_id, periodo
        )
        if not orcamento:
            return None

        total_gasto = self.repo_despesa.total_por_categoria_periodo(
            usuario_id, categoria_id, periodo
        )
        percentual = orcamento.percentual_consumido(total_gasto)
        if percentual >= 80:
            logger.warning(
                "orcamento_proximo_ou_excedido",
                usuario_id=usuario_id,
                categoria_id=categoria_id,
                percentual=percentual,
            )
        if orcamento.excedeu(total_gasto):
            return OrcamentoExcedidoError(categoria=str(categoria_id), percentual=percentual)
        return None

    def _registrar_auditoria(
        self,
        usuario_id: int,
        entidade: str,
        entidade_id: int,
        acao: str,
        antes: dict | None,
        depois: dict | None,
        ip: str | None,
        correlation_id: str,
    ) -> None:
        log = LogAuditoria(
            id=None,
            usuario_id=usuario_id,
            entidade=entidade,
            entidade_id=entidade_id,
            acao=acao,
            valores_antes=antes,
            valores_depois=depois,
            ip=ip,
            correlation_id=correlation_id,
        )
        self.repo_auditoria.registrar(log)

    def _invalidar_dashboard(self, usuario_id: int, data_lanc: date) -> None:
        self.cache.invalidar(chave_dashboard(usuario_id, data_lanc.month, data_lanc.year))
