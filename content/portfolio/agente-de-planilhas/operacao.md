---
title: Operação
order: 9
summary: Quickstart com stack _data, Alembic e CLI bootstrap, benchmarks reais em Docker (M1-M4) calibrados para a Hostinger KVM 4 e backup/restore verificado.
---

## Rodar localmente (stack `_data` + API v2.0)

```bash
# 1. Subir a stack compartilhada _data (PostgreSQL 16 + pgvector + Apache AGE · porta local 15432)
cd _data
python scripts/gen_env.py
docker compose -f compose.yml -f compose.local.yml up -d --build
python scripts/smoke_test.py

# 2. Aplicar migrações Alembic (9 tabelas + 26 índices) e provisionar tenant/projeto/API Key
cd ../02-agente-planilhas
# Defina DATABASE_URL=postgresql+asyncpg://user_planilhas:<SENHA>@127.0.0.1:15432/db_planilhas
alembic upgrade head
python -m app.cli bootstrap --tenant dev --project default

# 3. Subir a API (REST + SSE + Google A2A + Web Playground)
uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000
```

Para LLM real, defina `GOOGLE_API_KEY`; com `LOCAL_LLM_ENABLED=true`, o Ollama local (`llama3.1:8b`) assume automaticamente se a API do Google falhar ou atingir limite de cota.

## Principais variáveis de ambiente (`.env.example`)

| Variável | Padrão | Papel |
|---|---|---|
| `DATABASE_URL` | — | Conexão asyncpg com `db_planilhas` na rede interna `data-net` |
| `ADMIN_API_KEY` | — | Chave administrativa para `/api/v1/admin/*` |
| `STORAGE_BACKEND` / `STORAGE_ROOT` | `fs` / `/srv/data/parquet` | Volume montado (padrão KVM 4) ou `s3` (MinIO opcional) |
| `PORTFOLIO_SHEETS_AUTH_MAX_MB` / `_MAX_MB` | `25` / `5` | Limite autenticado (25 MB) vs. Modo Demo (5 MB) |
| `PORTFOLIO_SHEETS_MAX_CONCURRENT_DUCKDB` | `2` | Semáforo de sandboxes DuckDB simultâneos |
| `LLM_PROVIDER` / `LLM_MODEL` / `LOCAL_LLM_ENABLED` | `google_genai` / `gemini-flash-lite-latest` / `false` (VPS) | Provedor primário + reserva local Ollama |

## Benchmarks reais em Docker (M1–M4 · Hostinger KVM 4 16 GB / 8 vCPUs)

Medidos localmente em 2026-11-30 com `data-postgres` + `planilhas-api` conectados na rede `data-net`:

| Cenário | `data-postgres` (PG16 + pgvector + AGE) | `planilhas-api` (FastAPI + DuckDB) | Resultado |
|---|---|---|---|
| **Tamanho da imagem** | **460 MB** | **527 MB** | Builds multi-stage enxutos |
| **M1/M2 · Repouso (Idle)** | **89,18 MiB** (`0,00%` CPU) | **172,9 MiB** (`0,24%` CPU) | **~262 MiB** combinados em repouso |
| **M3 · Carga real** (CSV 80k linhas / 1,53 MB → Parquet ZSTD 6,2 KB em `1,61 s` + 4 reqs concorrentes `pgvector` + REST JOIN + A2A em `0,74 s`) | **111,6 MiB** (`0,03%` CPU) | **182,3 MiB** (`0,27%` CPU) | Picos extremamente baixos e previsíveis |
| **M4 · Teto calibrado em `compose.yml`** | **`mem_limit: 1536m`** (`cpus: 2.0`) | **`mem_limit: 1536m`** (`cpus: 2.0`, `tmpfs 512m`) | Lançamento 1 (Edge + Site + `_data` + Planilhas) ocupa teto de **3,4 GiB (21% da KVM 4)**, deixando **~9,6 GiB livres** |

O proxy `deploy/planilhas.caddy` foi calibrado com `request_body.max_size 26MB` e `flush_interval -1` para streaming SSE e A2A.

## Backup, restore e testes

```bash
# Backup pg_dump + teste automático de restauração em banco temporário (validado)
python _data/scripts/backup.py --db db_planilhas --verify-restore

# Testes automatizados (128 API + 5 _data)
cd 02-agente-planilhas && ../.venv/Scripts/python -m pytest -q
cd ../_data && ../.venv/Scripts/python -m pytest -q
```
