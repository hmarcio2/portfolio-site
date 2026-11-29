---
title: Benchmark e resultados
order: 3
summary: "O método, os motores, os níveis de degradação, as tabelas completas de resultados e como interpretá-las."
---

> **Leia primeiro:** 11 páginas de 4 documentos, em 3 níveis de degradação **simulada** (33 imagens por motor), uma execução. É uma amostra pequena: valem as **ordens de grandeza**, não diferenças de poucos pontos. Os limites completos estão no fim e em [Limites](@root/portfolio/conversor-ocr-markdown/limites-e-roadmap.html). Medido em 2026-11-08.

## O método

1. **Documentos de origem** (PDFs digitais): um edital universitário em português (4 páginas), um artigo de blog impresso em PDF, em português, com blocos de código (3), um artigo científico em duas colunas, em inglês (2) e outro artigo científico, em inglês (2). As páginas são escolhidas **espaçadas** pelo documento, entre as que têm texto suficiente (pelo menos 1.200 caracteres normalizados), para excluir capas e sumários.
2. **Imagens:** cada página vira uma imagem em **três níveis**:

| Nível | Resolução | Defeitos |
|---|---|---|
| `clean` | 200 dpi | nenhum |
| `scan` | 150 dpi | inclinação até 1,5°, desfoque leve, ruído, JPEG 60, papel cinza, sombra leve |
| `rough` | 100 dpi | inclinação até 3°, desfoque maior, ruído alto, JPEG 40, sombra forte, papel escuro |

3. **Gabarito:** o texto do próprio PDF (veja [Métricas e gabarito](@root/portfolio/conversor-ocr-markdown/metricas.html), com o defeito da ordem de leitura).
4. **Motores:** os de [Motores e pré-processamento](@root/portfolio/conversor-ocr-markdown/motores.html), cada um numa configuração razoável, sem ajuste fino.
5. **Medidas** por página: chrF, F1 de palavras, CER, WER, segundos e (no Gemini) tokens. As médias são **por página** (cada página pesa igual).

## Resumo por motor (os três níveis juntos)

| Motor | Páginas lidas | chrF | F1 de palavras | CER | WER | Mediana por página | Carga dos modelos |
|---|---|---|---|---|---|---|---|
| `gemini` | 33/33 | **95,2%** | **94,6%** | **11,3%** | **14,1%** | 4,2 s | 6,6 s |
| `tesseract_prep` | 33/33 | 62,9% | 62,3% | 35,5% | 50,4% | 3,7 s | 0,1 s |
| `tesseract_up_prep` | 33/33 | 62,4% | 62,3% | 37,1% | 65,4% | 4,8 s | 0,1 s |
| `tesseract_best` | 33/33 | 60,2% | 59,8% | 45,0% | 49,6% | 9,7 s | 0,3 s |
| `tesseract_up` | 33/33 | 60,0% | 60,1% | 43,6% | 49,7% | 3,5 s | 0,1 s |
| `tesseract` | 33/33 | 59,9% | 59,5% | 44,8% | 50,2% | 3,3 s | 0,1 s |
| `docling` | 33/33 | 53,5% | 51,7% | 51,0% | 60,0% | 16,0 s | 88,1 s |

O **Gemini consumiu 38.637 tokens de entrada e 21.081 de saída** nas 33 páginas (cerca de 1.170 e 640 por página). Preço: depende da tabela do Google; o projeto não embute valores.

**As médias juntam os três níveis, e escondem o essencial** (a tabela seguinte).

## chrF por nível de degradação

| Motor | limpa (200 dpi) | escaneada (150 dpi) | ruim (100 dpi) |
|---|---|---|---|
| `gemini` | **96,7%** | **96,2%** | **92,6%** |
| `tesseract_best` | 90,8% | 89,2% | 0,5% |
| `tesseract` | 90,4% | 88,9% | 0,4% |
| `tesseract_up` | 90,2% | 89,2% | 0,5% |
| `tesseract_prep` | 90,1% | 81,9% | 16,7% |
| `tesseract_up_prep` | 89,8% | 87,8% | 9,5% |
| `docling` | 84,9% | 73,2% | 2,2% |

O desenho é este: **na página limpa, os motores clássicos estão a 6 pontos do Gemini; na foto ruim, a 90**. O benchmark existe para mostrar essa diferença, e não a média.

## CER por nível (pessimista, pela ordem de leitura)

| Motor | limpa | escaneada | ruim |
|---|---|---|---|
| `gemini` | 9,8% | 10,8% | 13,3% |
| `tesseract` | 17,6% | 18,7% | 98,3% |
| `tesseract_up` | 17,7% | 16,2% | 96,7% |
| `tesseract_best` | 18,0% | 18,6% | 98,3% |
| `tesseract_prep` | 17,2% | 22,0% | 67,2% |
| `tesseract_up_prep` | 18,1% | 17,6% | 75,5% |
| `docling` | 23,0% | 31,8% | 98,2% |

Note: o `tesseract_up_prep` chegou a **WER de 142%** na foto ruim: ele **inventou** palavras (leu ruído como texto), mais do que o gabarito tem.

