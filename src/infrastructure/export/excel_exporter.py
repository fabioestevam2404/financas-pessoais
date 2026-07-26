"""Exportador de relatório em Excel (openpyxl)."""

from __future__ import annotations

import io

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


class ExcelExporter:
    def gerar_relatorio_mensal(self, dados: dict) -> bytes:
        wb = Workbook()
        ws = wb.active
        ws.title = f"{dados['mes']:02d}-{dados['ano']}"

        ws["A1"] = f"Relatório Financeiro — {dados['mes']:02d}/{dados['ano']}"
        ws["A1"].font = Font(bold=True, size=14)

        ws["A3"], ws["B3"] = "Total de Receitas", dados["total_receitas"]
        ws["A4"], ws["B4"] = "Total de Despesas", dados["total_despesas"]
        ws["A5"], ws["B5"] = "Saldo do período", dados["saldo"]

        header_row = 7
        ws.cell(row=header_row, column=1, value="Categoria").font = Font(bold=True, color="FFFFFF")
        ws.cell(row=header_row, column=2, value="Valor Gasto").font = Font(
            bold=True, color="FFFFFF"
        )
        ws.cell(row=header_row, column=3, value="% do Total").font = Font(bold=True, color="FFFFFF")
        for col in range(1, 4):
            ws.cell(row=header_row, column=col).fill = PatternFill(
                start_color="6366F1", end_color="6366F1", fill_type="solid"
            )

        for i, item in enumerate(dados.get("por_categoria", []), start=header_row + 1):
            ws.cell(row=i, column=1, value=item["categoria"])
            ws.cell(row=i, column=2, value=item["valor"])
            ws.cell(row=i, column=3, value=f"{item['percentual']:.1f}%")

        for col, width in zip("ABC", (30, 18, 14), strict=False):
            ws.column_dimensions[col].width = width

        buffer = io.BytesIO()
        wb.save(buffer)
        return buffer.getvalue()
