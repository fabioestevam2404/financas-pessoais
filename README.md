# Sistema de Gestão Financeira Pessoal

API REST para gestão financeira pessoal — receitas, despesas, categorias,
orçamentos, metas e relatórios (dashboard + exportação PDF/Excel).

Construído seguindo Clean Architecture, com FastAPI + PostgreSQL + SQLAlchemy
+ Redis + Docker + GitHub Actions.

## Arquitetura

```
src/
├── domain/          # Entidades e regras de negócio puras (zero dependências externas)
├── application/      # Casos de uso (services) e DTOs (schemas Pydantic)
├── infrastructure/   # SQLAlchemy, JWT, Redis, exportação PDF/Excel, e-mail
├── api/v1/           # Routers FastAPI, dependências, wiring da aplicação
└── core/             # Configuração central e logging estruturado
```

Regra de dependência: `domain` não conhece nada acima dele. `infrastructure`
implementa as interfaces (Protocols) definidas em `domain/repositories`.

---

## 1. Pré-requisitos

- Docker e Docker Compose
- (Opcional, para desenvolvimento local sem Docker) Python 3.12+

---

## 2. Subindo o projeto com Docker (recomendado)

```bash
# 1. Clonar/entrar na pasta do projeto
cd financas-pessoais

# 2. Copiar o arquivo de variáveis de ambiente
cp .env.example .env
# Edite o .env e troque JWT_SECRET_KEY por um valor forte antes de produção

# 3. Subir os containers (API + PostgreSQL + Redis)
docker compose up --build
```

O `docker-compose.yml` já executa automaticamente, na inicialização do container `api`:
1. `alembic upgrade head` (aplica as migrations)
2. `python -m scripts.seed_categorias` (popula categorias padrão)
3. Sobe o servidor com `--reload`

A API estará disponível em: **http://localhost:8000**
Documentação interativa (Swagger): **http://localhost:8000/docs**
Documentação alternativa (ReDoc): **http://localhost:8000/redoc**

---

## 3. Rodando localmente sem Docker (desenvolvimento)

```bash
# 1. Criar e ativar um ambiente virtual
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# 2. Instalar dependências (inclui ferramentas de dev/teste)
pip install -r requirements-dev.txt

# 3. Subir apenas o Postgres e o Redis via Docker
docker compose up -d db cache

# 4. Configurar variáveis de ambiente
cp .env.example .env

# 5. Rodar as migrations
alembic upgrade head

# 6. Popular categorias padrão
python -m scripts.seed_categorias

# 7. Subir a API com reload automático
uvicorn src.api.v1.main:app --reload
```

---

## 4. Testando a API (passo a passo manual)

```bash
# Registrar um usuário
curl -X POST http://localhost:8000/api/v1/auth/registrar \
  -H "Content-Type: application/json" \
  -d '{"nome": "Maria Silva", "email": "maria@example.com", "senha": "senha12345"}'

# Login (retorna access_token e refresh_token)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "senha": "senha12345"}'

# Guarde o access_token retornado e use nas próximas chamadas:
export TOKEN="<access_token retornado acima>"

# Listar categorias (inclui as categorias padrão do seed)
curl http://localhost:8000/api/v1/categorias -H "Authorization: Bearer $TOKEN"

# Criar uma despesa
curl -X POST http://localhost:8000/api/v1/despesas \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"categoria_id": 5, "valor": "150.00", "data": "2026-07-20", "descricao": "Mercado", "forma_pagamento": "PIX"}'

# Ver o dashboard do mês
curl "http://localhost:8000/api/v1/relatorios/dashboard?mes=7&ano=2026" -H "Authorization: Bearer $TOKEN"

# Exportar relatório em PDF
curl "http://localhost:8000/api/v1/relatorios/exportar?mes=7&ano=2026&formato=pdf" \
  -H "Authorization: Bearer $TOKEN" -o relatorio.pdf
```

Ou, mais simples: abra **http://localhost:8000/docs** e use o botão **Authorize**
com o `access_token` para testar tudo pela interface do Swagger.

---

## 5. Rodando os testes

```bash
# Todos os testes (unitários + integração), com cobertura
pytest --cov=src --cov-report=term-missing

# Apenas testes unitários (regras de domínio, sem banco de dados)
pytest tests/unit -v

# Apenas testes de integração (API completa via SQLite em memória)
pytest tests/integration -v
```

Cobertura atual: **90%+**, com foco nas regras críticas do playbook
(autenticação, cálculo de orçamento/meta, exportação de relatórios).

---

## 6. Qualidade de código

```bash
# Lint
ruff check src tests

# Formatação
ruff format src tests

# Análise de tipos
mypy src

# Análise estática de segurança
bandit -r src -ll

# Scan de vulnerabilidades de dependências
pip-audit -r requirements.txt
```

Todos esses passos rodam automaticamente no pipeline de CI
(`.github/workflows/ci.yml`) a cada push/PR.

---

## 7. Migrations (Alembic)

```bash
# Criar uma nova migration a partir de mudanças nos modelos (src/infrastructure/db/models.py)
alembic revision --autogenerate -m "descricao_da_mudanca"

# Aplicar migrations pendentes
alembic upgrade head

# Reverter a última migration
alembic downgrade -1

# Ver histórico de migrations
alembic history
```

**Sempre revise o arquivo gerado antes de commitar** — o autogenerate nem
sempre captura 100% das mudanças (ex: renomear uma coluna aparece como
drop + add).

---

## 8. Estrutura de rotas da API

| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/api/v1/auth/registrar` | Cadastro de usuário |
| POST | `/api/v1/auth/login` | Login (rate limit: 5/min) |
| POST | `/api/v1/auth/refresh` | Renovação de access token |
| GET/POST | `/api/v1/categorias` | Listar/criar categorias |
| PUT/DELETE | `/api/v1/categorias/{id}` | Atualizar/excluir categoria |
| GET/POST | `/api/v1/receitas` | Listar/criar receitas |
| DELETE | `/api/v1/receitas/{id}` | Excluir receita |
| GET/POST | `/api/v1/despesas` | Listar/criar despesas |
| DELETE | `/api/v1/despesas/{id}` | Excluir despesa |
| GET/POST | `/api/v1/orcamentos` | Listar (com % consumido)/criar orçamento |
| GET/POST | `/api/v1/metas` | Listar/criar metas financeiras |
| PUT | `/api/v1/metas/{id}/progresso` | Atualizar progresso de uma meta |
| GET | `/api/v1/relatorios/dashboard` | Dashboard agregado do mês (cacheado) |
| GET | `/api/v1/relatorios/exportar` | Exportar relatório (`?formato=pdf` ou `xlsx`) |
| GET | `/health` | Health check |

---

## 9. Decisões de arquitetura (ADRs)

Ver `docs/adr/` para o registro de decisões importantes:
- Por que Clean Architecture em monólito modular (não microsserviços)
- Por que reportlab em vez de weasyprint para geração de PDF
- Por que mensageria (Kafka/RabbitMQ) foi adiada para uma fase futura

---

## 10. Checklist de deploy (referência rápida)

- [ ] Trocar `JWT_SECRET_KEY` por um valor forte e único em produção
- [ ] Configurar `CORS_ORIGINS` com os domínios reais do frontend
- [ ] Rodar `alembic upgrade head` no ambiente de destino
- [ ] Rodar `python -m scripts.seed_categorias` (idempotente)
- [ ] Confirmar que o pipeline de CI está verde (lint, security, testes)
- [ ] Ter um plano de rollback: reverter a imagem Docker + `alembic downgrade`
