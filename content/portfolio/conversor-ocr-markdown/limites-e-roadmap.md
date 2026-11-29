---
title: Limites e próximos passos
order: 6
summary: "O que o conversor já resolve, o que o benchmark não prova, os cuidados de privacidade e os próximos passos."
---

## O que o conversor já entrega

A partir das lições do benchmark, o projeto deixou de ser apenas um conjunto de avaliação e passou a entregar a aplicação completa:

- **Pipeline adaptativo (`app/pipeline.py`):** roda o Tesseract rápido primeiro; quando `assess_ocr_quality` detecta falha silenciosa (poucas palavras, confiança média < 62% ou ruído), aplica ampliação para 300 dpi + *deskew* + binarização (`tesseract_up_prep`); se ainda ficar fraco e houver chave configurada, aciona o Gemini Vision apenas nas páginas difíceis.
- **Estrutura em Markdown a partir do Tesseract (`app/markdown.py`):** usa a saída TSV do Tesseract para inferir títulos (`#` e `##`) pela altura relativa da fonte, listas com marcadores ou numeração, tabelas simples por espaçamento de colunas e junção de palavras hifenizadas.
- **Métrica de estrutura (`score_structure` em `app/metrics.py`):** mede o F1 de títulos, itens de lista e linhas de tabela preservados no Markdown gerado.
- **Pós-correção por LLM com trava anti-alucinação:** corrige erros típicos de OCR, mas exige preservação exata de todos os números do documento e `word_f1 >= 0,72`.
- **API FastAPI, fila assíncrona de jobs, interface web, Langfuse, Docker e CI/CD.**

## O que o benchmark não prova

- **Amostra pequena:** 11 páginas, 4 documentos, uma execução. As diferenças de poucos pontos não são conclusivas.
- **Escaneamentos simulados**, a partir de PDFs digitais: sem papel amassado, manchas reais, carimbos, manuscritos nem tabelas desenhadas à mão. O nível `rough` mistura vários defeitos e não os separa.
- **Gabarito pela camada de texto, na ordem do PDF:** o CER e o WER são pessimistas, e por isso a comparação usa o chrF e o F1 ([Métricas](@root/portfolio/conversor-ocr-markdown/metricas.html)).
- **Possível memorização** do Gemini nos dois artigos públicos do arXiv.
- **Cada motor numa configuração razoável, sem ajuste fino.** O Docling foi testado só com o EasyOCR; o Tesseract com `psm 3`.

## Riscos do produto e como o pipeline os mitiga

- **Privacidade em nuvem (LGPD):** o Gemini envia a imagem da página para a API do Google. Para documentos sensíveis, a interface e a API oferecem os modos **Só local (`tesseract` e `tesseract_prep`)**, que rodam 100% na CPU local sem enviar nenhum byte para fora, além de apagar os arquivos temporários imediatamente no bloco `finally`.
- **Sem GPU, o Docling não cabe na VPS:** com 16 s por página na RTX 3060 (e mais de 100 s em CPU), o Docling ficou isolado para uso local/benchmark, enquanto a imagem Docker de produção combina Tesseract + OpenCV + fallback Gemini.
- **Falha silenciosa do Tesseract:** mitigada pelo detector `assess_ocr_quality`, que inspeciona contagem de palavras, confiança média do TSV e proporção de caracteres alfanuméricos.
- **Alucinação numérica em pós-correção por LLM:** mitigada pela trava `validate_post_correction`, que rejeita qualquer edição que altere, omita ou invente dígitos.

## Próximos passos

1. **Publicar o repositório `portfolio-ocr` no GitHub** e ativar o subdomínio `ocr.` na VPS junto aos demais serviços.
2. **Ampliar o benchmark com escaneamentos reais** e transcrição humana revisada em ordem de leitura (incluindo avaliação sistemática com `score_structure`).
3. **Worker opcional em Redis/GPU** caso o volume de lotes ou o uso do Docling em produção justifique separar a fila em outro container.
4. Testar outros motores de OCR dentro do Docling (RapidOCR) e modos adicionais de segmentação (`--psm 6`, `--psm 4`) no Tesseract.

## Decisões que valem ser revistas no futuro

| Decisão | Motivo atual | Quando mudar |
|---|---|---|
| Cinco métricas (`chrF`, `F1`, `CER`, `WER`, `score_structure`) | O gabarito do PDF não segue a ordem visual de leitura | Com gabarito de escaneamentos reais revisto manualmente |
| Degradação simulada | Dá gabarito exato e controle determinístico | Assim que houver conjunto de escaneamentos reais anotados |
| Fila assíncrona em memória (`asyncio.Queue`) | Simples, sem custo de RAM extra na VPS para a demo | Se houver múltiplos workers ou necessidade de persistência entre reinícios (migrar para Redis) |
| Gemini Flash-Lite como fallback de nuvem | Barato, rápido e excelente em páginas degradadas (95,2% chrF) | Se o custo por página ou exigências contratuais pedirem VLM local |
| Tesseract `fast` como primeiro passo | 3× mais rápido que o `best` sem perda relevante no benchmark | Se uma amostra maior mostrar ganho expressivo do `best` |
