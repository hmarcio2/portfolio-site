---
title: Agente analista de planilhas
date: 2026-11-30
seq: 5
category: agentes-rag
tier: produto
status: local
stage: 4
kind: Produto
pitch_badge: "Produto · BI Conversacional"
image: assets/images/proj-planilhas.jpg
highlight_metric: "100% precisão · US$ 0,36 / 1.000 análises"
card_proof: "100% precisão · US$ 0,36 / 1k análises"
card_value: "Cruza até 5 planilhas com cálculos auditáveis e zero números inventados."
readiness: "Pronto para equipes e outros sistemas (web, API REST e Google A2A)"
target_host: "planilhas.seudominio.com"
infra: "FastAPI · DuckDB · PostgreSQL 16 + pgvector · Docker"
stack: [Python, FastAPI, DuckDB, PostgreSQL, pgvector, Google A2A, Docker]
repo: https://github.com/hmarcio2/portfolio-planilhas
tagline: "Transforme planilhas soltas em respostas exatas, gráficos e relatórios auditáveis em segundos."
pitch_lead: "Envie arquivos Excel ou CSV, faça perguntas em português e receba análises confiáveis — inclusive cruzando até 5 planilhas ao mesmo tempo — com checagem automática que impede a IA de inventar números."
summary: Plataforma de análise conversacional de planilhas que cruza até 5 arquivos com cálculos exatos, gráficos instantâneos e proteção contra números inventados.
tags: [BI Conversacional, Planilhas, Multi-tenant, Google A2A, DuckDB, SQL Seguro]
audience:
  - "Times financeiros, comerciais e de operações"
  - "Consultorias e analistas de dados"
  - "ERPs e plataformas SaaS via API ou A2A"
proof:
  - value: "100%"
    label: "Acurácia em testes reais"
    note: "13 de 13 casos aprovados por maioria em 39 rodadas reais — incluindo cruzamentos entre múltiplas planilhas."
  - value: "2,5 s"
    label: "Tempo mediano de resposta"
    note: "Da pergunta em linguagem natural ao cálculo real, gráfico pronto e síntese explicada."
  - value: "US$ 0,36"
    label: "Por 1.000 análises"
    note: "Custo previsível e viável para operar em escala no dia a dia de equipes e clientes."
  - value: "Zero"
    label: "Vazamento de dados ou SQL destrutivo"
    note: "Sandbox somente leitura, isolamento multi-tenant e verificação mecânica de cada número citado."
problem:
  title: "Decisões travam esperando alguém montar a próxima tabela dinâmica"
  text: "Empresas operam em cima de planilhas espalhadas — vendas, estoque, metas, custos — mas transformar esses arquivos em respostas rápidas ainda depende de fórmulas frágeis, horas manuais ou chatbots genéricos que inventam contas."
  pain_points:
    - "Horas perdidas toda semana cruzando arquivos Excel e CSV manualmente para responder perguntas simples de gestão."
    - "Chatbots comuns de IA 'chutam' somas, médias e percentuais sem rodar cálculo real, gerando risco financeiro."
    - "Dificuldade de oferecer análise self-service para múltiplos clientes ou áreas sem misturar dados confidenciais."
solution:
  title: "Um analista de dados sob demanda — rápido como chat, exato como SQL"
  text: "Em vez de pedir ao modelo de IA que faça contas de cabeça, o produto converte suas planilhas em formato analítico otimizado, executa consultas reais em ambiente isolado e confere cada número antes de entregar a resposta."
  pillars:
    - title: "Cruzamento real entre até 5 planilhas"
      desc: "Junte vendas, catálogo, metas e custos na mesma pergunta — sem precisar copiar colunas ou criar PROCV."
    - title: "Trava anti-alucinação numérica"
      desc: "Se um número aparecer no texto final sem ter vindo de um cálculo real executado nos dados, o sistema detecta e sinaliza."
    - title: "Pronto para pessoas e para outros sistemas"
      desc: "Interface web imediata, API REST para integrar ao seu ERP e protocolo Google A2A para outros agentes consumirem o serviço."
workflow:
  - step: "01"
    title: "Envie suas planilhas"
    desc: "Suba um ou mais arquivos Excel (.xlsx) ou CSV. O sistema identifica colunas, tipos e organiza tudo automaticamente."
  - step: "02"
    title: "Pergunte em linguagem natural"
    desc: "Ex.: 'Qual categoria cresceu mais no último trimestre cruzando vendas com a tabela de margens?'"
  - step: "03"
    title: "Cálculo exato + gráfico instantâneo"
    desc: "O motor executa a consulta real em segundos, gera gráficos visuais e verifica a consistência de cada número."
  - step: "04"
    title: "Exporte ou integre"
    desc: "Baixe o relatório auditável com as consultas usadas ou conecte direto ao seu software via API Key ou Google A2A."
use_cases:
  - impact: "Gestão & Financeiro"
    title: "Fechamento gerencial em minutos"
    desc: "Cruze lançamentos, centros de custo e orçamento planejado para identificar desvios sem esperar a equipe de BI."
  - impact: "Vendas & Operações"
    title: "Diagnóstico comercial self-service"
    desc: "Líderes comerciais consultam margem por região, curva ABC e performance de vendedores direto das exportações do CRM."
  - impact: "SaaS & Ecossistema de Agentes"
    title: "Motor analítico embarcado"
    desc: "Empresas de software integram análise conversacional multi-tenant ao próprio produto com isolamento completo por cliente."
deliverables:
  - "Interface Web Playground pronta para uso imediato com gráficos interativos"
  - "Modo Demo efêmero sem login e com exclusão automática de arquivos (LGPD)"
  - "Isolamento multi-tenant por API Key com cotas e auditoria de uso"
  - "API REST + Streaming SSE e suporte nativo ao protocolo Google Agent2Agent (A2A)"
  - "128 testes automatizados cobrindo segurança SQL, isolamento e cruzamento de dados"
  - "Container Docker enxuto (~182 MiB sob carga), pronto para o seu servidor"
---
