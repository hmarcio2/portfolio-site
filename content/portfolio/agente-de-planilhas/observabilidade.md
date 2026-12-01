---
title: Observabilidade e privacidade
order: 8
summary: Fingerprint mascarado, correlação X-Request-ID/error_id, traces e feedback no Langfuse, usage_events e proteção LGPD no pgvector.
---

## Logs estruturados, fingerprint e correlação

- **Startup auditável (`config_fingerprint()`):** loga toda a configuração ativa em JSON mascarando 100% dos segredos (`GOOGLE_API_KEY`, `DATABASE_URL`, `ADMIN_API_KEY`, `S3_SECRET_KEY`, `SENTRY_DSN` — validado em `T-13`).
- **Correlação fim a fim:** `RequestIDMiddleware` propaga `X-Request-ID` em 100% das respostas REST, SSE e Google A2A; erros recebem `error_id` único correlacionável com logs JSON e Sentry.
- **Contabilização de uso (`usage_events`):** cada análise autenticada (canal `rest` ou `a2a`) registra tokens de entrada/saída e custo estimado em USD para enforcement de cota diária e controle financeiro.

## Traces e notas no Langfuse

Com as chaves configuradas (Cloud free tier no Lançamento 1 para poupar ~3–5 GiB de RAM na VPS), cada consulta vira um trace (`sheet-turn` no demo, `sheet-query-v2` na API/A2A) com spans `generation` e `tool` (`run_sql`, `describe_table`, `make_chart`) e 4 sinais:

| Nota | Tipo | O que mede |
|---|---|---|
| `unverified_numbers` | numérica | Quantos números ≥ 1.000 da resposta não apareceram no SQL |
| `tool_errors` | numérica | Chamadas de ferramenta que falharam (mesmo com autocorreção) |
| `no_query` | booleana | Resposta gerada sem SQL bem-sucedido |
| `user_feedback` | booleana | Voto 👍/👎 enviado em `POST /api/v1/feedback` (aceito apenas para `trace_id` emitido naquela sessão/projeto) |

## Privacidade e LGPD

| Camada | Proteção implementada |
|---|---|
| **Catálogo vetorial (`DP-02`)** | `dataset_embeddings` indexa apenas descrição, nomes de tabelas e colunas — **nunca valores de células** |
| **Expurgo físico (`DP-03`)** | Soft-delete apaga embeddings imediatamente; `DELETE ?purge=true` e `purge_expired` removem Parquets do disco e registros do banco |
| **Traces Langfuse** | `LANGFUSE_CAPTURE_CONTENT=false` por padrão; nome de arquivo nunca vai no trace; PII textual mascarado pelo `portfolio-core` |
| **API Keys** | Segredo exibido 1 única vez na emissão; apenas `key_prefix` + hash `SHA-256` ficam salvos |
