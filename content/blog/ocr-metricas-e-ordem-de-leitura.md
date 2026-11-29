---
title: "O que a métrica de OCR esconde: a ordem de leitura"
date: 2026-11-14
seq: 8
category: analises
summary: "O CER de um motor de OCR dizia 65,8% numa página que ele leu quase toda certa. O gabarito estava na ordem errada. Como descobri, o que tentei e o que fiz."
tags: [OCR, avaliação, métricas, chrF]
---

**Contexto:** no [conversor OCR para Markdown](@root/portfolio/conversor-ocr-markdown/index.html), o primeiro passo foi montar um benchmark: páginas de PDFs digitais, transformadas em imagens com defeitos de escaneamento, com **o texto do próprio PDF como gabarito**. Aí o primeiro resultado do Tesseract me assustou.

## O que apareceu

Numa página limpa, sem degradação nenhuma, de um artigo de blog impresso em PDF:

- **CER: 65,8%** (de cada 100 caracteres do gabarito, 66 "errados").
- **F1 de palavras: 87,1%** e **chrF: 91,6%** (quase tudo certo).

As duas coisas não cabem juntas. Um motor que erra dois terços dos caracteres não acerta nove décimos das palavras. Olhei os dois textos lado a lado: o Tesseract tinha lido a página **corretamente**, na ordem em que ela aparece na tela. O gabarito trazia os mesmos blocos, **em outra ordem**.

## A causa

O texto que um PDF guarda vem **na ordem em que o programa que o gerou o desenhou**, que não é a ordem em que uma pessoa lê. Nesse PDF, impresso pelo navegador a partir de uma página da web, um bloco de código aparecia no fluxo do PDF em outro lugar que na tela. O OCR lê o que **vê**; o gabarito traz o que foi **desenhado**. O CER mede a distância de edição da sequência inteira, então **trocar um bloco de lugar custa tanto quanto errar todas as letras dele**.

## O que tentei para consertar o gabarito

1. **Reconstruir a ordem pela geometria:** pegar a posição de cada linha, ordenar de cima para baixo e detectar colunas. **Falhou:** a extração por caixas misturava e perdia palavras. Para checar, comparei as palavras da minha reconstrução com as do texto original (que são as mesmas, só em outra ordem): o F1 deveria dar 100%, e deu entre **2% e 100%**, conforme a página.
2. **Comparar com um segundo extrator de PDF** (`pdfminer`, que faz análise de layout): concordava nas palavras (F1 perto de 100%), mas **discordava da ordem justamente** onde eu sabia que a ordem do PDF estava certa: numa página de duas colunas, em que o Tesseract bateu com a ordem do PDF (CER de 1,5%) e o `pdfminer` não (76% de diferença).

Nenhum dos dois era confiável o bastante para virar gabarito. Eu estaria trocando um defeito conhecido por outro que não conheço.

## O que fiz

**Aceitar o defeito e usar métricas que não dependem da ordem**, mantendo as sequenciais como complemento:

| Métrica | Depende da ordem? | O que vê |
|---|---|---|
| **chrF** (n-gramas de 5 caracteres) | Não | Letras erradas dentro das palavras |
| **F1 de palavras** (saco de palavras) | Não | Palavras inteiras certas |
| CER / WER | **Sim** | A sequência inteira, inclusive a ordem |

Ler as quatro **juntas** diz o que aconteceu: **CER alto com chrF alto** é "leu bem, em outra ordem" (blocos de código, colunas, tabelas); **os dois ruins** é "leu errado". Em todas as comparações entre motores, usei o chrF e o F1.

O resultado muda o que se conclui. Com o CER sozinho, o Tesseract, em página limpa, parecia errar **18%**; com o chrF, ele acerta **90%** do conteúdo. Qual dos dois está certo? Os dois: medem coisas diferentes, e só saber a diferença evita a conclusão errada.

## O que ficou de lição

1. **Desconfie de um número que não combina com os outros.** O CER de 65,8% ao lado de 91,6% de chrF era a pista; se eu tivesse olhado só uma métrica, teria concluído "o Tesseract é péssimo" ou "o Tesseract é ótimo", sem saber.
2. **O gabarito é parte do experimento.** Uma métrica só é tão boa quanto o gabarito, e o "texto do PDF" parece óbvio, mas esconde uma suposição (a ordem).
3. **Não troque um defeito conhecido por um desconhecido.** Testei duas "correções" e as descartei por não conseguir **medir se estavam certas**.
4. **Escreva o limite no relatório.** O benchmark diz, no topo, que o CER e o WER são pessimistas e por quê.

## O que continua sem solução

Não tenho um gabarito em **ordem de leitura de verdade**. Para tê-lo, precisaria de escaneamentos reais com **transcrição revisada por uma pessoa** (por exemplo, páginas de domínio público com texto revisado). Aí o CER volta a ser confiável. Está nos próximos passos do projeto.
