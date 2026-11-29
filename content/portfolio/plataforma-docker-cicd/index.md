---
title: Plataforma comum, Docker e CI/CD
date: 2026-10-12
seq: 1
category: plataforma
status: local
stage: 4
kind: Infraestrutura
image: assets/images/proj-platform.jpg
highlight_metric: "7 repos · 429 testes · Caddy HTTPS"
target_host: "VPS dedicada · Rede Docker Edge"
infra: "Caddy 2 · Docker Compose · GHCR · CI/CD"
repo: https://github.com/hmarcio2/portfolio-edge
summary: Sete repositórios públicos com uma biblioteca compartilhada versionada, imagens Docker enxutas e endurecidas, um proxy Caddy único e GitHub Actions, prontos para uma VPS de 16 GB.
tags: [Docker, GitHub Actions, Caddy, Python, GHCR]
---

## O que é

A base que sustenta os projetos do portfólio: **como o código é organizado, empacotado, testado, publicado e hospedado**. Cada projeto é um **repositório próprio**, com testes, imagem Docker e CI/CD, e todos devem rodar juntos numa VPS de 16 GB atrás de **um único proxy**. Esta documentação descreve essa plataforma, incluindo o que **ainda não foi exercitado**.

## Os sete repositórios

| Repositório | Papel | Documentação |
|---|---|---|
| [`portfolio-core`](https://github.com/hmarcio2/portfolio-core) | Biblioteca Python compartilhada, instalada por **tag do Git** | [A biblioteca](@root/portfolio/plataforma-docker-cicd/biblioteca-core.html) |
| [`portfolio-chat`](https://github.com/hmarcio2/portfolio-chat) | O chat do portfólio | [Chat](@root/portfolio/chat-do-portfolio/index.html) |
| [`portfolio-filmes`](https://github.com/hmarcio2/portfolio-filmes) | O recomendador de filmes | [Recomendador](@root/portfolio/recomendador-de-filmes/index.html) |
| [`portfolio-planilhas`](https://github.com/hmarcio2/portfolio-planilhas) | O analista de planilhas | [Analista](@root/portfolio/agente-de-planilhas/index.html) |
| [`portfolio-site`](https://github.com/hmarcio2/portfolio-site) | Este site, gerado de Markdown e servido por nginx | [O site](@root/portfolio/plataforma-docker-cicd/site.html) |
| [`portfolio-edge`](https://github.com/hmarcio2/portfolio-edge) | Caddy com HTTPS e a rede Docker compartilhada | [Edge](@root/portfolio/plataforma-docker-cicd/edge-caddy.html) |
| [`portfolio-langfuse`](https://github.com/hmarcio2/portfolio-langfuse) | Langfuse self-hosted | [Observabilidade](@root/portfolio/observabilidade-langfuse/index.html) |

Todos são **públicos**, com licença MIT, e o código está no GitHub (2026-11-08).

## Como as peças se encaixam

```mermaid
flowchart LR
    subgraph GH["GitHub (1 repositório por projeto)"]
        PUSH["git push"]:::input --> CI["CI: testes + build + /health"]:::data
        CI --> DEP["Deploy → GHCR\nghcr.io/hmarcio2/repo:sha"]:::obs
    end

    subgraph VPS["VPS Hostinger · Rede Docker edge"]
        CAD["Caddy HTTPS\n(portfolio-edge · 80/443)"]:::edge
        SITE["site:8080\nseudominio.com"]:::client
        CHAT["chat:8000\n/api/chat"]:::ai
        FIL["filmes:8000\nfilmes.*"]:::db
        PLA["planilhas:8000\nplanilhas.*"]:::db
        LF["langfuse:3000\nlangfuse.*"]:::obs
    end

    INT["Internet / Visitantes"]:::input --> CAD
    DEP -.->|"SSH + docker compose pull/up --wait"| VPS
    CAD --> SITE & CHAT & FIL & PLA & LF

    classDef input fill:#e0f2fe,stroke:#0284c7,stroke-width:2px,color:#0c4a6e
    classDef data fill:#e0e7ff,stroke:#4f46e5,stroke-width:2px,color:#1e1b4b
    classDef obs fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#3b0764
    classDef edge fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f
    classDef client fill:#cffafe,stroke:#0891b2,stroke-width:2px,color:#164e63
    classDef ai fill:#ffedd5,stroke:#ea580c,stroke-width:2px,color:#7c2d12
    classDef db fill:#d1fae5,stroke:#059669,stroke-width:2px,color:#064e3b
```

## Estado

- **Validado localmente:** os testes de todos os repositórios, a construção e a execução das imagens dos quatro componentes (site, chat, filmes, planilhas) **com as restrições de produção**, e o Langfuse levantado de verdade.
- **Nunca executado:** o **build no CI do GitHub** (a conta está com um bloqueio de cobrança, e os jobs nem iniciam), o **pull das imagens do GHCR**, o **deploy por SSH** e **tudo na VPS** (HTTPS, DNS, rede `edge`).
- Por isso, o que está descrito em [CI/CD e deploy](@root/portfolio/plataforma-docker-cicd/ci-cd.html) e [Edge](@root/portfolio/plataforma-docker-cicd/edge-caddy.html) é **projeto não exercitado**, e pode ter defeitos que só aparecem no primeiro deploy.

## Resultados em números

| O quê | Resultado |
|---|---|
| Testes automáticos | core 51, chat 75, filmes 66, planilhas 97, OCR 87, site 29, Langfuse 24: **429**, nenhum chama um LLM real |
| Imagens Docker | site 48,5 MB; chat 271 MB; filmes 354 MB; planilhas 476 MB |
| Memória em repouso, medida em Docker | chat 108 MiB, filmes 217 MiB (321 MiB com 5000 filmes), planilhas 170 MiB |
| Orçamento de memória da VPS | Langfuse 8 GiB + apps ~2,4 GiB de tetos + sistema |
| Restrições dos containers | somente leitura, `cap_drop: ALL`, `no-new-privileges`, limite de memória, usuário sem privilégios |

## Tecnologias

Docker e Docker Compose, GitHub Actions, GitHub Container Registry (GHCR), Caddy 2 (HTTPS automático), nginx (site), Python 3.12, pytest, Jinja2 e Markdown (o gerador do site).
