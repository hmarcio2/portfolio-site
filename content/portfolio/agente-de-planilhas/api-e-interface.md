---
title: API, protocolo A2A e interface
order: 7
summary: Rotas REST/SSE (/api/v1/*), protocolo Google Agent2Agent (Agent Card + JSON-RPC 2.0 /a2a), contratos de erro com error_id e Web Playground v2.0.
---

## 1. API Convencional (REST + SSE · `/api/v1`)

| Método e rota | Auth / Escopo | Função |
|---|---|---|
| `GET /health` | Público | Saúde da API, `db` (`ok\|disabled\|error`) e `storage` (200 ou 503) |
| `POST /api/v1/admin/tenants` | `X-Admin-Key` | Cria tenant (201 / 409) |
| `POST /api/v1/admin/tenants/{tid}/projects` | `X-Admin-Key` | Cria projeto com cota diária e retenção padrão |
| `POST /api/v1/admin/projects/{pid}/keys` | `X-Admin-Key` | Emite API Key escopada (retorna segredo 1 única vez; salva só hash SHA-256) |
| `DELETE /api/v1/admin/keys/{kid}` | `X-Admin-Key` | Revoga API Key imediatamente |
| `GET /api/v1/auth/me` | `X-API-Key` | Introspecção do tenant, projeto, escopos e cota |
| `POST /api/v1/datasets` | `datasets:write` | Upload ≤ 25 MB → Parquet ZSTD + `pgvector` (idempotente por SHA-256) |
| `GET /api/v1/datasets?page&size&q` | `datasets:read` | Lista paginada ou busca semântica (`?q=`) no projeto |
| `GET /api/v1/datasets/{did}/schema` | `datasets:read` | URN canônico, versão atual e esquema das tabelas/colunas |
| `DELETE /api/v1/datasets/{did}?purge=bool` | `datasets:write` | Soft-delete + remoção imediata de vetores (ou expurgo físico imediato) |
| `POST /api/v1/query` | `agent:query` | Consulta 1..5 datasets (explícitos ou `pgvector`) em JSON síncrono ou SSE (`stream: true`) |
| `GET /api/v1/conversations/{cid}/report.md` | `datasets:read` | Relatório Markdown auditável com URNs e SQL executado |
| `POST /api/v1/feedback` | `X-API-Key` ou demo | Registra 👍/👎 vinculado ao `trace_id` emitido |
| `/api/v1/demo/*` | Público (IP limit) | Modo Demo efêmero (≤ 5 MB, 30 min TTL, sem Postgres) |

Eventos SSE emitidos por `POST /api/v1/query` (`stream: true`): `meta`, `datasets`, `tool`, `chart`, `delta`, `warning`, `done` ou `error`.

## 2. Protocolo Google Agent2Agent (A2A)

Para consumo direto por outros agentes e orquestradores, a plataforma expõe:

- **`GET /.well-known/agent.json` (público):** publica o **Agent Card** declarando URL `/a2a`, esquema de autenticação `apiKey` (`X-API-Key`), `streaming: true` e 3 skills (`analyze_dataset`, `describe_schema`, `generate_chart_spec`).
- **`POST /a2a` (JSON-RPC 2.0 · `agent:query`):**
  - `message/send`: executa a análise, persiste a Task em `a2a_tasks` e retorna `Task` com 2 Artifacts estruturados (`answer` em texto e `analysis_metadata` em JSON com `datasets_used`, `queries`, `charts`, `grounding`, `trace_id`, `request_id`).
  - `message/stream`: stream SSE em envelope JSON-RPC 2.0 (`TaskStatusUpdateEvent` e `TaskArtifactUpdateEvent`).
  - `tasks/get` e `tasks/cancel`: consulta e cancelamento cooperativo de Tasks do próprio projeto (cross-tenant retorna `-32001 TASK_NOT_FOUND`; cancelar task terminal retorna `-32002 TASK_NOT_CANCELABLE`).
- Um cliente funcional de exemplo está em `examples/a2a_client.py`.

## Contrato único de erros (`X-Request-ID` + `error_id`)

Um único handler global em `app/core/errors.py` padroniza erros REST (`{error, code, error_id, request_id, retryable}`) e converte automaticamente qualquer `AppError` para JSON-RPC 2.0 no `/a2a` (`error.data.{code, error_id, request_id}`), sem nunca vazar stacktraces ou detalhes internos.

## Web Playground v2.0 (`web/`)

HTML, CSS e JS puros + Chart.js (zero etapa de build), com cliente único `apiFetch` (injeta `X-Request-ID`, trata `ApiError` com `error_id`, suporta botão **Parar** via `AbortController` e feedback 👍/👎) e duas abas:

1. **Modo Demo (efêmero · 30 min):** upload arrastando o arquivo, esquema das tabelas, chat SSE, gráficos e download de `analise.md`.
2. **Playground API / A2A (API Key):** conecta via `X-API-Key`, sobe datasets ≤ 25 MB, faz busca semântica (`pgvector`), permite marcar de 1 a 5 datasets para JOIN (ou deixar em branco para seleção automática), exclui com `?purge=true` e inclui um **Inspetor REST & Google A2A** com snippets `cURL` prontos e link direto para o Agent Card.
