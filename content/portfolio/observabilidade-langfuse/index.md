---
title: Observabilidade com Langfuse (self-hosted)
date: 2026-10-18
seq: 2
category: observabilidade
tier: plataforma
status: local
stage: 4
kind: Plataforma
pitch_badge: "Plataforma · Observabilidade de IA"
image: assets/images/proj-observability.jpg
highlight_metric: "13 guardrails · 8 GiB RAM · Privacidade LGPD"
card_proof: "13 sinais automáticos · Self-hosted 8 GiB"
card_value: "Visibilidade total de custos, latência, falhas e segurança de todos os agentes de IA — sem enviar dados a terceiros."
readiness: "Servidor próprio validado, sem enviar dados a terceiros"
target_host: "langfuse.seudominio.com"
infra: "Langfuse 4 · OpenTelemetry · ClickHouse · Docker"
stack: [Langfuse, OpenTelemetry, ClickHouse, PostgreSQL, Redis, MinIO, Docker Compose]
repo: https://github.com/hmarcio2/portfolio-langfuse
tagline: "Enxergue cada resposta, custo e alerta de segurança dos seus agentes de IA em tempo real — na sua própria infraestrutura."
pitch_lead: "Uma camada unificada de governança e observabilidade para aplicações de IA: captura passo a passo o que cada agente pensou, buscou e respondeu, aplica notas automáticas de guardrails e roda 100% self-hosted com orçamento rigoroso de memória."
summary: Camada compartilhada de tracing, avaliação contínua e guardrails para agentes de IA, apoiada por servidor Langfuse self-hosted pronto para produção.
tags: [Observabilidade IA, Langfuse, Guardrails, Governança, Self-hosted, OpenTelemetry]
audience:
  - "Líderes de engenharia colocando agentes em produção"
  - "Empresas com exigência de privacidade e dados sob controle"
  - "Times que precisam controlar custos e qualidade de LLMs"
proof:
  - value: "100%"
    label: "Soberania dos dados (Self-hosted)"
    note: "Nenhum prompt ou conversa sai para SaaS de terceiros; dados pessoais são mascarados antes mesmo do envio."
  - value: "13+"
    label: "Sinais automáticos de qualidade e risco"
    note: "Pontuação automática de prompt injection, dados pessoais, links inventados, erros de SQL e feedback do usuário."
  - value: "8 GiB"
    label: "Orçamento de RAM auditado no CI"
    note: "6 serviços coordenados com teto rígido verificado automaticamente para caber junto aos apps numa VPS de 16 GB."
  - value: "3/3"
    label: "Alertas verdadeiros em conversas reais"
    note: "Validação real com 60 notas geradas detectou falhas genuínas sem ruído operacional."
problem:
  title: "Colocar um agente de IA no ar sem observabilidade é voar às cegas"
  text: "Diferente de software tradicional, sistemas com LLM podem degradar silenciosamente: responder algo errado, entrar em loop caro de ferramentas ou sofrer tentativas de manipulação sem disparar um único erro HTTP 500."
  pain_points:
    - "Sem rastreamento passo a passo, é impossível descobrir por que o agente deu uma resposta errada ou lenta."
    - "Custos de tokens e chamadas de ferramentas fogem do controle quando não há medição por sessão e por produto."
    - "Enviar logs de conversas para nuvens de observabilidade externas gera atrito jurídico e risco de LGPD."
solution:
  title: "Torre de controle unificada para qualidade, custo e segurança de IA"
  text: "Uma única instrumentação padronizada pluga todos os agentes do portfólio a um servidor Langfuse próprio — entregando raio-X completo de cada conversa com impacto zero quando desativado."
  pillars:
    - title: "Raio-X completo de cada decisão"
      desc: "Mostra a sessão, os trechos recuperados no RAG, cada chamada de ferramenta (SQL, busca), latência do primeiro token e custo."
    - title: "Guardrails transformados em métricas acionáveis"
      desc: "Cada interação recebe notas automáticas de segurança e confiabilidade somadas ao feedback direto do usuário final."
    - title: "Isolamento por produto e privacidade nativa"
      desc: "Um projeto isolado por aplicação (evitando vazamento cruzado de chaves) e mascaramento automático de dados sensíveis."
workflow:
  - step: "01"
    title: "Instrumentação única"
    desc: "Os apps herdam a camada comum de observabilidade sem duplicar código — e rodam normalmente mesmo sem chaves."
  - step: "02"
    title: "Captura estruturada e segura"
    desc: "Cada turno registra buscas, tools, tokens e latência já com dados pessoais (PII) mascarados."
  - step: "03"
    title: "Avaliação automática de guardrails"
    desc: "Regras determinísticas atribuem notas de segurança e detectam alucinações, falhas e lacunas de base."
  - step: "04"
    title: "Auditoria centralizada"
    desc: "Todos os projetos aparecem no painel self-hosted para priorizar correções com base em evidências reais."
use_cases:
  - impact: "Confiabilidade em Produção"
    title: "Diagnóstico rápido de respostas incorretas"
    desc: "Veja em segundos se a falha veio da busca de documentos, do prompt, da consulta SQL ou do modelo escolhido."
  - impact: "Segurança & Compliance"
    title: "Monitoramento contínuo contra abuso"
    desc: "Identifique tentativas de prompt injection, vazamento de PII e violações de escopo antes que virem incidente."
  - impact: "FinOps de IA"
    title: "Controle fino de latência e custo"
    desc: "Compare modelos, acompanhe tempo até o primeiro token e audite consumo por aplicação e por sessão."
deliverables:
  - "Camada de instrumentação reutilizável no portfolio-core (com modo no-op seguro)"
  - "Stack self-hosted completa (Langfuse 4, ClickHouse, Postgres, Redis, MinIO) via Docker Compose"
  - "Script automatizado de auditoria de orçamento de memória (8 GiB) integrado ao CI"
  - "Gerador seguro de segredos e configuração .env em Python"
  - "Testes de fumaça validados nos 3 agentes reais + 24 testes automatizados do servidor"
  - "Separação de projetos e chaves por aplicação para segurança em produção"
---
