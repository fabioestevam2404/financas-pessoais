from __future__ import annotations

from decimal import Decimal

from src.domain.repositories.interfaces import (
    RepositorioCategoria,
    RepositorioDespesa,
    RepositorioReceita,
)
from src.domain.value_objects.money import Money
from src.domain.value_objects.periodo import Periodo
from src.infrastructure.cache.redis_cache import CacheService, chave_dashboard
from src.infrastructure.export.excel_exporter import ExcelExporter
from src.infrastructure.export.pdf_exporter import PDFExporter


class RelatorioService:
    def __init__(
        self,
        repo_receita: RepositorioReceita,
        repo_despesa: RepositorioDespesa,
        repo_categoria: RepositorioCategoria,
        cache: CacheService | None = None,
    ) -> None:
        self.repo_receita = repo_receita
        self.repo_despesa = repo_despesa
        self.repo_categoria = repo_categoria
        self.cache = cache or CacheService()
        self.pdf_exporter = PDFExporter()
        self.excel_exporter = ExcelExporter()

    def montar_dashboard(self, usuario_id: int, periodo: Periodo) -> dict:
        chave = chave_dashboard(usuario_id, periodo.mes, periodo.ano)
        cacheado = self.cache.obter(chave)
        if cacheado:
            return cacheado

        despesas = self.repo_despesa.listar(usuario_id, periodo)
        receitas = self.repo_receita.listar(usuario_id, periodo)
        categorias = {c.id: c.nome for c in self.repo_categoria.listar(usuario_id)}

        total_receitas = sum((r.valor.amount for r in receitas), Decimal(0))
        total_despesas = sum((d.valor.amount for d in despesas), Decimal(0))

        gastos_por_categoria: dict[int, Decimal] = {}
        for d in despesas:
            gastos_por_categoria[d.categoria_id] = (
                gastos_por_categoria.get(d.categoria_id, Decimal(0)) + d.valor.amount
            )

        total_despesas_money = Money(total_despesas) if total_despesas > 0 else Money(0)
        por_categoria = [
            {
                "categoria": categorias.get(cat_id, f"Categoria {cat_id}"),
                "valor": float(valor),
                "percentual": Money(valor).percentual_de(total_despesas_money)
                if total_despesas_money.amount > 0
                else 0.0,
            }
            for cat_id, valor in gastos_por_categoria.items()
        ]

        dashboard = {
            "mes": periodo.mes,
            "ano": periodo.ano,
            "total_receitas": float(total_receitas),
            "total_despesas": float(total_despesas),
            "saldo": float(total_receitas - total_despesas),
            "por_categoria": por_categoria,
        }
        self.cache.definir(chave, dashboard, ttl_segundos=300)
        return dashboard

    def exportar_pdf(self, usuario_id: int, periodo: Periodo) -> bytes:
        dados = self.montar_dashboard(usuario_id, periodo)
        return self.pdf_exporter.gerar_relatorio_mensal(dados)

    def exportar_excel(self, usuario_id: int, periodo: Periodo) -> bytes:
        dados = self.montar_dashboard(usuario_id, periodo)
        return self.excel_exporter.gerar_relatorio_mensal(dados)
