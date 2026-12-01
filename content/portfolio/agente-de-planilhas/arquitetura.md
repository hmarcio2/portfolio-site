---
title: Arquitetura
order: 1
summary: Modular Monolith + Hexagonal, stack _data (PG16 + pgvector), multi-tenancy, dual-protocolo (REST/SSE + Google A2A) e fronteiras verificadas por AST.
---

## Estilo arquitetural: Modular Monolith + Hexagonal

A v2.0 reorganizou o código em camadas com fronteiras rígidas verificadas automaticamente por testes AST (`tests/test_architecture.py` · T-14):

| Camada / Pasta | Responsabilidade | Regra de isolamento (AST) |
|---|---|---|
| `app/domain/` | Modelos puros, `DatasetURN`, `AuthContext`, `A2ATaskState`, **Portas Hexagonais (`ports.py`)**, guarda SQL, ancoragem e relatório | Não importa FastAPI, SQLAlchemy, `asyncpg`, `services/`, `infrastructure/` nem `agents/` |
| `app/application/` | Casos de uso (`tenancy_uc`, `ingestion_uc`, `query_uc`, `a2a_uc`) | Não importa FastAPI nem SQLAlchemy; depende apenas de `domain/` e portas |
| `app/agents/sheets_analyst/` | Agente ReAct `AGT-01` com fachada pública única (`__init__.py`) | Submódulos privados (`_*.py`) não podem ser importados fora do pacote |
| `app/infrastructure/db/` | SQLAlchemy 2.0 async, `DatabaseManager` e 5 repositórios (`tenants`, `catalog`, `vector`, `conversations`, `a2a_tasks`) | Não importa FastAPI; toda consulta filtra obrigatoriamente por `project_id` |
| `app/services/` | `LocalFileStorage` / `S3Storage` (`StoragePort`), `DuckDBSandboxEngine` (`QueryEnginePort`), `Embeddings` (`EmbeddingPort`) e `DatasetStore` (modo demo) | Não importa `app/api/` |
| `app/api/` | Adaptadores finos HTTP/SSE e JSON-RPC 2.0 (`admin_routes`, `datasets_routes`, `query_routes`, `a2a_routes`, `routes` + `auth` + `dependencies`) | Apenas traduz transporte e chama casos de uso |
| `app/core/` | `AppConfig` + `config_fingerprint()` mascarado, `RequestIDMiddleware` e handler único de erros (REST + A2A) | Camada transversal única |

## Control Plane (`_data`) vs. Data Plane (DuckDB)

Uma decisão central da arquitetura (**ADR-014** e **ADR-015**) separa estritamente metadados de execução analítica:

1. **Stack compartilhada `_data` (PostgreSQL 16 multi-modal):** roda em rede privada (`data-net`, `internal: true`, sem portas públicas) com `pgvector`, `Apache AGE` e `JSONB`. O app usa database e role dedicados (`db_planilhas` / `user_planilhas`, sem privilégio de superuser) com **9 tabelas** e **26 índices** gerenciados via Alembic (`migrations/versions/0001_initial_schema.py`).
2. **Parquets particionados (`StoragePort`):** dados tabulares nunca entram como `BYTEA` no Postgres. Cada versão de planilha gera Parquets ZSTD em `tenants/{tenant}/projects/{project}/datasets/{dataset}/vN/`.
3. **DuckDB Sandbox efêmero (`QueryEnginePort`):** a cada pergunta, o motor monta apenas os Parquets de 1 a 5 datasets autorizados no projeto, aplica as 4 travas SQL e libera tudo ao fim do turno (sob semáforo `MAX_CONCURRENT_DUCKDB=2`). O SQL do LLM **nunca alcança o PostgreSQL** nem arquivos de outros tenants.

## Multi-tenancy, IAM e Dual-Protocolo

- **Hierarquia:** `tenant → project → dataset`, com endereço canônico `urn:sheets:<tenant>:<project>:<dataset>`.
- **Identidade inviolável:** `tenant_id` e `project_id` vêm exclusivamente do lookup por **hash SHA-256** da `X-API-Key` (ou `Authorization: Bearer`) — nunca de campos do body/query. Tentar acessar dataset, conversa ou Task A2A de outro projeto retorna `404` silencioso.
- **Escopos granulares:** `datasets:read`, `datasets:write` e `agent:query` (`403 FORBIDDEN_SCOPE` quando ausente) + cota diária por projeto contabilizada em `usage_events` (`429 PROJECT_QUOTA_EXCEEDED`).
- **Mesmo motor para REST e Google A2A:** tanto `POST /api/v1/query` quanto `POST /a2a` invocam exatamente o mesmo `QueryUseCase`, garantindo as mesmas regras de cota, descoberta `pgvector`, DuckDB, ancoragem e Langfuse sem duplicação.

## Ciclo de vida dos dados

| Modo | Onde vive | Retenção e exclusão |
|---|---|---|
| **Plataforma autenticada (`/api/v1/*`, `/a2a`)** | Parquets em `StoragePort` + metadados em `db_planilhas` | Configurável por projeto (`retention_days`, padrão 30 dias); soft-delete remove vetores na hora; `?purge=true` e job `purge_expired` apagam Parquets fisicamente (LGPD) |
| **Modo Demo público (`/api/v1/demo/*`)** | DuckDB em memória + `tmpfs` (512 MB no Docker), isolado do Postgres | Apagado em 30 minutos sem uso, ao clicar em "Nova planilha" ou ao reiniciar o container |
