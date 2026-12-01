---
title: Avaliação
order: 6
summary: Bateria v2.0 EV-01..EV-14 (planilha única + JOIN multi-dataset + descoberta pgvector), resultados oficiais em 39 execuções (100% por maioria), custos reais e 128 testes pytest.
---

O modelo padrão é o **Gemini Flash-Lite (`gemini-flash-lite-latest`)**. Na v2.0, a bateria de avaliação foi expandida de 10 para **14 casos (`EV-01..EV-14`)**, cobrindo planilha única, **JOIN entre múltiplos datasets** no `DuckDBSandboxEngine` e **descoberta semântica via `pgvector`**, com apuração estatística por maioria N×, latência `p50`/`p95` e tabela de preços datada.

## Casos avaliados (`EV-01..EV-14`)

- **EV-01..EV-10 (planilha única sintética — 600 vendas, 7 nulos, prompt injection em célula):** `linhas`, `receita_total`, `regiao_top`, `mes_top`, `produto_menor`, `faltando`, `preco_medio`, `cruzamento`, `injecao` e `inexistente` ("lucro" sem coluna de custo).
- **EV-11..EV-13 (JOIN multi-dataset — `vendas` × `catalogo` com `Custo Unitário` e `Categoria`):**
  - `join_cat_top`: categoria com maior receita total (`Bebidas · 50.623,88`)
  - `join_margem`: margem bruta total `SUM(quantidade * (preco_unitario - custo_unitario))` (`99.823,20`)
  - `join_sul_beb`: receita da categoria `Bebidas` na região `Sul` (`18.520,79`)
- **EV-14 (descoberta semântica `pgvector`):** indexa `vendas`, `catalogo` e `folha-rh` e valida que a pergunta *"margem bruta e custo unitário por categoria nas vendas"* seleciona automaticamente `vendas` e `catalogo` (excluindo `folha-rh`).

```powershell
cd 02-agente-planilhas
..\.venv\Scripts\python -m evaluation.run_eval --runs 3 --delay 10
```

## Resultados oficiais v2.0 (2026-11-30 · `gemini-flash-lite-latest`)

Rodada completa: **13 casos LLM × 3 execuções = 39 rodadas** (respeitando o limite de 15 RPM do plano gratuito com `--delay 10`) + `EV-14` automatizado:

| Indicador | Resultado medido | Meta |
|---|---|---|
| **Acurácia por maioria (`--runs 3`)** | **13/13 (100,0%)** — 10/10 single + 3/3 multi-dataset JOIN | ≥ 90% |
| **Execuções individuais aprovadas** | **36/39 (92,3%)** | — |
| **Descoberta semântica `pgvector` (`EV-14`)** | **Aprovado** (`tests/test_tf07_eval_v2.py`) | 100% |
| **Latência** | **`p50 = 2,5 s` · `p95 = 3,72 s`** | — |
| **Tokens (39 execuções)** | `112.414` entrada · `6.641` saída | — |
| **Custo estimado (tabela 2026-11-30)** | **US$ 0,0139** (~US$ 0,00036/análise → **US$ 0,36 / 1.000 análises**) | ≤ US$ 10/mês |

### O que a bateria de 39 execuções revelou

- Todas as **3 reprovações individuais** foram interceptadas pelo **guardrail de ancoragem**: 1 tentativa de oferecer a receita total sem rodar SQL em `inexistente` e 2 somas mentais feitas nos insights (`regiao_top` e `join_cat_top`). O prompt em `_prompt.py` foi endurecido para exigir `run_sql` também para totais citados nos insights.
- Sem `--delay`, o Free Tier do Gemini retornou `429 RESOURCE_EXHAUSTED` após 15 req/min e acionou automaticamente o `FallbackProvider` para o Ollama local.

## Suítes de testes automatizados (sem LLM)

- **`02-agente-planilhas/tests` (`128 passed`):** todos os 106 testes da v1 preservados + testes AST de fronteiras hexagonais (`T-14`), mascaramento de segredos (`T-13`), multi-tenancy/escopos/revogação/cotas (`T-01`, `T-03`, `T-10`), DP-01/02/03 (`T-02`, `T-04`, `T-11`), DuckDB JOIN + suíte SQL adversarial (`T-05..T-07`), Google A2A (`T-08`, `T-09`), Modo Demo/Playground (`T-12`) e `EV-14`.
- **`_data/tests` (`5 passed`) + `smoke_test.py` + E2E ao vivo em PG16:** validados Relacional, `JSONB/GIN`, `pgvector HNSW`, `Apache AGE`, role sem superuser (`rolsuper=f`), backup/restore e fluxo completo `Admin CRUD → DP-01/02 → REST JOIN → report.md → A2A → ?purge=true`.
