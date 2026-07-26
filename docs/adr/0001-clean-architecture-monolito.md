# ADR 0001: Clean Architecture em monólito modular (não microsserviços)

## Status
Aceito

## Contexto
O sistema precisa ser organizado de forma que regras de negócio (cálculo de
orçamento, progresso de metas, validações) não fiquem acopladas a FastAPI ou
SQLAlchemy, permitindo testá-las isoladamente e trocar frameworks no futuro
sem reescrever tudo.

## Decisão
Adotar Clean Architecture (domain → application → infrastructure → api) em
um único deployable (monólito modular), não microsserviços.

## Justificativa
- O volume de dados e usuários de um sistema de gestão financeira pessoal
  não justifica, nesta fase, a complexidade operacional de múltiplos
  serviços (deploy independente, comunicação de rede, consistência
  eventual).
- Um monólito modular com fronteiras internas bem definidas permite migrar
  para microsserviços no futuro, se necessário, extraindo um módulo por vez.
- Evita a armadilha de "microsserviços prematuros" citada no playbook de
  desenvolvimento.

## Consequências
- Deploy mais simples (uma imagem Docker).
- Escalabilidade horizontal ainda é possível (API stateless, múltiplas
  réplicas atrás de um load balancer).
- Se o produto crescer significativamente (ex: virar multi-tenant B2B em
  larga escala), reavaliar esta decisão.
