---
title: Recomendador de filmes por descrição
date: 2026-11-02
seq: 4
category: agentes-rag
status: local
stage: 4
kind: Aplicação
image: assets/images/proj-filmes.jpg
highlight_metric: "nDCG@10 0,996 · 5.000 filmes"
target_host: "filmes.seudominio.com"
infra: "FastAPI · Qdrant · Docker (217 MiB)"
repo: https://github.com/hmarcio2/portfolio-filmes
summary: Agente que recomenda filmes por descrição livre ou a partir de um filme de exemplo, sobre 5000 filmes em inglês, com busca híbrida (Qdrant + BM25 + RRF) e avaliação da busca.
tags: [RAG, Qdrant, busca híbrida, embeddings, agente, tool use]
---

## O que é

O usuário descreve o que quer assistir ("um suspense psicológico tipo Ilha do Medo, mas mais leve") **ou cita um filme de exemplo** ("algo como Matrix, mas mais recente") e recebe filmes de sinopse parecida, com a explicação de por que combinam. A conversa permite refinar ("mais antigo", "me mostre outros") sem repetir filmes já mostrados.

Por baixo há um agente com duas ferramentas de busca sobre um catálogo de sinopses. A busca combina **similaridade semântica** (banco vetorial Qdrant) e **busca por palavras** (BM25), fundidas por *Reciprocal Rank Fusion*. É um RAG: as sinopses recuperadas entram no contexto do modelo, que escolhe e explica as recomendações a partir delas.

## Como funciona, em um desenho

```mermaid
flowchart TD
    Q["Pergunta do usuário"]:::input --> AG["Agente (LLM + tool use)"]:::ai
    AG -->|"um suspense tipo..."| T1["search_movies\n(descrição, filtros)"]:::data
    AG -->|"algo como Matrix"| T2["similar_movies\n(título, filtros)"]:::data
    T1 --> VEC["Embedding da consulta → Qdrant\n(vetorial com filtros)"]:::db
    T1 --> BM["BM25 lexical\n(mesmos filtros)"]:::db
    T2 --> VEC
    VEC --> RRF["Reciprocal Rank Fusion"]:::obs
    BM --> RRF
    RRF --> OUT["Cartões de filmes (catálogo)\n+ Explicação do LLM na interface"]:::client

    classDef input fill:#e0f2fe,stroke:#0284c7,stroke-width:2px,color:#0c4a6e
    classDef ai fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f
    classDef data fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px,color:#1e1b4b
    classDef db fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#064e3b
    classDef obs fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#3b0764
    classDef client fill:#cffafe,stroke:#0891b2,stroke-width:2px,color:#164e63
```

## Estado

- **Implementado e testado:** 66 testes; a busca foi avaliada com três embedders e a busca "parecidos com este filme" com 128 consultas em 5000 filmes.
- **Dois catálogos:** uma amostra de 44 filmes em português (para rodar offline) e **5000 filmes em inglês** do CMU Movie Summary Corpus (a consulta é traduzida pelo agente). O TMDB também é suportado por um script, mas **não foi testado** contra a API real.
- **Código publicado** no GitHub, **sem demo online ainda**. A imagem Docker foi construída e executada com as restrições de produção.

## Resultados em números

| O quê | Resultado | Detalhe |
|---|---|---|
| Busca por descrição, catálogo de 44 filmes, 30 consultas (nDCG@10) | **0,996** com o embedder do Google (só vetor); **0,943** com `nomic-embed-text` (híbrida) | [Avaliação](@root/portfolio/recomendador-de-filmes/avaliacao.html) |
| "Parecidos com este filme", 5000 filmes, 128 consultas (recall@10 pela franquia) | **0,999** só vetorial; 0,921 só BM25 | [Avaliação](@root/portfolio/recomendador-de-filmes/avaliacao.html) |
| Peso ideal do BM25 | **Depende do embedder**: 0 para o Google, 1 para o `nomic-embed-text` | [Busca híbrida](@root/portfolio/recomendador-de-filmes/busca.html) |
| Memória em Docker | 217 MiB (321 MiB com 5000 filmes) para um teto de 768 | [Operação](@root/portfolio/recomendador-de-filmes/operacao.html) |

A busca por descrição **no catálogo grande não foi medida** (não há gabarito para 5000 filmes), e os números do catálogo pequeno vêm de consultas que eu escrevi conhecendo as sinopses. Veja os limites em [Limites e próximos passos](@root/portfolio/recomendador-de-filmes/limites-e-roadmap.html) e o estudo [Busca híbrida: o peso do BM25 depende do embedder](@root/blog/busca-hibrida-peso-do-bm25.html).

## Tecnologias

Python 3.12, FastAPI e SSE, Qdrant (modo local), BM25 e RRF (em `portfolio-core`), embeddings do Google (`gemini-embedding-001`) ou do Ollama (`nomic-embed-text`), Gemini Flash-Lite como modelo padrão com *tool use*, Langfuse, Docker e GitHub Actions. A interface é HTML, CSS e JavaScript puros.
