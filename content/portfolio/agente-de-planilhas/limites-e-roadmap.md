---
title: Limites e próximos passos
order: 10
summary: O que já foi concluído na v2.0, os limites conhecidos honestos e o que fica para o deploy na VPS (TF-08) e próximas releases.
---

## O que evoluiu da v1 para a v2.0

- [x] Stack compartilhada `_data` (PostgreSQL 16 + `pgvector` + `Apache AGE`) com backup/restore verificado (`TF-00`).
- [x] Arquitetura Hexagonal + Alembic (9 tabelas, 26 índices) + testes AST (`TF-01`).
- [x] Multi-tenancy (`tenant → project → dataset`), API Keys SHA-256 com escopos, cotas diárias e CLI `bootstrap` (`TF-02`).
- [x] Ingestão versionada ≤ 25 MB em Parquet ZSTD, catálogo semântico `pgvector` sem vazar células e expurgo LGPD (`TF-03`).
- [x] `DuckDBSandboxEngine` multi-dataset (JOIN entre até 5 planilhas) + REST/SSE `/api/v1/query` (`TF-04`).
- [x] Protocolo **Google Agent2Agent (A2A)** (`/.well-known/agent.json`, `POST /a2a`, Tasks persistidas, Artifacts e cliente exemplo) (`TF-05`).
- [x] Modo Demo efêmero `/api/v1/demo/*`, `/api/v1/feedback` e Web Playground v2.0 (`TF-06`).
- [x] Rodada oficial de avaliação N× (`EV-01..EV-14`, `--runs 3`, 39 execuções) fechando em **13/13 (100% por maioria)** + benchmarks Docker M1–M4 (`TF-07`).
- [x] Documentação As-Built modular (Modelo Tipo 2) em `docs/` no repositório do projeto (`TF-08.3` parcial).

## Limites conhecidos

- **Publicação na VPS (`TF-08.1` / `TF-08.2`):** toda a stack está calibrada e medida localmente, mas o deploy na Hostinger KVM 4 ainda será executado (e o billing do GitHub Actions precisa ser liberado para o pipeline GHCR).
- **Planilhas "bagunçadas" e fórmulas:** assume 1 tabela por aba com cabeçalho na primeira linha; fórmulas do Excel chegam como último valor salvo; `.xls` antigo e arquivos com senha não são suportados.
- **Conteúdo enviado ao provedor LLM:** até 30 linhas por resultado SQL (células ≤ 200 chars) são enviadas ao provedor de IA. Antes de abrir a demo pública, conferir os termos do plano pago/gratuito do Google.
- **Ancoragem:** verifica números ≥ 1.000 (não prova correção semântica de um SQL mal formulado).
- **A2A Push Notifications:** declarado `pushNotifications: false`; consumidores usam `message/send`, `message/stream` ou `tasks/get`.

## Próximos passos

- [ ] **Lançamento 1 na Hostinger KVM 4 (`TF-08`):** subir `portfolio-edge`, `_data`, `planilhas-api` e `portfolio-site`, validar `docker stats` em produção e publicar a URL ao vivo na documentação.
- [ ] **`REL-02`:** BYOK (chave LLM por projeto), linhagem de datasets usando `Apache AGE` (já instalado no `_data`), webhooks A2A (`pushNotifications`) e exportação de relatório em PDF/DOCX com gráficos.
- [ ] **`REL-03`:** extrair `DuckDBSandboxEngine` para container `duckdb-runner` dedicado atrás de `QueryEnginePort` caso a concorrência cresça além de uma única VPS.
