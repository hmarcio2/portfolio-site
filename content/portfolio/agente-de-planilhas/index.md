---
title: Agente analista de planilhas
date: 2026-11-30
seq: 5
category: agentes-rag
status: local
stage: 4
kind: Aplicação
image: assets/images/proj-planilhas.jpg
highlight_metric: "13/13 maioria · 128 testes · REST + A2A"
target_host: "planilhas.seudominio.com"
infra: "FastAPI · DuckDB · PG16/pgvector · Docker (182 MiB)"
repo: https://github.com/hmarcio2/portfolio-planilhas
summary: Plataforma analítica multi-tenant com DuckDB travado (JOIN entre até 5 planilhas), catálogo semântico pgvector, ancoragem numérica, API REST/SSE, protocolo Google A2A e modo demo efêmero.
tags: [DuckDB, Parquet, PostgreSQL, pgvector, Google A2A, Multi-tenant, agente ReAct, SQL seguro, avaliação]
---

## O que é

Uma **plataforma analítica de planilhas (v2.0)** que recebe arquivos `.csv` ou `.xlsx`, converte para **Parquet ZSTD** particionado por cliente/projeto e responde perguntas em linguagem natural executando **SQL real em DuckDB somente leitura** — inclusive cruzando (**JOIN**) de **1 a 5 planilhas** simultaneamente — com gráficos, relatório auditável em Markdown e **checagem mecânica de ancoragem** dos números.

Evolução completa da versão inicial: além do **Modo Demo** público e efêmero (sem login, 5 MB, TTL de 30 min), a plataforma agora opera como serviço **multi-tenant** com isolamento por **API Key (SHA-256)** e **duas superfícies de consumo** sobre o mesmo núcleo analítico:

- **API Convencional (REST + SSE · `/api/v1/*`)** para aplicações web, ERPs e pipelines;
- **Protocolo Google Agent2Agent (`/.well-known/agent.json` + `POST /a2a` JSON-RPC 2.0)** para ser consumido diretamente por outros agentes de IA com Tasks persistidas e Artifacts estruturados.

## Como funciona

```mermaid
flowchart LR
    U["Web Playground / App REST\n(/api/v1/* ou /api/v1/demo/*)"]:::client --> API["planilhas-api v2.0\nFastAPI · Hexagonal · AGT-01"]:::svc
    A2A["Outro Agente IA\n(Google A2A · /a2a)"]:::client --> API
    API -->|"Control Plane + pgvector HNSW"| PG[("Stack _data\nPostgreSQL 16 + pgvector + AGE")]:::data
    API -->|"Parquets ZSTD por tenant/projeto"| PQ[("StoragePort\nFS local / S3")]:::data
    API -->|"1..5 datasets (JOIN)"| DK[("DuckDB Sandbox\n(TRAVADO)")]:::db
    API -->|"SQL + síntese + ancoragem"| LLM["Gemini Flash-Lite\n(+ fallback Ollama local)"]:::ai

    classDef client fill:#cffafe,stroke:#0891b2,stroke-width:2px,color:#164e63
    classDef svc fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#3b0764
    classDef data fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px,color:#1e1b4b
    classDef db fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#064e3b
    classDef ai fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f
```

## Estado

- **Plataforma v2.0 implementada e validada ponta a ponta (`TF-00` a `TF-07`):** **128 testes pytest** na API (incluindo AST de fronteiras hexagonais `T-14`, multi-tenancy/escopos/cotas, DP-01/02/03, SQL adversarial, JOIN multi-dataset, Google A2A e modo demo) + **5 testes** na stack `_data` + **E2E ao vivo** contra o PostgreSQL 16 + `pgvector` real.
- **Avaliação real com LLM (`EV-01..EV-14`, `--runs 3`):** **13/13 (100% por maioria)** em 39 execuções com `gemini-flash-lite-latest` (10 casos de planilha única + 3 casos de **JOIN multi-dataset**) + descoberta semântica `pgvector` validada (`EV-14`).
- **Docker medido e calibrado para a VPS Hostinger KVM 4 (16 GB RAM · 8 vCPUs):** `planilhas-api` (527 MB) mediu **172,9 MiB** em repouso e **182,3 MiB** sob carga concorrente (CSV 80k linhas + `pgvector` + REST + A2A); `data-postgres` (460 MB) mediu **89–112 MiB**.
- **Documentação As-Built completa (Modelo Tipo 2):** também disponível em `docs/` no [repositório do projeto](https://github.com/hmarcio2/portfolio-planilhas) com visões Executiva, Técnica e Runbooks SRE.
- **Próximo marco (`TF-08`):** publicação na Hostinger KVM 4 junto com o site do portfólio e a stack `_data`.

## Resultados em números

| O quê | Resultado medido (2026-11-30) | Detalhe |
|---|---|---|
| Avaliação N× (`EV-01..EV-13`, 13 casos × 3 execuções = 39 rodadas) | **13/13 (100% maioria)** · 36/39 runs OK | [Avaliação](@root/portfolio/agente-de-planilhas/avaliacao.html) |
| JOIN multi-dataset (`vendas` × `catalogo` · 3 casos × 3 runs) | **3/3 por maioria** com SQL DuckDB verificado | [Avaliação](@root/portfolio/agente-de-planilhas/avaliacao.html) |
| Descoberta semântica `pgvector` (`EV-14`) | **100%** (ranqueia `vendas` e `catalogo` sem vazar células) | [Ingestão](@root/portfolio/agente-de-planilhas/ingestao.html) |
| Latência e custo real (`gemini-flash-lite-latest`) | **`p50 = 2,5 s` · `p95 = 3,72 s`** · **US$ 0,0139** nas 39 runs (**US$ 0,36 / 1.000 análises**) | [Avaliação](@root/portfolio/agente-de-planilhas/avaliacao.html) |
| Compressão Parquet ZSTD (80.000 linhas / 1,53 MB CSV) | **6,2 KB** gravados em **1,61 s** | [Operação](@root/portfolio/agente-de-planilhas/operacao.html) |
| Consumo medido em Docker sob carga (M3) | **`planilhas-api`: 182,3 MiB** · **`data-postgres`: 111,6 MiB** | [Operação](@root/portfolio/agente-de-planilhas/operacao.html) |
| Suíte automatizada | **128 testes** (API) + **5 testes** (`_data`) + **E2E PG16 ao vivo** | [Avaliação](@root/portfolio/agente-de-planilhas/avaliacao.html) |

## Tecnologias

Python 3.12+, FastAPI e SSE, **Google Agent2Agent (A2A · JSON-RPC 2.0)**, SQLAlchemy 2.0 async, `asyncpg`, Alembic, **PostgreSQL 16 + `pgvector` (HNSW) + Apache AGE**, DuckDB 2.0, Parquet ZSTD, pandas e openpyxl, `portfolio-core` (Gemini Flash-Lite + fallback automático Ollama local), Web Playground + Chart.js, Langfuse, Sentry e Docker.
