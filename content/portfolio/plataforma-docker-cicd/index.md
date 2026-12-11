---
title: Plataforma comum, Docker e CI/CD
date: 2026-10-12
seq: 1
category: plataforma
tier: plataforma
status: local
stage: 4
kind: Plataforma
pitch_badge: "Plataforma · Infraestrutura & Delivery"
image: assets/images/proj-platform.jpg
highlight_metric: "7 repos · 429+ testes · VPS 16 GB"
card_proof: "7 repos · 429+ testes · Deploy enxuto"
card_value: "Arquitetura padronizada que hospeda múltiplos produtos de IA com HTTPS automático, isolamento e custo previsível."
readiness: "Base padronizada: HTTPS automático, isolamento e entrega contínua"
target_host: "VPS dedicada · Rede Docker Edge"
infra: "Docker Compose · Caddy 2 HTTPS · GitHub Actions · GHCR"
stack: [Python, Docker, Docker Compose, Caddy, GitHub Actions, GHCR]
repo: https://github.com/hmarcio2/portfolio-edge
tagline: "A fundação que transforma protótipos de IA em serviços isolados, seguros e prontos para rodar juntos em um único servidor."
pitch_lead: "Uma plataforma de entrega enxuta que elimina retrabalho entre projetos: biblioteca central versionada, containers endurecidos com memória medida, proxy HTTPS automático e esteira de publicação pronta para escalar vários produtos com orçamento controlado."
summary: Fundação compartilhada de engenharia com 7 repositórios, biblioteca core versionada, containers endurecidos, proxy HTTPS único e CI/CD pronto para VPS.
tags: [Infraestrutura, Docker, CI/CD, Caddy HTTPS, Segurança, Engenharia de Plataforma]
audience:
  - "Startups e consultorias rodando múltiplos produtos de IA"
  - "Times enxutos que precisam de produção sem custo de cloud inflado"
  - "Recrutadores avaliando maturidade de engenharia ponta a ponta"
proof:
  - value: "429+"
    label: "Testes automatizados integrados"
    note: "Suíte distribuída nos 7 repositórios — todos executáveis em segundos sem depender de chamadas pagas a LLM."
  - value: "7 repos"
    label: "Ecossistema modular e desacoplado"
    note: "Cada produto tem ciclo de vida, imagem Docker e deploy próprios, compartilhando uma única biblioteca core versionada."
  - value: "~2,4 GiB"
    label: "Teto combinado dos 4 apps"
    note: "Imagens enxutas e consumo medido em Docker para rodar todos os produtos + observabilidade em uma VPS de 16 GB."
  - value: "Hardened"
    label: "Segurança por padrão nos containers"
    note: "Filesystem somente leitura, usuário sem privilégios, cap_drop: ALL, limites de RAM e HTTPS automático no edge."
problem:
  title: "Protótipos de IA morrem no notebook quando falta base padronizada de produção"
  text: "Construir cada agente do zero costuma gerar código duplicado (streaming, rate limit, provedor de LLM), containers pesados, custos imprevisíveis de nuvem e deploys manuais cheios de risco."
  pain_points:
    - "Reescrever autenticação, provedor de LLM, streaming e tracing a cada novo projeto consome semanas preciosas."
    - "Hospedar vários serviços em nuvens gerenciadas rapidamente explode o orçamento mensal de projetos enxutos."
    - "Subir containers sem limites de memória, sem isolamento de rede e sem hardening expõe todo o servidor."
solution:
  title: "Engenharia de plataforma enxuta: escreva o produto uma vez, publique com padrão de produção"
  text: "A plataforma separa claramente o que é comum (biblioteca portfolio-core, proxy HTTPS Caddy e observabilidade) do que é específico de cada produto — acelerando lançamentos com segurança e custo fixo."
  pillars:
    - title: "Biblioteca compartilhada versionada (portfolio-core)"
      desc: "Abstração de provedores de LLM, streaming SSE, busca BM25, rate limit, teto de gasto e tracing — reutilizados por todos os apps."
    - title: "Edge único com HTTPS automático"
      desc: "Proxy Caddy centralizado roteia cada produto em seu subdomínio sobre rede Docker isolada, sem expor portas internas."
    - title: "Previsibilidade de custo e capacidade"
      desc: "Cada imagem tem tamanho e memória medidos antecipadamente para garantir operação estável em servidor dedicado."
workflow:
  - step: "01"
    title: "Novo produto nasce sobre o Core"
    desc: "O projeto já começa com LLM plugável, streaming, proteções de abuso e tracing prontos."
  - step: "02"
    title: "Validação automática no push"
    desc: "Pipeline roda os testes unitários, constrói a imagem Docker endurecida e valida o endpoint de saúde (/health)."
  - step: "03"
    title: "Publicação versionada"
    desc: "A imagem validada vai para o registro (GHCR) pronta para atualização controlada com rollback simples."
  - step: "04"
    title: "Roteamento seguro no Edge"
    desc: "O Caddy provisiona TLS/HTTPS automaticamente e publica o produto em seu subdomínio isolado."
use_cases:
  - impact: "Velocidade de Entrega"
    title: "Lançar novos agentes em dias, não meses"
    desc: "A base reutilizável permite focar 100% no problema de negócio do novo produto sem reconstruir infraestrutura."
  - impact: "Eficiência Financeira"
    title: "Múltiplos produtos de IA com custo fixo"
    desc: "Consolida site, APIs, banco vetorial, banco analítico e observabilidade em uma única VPS bem dimensionada."
  - impact: "Governança & Segurança"
    title: "Padrão enterprise em arquitetura enxuta"
    desc: "Containers endurecidos, segredos fora do código, redes separadas e transparência total sobre o que já foi validado."
deliverables:
  - "7 repositórios públicos (licença MIT) com arquitetura desacoplada e reproduzível"
  - "Biblioteca Python compartilhada (portfolio-core) instalada por tag Git"
  - "Imagens Docker endurecidas (read-only, non-root, cap_drop: ALL) com memória medida"
  - "Topologia Edge com Caddy 2 (HTTPS automático) e rede Docker compartilhada"
  - "Workflows GitHub Actions de CI, build de imagem e deploy automatizado"
  - "429+ testes automatizados garantindo estabilidade antes de cada release"
---
