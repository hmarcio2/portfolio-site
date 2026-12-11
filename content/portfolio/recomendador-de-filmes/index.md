---
title: Recomendador de filmes por descrição
date: 2026-11-02
seq: 4
category: agentes-rag
tier: produto
status: local
stage: 4
kind: Produto
pitch_badge: "Produto · Descoberta Semântica"
image: assets/images/proj-filmes.jpg
highlight_metric: "nDCG@10 0,996 · 5.000 filmes"
card_proof: "99,6% relevância · 5.000 títulos"
card_value: "Encontra o filme certo por clima, história ou referência — sem inventar títulos fora do catálogo."
readiness: "Catálogo de 5.000 filmes indexado e pronto para busca"
target_host: "filmes.seudominio.com"
infra: "FastAPI · Qdrant · Busca Híbrida · Docker"
stack: [Python, FastAPI, Qdrant, BM25, RAG, Langfuse, Docker]
repo: https://github.com/hmarcio2/portfolio-filmes
tagline: "Descreva o clima ou a história que você quer assistir e encontre o filme ideal em segundos."
pitch_lead: "Uma vitrine conversacional de descoberta semântica: o usuário pede em linguagem natural ('um suspense psicológico tipo Ilha do Medo, mas mais leve'), refina na conversa sem repetições e recebe recomendações explicadas — sempre ancoradas em um catálogo real."
summary: Motor conversacional de recomendação por descrição livre ou título de referência, sobre 5.000 filmes, com explicação personalizada e busca híbrida calibrada.
tags: [Busca Semântica, Recomendação, Qdrant, Busca Híbrida, RAG, Catálogo]
audience:
  - "Plataformas de streaming e entretenimento"
  - "E-commerces e marketplaces com catálogos extensos"
  - "Times de produto buscando busca conversacional real"
proof:
  - value: "0,996"
    label: "Precisão de ranqueamento (nDCG@10)"
    note: "Medida em avaliação comparativa entre 3 modelos de embeddings — calibrando o peso entre vetor e palavra-chave."
  - value: "99,9%"
    label: "Recall em títulos semelhantes"
    note: "Validado em 128 consultas sobre 5.000 filmes para a busca 'parecidos com este filme'."
  - value: "5.000+"
    label: "Títulos indexados"
    note: "Busca multilíngue com filtros de ano e gênero, mantendo memória leve (~321 MiB em Docker)."
  - value: "Zero"
    label: "Títulos inventados fora do catálogo"
    note: "Os cartões exibidos vêm direto do catálogo indexado, e a conversa lembra o que já foi sugerido para não repetir."
problem:
  title: "Filtros de gênero não capturam o que o usuário realmente quer descobrir"
  text: "Em catálogos grandes — seja cinema, livros ou e-commerce — o usuário raramente sabe o título exato ou a palavra-chave técnica. Ele sabe a sensação, o enredo ou um item parecido, e acaba desistindo após rolar dezenas de telas."
  pain_points:
    - "Buscas tradicionais por palavra-chave falham quando o usuário usa paráfrases ou descreve o clima da obra."
    - "Chatbots genéricos sem catálogo real sugerem títulos que não existem na plataforma ou repetem sempre os mesmos clássicos."
    - "Recomendações sem explicação não geram confiança nem permitem refinar o pedido ('algo mais recente', 'menos violento')."
solution:
  title: "Descoberta conversacional ancorada no seu catálogo real"
  text: "O assistente entende intenções complexas, combina busca semântica vetorial com busca lexical calibrada e devolve cartões reais do catálogo acompanhados do motivo de cada escolha."
  pillars:
    - title: "Busca por descrição livre ou por referência"
      desc: "Funciona tanto para 'um drama sobre recomeços no espaço' quanto para 'algo parecido com Matrix, mas mais atual'."
    - title: "Refinamento contínuo sem repetições"
      desc: "A conversa mantém histórico de títulos já sugeridos e aplica filtros de ano, idioma e gênero em tempo real."
    - title: "Padrão replicável para qualquer catálogo"
      desc: "A mesma arquitetura de busca híbrida calibrada serve para catálogos de produtos, cursos, imóveis ou documentos."
workflow:
  - step: "01"
    title: "Descreva ou cite um exemplo"
    desc: "Escreva naturalmente o tipo de filme, o clima desejado ou um título de referência."
  - step: "02"
    title: "Busca inteligente no catálogo"
    desc: "O sistema cruza significado semântico, palavras-chave e filtros estruturados sobre os 5.000 títulos."
  - step: "03"
    title: "Receba recomendações explicadas"
    desc: "Cartões reais do catálogo aparecem junto a uma explicação clara de por que cada filme combina com o pedido."
  - step: "04"
    title: "Refine na conversa"
    desc: "Peça ajustes como 'mais leve', 'anos 90' ou 'mostre outros' sem ver sugestões repetidas."
use_cases:
  - impact: "Streaming & Mídia"
    title: "Redução de abandono na escolha de conteúdo"
    desc: "Substitui minutos rolando carrosséis por uma conversa rápida que leva o usuário direto ao título certo."
  - impact: "Varejo & Marketplaces"
    title: "Personal shopper sobre catálogo próprio"
    desc: "A mesma engine recomenda produtos por necessidade de uso ('tênis confortável para corrida leve na chuva') sem inventar SKUs."
  - impact: "Engenharia de Busca"
    title: "Blueprint validado de busca híbrida"
    desc: "Demonstra na prática quando combinar vetor + BM25 ajuda e quando piora, com métricas reproduzíveis."
deliverables:
  - "Interface web conversacional com streaming em tempo real e cartões visuais de filmes"
  - "Duas ferramentas de descoberta: busca por descrição livre e busca por título semelhante"
  - "Catálogo pronto com 5.000 filmes (e modo offline de 44 títulos em português)"
  - "Busca híbrida configurável (Qdrant + BM25 + RRF) calibrada por benchmark"
  - "Observabilidade completa via Langfuse + 66 testes automatizados"
  - "Pronto para publicar no seu servidor, empacotado em container Docker enxuto"
---
