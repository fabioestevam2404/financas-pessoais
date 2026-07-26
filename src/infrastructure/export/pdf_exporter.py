"""Exportador de relatório em PDF (reportlab).

Escolhido reportlab em vez de weasyprint por não exigir dependências
de sistema (libpango, etc.), simplificando o Dockerfile.
"""

from __future__ import annotations

import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class PDFExporter:
    def gerar_relatorio_mensal(self, dados: dict) -> bytes:
        """dados: {mes, ano, total_receitas, total_despesas, saldo, por_categoria: [...] }"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        elementos = []

        titulo = f"Relatório Financeiro — {dados['mes']:02d}/{dados['ano']}"
        elementos.append(Paragraph(titulo, styles["Title"]))
        elementos.append(Spacer(1, 12))

        resumo = (
            f"Total de Receitas: R$ {dados['total_receitas']:.2f}<br/>"
            f"Total de Despesas: R$ {dados['total_despesas']:.2f}<br/>"
            f"Saldo do período: R$ {dados['saldo']:.2f}"
        )
        elementos.append(Paragraph(resumo, styles["Normal"]))
        elementos.append(Spacer(1, 20))

        tabela_dados = [["Categoria", "Valor Gasto", "% do Total"]]
        for item in dados.get("por_categoria", []):
            tabela_dados.append(
                [item["categoria"], f"R$ {item['valor']:.2f}", f"{item['percentual']:.1f}%"]
            )

        tabela = Table(tabela_dados, colWidths=[200, 150, 100])
        tabela.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#6366F1")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                ]
            )
        )
        elementos.append(tabela)

        doc.build(elementos)
        return buffer.getvalue()
