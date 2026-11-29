---
title: Conversor OCR para Markdown
date: 2026-11-14
seq: 6
category: documentos
status: local
stage: 4
kind: Aplicação
image: assets/images/proj-ocr.jpg
highlight_metric: "chrF 95,2% · 87 testes"
target_host: "ocr.seudominio.com"
infra: "FastAPI · Fila Assíncrona · Docker · Langfuse"
summary: "Conversor adaptativo de PDF e imagem para Markdown estruturado (Tesseract TSV, pré-processamento sob demanda e fallback para Gemini Vision), guiado por um benchmark próprio em páginas em português."
tags: [OCR, Tesseract, Docling, Gemini, FastAPI, avaliação, benchmark]
---

## O que é

Enviar um PDF escaneado ou uma foto de documento e receber um `.md` estruturado com títulos, listas e tabelas. O diferencial do projeto foi **medir antes de construir o pipeline**: primeiro construí um benchmark reprodutível comparando motores de OCR (Tesseract em 5 variantes, Docling+EasyOCR e Gemini Vision) em páginas em português sob três níveis de degradação, e depois usei os números medidos para projetar o **conversor adaptativo**.

## Estado atual

- **Núcleo de avaliação (pronto e medido):** leitura de PDF (`pypdfium2`), simulação determinística de escaneamento (`clean`, `scan`, `rough`), normalização de texto, métricas de conteúdo (`chrF`, `word_f1`, `CER`, `WER`) e de estrutura Markdown (`score_structure`), e o benchmark retomável.
- **Conversor e aplicação web (prontos em código):**
  - **Reconstrução de Markdown a partir do Tesseract TSV** (`app/markdown.py`): usa a altura das palavras na página para inferir títulos (`#` e `##`), padroniza listas com marcadores ou números, reconstrói tabelas simples por vãos de coluna e junta palavras hifenizadas na quebra de linha.
  - **Pipeline adaptativo** (`app/pipeline.py`): tenta o Tesseract rápido primeiro; se detectar leitura fraca (texto vazio, poucas palavras, confiança média < 62% ou ruído), repete com ampliação para 300 dpi + *deskew* + binarização (`tesseract_up_prep`); se ainda continuar fraca e houver chave configurada, aciona o `gemini` Vision só naquela página.
  - **Pós-correção por LLM com trava anti-alucinação**: corrige letras trocadas pelo OCR, mas valida deterministicamente se **todos os números** (datas, valores, códigos) permaneceram idênticos e se `word_f1 >= 0,72` — descartando a resposta do LLM se houver reescrita ou invenção.
  - **API FastAPI, fila assíncrona e interface web** (`app/main.py`, `web/`): endpoints síncrono (`/convert`) e assíncrono em fila (`/jobs`), limites de upload e páginas, apagamento imediato dos arquivos temporários (LGPD), traces no Langfuse, `Dockerfile` multi-stage e workflows de CI/CD.
- **87 testes automatizados** passando sem depender de GPU nem de chamadas reais à API paga.
- **Pendente:** publicar o repositório `portfolio-ocr` no GitHub e colocar o subdomínio no ar na VPS.

## O resultado principal do benchmark

11 páginas de 4 documentos, em 3 níveis de degradação (33 imagens por motor):

| Motor | chrF | F1 de palavras | Mediana por página |
|---|---|---|---|
| Gemini Flash-Lite com visão | **95,2%** | **94,6%** | 4,2 s |
| Tesseract (modelo fast) | 59,9% | 59,5% | 3,3 s |
| Tesseract com endireitar e binarizar | 62,9% | 62,3% | 3,7 s |
| Tesseract (modelo best) | 60,2% | 59,8% | 9,7 s |
| Docling com EasyOCR (GPU) | 53,5% | 51,7% | 16,0 s |

- O **Gemini quase não sofre** com a degradação (96,7% na página limpa e 92,6% na foto ruim); o **Tesseract cai de 90,4% para 0,4%** e falha em silêncio em fotos ruins — o que motivou o detector de leitura fraca do pipeline adaptativo.
- **Pré-processar nem sempre ajuda:** salva o Tesseract no pior caso e o piora no escaneamento comum — por isso no pipeline ele só roda quando a primeira leitura falha.

Os números, as ressalvas e como repetir estão em [Benchmark e resultados](@root/portfolio/conversor-ocr-markdown/benchmark.html). Veja também [Métricas](@root/portfolio/conversor-ocr-markdown/metricas.html) e o estudo [O que a métrica de OCR esconde](@root/blog/ocr-metricas-e-ordem-de-leitura.html).

## Tecnologias

Python 3.12+, FastAPI, `pypdfium2`, Pillow, OpenCV, NumPy e RapidFuzz; Tesseract 5 (modo TSV); Docling e EasyOCR (em worker isolado); Gemini Flash-Lite via `portfolio-core` / LangChain; Langfuse; Docker e GitHub Actions; pytest (87 testes).
