---
title: Motores e pré-processamento
order: 4
summary: "Os três motores e as cinco variantes do Tesseract, o pré-processamento em passos separados, o que cada ablação mostrou."
---

## Os motores

### Tesseract 5

O motor clássico, de código aberto. Roda em CPU, em qualquer lugar, sem custo por página, e o projeto o chama pelo **executável** (`tesseract.exe ... stdout --psm 3 -l por+eng --tessdata-dir ...`), sem biblioteca Python. Lê a **página inteira** (`psm 3`, segmentação automática) em **português e inglês** ao mesmo tempo.

Duas famílias de modelos de idioma, do projeto `tesseract-ocr`:

| Modelo | Tamanho (por + eng) | O que é |
|---|---|---|
| `fast` | 2 MB + 4 MB | O que o instalador do Windows traz; rápido |
| `best` | 8 MB + 15 MB | Maior; mais lento, em tese mais preciso |

Ele devolve **texto puro**: não reconstrói títulos, listas nem tabelas. Para virar Markdown estruturado, é preciso um passo a mais (próximos passos).

### Docling com EasyOCR

O Docling (IBM) converte documentos direto para Markdown, com análise de layout e **estrutura de tabelas**. Aqui foi usado com o **EasyOCR** (português e inglês) lendo a **página inteira** (`force_full_page_ocr`), na GPU (RTX 3060), com a imagem convertida num PDF de uma página **sem camada de texto**, para forçar o OCR.

Ele roda num **processo e num ambiente Python separados** (que já tinha o PyTorch com CUDA), chamado pelo motor. Os modelos são carregados **uma vez** por rodada e o tempo de carga (88 s) é registrado à parte do tempo de cada página. O worker aplica dois remendos de compatibilidade herdados do meu ambiente de testes do Docling.

### Gemini com visão

O **Gemini Flash-Lite** (o modelo mínimo do Google, o mesmo padrão dos outros projetos) recebe a imagem e um pedido:

> Transcreva fielmente esta página para Markdown. Preserve o texto exatamente como aparece, no idioma original (não traduza, não resuma e não corrija). Use # para títulos, listas com marcadores e tabelas em Markdown. Não escreva comentários nem explicações: devolva só o Markdown da página. Se algo estiver ilegível, escreva [ilegível].

Temperatura 0. Tratamento de erro: tenta de novo (até 3 vezes, esperando 5 e 10 segundos) em cota (429), serviço indisponível (503) e afins; **outros erros não são repetidos**. Se o modelo embrulhar a resposta num bloco de código Markdown, o embrulho é removido. Os **tokens** de entrada e de saída são registrados em cada página.

**Privacidade:** a página inteira é enviada ao Google. O plano gratuito, em geral, permite usar o conteúdo para melhorar produtos: **não use com documentos sensíveis** sem conferir os termos.

## O pré-processamento, em passos separados

O pré-processamento é uma cadeia de três passos independentes (`app/preprocess.py`), e o benchmark mede combinações para saber **qual passo ajuda**:

| Passo | O que faz | Como |
|---|---|---|
| **Ampliar** (`upscale`) | Leva a página até 300 dpi se estiver abaixo | Interpolação Lanczos; o Tesseract lê melhor letras de 20 pixels ou mais |
| **Endireitar** (`deskew`) | Corrige a inclinação | Binariza com Otsu, une as letras em linhas por dilatação, acha o retângulo mínimo que envolve o texto e gira o ângulo; só aceita ângulos de até 8° (acima disso, é provavelmente um erro) |
| **Binarizar** | Preto sobre branco | Limiar adaptativo gaussiano (bloco de 41 pixels), que vence sombras e iluminação irregular |

### O que a ablação mostrou (chrF)

| Variante | limpa | escaneada | ruim |
|---|---|---|---|
| `tesseract` (nada) | 90,4% | 88,9% | 0,4% |
| `tesseract_up` (ampliar) | 90,2% | 89,2% | 0,5% |
| `tesseract_prep` (endireitar + binarizar) | 90,1% | **81,9%** | **16,7%** |
| `tesseract_up_prep` (os três) | 89,8% | 87,8% | 9,5% |

1. **Ampliar sozinho não ajudou**, nem na foto ruim. Minha hipótese (não testada) é que, a 100 dpi e com desfoque, a informação das letras já se perdeu, e ampliar a imagem não a devolve.
2. **Endireitar e binarizar ajudou muito no pior caso** (de quase zero a 16,7%): o limiar adaptativo separa o texto do fundo escuro e da sombra, onde o limiar interno do Tesseract falha.
3. **Mas piorou o escaneamento comum** (81,9% contra 88,9%). Minha hipótese: binarizar descarta os tons de cinza que o Tesseract aproveitaria numa imagem boa (não isolei a causa). Pré-processar tudo, sempre, **é pior** que não pré-processar uma imagem legível.
4. **Combinar os três não fechou a conta:** melhor que nada no pior caso, pior no resto, e na foto ruim ele **inventou texto** (WER de 142%: leu ruído como palavras).

**A lição de engenharia:** o pré-processamento deve ser **condicional**: primeiro lê-se a página como está; só se a leitura falhar (pouco texto, muitas palavras desconhecidas, baixa confiança) tenta-se de novo com o pré-processamento, e só depois se paga pelo Gemini. Isso é o pipeline adaptativo dos próximos passos. A análise é uma amostra pequena (11 páginas por nível), então vale como hipótese a confirmar.

## Por que o Tesseract "colapsa" na foto ruim

Na página de exemplo do nível `rough` que inspecionei, o Tesseract devolveu **texto vazio** (0 caracteres): não achou texto para ler. A imagem (100 dpi, desfocada, escura, inclinada 3°) é legível por uma pessoa e pelo Gemini, mas o texto tem poucos pixels de altura e pouco contraste. O Docling devolveu 7 caracteres. É um resultado real para esse nível de degradação, **não uma sentença sobre o Tesseract em geral**: com um escaneamento a 300 dpi e boa luz, os mesmos motores leem bem.
