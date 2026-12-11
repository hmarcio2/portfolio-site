(function () {
  "use strict";

  var prefersReduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.documentElement.classList.add("js-motion");

  // ---------- 0. Theme Toggle (Light default / Dark) ----------
  var THEME_KEY = "portfolio-theme";
  var themeButtons = Array.prototype.slice.call(document.querySelectorAll("[data-theme-toggle]"));

  function currentTheme() {
    return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }

  // Idioma da página (<html lang>): os textos que o script cria saem no mesmo idioma.
  var EN = (document.documentElement.getAttribute("lang") || "").toLowerCase().indexOf("en") === 0;
  function tr(pt, en) { return EN ? en : pt; }

  function syncThemeButtons(theme) {
    var isDark = theme === "dark";
    themeButtons.forEach(function (btn) {
      btn.setAttribute("aria-pressed", String(isDark));
      btn.setAttribute("aria-label", isDark ? tr("Ativar tema claro", "Switch to light theme") : tr("Ativar tema escuro", "Switch to dark theme"));
      btn.setAttribute("title", isDark ? tr("Mudar para tema claro", "Switch to light theme") : tr("Mudar para tema escuro", "Switch to dark theme"));
    });
  }

  function applyTheme(theme, persist) {
    document.documentElement.setAttribute("data-theme", theme);
    syncThemeButtons(theme);
    if (persist) {
      try { localStorage.setItem(THEME_KEY, theme); } catch (e) { /* storage unavailable */ }
    }
    if (typeof window.__renderMermaidDiagrams === "function") {
      window.__renderMermaidDiagrams(theme);
    }
  }

  syncThemeButtons(currentTheme());
  themeButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      applyTheme(next, true);
    });
  });

  // ---------- 1. Sticky Navbar Elevation & Mobile Menu ----------
  var header = document.querySelector(".top");
  var menuBtn = document.getElementById("nav-toggle");
  var navDrawer = document.getElementById("nav-drawer");

  function onScrollHeader() {
    if (!header) return;
    if (window.scrollY > 18) header.classList.add("is-scrolled");
    else header.classList.remove("is-scrolled");
  }
  onScrollHeader();
  window.addEventListener("scroll", onScrollHeader, { passive: true });

  if (menuBtn && navDrawer) {
    menuBtn.addEventListener("click", function () {
      var expanded = menuBtn.getAttribute("aria-expanded") === "true";
      menuBtn.setAttribute("aria-expanded", String(!expanded));
      navDrawer.classList.toggle("is-open", !expanded);
    });
    navDrawer.querySelectorAll("a").forEach(function (a) {
      a.addEventListener("click", function () {
        menuBtn.setAttribute("aria-expanded", "false");
        navDrawer.classList.remove("is-open");
      });
    });
  }

  // ---------- 2. Reading Progress Bar & TOC Scroll-Spy ----------
  var progressBar = document.getElementById("reading-progress");
  var articleWrap = document.querySelector(".prose-wrap");

  if (progressBar && articleWrap) {
    function updateProgress() {
      var rect = articleWrap.getBoundingClientRect();
      var total = Math.max(1, articleWrap.offsetHeight - window.innerHeight * 0.7);
      var scrolled = Math.max(0, -rect.top + 80);
      var pct = Math.min(100, Math.max(0, (scrolled / total) * 100));
      progressBar.style.transform = "scaleX(" + (pct / 100).toFixed(4) + ")";
    }
    updateProgress();
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress, { passive: true });
  }

  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc a[href^='#']"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    var headings = tocLinks
      .map(function (link) {
        var id = link.getAttribute("href").slice(1);
        var el = document.getElementById(id);
        return el ? { id: id, el: el, link: link } : null;
      })
      .filter(Boolean);

    var tocObserver = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            tocLinks.forEach(function (l) { l.classList.remove("is-active"); });
            var match = headings.find(function (h) { return h.el === entry.target; });
            if (match) match.link.classList.add("is-active");
          }
        });
      },
      { rootMargin: "-15% 0px -70% 0px", threshold: 0 }
    );
    headings.forEach(function (h) { tocObserver.observe(h.el); });
  }

  // ---------- 3. Scroll-Triggered Staggered Reveals ----------
  var reveals = Array.prototype.slice.call(document.querySelectorAll("[data-reveal]"));
  if (prefersReduced || !("IntersectionObserver" in window)) {
    reveals.forEach(function (el) { el.classList.add("is-visible"); });
  } else {
    var revealObserver = new IntersectionObserver(
      function (entries, observer) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var target = entry.target;
          var delay = target.getAttribute("data-delay");
          if (delay) target.style.transitionDelay = delay + "ms";
          target.classList.add("is-visible");
          observer.unobserve(target);
        });
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    reveals.forEach(function (el) { revealObserver.observe(el); });
  }

  // ---------- 4. Animated Metric Counters ----------
  var counters = Array.prototype.slice.call(document.querySelectorAll("[data-count]"));
  if (counters.length) {
    function animateCounter(el) {
      var target = parseInt(el.getAttribute("data-count"), 10);
      var suffix = el.getAttribute("data-suffix") || "";
      if (isNaN(target) || prefersReduced) {
        el.textContent = target + suffix;
        return;
      }
      var duration = 1100;
      var startTime = null;
      function tick(now) {
        if (!startTime) startTime = now;
        var progress = Math.min(1, (now - startTime) / duration);
        var eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(eased * target) + suffix;
        if (progress < 1) requestAnimationFrame(tick);
      }
      requestAnimationFrame(tick);
    }

    if ("IntersectionObserver" in window) {
      var countObserver = new IntersectionObserver(
        function (entries, obs) {
          entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            animateCounter(entry.target);
            obs.unobserve(entry.target);
          });
        },
        { threshold: 0.25 }
      );
      counters.forEach(function (c) { countObserver.observe(c); });
    } else {
      counters.forEach(animateCounter);
    }
  }

  // ---------- 5. Cursor Spotlight & Subtle 3D Tilt ----------
  if (!prefersReduced && window.matchMedia && window.matchMedia("(pointer: fine)").matches) {
    document.querySelectorAll("[data-spotlight]").forEach(function (el) {
      el.addEventListener("mousemove", function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty("--mx", (e.clientX - r.left).toFixed(1) + "px");
        el.style.setProperty("--my", (e.clientY - r.top).toFixed(1) + "px");
      });
    });

    document.querySelectorAll("[data-tilt]").forEach(function (el) {
      el.addEventListener("mousemove", function (e) {
        var r = el.getBoundingClientRect();
        var px = (e.clientX - r.left) / r.width - 0.5;
        var py = (e.clientY - r.top) / r.height - 0.5;
        el.style.transform = "perspective(900px) rotateX(" + (-py * 5.5).toFixed(2) + "deg) rotateY(" + (px * 6.5).toFixed(2) + "deg)";
      });
      el.addEventListener("mouseleave", function () {
        el.style.transform = "";
      });
    });

    // Magnetic primary buttons
    document.querySelectorAll("[data-magnetic]").forEach(function (btn) {
      btn.addEventListener("mousemove", function (e) {
        var r = btn.getBoundingClientRect();
        var dx = (e.clientX - (r.left + r.width / 2)) * 0.14;
        var dy = (e.clientY - (r.top + r.height / 2)) * 0.18;
        btn.style.transform = "translate3d(" + dx.toFixed(1) + "px, " + dy.toFixed(1) + "px, 0)";
      });
      btn.addEventListener("mouseleave", function () {
        btn.style.transform = "";
      });
    });
  }

  // ---------- 6. Instant Listing Search Filter ----------
  var searchInput = document.getElementById("listing-search");
  if (searchInput) {
    var cards = Array.prototype.slice.call(document.querySelectorAll(".listing-grid .card"));
    var tierBlocks = Array.prototype.slice.call(document.querySelectorAll("[data-tier-group]"));
    var emptyMsg = document.getElementById("listing-empty-filter");
    searchInput.addEventListener("input", function () {
      var q = searchInput.value.trim().toLowerCase();
      var visible = 0;
      cards.forEach(function (card) {
        var hay = (card.getAttribute("data-search") || card.textContent || "").toLowerCase();
        var match = !q || hay.indexOf(q) !== -1;
        card.hidden = !match;
        if (match) visible += 1;
      });
      tierBlocks.forEach(function (block) {
        var blockVisible = block.querySelectorAll(".card:not([hidden])").length;
        block.hidden = blockVisible === 0;
      });
      if (emptyMsg) emptyMsg.hidden = visible > 0;
    });
  }

  // ---------- 7. Toast & Copy Buttons (Code Blocks, Email, Share Link) ----------
  function showToast(msg) {
    var toast = document.getElementById("site-toast");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "site-toast";
      toast.className = "site-toast";
      toast.setAttribute("role", "status");
      toast.setAttribute("aria-live", "polite");
      document.body.appendChild(toast);
    }
    toast.textContent = msg;
    toast.classList.add("is-visible");
    clearTimeout(toast._timer);
    toast._timer = setTimeout(function () {
      toast.classList.remove("is-visible");
    }, 2400);
  }

  function copyText(text, successMsg) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () {
        showToast(successMsg);
      }).catch(function () {
        fallbackCopy(text, successMsg);
      });
    } else {
      fallbackCopy(text, successMsg);
    }
  }

  function fallbackCopy(text, successMsg) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand("copy");
      showToast(successMsg);
    } catch (e) { /* ignore */ }
    ta.remove();
  }

  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var value = btn.getAttribute("data-copy");
      if (value === "@url") value = window.location.href;
      var msg = btn.getAttribute("data-copy-msg") || tr("Copiado para a área de transferência!", "Copied to clipboard!");
      copyText(value, msg);
    });
  });

  // Add Copy button to prose code blocks (excluding Mermaid diagram blocks)
  document.querySelectorAll(".prose pre").forEach(function (pre) {
    if (pre.querySelector("code.language-mermaid")) return;
    var wrap = document.createElement("div");
    wrap.className = "code-block-wrap";
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(pre);

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "code-copy-btn";
    btn.textContent = tr("Copiar", "Copy");
    btn.setAttribute("aria-label", tr("Copiar código", "Copy code"));
    btn.addEventListener("click", function () {
      var code = pre.querySelector("code");
      copyText((code ? code.textContent : pre.textContent) || "", tr("Código copiado!", "Code copied!"));
      btn.textContent = tr("Copiado ✓", "Copied ✓");
      setTimeout(function () { btn.textContent = tr("Copiar", "Copy"); }, 1800);
    });
    wrap.appendChild(btn);
  });

  // ---------- 8. Colorful Mermaid Diagrams (Theme-Aware Light/Dark) ----------
  var mermaidCodes = Array.prototype.slice.call(document.querySelectorAll("pre > code.language-mermaid"));
  if (mermaidCodes.length) {
    var diagramHosts = mermaidCodes.map(function (codeEl, idx) {
      var pre = codeEl.parentNode;
      var rawSrc = (codeEl.textContent || "").trim();
      var normalizedSrc = rawSrc.replace(/\\n/g, "<br/>");

      var card = document.createElement("figure");
      card.className = "mermaid-card";
      card.setAttribute("data-reveal", "");

      var head = document.createElement("div");
      head.className = "mermaid-card-head";
      head.innerHTML = '<span class="mermaid-dot" aria-hidden="true"></span><span>Diagrama de Arquitetura · Mermaid</span>';

      var stage = document.createElement("div");
      stage.className = "mermaid-stage";
      stage.textContent = rawSrc;

      card.appendChild(head);
      card.appendChild(stage);
      pre.parentNode.replaceChild(card, pre);
      card.classList.add("is-visible");

      return { id: "mmd-diagram-" + idx, source: normalizedSrc, stage: stage, raw: rawSrc };
    });

    var mermaidRenderSeq = 0;

    function getMermaidConfig(theme) {
      var isDark = theme === "dark";
      return {
        startOnLoad: false,
        securityLevel: "loose",
        theme: "base",
        flowchart: {
          useMaxWidth: true,
          htmlLabels: true,
          curve: "basis",
          padding: 16,
          nodeSpacing: 36,
          rankSpacing: 46,
        },
        themeVariables: isDark
          ? {
              fontFamily: "Inter, system-ui, sans-serif",
              fontSize: "14px",
              primaryColor: "#1e293b",
              primaryTextColor: "#f8fafc",
              primaryBorderColor: "#38bdf8",
              lineColor: "#7dd3fc",
              secondaryColor: "#172554",
              tertiaryColor: "#0f172a",
              edgeLabelBackground: "#0d1526",
              clusterBkg: "rgba(15, 23, 42, 0.72)",
              clusterBorder: "rgba(56, 189, 248, 0.42)",
              titleColor: "#f8fafc",
              textColor: "#e2e8f0",
            }
          : {
              fontFamily: "Inter, system-ui, sans-serif",
              fontSize: "14px",
              primaryColor: "#e0f2fe",
              primaryTextColor: "#0f172a",
              primaryBorderColor: "#0284c7",
              lineColor: "#475569",
              secondaryColor: "#fef3c7",
              tertiaryColor: "#f8fafc",
              edgeLabelBackground: "#ffffff",
              clusterBkg: "rgba(241, 245, 249, 0.85)",
              clusterBorder: "rgba(2, 132, 199, 0.35)",
              titleColor: "#0f172a",
              textColor: "#1e293b",
            },
      };
    }

    function renderAllMermaid(theme) {
      if (!window.mermaid) return;
      mermaidRenderSeq += 1;
      var runId = mermaidRenderSeq;
      window.mermaid.initialize(getMermaidConfig(theme || currentTheme()));
      diagramHosts.forEach(function (item) {
        var uid = item.id + "-" + runId;
        try {
          Promise.resolve(window.mermaid.render(uid, item.source))
            .then(function (result) {
              if (runId !== mermaidRenderSeq) return;
              item.stage.innerHTML = result.svg;
              item.stage.classList.add("is-rendered");
            })
            .catch(function () {
              item.stage.classList.add("is-fallback");
              item.stage.textContent = item.raw;
            });
        } catch (e) {
          item.stage.classList.add("is-fallback");
          item.stage.textContent = item.raw;
        }
      });
    }

    window.__renderMermaidDiagrams = renderAllMermaid;

    if (window.mermaid) {
      renderAllMermaid(currentTheme());
    } else {
      var script = document.createElement("script");
      script.src = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js";
      script.async = true;
      script.onload = function () { renderAllMermaid(currentTheme()); };
      script.onerror = function () {
        diagramHosts.forEach(function (item) {
          item.stage.classList.add("is-fallback");
        });
      };
      document.head.appendChild(script);
    }
  }

  // Share buttons on blog posts
  document.querySelectorAll("[data-share]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var kind = btn.getAttribute("data-share");
      var url = encodeURIComponent(window.location.href);
      var title = encodeURIComponent(document.title);
      if (kind === "linkedin") {
        window.open("https://www.linkedin.com/sharing/share-offsite/?url=" + url, "_blank", "noopener,noreferrer");
      } else if (kind === "x") {
        window.open("https://twitter.com/intent/tweet?text=" + title + "&url=" + url, "_blank", "noopener,noreferrer");
      }
    });
  });
})();
