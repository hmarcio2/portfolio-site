---
title: Chat do portfólio (RAG com BM25)
date: 2026-10-25
seq: 3
category: agentes-rag
tier: produto
status: local
stage: 4
kind: Produto
pitch_badge: "Produto · Assistente Institucional"
image: assets/images/proj-chat.jpg
highlight_metric: "16/16 eval · ~1 s · 7 guardrails"
card_proof: "100% fidelidade · ~1 s · 7 guardrails"
card_value: "Responde em PT/EN só com fatos verificados da base — e sabe dizer 'não sei' sem inventar."
readiness: "Widget leve que se encaixa em qualquer site"
target_host: "seudominio.com/api/chat"
infra: "FastAPI · BM25 RAG · Streaming SSE · Docker"
stack: [Python, FastAPI, JavaScript, BM25, RAG, SSE, Langfuse, Docker]
repo: https://github.com/hmarcio2/portfolio-chat
tagline: "Um assistente bilíngue que responde sobre seu negócio ou perfil em ~1 segundo — sem inventar fatos nem vazar informações."
pitch_lead: "Widget embarcado leve que responde perguntas de visitantes, recrutadores ou clientes em português e inglês exclusivamente a partir de documentos curados, citando fontes, recusando temas fora de escopo e registrando feedback em tempo real."
summary: Assistente conversacional bilíngue com RAG leve sobre documentos Markdown, streaming instantâneo, 7 guardrails automáticos e 100% de acerto na avaliação real.
tags: [Assistente IA, RAG Auditável, Guardrails, Streaming SSE, Bilíngue, Widget]
audience:
  - "Sites institucionais, portfólios e centrais de ajuda"
  - "Times de atendimento buscando FAQ inteligente seguro"
  - "Empresas que querem IA leve sem custo de banco vetorial"
proof:
  - value: "16/16"
    label: "Acertos em avaliação ponta a ponta"
    note: "Aprovado em fatos, perguntas sem resposta ('não sei'), fora de escopo e tentativas de prompt injection."
  - value: "~1 s"
    label: "Resposta em streaming"
    note: "Recuperação lexical ultra-rápida (acerto@5 = 1,00 em 41 perguntas) sem latência de embeddings pesados."
  - value: "7"
    label: "Guardrails automáticos por turno"
    note: "Detecta injeção de prompt, dados pessoais, links inventados, vazamento de instruções e lacunas de conhecimento."
  - value: "108 MiB"
    label: "Pegada de memória em produção"
    note: "Roda enxuto em servidor econômico, sem infraestrutura pesada e com limites de uso por visitante."
problem:
  title: "Visitantes não têm tempo para ler 10 páginas — e chatbots comuns arriscam sua reputação"
  text: "Quem entra em um site institucional ou portfólio quer respostas diretas em segundos. Porém, colocar um chatbot genérico no ar abre brechas sérias: ele pode inventar preços, prometer o que não existe ou cair em ataques de manipulação de prompt."
  pain_points:
    - "Informação valiosa fica enterrada em múltiplas páginas e o visitante sai sem tirar a dúvida principal."
    - "Modelos sem restrição inventam links, contatos ou respostas quando a informação não existe na base."
    - "Soluções com banco vetorial dedicado muitas vezes adicionam custo e complexidade desnecessários para bases enxutas."
solution:
  title: "Atendimento instantâneo, auditável e blindado para operar em público"
  text: "O assistente busca os trechos exatos na documentação em Markdown, responde em streaming no idioma do visitante (PT ou EN), mostra as fontes usadas e aplica 7 checagens automáticas de segurança a cada interação."
  pillars:
    - title: "Honestidade programada ('não sei')"
      desc: "Quando a resposta não está nos documentos — como pretensão salarial, preços ou dados privados — o assistente admite o limite e direciona ao canal certo."
    - title: "Simplicidade que performa"
      desc: "Medido contra embeddings: para bases focadas, a busca BM25 bem calibrada atingiu 100% de acerto no top-5 com custo de infraestrutura próximo de zero."
    - title: "Defesa e auditoria nativas"
      desc: "Mascaramento de dados pessoais, proteção contra prompt injection, teto de uso e feedback de 1 clique ('útil / não ajudou')."
workflow:
  - step: "01"
    title: "Visitante faz a pergunta"
    desc: "Em português ou inglês, direto no widget flutuante presente em qualquer página do site."
  - step: "02"
    title: "Busca exata nos documentos"
    desc: "O motor recupera os 5 trechos mais relevantes da base de conhecimento versionada em Markdown."
  - step: "03"
    title: "Resposta em tempo real com fontes"
    desc: "O texto chega palavra por palavra (~1 s), ancorado exclusivamente no conteúdo recuperado."
  - step: "04"
    title: "Auditoria e melhoria contínua"
    desc: "Cada conversa passa por 7 guardrails automáticos e coleta avaliação do usuário para fechar lacunas da base."
use_cases:
  - impact: "Portfólios & Marca Pessoal"
    title: "Entrevista interativa 24/7 para recrutadores"
    desc: "Recrutadores consultam experiência, stack, projetos e resultados em português ou inglês em segundos."
  - impact: "Centrais de Ajuda & SaaS"
    title: "FAQ inteligente sem alucinações"
    desc: "Transforma manuais e políticas em atendimento instantâneo com garantia de não inventar links ou promessas."
  - impact: "Base de Referência"
    title: "Template de produção para chatbots"
    desc: "Valida streaming SSE, rate limiting, observabilidade e container endurecido reutilizados pelos demais produtos."
deliverables:
  - "Widget em HTML/CSS/JS puro (zero framework) pronto para embarcar em qualquer site"
  - "Motor RAG BM25 bilíngue (PT/EN) com 100% de acerto@5 na suíte de 41 perguntas"
  - "7 guardrails automáticos + mascaramento de PII integrados ao Langfuse"
  - "Avaliação real aprovada (16/16 casos) e 75 testes automatizados"
  - "Controle de taxa por IP e teto de gasto para operação segura em público"
  - "Container leve (108 MiB em repouso), pronto para publicar com HTTPS"
---
