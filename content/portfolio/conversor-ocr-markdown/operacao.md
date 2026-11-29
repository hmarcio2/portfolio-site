---
title: Como rodar e testar
order: 5
summary: "Requisitos, execução da API e da interface web, Docker Compose, variáveis de ambiente, benchmark e testes."
---

## Requisitos

- **Python 3.12 ou mais novo** (desenvolvido em 3.12/3.14).
- **Tesseract 5**: no Windows, o instalador da UB Mannheim (`C:\Program Files\Tesseract-OCR`); no Linux, `apt install tesseract-ocr tesseract-ocr-por tesseract-ocr-eng`.
- **Para o Gemini (opcional no modo `auto`, obrigatório no modo `gemini`):** chave `GOOGLE_API_KEY`.
- **Para o Docling (opcional, apenas para o benchmark em GPU):** segundo ambiente Python indicado por `DOCLING_PYTHON`.

## Instalar e subir a aplicação web

```bash
pip install -r requirements-core.txt -r requirements.txt -r requirements-dev.txt
python scripts/download_tessdata.py            # modelos pt e en do Tesseract (29 MB em tessdata/)
uvicorn app.main:create_app --factory --reload --port 8003
```

Abra `http://localhost:8003` para usar a interface web, ou chame a API diretamente:

- `POST /convert`: envia `file` (`.pdf`, `.png`, `.jpg`, `.webp`), `strategy` (`auto | tesseract | tesseract_prep | gemini`) e `post_correct` (`true | false`) e recebe o Markdown completo e o diagnóstico por página.
- `POST /jobs`, `GET /jobs/{id}`, `GET /jobs/{id}/result.md`, `DELETE /jobs/{id}`: fila assíncrona em segundo plano com acompanhamento de progresso página a página.
- `GET /health` e `GET /engines`: estado do serviço, motores disponíveis na máquina e limites configurados.

## Subir com Docker Compose

A imagem Docker (`Dockerfile` multi-stage) já instala o Tesseract 5 com os modelos `por` e `eng` e roda com usuário sem privilégios (`uid 10001`), sistema de arquivos somente leitura e `HEALTHCHECK`:

```bash
cp .env.example .env
docker compose -f compose.yml -f compose.local.yml up --build
```

## Variáveis de ambiente

| Variável | Para quê |
|---|---|
| `PORTFOLIO_OCR_MAX_MB` | Tamanho máximo do arquivo enviado (padrão: `10` MB) |
| `PORTFOLIO_OCR_MAX_PAGES` | Limite de páginas por PDF na demo (padrão: `10`) |
| `PORTFOLIO_OCR_TTL_SECONDS` | Tempo de retenção dos jobs na fila em memória (padrão: `1800` s) |
| `TESSERACT_CMD` | Caminho do executável do Tesseract (se não estiver no PATH) |
| `GOOGLE_API_KEY` | Chave do Gemini (usada no fallback do modo `auto`, no modo `gemini` e na pós-correção) |
| `OCR_GEMINI_MODEL` | Modelo do Gemini (padrão: `gemini-flash-lite-latest`) |
| `DOCLING_PYTHON` | O `python` de um ambiente com o Docling instalado (para o benchmark) |
| `LANGFUSE_PUBLIC_KEY` / `SECRET_KEY` | Ativa o envio de traces e notas de confiança (`ocr_confidence`, `fallback_rate`) ao Langfuse |

## Rodar o benchmark

O passo a passo está em [Benchmark e resultados](@root/portfolio/conversor-ocr-markdown/benchmark.html#como-repetir): montar o conjunto com `python -m evaluation.dataset --source <pasta dos PDFs>` e rodar `python -m evaluation.run_benchmark --engines <motores>`. `python -m evaluation.report <pasta>` regenera o relatório a partir de `results.jsonl`.

## Testes

```bash
python -m pytest        # 87 testes
```

Sem chamar LLM pago nem exigir GPU. Cobrem:
- **Normalização e métricas (`test_metrics.py`, `test_pipeline_and_api.py`):** `cer`, `wer`, `word_f1`, `chrf` e `score_structure` (preservação de títulos `#`, listas e tabelas Markdown).
- **PDF, degradação e pré-processamento (`test_pdf_and_preprocess.py`):** geração de PDF em memória, determinismo da semente `crc32`, estimativa de inclinação (*deskew*) e binarização.
- **Reconstrução de Markdown e motores (`test_engines.py`, `test_pipeline_and_api.py`):** parser TSV do Tesseract (títulos por altura da fonte, listas, tabelas por vão de coluna e hifenização), Gemini e Docling simulados.
- **Pipeline adaptativo, trava de pós-correção e API (`test_pipeline_and_api.py`):** parada no passo 1 quando a leitura é boa, fallback para `tesseract_up_prep` e para `gemini`, rejeição de pós-correção quando o LLM altera números ou resume o texto, endpoints `/convert` e fila assíncrona `/jobs`.
- **Benchmark (`test_benchmark.py`):** pontuação por imagem, página que falha, retomada `--resume` e geração de relatório.
