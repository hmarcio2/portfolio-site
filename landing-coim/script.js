{
  const semMovimento = matchMedia('(prefers-reduced-motion: reduce)');

  /* 1. Linha sob o cabeçalho ao rolar */
  const topo = document.getElementById('topo');
  const atualizarTopo = () => topo.classList.toggle('rolado', window.scrollY > 24);
  atualizarTopo();
  window.addEventListener('scroll', atualizarTopo, { passive: true });

  /* 2. Destaca o dia de hoje na tabela, no fuso de João Pessoa.
     Não mostramos "aberto agora": o site não conhece feriados nem folgas. */
  try {
    const nome = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Fortaleza', weekday: 'short' }).format(new Date());
    const dia = String(['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].indexOf(nome));
    document.querySelectorAll('.horarios > div[data-dias]').forEach(linha => {
      linha.classList.toggle('hoje', linha.dataset.dias.split(',').includes(dia));
    });
  } catch { /* sem suporte ao fuso: a tabela continua normal */ }

  /* 3. Carrossel da equipe */
  const secao = document.getElementById('equipe');
  if (secao) { // a seção pode estar escondida em index.html
    const slides = [...secao.querySelectorAll('.slide')];
    const posicao = document.getElementById('posicao');
    const pausa = document.getElementById('pausa');
    const INTERVALO = 6000;
    let atual = 0, parado = semMovimento.matches, mouseEmCima = false;

    const mostrar = n => {
      const anterior = slides[atual];
      atual = (n + slides.length) % slides.length;
      slides.forEach((s, i) => {
        s.classList.toggle('ativo', i === atual);
        s.classList.toggle('saiu', s === anterior && i !== atual);
        s.setAttribute('aria-hidden', i !== atual);
      });
      posicao.textContent = `${atual + 1} de ${slides.length}`;
    };
    const definirPausa = v => {
      parado = v;
      pausa.classList.toggle('parado', v);
      pausa.setAttribute('aria-label', v ? 'Retomar a troca automática' : 'Pausar a troca automática');
      posicao.setAttribute('aria-live', v ? 'polite' : 'off');
    };
    const manual = passo => { definirPausa(true); mostrar(atual + passo); };

    document.getElementById('anterior').addEventListener('click', () => manual(-1));
    document.getElementById('proximo').addEventListener('click', () => manual(1));
    pausa.addEventListener('click', () => definirPausa(!parado));
    secao.addEventListener('pointerenter', e => { mouseEmCima = e.pointerType === 'mouse'; });
    secao.addEventListener('pointerleave', () => { mouseEmCima = false; });

    let toqueX = 0;
    secao.addEventListener('touchstart', e => { toqueX = e.touches[0].clientX; }, { passive: true });
    secao.addEventListener('touchend', e => {
      const dx = e.changedTouches[0].clientX - toqueX;
      if (Math.abs(dx) > 50) manual(dx < 0 ? 1 : -1);
    });

    mostrar(0);
    definirPausa(parado);
    if (slides.length > 1) {
      secao.querySelector('.controles').hidden = false;
      setInterval(() => {
        const comFoco = secao.querySelector(':focus-visible');
        if (!parado && !mouseEmCima && !comFoco && !document.hidden) mostrar(atual + 1);
      }, INTERVALO);
    }
  }

  /* 4. Entrada suave das seções */
  const alvos = [...document.querySelectorAll('[data-revelar]')];
  if (alvos.length && 'IntersectionObserver' in window && !semMovimento.matches) {
    document.documentElement.classList.add('js-pronto');
    const observador = new IntersectionObserver(entradas => {
      entradas.forEach(entrada => {
        if (!entrada.isIntersecting) return;
        entrada.target.classList.add('visivel');
        observador.unobserve(entrada.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -32px 0px' });
    alvos.forEach(el => observador.observe(el));
  }
}