## chrF por documento

| Motor | `artigo-cientifico` (en) | `artigo-web` (pt) | `edital` (pt) | `survey-rag` (en, 2 colunas) |
|---|---|---|---|---|
| `gemini` | 89,6% | 98,5% | 97,5% | 91,2% |
| `tesseract_prep` | 60,3% | 72,2% | 58,5% | 60,3% |
| `tesseract` | 58,1% | 60,3% | 59,3% | 62,4% |
| `docling` | 49,5% | 56,9% | 55,0% | 49,1% |

Por idioma, o Gemini tem 97,9% em português e 90,4% em inglês, **mas isso não é um efeito do idioma**: os dois documentos em português são mais simples (um edital e um artigo de blog) que os dois em inglês (artigos científicos com fórmulas, referências e colunas). Os dois fatores estão misturados e esta amostra não os separa.

## O que dá para concluir (e o que não)

**Com segurança razoável** (as diferenças são de dezenas de pontos):
- Na foto ruim, o Gemini com visão lê e os motores clássicos configurados assim, não.
- Na página limpa e no escaneamento comum, o Tesseract chega a cerca de 90% de chrF; o Gemini, a 96%.
- O modelo "best" do Tesseract custa 3 vezes mais tempo e não muda o resultado.

**Com menos segurança** (poucos pontos ou poucas páginas):
- Se o pré-processamento melhora ou piora: só no pior nível ele ajuda claramente (16,7% contra 0,4%). No escaneamento comum ele **piora** (81,9% contra 88,9%): isso é uma diferença de 7 pontos em 11 páginas, plausível (binarizar descarta informação de uma imagem boa), mas não definitiva.
- Qualquer ranking entre as variantes do Tesseract (a diferença entre elas é de 3 pontos ou menos nos dois primeiros níveis).

**Não dá para concluir:**
- Que o Docling é "pior": foi medido com uma única configuração (EasyOCR, página inteira, imagem convertida em PDF sem camada de texto), numa tarefa que não é onde ele brilha (PDFs com texto). Ele devolveu **tabelas em Markdown**, que estas métricas não medem.
- Que o Gemini seria assim com documentos reais: pode haver **memorização** nos dois artigos do arXiv.
- Nada sobre estrutura (títulos, listas, tabelas).

## Custo e tempo, lado a lado

| Motor | Custo por página | Tempo (mediana) | Precisa de | Privacidade |
|---|---|---|---|---|
| Tesseract | zero | 3 a 5 s (CPU, um processo) | o executável e os modelos de idioma | local |
| Tesseract best | zero | 9,7 s | o mesmo, com modelos maiores | local |
| Docling + EasyOCR | zero | 16 s na RTX 3060 (e 88 s para carregar os modelos; **mais de 100 s por PDF em CPU**, no meu teste anterior) | GPU, PyTorch e vários GB de modelos | local |
| Gemini Flash-Lite | ~1.170 tokens de entrada e ~640 de saída | 4,2 s (inclui a rede) | chave da API | **a página vai ao Google** |

Para uma VPS sem GPU, **só os dois primeiros e o Gemini são realistas**, o que desenha um pipeline: Tesseract primeiro (grátis, local), e o Gemini só quando a leitura falha ([Próximos passos](@root/portfolio/conversor-ocr-markdown/limites-e-roadmap.html)).

## Como repetir

```powershell
python scripts/download_tessdata.py                                       # modelos de idioma do Tesseract
python -m evaluation.dataset --source C:\pasta\dos\pdfs                   # monta as 33 imagens e os gabaritos
python -m evaluation.run_benchmark --engines tesseract tesseract_best tesseract_prep tesseract_up tesseract_up_prep
$env:DOCLING_PYTHON = "C:\...\.venv\Scripts\python.exe"                   # um ambiente com o Docling instalado
python -m evaluation.run_benchmark --engines docling --resume
$env:GOOGLE_API_KEY = "..."                                               # no seu terminal
python -m evaluation.run_benchmark --engines gemini --resume              # custa tokens
```

Os PDFs **não estão no repositório**; o conjunto é regenerado a partir de uma pasta indicada. Cada execução grava `results.jsonl` (uma linha por motor e imagem), o texto lido por cada motor e o relatório.

## Limites do benchmark

- **11 páginas, 4 documentos, uma execução:** sem variação medida (o Tesseract é determinístico; o Gemini e o tempo, não).
- **Degradação simulada e PDFs digitais:** sem manchas, dobras, carimbos, manuscritos nem papel de verdade. O nível `rough` mistura resolução, desfoque, inclinação, ruído e sombra e **não separa o efeito de cada um**.
- **Gabarito na ordem do PDF:** por isso o chrF e o F1 são as métricas de comparação.
- **Possível memorização** do Gemini nos dois artigos públicos.
- **Sem ajuste fino** de nenhum motor.
- **Tempos** numa máquina só, e parte do benchmark rodou enquanto os testes automáticos rodavam em paralelo, o que pode inflar um pouco as medianas.
