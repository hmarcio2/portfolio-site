---
title: Ancoragem dos números
order: 5
summary: Como a checagem mecânica verifica números grandes contra os resultados SQL no REST, SSE e Google A2A — e o que ela flagrou na bateria v2.0.
---

## O problema

Modelos rápidos às vezes completam uma resposta com um número plausível **sem tê-lo calculado via SQL**. Na primeira avaliação do projeto (v1), ao negar o cálculo de "lucro" por falta de coluna de custo, o modelo ofereceu uma *"receita total de R$ 96.069,57"* sem rodar nenhuma consulta (o valor real era R$ 128.158,70).

Na bateria oficial da v2.0 (`EV-01..EV-13`, 39 execuções), o guardrail voltou a provar seu valor: **flagrou 3 ocorrências exatas** — 1 tentativa de oferecer receita sem rodar SQL em `inexistente` (alucinando `137.957,86`) e 2 casos em que o modelo acertou o valor principal via SQL, mas somou totais de linhas "de cabeça" nos insights (`128.158,70`) sem pedir `SUM` no SQL. Isso levou ao endurecimento direto de `_prompt.py`.

## Como funciona (`app/domain/grounding.py`)

Ao fim de cada turno, antes de concluir a resposta:

1. **Coleta evidências:** extrai todos os números retornados nos JSONs das ferramentas SQL executadas naquele turno + números já citados pelo usuário na conversa.
2. **Interpreta números da resposta:** suporta notação brasileira (`1.234,56`) e americana (`1,234.56`).
3. **Sinaliza divergências:** todo número ≥ 1.000 (exceto anos entre 1900 e 2100, com tolerância de 0,5% para arredondamentos) que não apareça na evidência é listado em `unverified`.

## Como chega ao consumidor (REST, SSE e Google A2A)

- **SSE (`/api/v1/query` stream e `/api/v1/demo/chat`):** emite o evento `warning` (`{"unverified": [...]}`) antes do `done`; o Web Playground exibe alerta visual no balão da resposta.
- **REST JSON (`POST /api/v1/query`):** retorna objeto explícito `"grounding": {"verified": true|false, "unverified_numbers": [...]}`.
- **Google A2A (`POST /a2a`):** inclui o mesmo objeto `grounding` dentro do Artifact estruturado `analysis_metadata`, permitindo que um agente orquestrador decida automaticamente se confia na resposta ou pede uma nova execução.
- **Relatório e Langfuse:** entra no `analise.md` e gera a nota numérica `unverified_numbers` no trace.

## Limites honestos

- **Prova proveniência, não correção da lógica:** um SQL mal formulado produz um número "ancorado" porém conceitualmente errado.
- **Números pequenos e percentuais (< 1.000)** e números por extenso não são verificados para evitar falsos alarmes em derivados simples.
- **Coincidência numérica:** um valor alucinado que por acaso coincida com outro número retornado pelo SQL passa pela checagem.
