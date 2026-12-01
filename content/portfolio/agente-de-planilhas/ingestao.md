---
title: Ingestão dos dados
order: 2
summary: Pipelines DP-01 (Parquet ZSTD até 25 MB), DP-02 (indexação semântica pgvector sem vazar células), DP-03 (expurgo LGPD) e modo demo.
---

A ingestão opera em dois fluxos compartilhando a mesma base de validação defensiva (`.csv` e `.xlsx`, anti-*zip-bomb* 20×, normalização de nomes e tipos): o fluxo **versionado multi-tenant (`DP-01` → `DP-02` → `DP-03`)** e o **Modo Demo efêmero**.

## Validações (`DP-01`)

| Verificação | Regra | Mensagem ao usuário (HTTP 422) |
|---|---|---|
| Arquivo vazio | Recusado | "O arquivo está vazio." |
| Formato | Só `.csv` e `.xlsx` | "Formato não suportado. Envie um arquivo .csv ou .xlsx." |
| Tamanho | Até **25 MB** no modo autenticado (`PORTFOLIO_SHEETS_AUTH_MAX_MB`) · **5 MB** no Modo Demo | "O arquivo excede o limite de X MB." |
| `.xlsx` válido e *zip bomb* | Zip válido e conteúdo descompactado ≤ 20× o limite | "O conteúdo descompactado do arquivo é grande demais." |
| Dimensões | Até 200.000 linhas, 100 colunas e 5 abas com dados por arquivo | Mensagem específica indicando tabela/limite |

## Pipeline versionado: Parquet ZSTD + URN + Idempotência

Ao chamar `POST /api/v1/datasets` (escopo `datasets:write`), `IngestionUseCase` executa:

1. **Validação de slug e URN:** constrói `urn:sheets:<tenant>:<project>:<dataset>` (`DatasetURN`, rejeitando caracteres inválidos e path traversal).
2. **Idempotência por `file_sha256`:** se o mesmo arquivo já for a versão atual daquele dataset, retorna a versão existente sem reescrever Parquets nem duplicar registros.
3. **Conversão para Parquet ZSTD (`convert_spreadsheet_to_parquets`):** cada aba vira um Parquet comprimido em `tenants/{t}/projects/{p}/datasets/{d}/vN/{tabela}.parquet` via `StoragePort` (`LocalFileStorage` por padrão na KVM 4 ou `S3Storage` para MinIO). No benchmark local M3, um CSV de **80.000 linhas (1,53 MB)** comprimiu para **6,2 KB em Parquet ZSTD** em **1,61 s**.
4. **Registro no Control Plane (`db_planilhas`):** persiste `datasets` e `dataset_versions` (com `tables_schema` em `JSONB` indexado com GIN e `expires_at` calculado pela retenção do projeto).

## Catálogo semântico `pgvector` (`DP-02`)

Logo após gravar a nova versão, `DP-02` gera um resumo textual **estritamente de metadados** — `slug`, `urn`, descrição fornecida pelo usuário, nomes de tabelas, colunas e tipos — **sem nunca incluir valores de células** (proteção LGPD).

- O texto é vetorizado em **768 dimensões** (`GeminiEmbeddingAdapter` via `text-embedding-004` quando `GOOGLE_API_KEY` está ativa, com fallback determinístico `DeterministicHashEmbedding` para offline/testes) e salvo em `dataset_embeddings` com índice **HNSW (`vector_cosine_ops`)**.
- Na busca (`GET /api/v1/datasets?q=...`) ou na resolução automática de `POST /api/v1/query` e `POST /a2a` (quando o consumidor omite `dataset_ids`), o banco executa distância cosseno **sempre filtrada por `project_id` e `deleted_at IS NULL`**.
- Validado no teste `EV-14` (`tests/test_tf07_eval_v2.py`) e no teste E2E real contra o PostgreSQL 16 + `pgvector`.

## Soft-delete e expurgo físico LGPD (`DP-03`)

- **`DELETE /api/v1/datasets/{did}`:** marca `deleted_at` e **apaga imediatamente os embeddings** de `dataset_embeddings` (o dataset some no mesmo instante do catálogo e da busca semântica).
- **`DELETE /api/v1/datasets/{did}?purge=true`:** além do soft-delete e da limpeza de vetores, remove fisicamente todos os Parquets no `StoragePort` e exclui definitivamente os metadados do banco (direito do titular LGPD).
- **`purge_expired` (job idempotente):** varre datasets soft-deleted ou com `expires_at` vencido e executa a limpeza física de Parquets e registros.

## O que a ingestão não resolve

- **Planilhas "bagunçadas":** cabeçalhos em várias linhas, tabelas lado a lado na mesma aba e células mescladas são lidos como vierem.
- **Fórmulas do Excel:** chegam como o último valor calculado salvo no arquivo.
- **Datas ambíguas (`03/04/2026`):** tratadas no padrão brasileiro (`dd/mm/aaaa`).
