# Landing page do COIM

Página estática (HTML, CSS e JavaScript puros, sem build). Para visualizar localmente:

```bash
python -m http.server 8046 --directory landing-coim
```

Depois abra `http://localhost:8046`.

## Trocar as imagens ilustrativas por fotos reais

As fotografias em `img/` são ilustrativas e as três pessoas são fictícias; não representam a equipe nem o consultório real.

A seção da equipe está **escondida** até chegarem as fotos e os nomes reais. Para mostrar, apague as linhas `<template>` e `</template>` em volta dela em `index.html` e tire o link "Equipe" do comentário no menu.

1. **Equipe:** foto vertical `3:4`, da cintura para cima, com **fundo transparente** (WebP ou PNG, cerca de `900×1200 px`), salva em `img/`.
2. Em `index.html`, em cada `<article class="slide">`, troque o `src` e o `alt`, preencha nome, função e registro e apague o `<span class="aviso">`.
3. Para incluir ou remover alguém, basta duplicar ou apagar um `<article class="slide">`.
4. **Fotos do consultório:** substitua `img/hero-consultorio.webp` (`4:5`, cerca de `960×1200 px`) e `img/detalhe-optica.webp` (`3:2`, cerca de `1080×720 px`) por fotos reais do espaço e apague o aviso da foto principal. O fundo do carrossel é `img/fundo-equipe.webp`.

Os arquivos `profissional-1.webp` a `-3.webp` são os originais dos recortes e não aparecem na página.

## Antes de publicar

- Trocar as fotos e os dados da equipe pelos reais, com autorização de uso de imagem.
- Ter os textos revisados por um profissional do consultório.
- Trocar o logo provisório (`img/logo-coim.webp`, `img/logo-coim-clara.webp` e `img/favicon.png`) pelo arquivo oficial.

QR code para pedir avaliações: `impressos/qr-avaliacao-google.png` e `.svg`. Abre https://search.google.com/local/writereview?placeid=ChIJ1_VT6C_DrAcRivv9hfl1_e0 (o cliente precisa estar com a conta Google aberta). A pasta não precisa ir ao ar.

Visitas e cliques: Umami, sem cookies, no painel de sites (site `coim`). Cada botão leva `data-umami-event="<canal>-<posição>"`. O script só conta no endereço de `data-domains`, em `index.html`: atualize se o domínio mudar.

Serviços externos: Google Fonts (`Newsreader` e `DM Sans`) e o mapa incorporado do Google.

Plaquinha para o balcão: `impressos/plaquinha-avaliacao-a5.pdf` (uma, 148 × 210 mm) e `plaquinha-avaliacao-a4-duas.pdf` (duas na mesma folha, com linha de corte). O texto fica em `plaquinha-avaliacao.html`: depois de editar, abra no Chrome e imprima em PDF, tamanho A5, sem margens. Se chegar o logo oficial, gere de novo.
