---
title: Métricas e gabarito
order: 2
summary: "O gabarito (o texto do PDF), seu defeito de ordem de leitura, as quatro métricas e como o texto é normalizado antes de comparar."
---

## O gabarito

Para medir um OCR é preciso saber o texto correto. A saída mais barata é partir de **PDFs digitais**, que têm o texto de verdade por baixo: o benchmark **desenha as páginas como imagens, degrada e usa o texto do próprio PDF como gabarito**. Vantagens: não precisa transcrever nada à mão, o texto é exato, e a página tem layout real (colunas, tabelas, código). Desvantagens: a imagem sai de um PDF digital, não de papel (veja [Limites](@root/portfolio/conversor-ocr-markdown/limites-e-roadmap.html)), e o gabarito tem um defeito.

### O defeito: a ordem do PDF não é a ordem de leitura

O texto de um PDF vem **na ordem em que o programa que gerou o PDF o desenha**, que nem sempre é a ordem em que uma pessoa lê. Numa página de blog impressa pelo navegador, por exemplo, um bloco de código aparece no fluxo do PDF em outro lugar que na tela. O OCR lê **como se vê**. Resultado: o mesmo texto, na ordem diferente, e uma métrica sequencial conta isso como erro do motor.

Exemplo medido: o Tesseract numa página limpa de um artigo de blog tem **CER de 65,8%** e, ao mesmo tempo, **chrF de 91,6%**. Ele leu quase tudo certo; só que em outra ordem em relação ao gabarito.

Tentei consertar o gabarito antes de aceitar o defeito:
1. Reconstruí a ordem de leitura pela **posição das linhas** (detectando colunas). Não funcionou: a extração por caixas misturava ou perdia palavras (o F1 entre as duas ordens do **mesmo** texto ficou entre 2% e 100%, quando deveria ser 100%).
2. Comparei com um **segundo extrator** (`pdfminer`), que concordava em palavras (F1 ≈ 100%) mas discordava da ordem em páginas de duas colunas, onde o fluxo do PDF estava, na verdade, certo.

Nenhum dos dois era confiável o bastante para ser chamado de gabarito, então **descartei os dois** e aceitei o defeito, tratando-o com métricas que não dependem da ordem.

## As quatro métricas

| Métrica | Como se calcula | Lê a ordem? | Para que serve |
|---|---|---|---|
| **chrF** | F1 entre os multiconjuntos de n-gramas de **5 caracteres** (texto normalizado) | Não | A métrica de caracteres justa: vê letras erradas dentro das palavras, sem depender da ordem. É a principal |
| **F1 de palavras** | F1 entre os **sacos de palavras** (conta as repetições) | Não | Quantas palavras inteiras o motor acertou |
| **CER** | Distância de edição dos caracteres ÷ tamanho do gabarito | **Sim** | O padrão da área; aqui, **pessimista** pela ordem |
| **WER** | O mesmo, por palavras | **Sim** | Idem |

Como ler juntas:
- **CER alto e chrF alto:** o motor leu bem e a ordem difere (típico de duas colunas, tabelas e blocos de código).
- **Os dois ruins:** o motor leu errado (ou não leu).
- **chrF muito acima do F1 de palavras:** muitas palavras com poucas letras erradas (leitura "quase certa").

O **CER** pode passar de 100% se o motor inventar muito texto. O **chrF** é uma métrica conhecida da tradução automática, adaptada aqui; o F1 de palavras e o chrF não substituem o CER: ele continua no relatório porque é o que a literatura de OCR espera.

## A normalização

Antes de qualquer cálculo, **os dois lados** passam pela mesma limpeza (`app/textnorm.py`), para medir o conteúdo lido e não a formatação:

- Unicode NFKC (as ligaduras `ﬁ` viram `fi`; espaços especiais viram espaço comum).
- Hifenização de fim de linha desfeita (`informa-` + quebra + `ção` vira `informação`; um hífen no meio da linha, como em `guarda-chuva`, fica).
- Sintaxe Markdown removida: títulos, ênfase, listas (`-`, `*`, números e o marcador `•` do PDF), links (fica o texto), imagens, blocos de código (a cerca some, o código fica), tabelas (as barras e a linha de separação somem) e comentários e etiquetas HTML.
- Espaços colapsados.

Com isso, a tabela em Markdown do Docling e o texto corrido do Tesseract são comparados pelo **conteúdo**.

## Métrica complementar de estrutura (`score_structure`)

Para medir a promessa do **"para Markdown"**, `app/metrics.py` inclui também `score_structure(reference, hypothesis)`, que extrai separadamente os **títulos** (`# ...`), os **itens de lista** (`- ...`, `1. ...`) e as **linhas de tabela** (`| ... |`) do gabarito e da saída, calculando o F1 de tokens de cada grupo (`heading_f1`, `list_f1`, `table_f1`) e a média global `structure_f1`. Assim é possível avaliar tanto a fidelidade do texto corrido (`chrF` / `word_f1`) quanto a preservação da hierarquia do documento.

## O que as métricas de texto não medem

- **Correção semântica:** nas métricas de texto, um número trocado pesa como qualquer letra trocada, embora mude o sentido (por isso a pós-correção por LLM no pipeline usa uma trava específica para números).
- **A ordem de leitura**, de propósito (veja acima): não dá para dizer, só com `chrF` e `word_f1`, qual motor ordena melhor as colunas.

## Testes das métricas

Cada métrica tem testes de valores conhecidos (um caractere trocado em quatro dá CER de 25%), o caso do gabarito vazio, e **o caso que motivou as quatro**: o texto certo em outra ordem tem CER alto e F1 de 100%. A normalização tem testes próprios (ligaduras, hifenização, tabelas, HTML, marcadores de lista iguais no PDF e no Markdown).
