---
title: Arquitetura
order: 1
summary: "Os módulos do conversor adaptativo e do núcleo de avaliação, o fluxo por página e as decisões de engenharia."
---

## O fluxo do conversor adaptativo

```mermaid
flowchart TD
    IN["PDF / Imagem"]:::input --> API["API FastAPI / Fila Assíncrona"]:::data
    API --> T1["1. Tesseract fast\n(modo TSV → Markdown)"]:::db
    T1 --> C1{"Leitura fraca?\n(poucas palavras · conf abaixo de 62% · ruído)"}:::guard
    C1 -->|"Boa"| POST["Pós-correção opcional por LLM\n(trava determinística de números & F1 ≥ 0,72)"]:::obs
    C1 -->|"Fraca"| T2["2. Tesseract + Upscale 300 dpi\n+ Deskew + Binarização"]:::ai
    T2 --> C2{"Ainda fraca &\nGOOGLE_API_KEY ativa?"}:::guard
    C2 -->|"Não"| POST
    C2 -->|"Sim"| GEM["3. Gemini Vision\n(fallback só na página difícil)"]:::ai
    GEM --> POST
    POST --> OUT["Markdown (.md) + diagnóstico\n+ trace no Langfuse"]:::out

    classDef input fill:#e0f2fe,stroke:#0284c7,stroke-width:2px,color:#0c4a6e
    classDef data fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px,color:#1e1b4b
    classDef db fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#064e3b
    classDef guard fill:#ffe4e6,stroke:#e11d48,stroke-width:2px,color:#881337
    classDef ai fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f
    classDef obs fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#3b0764
    classDef out fill:#cffafe,stroke:#0891b2,stroke-width:2px,color:#164e63
```

E o fluxo do **núcleo de avaliação (benchmark)** que guiou esse desenho:

```mermaid
flowchart LR
    PDF["PDF digital"]:::input --> PG["Páginas\n(pypdfium2)"]:::data
    PG -->|"camada de texto"| GAB["Gabarito\n(referência)"]:::db
    PG --> DEG["Degradação simulada\n(determinística)"]:::guard
    DEG --> IMG["Imagens\nclean · scan · rough"]:::data
    IMG --> MOT["Motores\nTesseract · Docling+EasyOCR · Gemini"]:::ai
    GAB --> MET["Métricas\nchrF · F1 · CER · WER · estrutura · tempo"]:::obs
    MOT --> MET
    MET --> REL["Relatório em Markdown"]:::out

    classDef input fill:#e0f2fe,stroke:#0284c7,stroke-width:2px,color:#0c4a6e
    classDef data fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px,color:#1e1b4b
    classDef db fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#064e3b
    classDef guard fill:#ffe4e6,stroke:#e11d48,stroke-width:2px,color:#881337
    classDef ai fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f
    classDef obs fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#3b0764
    classDef out fill:#cffafe,stroke:#0891b2,stroke-width:2px,color:#164e63
```

## Módulos

| Módulo | O que faz |
|---|---|
| `app/pdf.py` | Páginas como imagens na resolução pedida e o texto da camada de texto de cada página |
| `app/degrade.py` | Os três níveis de degradação e a função que os aplica, com semente fixa por página |
| `app/preprocess.py` | Os passos de pré-processamento: ampliar, endireitar (estimando o ângulo), binarizar |
| `app/markdown.py` | Reconstrói títulos (`#`/`##`), listas (`-`/`1.`), tabelas simples e parágrafos a partir do TSV do Tesseract |
| `app/textnorm.py` | Normaliza texto (Unicode, hifenização, espaços) e remove a sintaxe Markdown e HTML |
| `app/metrics.py` | `chrF`, `word_f1`, `cer`, `wer` e `score_structure` (F1 de títulos, listas e tabelas) |
| `app/engines/base.py` | A interface comum dos motores (`prepare`, `convert`, `convert_many`) |
| `app/engines/tesseract.py` | O Tesseract pelo executável (texto puro ou TSV → Markdown), com as 5 variantes |
| `app/engines/docling_engine.py`, `docling_worker.py` | O Docling, num processo e num ambiente separados |
| `app/engines/gemini.py` | O Gemini com visão, pela API |
| `app/pipeline.py` | `AdaptiveConverter` (estratégias `auto`, `tesseract`, `tesseract_prep`, `gemini`) e pós-correção por LLM com trava numérica |
| `app/main.py`, `web/` | API FastAPI (`/convert`, fila assíncrona `/jobs`, `/health`, `/engines`), interface web e traces no Langfuse |
| `evaluation/` | `dataset.py`, `run_benchmark.py` e `report.py` |

## Reconstrução de estrutura e pós-correção segura

1. **Markdown a partir do TSV do Tesseract (`app/markdown.py`):** no modo `tsv`, o Tesseract entrega a posição (`left`, `top`, `width`, `height`), o nível hierárquico (bloco, parágrafo, linha) e a confiança (`0..100`) de cada palavra. O reconstrutor calcula a altura mediana do corpo de texto da página e promove linhas curtas com fontes maiores a `# Título` (≥ 1,55×) ou `## Subtítulo` (≥ 1,26×), converte marcadores (`•`, `▪`, `-`, `1.`, `a)`) em listas Markdown, junta palavras hifenizadas na quebra de linha e formata blocos de colunas alinhadas como tabelas `| ... |`.
2. **Detector de leitura fraca (`assess_ocr_quality`):** como o Tesseract falha em silêncio em fotos ruins (devolve string vazia ou ruído sem levantar erro), o pipeline avalia contagem de palavras, confiança média do TSV e proporção alfanumérica antes de decidir se aceita a leitura rápida ou aciona o próximo passo.
3. **Trava anti-alucinação na pós-correção (`validate_post_correction`):** quando a pós-correção por LLM está ligada, o resultado só é aceito se o multiconjunto de números do documento permanecer **exatamente igual** ao lido pelo OCR e se `word_f1 >= 0,72`. Se o LLM inventar um número ou resumir o texto, a alteração é descartada automaticamente.

## Decisões de projeto

- **O Docling roda num processo e num ambiente separados.** Ele puxa o PyTorch e vários GB de modelos. Em vez de instalá-lo na imagem enxuta da API, o motor chama `DOCLING_PYTHON` e o `docling_worker.py`. Na VPS sem GPU, a aplicação opera com Tesseract (local) e Gemini (fallback em nuvem).
- **Sem PyMuPDF.** A licença AGPL não combina com um repositório MIT; usei o `pypdfium2` (Apache e BSD).
- **Privacidade por padrão (LGPD):** arquivos recebidos em `/convert` ou `/jobs` são processados em diretório temporário e apagados imediatamente no bloco `finally`. Nos modos locais (`tesseract` e `tesseract_prep`), nenhum dado sai do servidor.
