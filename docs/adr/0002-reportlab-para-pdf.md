# ADR 0002: reportlab em vez de weasyprint para geração de PDF

## Status
Aceito

## Contexto
O sistema precisa exportar relatórios financeiros em PDF. As duas opções
mais populares em Python são `weasyprint` (renderiza HTML/CSS para PDF) e
`reportlab` (API programática para desenhar o PDF diretamente).

## Decisão
Usar `reportlab`.

## Justificativa
- `weasyprint` depende de bibliotecas de sistema (libpango, libcairo, etc.),
  o que aumenta a complexidade e o tamanho da imagem Docker.
- `reportlab` é uma dependência puramente Python, simplificando o
  Dockerfile e reduzindo a superfície de possíveis problemas de build em
  diferentes ambientes (CI, produção).
- Para relatórios estruturados (tabelas, resumos), a API do reportlab é
  suficiente e não exige a flexibilidade de layout do HTML/CSS.

## Consequências
- Se no futuro o relatório precisar de um layout visual muito mais
  elaborado (próximo de um design de marketing), reavaliar `weasyprint` ou
  um serviço externo de geração de PDF.
