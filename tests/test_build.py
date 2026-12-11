import re
import shutil
from datetime import date
from pathlib import Path

import pytest

import build

ROOT = Path(__file__).resolve().parent.parent


def write_entry(folder: Path, slug: str, *, day: str, category: str, seq: int = 0, title: str | None = None) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{slug}.md").write_text(
        f"---\ntitle: {title or slug}\ndate: {day}\nseq: {seq}\ncategory: {category}\nsummary: Resumo de {slug}.\n---\nCorpo de {slug}.\n",
        encoding="utf-8",
    )


@pytest.fixture
def site(tmp_path):
    """Cópia do site real, sem os textos, para os testes controlarem o conteúdo."""
    for name in ("templates", "assets"):
        shutil.copytree(ROOT / name, tmp_path / name)
    content = tmp_path / "content"
    content.mkdir()
    for name in ("site.yml", "home.md", "curriculo.yml", "roadmap.md"):
        shutil.copy(ROOT / "content" / name, content / name)
    for section in ("portfolio",):
        (content / section).mkdir()
    return tmp_path


def run(site: Path) -> Path:
    build.build_site(site, site / "dist", langs=("pt",))  # conteúdo sintético: só em português
    return site / "dist"


def card_slugs(html: str) -> list[str]:
    """Textos mostrados nos cards (a barra lateral também lista os títulos, então só olho dentro dos cards)."""
    return re.findall(r'<article\b[^>]*\bclass="card"[^>]*>.*?class="stretch" href="[^"]*?/([^/"]+)\.html"', html, re.S)


def read(out: Path, rel: str) -> str:
    return (out / rel).read_text(encoding="utf-8")


# ---------- o site real ----------

def test_real_content_builds_and_every_internal_link_resolves(tmp_path):
    pages = build.build_site(ROOT, tmp_path)
    assert "index.html" in pages and "portfolio/index.html" in pages
    assert "en/index.html" in pages and "en/portfolio/index.html" in pages
    assert not (tmp_path / "blog").exists()
    broken = []
    for page in pages:
        html = (tmp_path / page).read_text(encoding="utf-8")
        assert "@root/" not in html, f"{page}: link interno sem resolver"
        for target in re.findall(r'(?:href|src)="([^"#]+)"', html):
            if re.match(r"^(https?:|mailto:)", target):
                continue
            if not (tmp_path / page).parent.joinpath(target.split("?")[0]).resolve().exists():  # a query (?v=) não faz parte do arquivo
                broken.append(f"{page} -> {target}")
    assert not broken, broken


def test_linkedin_and_github_are_in_the_header_of_every_page(tmp_path):
    cfg = build.load_site(ROOT / "content")
    for page in build.build_site(ROOT, tmp_path):
        header = re.search(r"<header.*?</header>", (tmp_path / page).read_text(encoding="utf-8"), re.S).group(0)
        assert cfg["linkedin"] in header and cfg["github"] in header, page


def test_css_and_js_urls_carry_a_version_that_changes_with_the_file(tmp_path):
    """Sem isso o navegador usa por até 1 hora o CSS/JS antigo depois de uma publicação."""
    import hashlib
    build.build_site(ROOT, tmp_path)
    for name in ("style.css", "motion.js"):
        digest = hashlib.sha256((ROOT / "assets" / name).read_bytes()).hexdigest()[:10]
        for page in ("index.html", "en/portfolio/index.html", "portfolio/recomendador-de-filmes/index.html"):
            depth = "../" * page.count("/")
            if page.startswith("en/"):
                depth += "../"
            assert f'assets/{name}?v={digest}"' in (tmp_path / page).read_text(encoding="utf-8"), f"{page}: {name}"


def test_every_page_has_the_navbar_theme_motion_and_no_embedded_chat(tmp_path):
    for page in build.build_site(ROOT, tmp_path):
        html = (tmp_path / page).read_text(encoding="utf-8")
        assert (
            html.count('class="main-nav"') == 1
            and '<aside id="chat"' not in html
            and 'id="chat-launcher"' not in html
            and 'id="open-chat"' not in html
            and 'assets/chat.js"></script>' not in html
            and "motion.js" in html
            and 'data-theme="light"' in html
            and "data-theme-toggle" in html
        ), page


def test_home_has_no_infrastructure_showcase_diagram_or_product_showcase(tmp_path):
    build.build_site(ROOT, tmp_path)
    for rel in ("index.html", "en/index.html"):
        home = (tmp_path / rel).read_text(encoding="utf-8")
        assert "SFORUM 2024" in home and "sforum-2024-poster.jpg" in home, rel
        assert "mermaid" not in home.lower(), rel
        for gone in ("Infraestrutura Unificada", "Unified Infrastructure", "Vitrine de Produtos", "Products Showcase"):
            assert gone not in home, f"{rel}: {gone}"


def test_no_technical_documentation_pages_are_published(tmp_path):
    """A documentação técnica fica no GitHub de cada projeto: o site mostra só a página do produto."""
    pages = build.build_site(ROOT, tmp_path)
    for lang_prefix in ("", "en/"):
        for project in sorted((ROOT / "content" / "portfolio").iterdir()):
            if project.is_dir():
                built = sorted(p for p in pages if p.startswith(f"{lang_prefix}portfolio/{project.name}/"))
                assert built == [f"{lang_prefix}portfolio/{project.name}/index.html"], built
    for page in pages:
        html = (tmp_path / page).read_text(encoding="utf-8")
        assert "documentacao.html" not in html and "language-mermaid" not in html, page


def test_real_portfolio_presents_products_and_groups_tiers(tmp_path):
    build.build_site(ROOT, tmp_path)
    listing_html = (tmp_path / "portfolio/index.html").read_text(encoding="utf-8")
    assert "Produtos &amp; Aplicações de IA" in listing_html
    assert "Plataforma &amp; Observabilidade" in listing_html
    assert 'data-tier-group="produto"' in listing_html
    assert 'data-tier-group="plataforma"' in listing_html
    assert "documentação técnica" not in listing_html

    for project in sorted((ROOT / "content" / "portfolio").iterdir()):
        if not project.is_dir():
            continue
        pitch_html = (tmp_path / "portfolio" / project.name / "index.html").read_text(encoding="utf-8")
        assert 'class="product-page"' in pitch_html
        assert '<aside class="side">' in pitch_html  # a barra de projetos continua na página do produto
        assert "Falar sobre esta solução" in pitch_html and "mailto:" in pitch_html


PUBLISHED_REPOS = {"portfolio-core", "portfolio-chat", "portfolio-filmes", "portfolio-planilhas", "portfolio-site",
                   "portfolio-edge", "portfolio-langfuse"}


def test_real_content_links_only_to_published_repositories(tmp_path):
    """Todo link para um repositório do portfólio tem de ser de um repositório que de fato existe no GitHub."""
    build.build_site(ROOT, tmp_path)
    for page in tmp_path.rglob("*.html"):
        for name in re.findall(r"github\.com/hmarcio2/([A-Za-z0-9_-]+)", page.read_text(encoding="utf-8")):
            if name.startswith("portfolio-"):
                assert name in PUBLISHED_REPOS, f"{page.name}: repositório inexistente {name}"


def test_every_project_page_shows_the_github_button(tmp_path):
    """Toda página de um projeto, nos dois idiomas, leva ao repositório (onde está a documentação técnica) quando o
    projeto tem ``repo`` no cabeçalho, e mostra o aviso "Repositório a publicar" quando ainda não tem."""
    build.build_site(ROOT, tmp_path)
    labels = {"": ("Código e documentação no GitHub", "Repositório a publicar"),
              "en/": ("Code and documentation on GitHub", "Repository to be published")}
    checked = 0
    for project in sorted((ROOT / "content" / "portfolio").iterdir()):
        if not project.is_dir():
            continue
        meta, _ = build.split_front_matter((project / "index.md").read_text(encoding="utf-8"), project.name)
        for prefix, (with_repo, without_repo) in labels.items():
            html = (tmp_path / prefix / "portfolio" / project.name / "index.html").read_text(encoding="utf-8")
            assert (with_repo if meta.get("repo") else without_repo) in html, f"{prefix}{project.name}"
            if meta.get("repo"):
                assert f'href="{meta["repo"]}"' in html
            checked += 1
    assert checked >= 12, "poucas páginas de projeto conferidas"


# ---------- barra lateral, skills e roadmap ----------

def test_sidebar_lists_only_project_names_and_stays_on_every_project_page(tmp_path):
    build.build_site(ROOT, tmp_path)
    projects = sorted(p.name for p in (ROOT / "content" / "portfolio").iterdir() if p.is_dir())
    for prefix in ("", "en/"):
        pages = [tmp_path / prefix / "portfolio" / "index.html"] + [tmp_path / prefix / "portfolio" / n / "index.html" for n in projects]
        bars = []
        for page in pages:
            html = page.read_text(encoding="utf-8")
            side = re.search(r'<aside class="side">.*?</aside>', html, re.S).group(0)
            links = re.findall(r'<li><a href="[^"]*?/([^/"]+)/index\.html"', side)  # só a lista (o título leva à vitrine)
            assert sorted(links) == projects, page
            assert "<details" not in side and "roadmap" not in side.lower() and 'class="count"' not in side
            bars.append(re.sub(r'href="(\.\./)+', 'href="', side.replace(' aria-current="page"', "")))  # os caminhos relativos mudam com a profundidade
        assert len(set(bars)) == 1, "a barra deve ser a mesma em todas as páginas do portfólio"
        current = re.findall(r'aria-current="page">([^<]+)</a>', re.search(r'<aside class="side">.*?</aside>', pages[1].read_text(encoding="utf-8"), re.S).group(0))
        assert len(current) == 1


def test_portfolio_home_shows_the_technologies_used_in_the_projects(tmp_path):
    build.build_site(ROOT, tmp_path)
    for prefix in ("", "en/"):
        html = (tmp_path / prefix / "portfolio" / "index.html").read_text(encoding="utf-8")
        panel = re.search(r'<section class="skills-panel".*?</section>', html, re.S).group(0)
        names = re.findall(r"<li><span>([^<]+)</span>", panel)
        assert {"Python", "FastAPI", "Docker", "Langfuse"} <= set(names)
        assert len(names) == len(set(names))
        assert panel.count("<li>") == len(names)
        assert html.index('class="skills-panel"') < html.index('class="card"')  # as skills vêm antes dos cards
        assert html.count('<article') >= 6  # e os cards dos projetos continuam
    category = (tmp_path / "portfolio" / "categoria" / "documentos.html").read_text(encoding="utf-8")
    assert "skills-panel" not in category


def test_roadmap_is_kept_in_the_repository_but_hidden_from_visitors(tmp_path):
    assert (ROOT / "content" / "roadmap.md").exists() and (ROOT / "content" / "en" / "roadmap.md").exists()
    pages = build.build_site(ROOT, tmp_path)
    assert not any("roadmap" in p for p in pages) and not list(tmp_path.rglob("roadmap.html"))
    for page in pages:
        assert "roadmap" not in (tmp_path / page).read_text(encoding="utf-8").lower(), page


def test_roadmap_page_returns_when_show_roadmap_is_true(tmp_path):
    shutil.copytree(ROOT / "templates", tmp_path / "templates")
    shutil.copytree(ROOT / "assets", tmp_path / "assets")
    shutil.copytree(ROOT / "content", tmp_path / "content")
    cfg = tmp_path / "content" / "site.yml"
    cfg.write_text(cfg.read_text(encoding="utf-8").replace("show_roadmap: false", "show_roadmap: true"), encoding="utf-8")
    pages = build.build_site(tmp_path, tmp_path / "dist")
    assert "portfolio/roadmap.html" in pages and "en/portfolio/roadmap.html" in pages
    assert "roadmap.html" in (tmp_path / "dist" / "portfolio" / "index.html").read_text(encoding="utf-8")


# ---------- idiomas ----------

def test_every_page_declares_its_language_and_its_alternates(tmp_path):
    pages = build.build_site(ROOT, tmp_path)
    base = "https://heribertomarcio.tech"
    for page in pages:
        html = (tmp_path / page).read_text(encoding="utf-8")
        english = page.startswith("en/")
        assert f'<html lang="{"en" if english else "pt-BR"}"' in html, page
        path = page.removeprefix("en/")
        slug = "" if path == "index.html" else path.removesuffix("index.html")
        assert f'hreflang="pt-BR" href="{base}/{slug}"' in html and f'hreflang="en" href="{base}/en/{slug}"' in html, page
        assert f'hreflang="x-default" href="{base}/{slug}"' in html, page
        assert f'rel="canonical" href="{base}/{"en/" if english else ""}{slug}"' in html, page


def test_language_switch_shows_the_current_flag_and_points_to_the_same_page_in_the_other_language(tmp_path):
    pages = build.build_site(ROOT, tmp_path)
    for page in pages:
        html = (tmp_path / page).read_text(encoding="utf-8")
        english = page.startswith("en/")
        switches = re.findall(r'<a class="lang-switch is-(pt|en)" href="([^"]+)"', html)
        assert switches and all(cur == ("en" if english else "pt") for cur, _ in switches), page
        for _, href in switches:
            target = (tmp_path / page).parent.joinpath(href).resolve()
            other = ("" if english else "en/") + page.removeprefix("en/")
            assert target == (tmp_path / other).resolve(), f"{page} -> {href}"
        # a bandeira da bolinha é a do idioma atual: Brasil em português, EUA em inglês
        for switch in re.findall(r'<a class="lang-switch.*?</a>', html, re.S):
            on = re.findall(r'<span class="lang-opt is-on"[^>]*>(.*?)</span></span>', switch, re.S)
            off = re.findall(r'<span class="lang-opt"[^>]*>(.*?)</span></span>', switch, re.S)
            assert len(on) == 1 and len(off) == 1, page
            assert ('data-flag="us"' in on[0] and 'class="lang-code">EN' in on[0]) if english else ('data-flag="br"' in on[0] and 'class="lang-code">PT' in on[0]), page
            assert ('data-flag="br"' in off[0] and 'class="lang-code">PT' in off[0]) if english else ('data-flag="us"' in off[0] and 'class="lang-code">EN' in off[0]), page


def test_english_pages_link_only_to_english_pages_and_the_switch(tmp_path):
    pages = build.build_site(ROOT, tmp_path)
    for page in (p for p in pages if p.startswith("en/")):
        html = (tmp_path / page).read_text(encoding="utf-8")
        for target in re.findall(r'<a [^>]*href="([^"#]+)"', html):
            if re.match(r"^(https?:|mailto:)", target) or 'lang-switch' in re.search(rf'<a [^>]*href="{re.escape(target)}"[^>]*>', html).group(0):
                continue
            resolved = (tmp_path / page).parent.joinpath(target).resolve().relative_to(tmp_path.resolve()).as_posix()
            assert resolved.startswith(("en/", "assets/")), f"{page} -> {target}"  # assets são comuns aos dois idiomas


def test_english_build_has_no_leftover_portuguese_interface_text(tmp_path):
    build.build_site(ROOT, tmp_path)
    leftovers = ("Saiba mais", "Conhecer o produto", "Falar sobre esta solução", "Resultados e provas de valor",
                 "Código e documentação", "Início", "Mais antigos", "min de leitura", "Todos os projetos")
    for page in (tmp_path / "en").rglob("*.html"):
        text = re.sub(r"<(script|style)\b.*?</\1>", "", page.read_text(encoding="utf-8"), flags=re.S)
        for word in leftovers:
            assert word not in text, f"{page.relative_to(tmp_path)}: '{word}'"


def test_a_missing_english_translation_stops_the_build(tmp_path):
    shutil.copytree(ROOT / "templates", tmp_path / "templates")
    shutil.copytree(ROOT / "assets", tmp_path / "assets")
    shutil.copytree(ROOT / "content", tmp_path / "content")
    ui = tmp_path / "content" / "en" / "ui.yml"
    ui.write_text(ui.read_text(encoding="utf-8").replace('"Explorar Portfólio":', '"Outra chave":'), encoding="utf-8")
    with pytest.raises(build.BuildError, match="Explorar Portfólio"):
        build.build_site(tmp_path, tmp_path / "dist")


def test_a_project_without_english_page_stops_the_build(tmp_path):
    shutil.copytree(ROOT / "templates", tmp_path / "templates")
    shutil.copytree(ROOT / "assets", tmp_path / "assets")
    shutil.copytree(ROOT / "content", tmp_path / "content")
    shutil.rmtree(tmp_path / "content" / "en" / "portfolio" / "chat-do-portfolio")
    with pytest.raises(build.BuildError, match="chat-do-portfolio"):
        build.build_site(tmp_path, tmp_path / "dist")


def test_only_active_channels_appear_on_the_home(tmp_path):
    build.build_site(ROOT, tmp_path)
    cfg = build.load_site(ROOT / "content")
    soon = [s["label"] for s in cfg["socials"] if s.get("status") != "active" or not s.get("url")]
    assert soon, "o teste só faz sentido enquanto houver canal 'em breve' no site.yml"
    for rel in ("index.html", "en/index.html"):
        home = (tmp_path / rel).read_text(encoding="utf-8")
        assert "Em breve" not in home and "Coming soon" not in home and "em breve" not in home, rel
        for label in soon:
            assert f">{label}<" not in home, f"{rel}: canal '{label}' ainda não existe"
        assert "linkedin.com/in/heribertomarcio" in home and "github.com/hmarcio2" in home


# ---------- ordenação e paginação ----------

def test_sort_is_newest_first_and_seq_breaks_ties(site):
    write_entry(site / "content" / "portfolio", "antigo", day="2026-01-05", category="agentes-rag")
    write_entry(site / "content" / "portfolio", "novo", day="2026-03-01", category="agentes-rag")
    write_entry(site / "content" / "portfolio", "mesmo-dia-a", day="2026-02-01", category="agentes-rag", seq=1)
    write_entry(site / "content" / "portfolio", "mesmo-dia-b", day="2026-02-01", category="agentes-rag", seq=2)
    entries = build.load_entries(site / "content", "portfolio", build.load_site(site / "content")["categories"]["portfolio"])
    assert [e.slug for e in entries] == ["novo", "mesmo-dia-b", "mesmo-dia-a", "antigo"]


def test_listing_is_paginated_with_links_between_pages(site):
    for i in range(14):
        write_entry(site / "content" / "portfolio", f"proj-{i:02d}", day=f"2026-02-{i + 1:02d}", category="agentes-rag")
    out = run(site)
    first, second, third = (read(out, f) for f in ("portfolio/index.html", "portfolio/pagina-2.html", "portfolio/pagina-3.html"))
    assert first.count('class="card"') == 6 and second.count('class="card"') == 6 and third.count('class="card"') == 2
    assert card_slugs(first) == [f"proj-{i:02d}" for i in range(13, 7, -1)]  # mais recente primeiro
    assert card_slugs(second)[0] == "proj-07" and card_slugs(third) == ["proj-01", "proj-00"]
    assert 'rel="next"' in first and 'rel="prev"' in third
    assert 'aria-current="page" aria-label="Página 2"' in second
    assert "pagina-4" not in third


def test_single_page_has_no_pagination(site):
    write_entry(site / "content" / "portfolio", "unico", day="2026-02-01", category="agentes-rag")
    assert 'class="pager"' not in read(run(site), "portfolio/index.html")


def test_category_pages_are_paginated_and_empty_categories_are_hidden(site):
    for i in range(8):
        write_entry(site / "content" / "portfolio", f"c-{i}", day=f"2026-02-{i + 1:02d}", category="agentes-rag")
    write_entry(site / "content" / "portfolio", "p-0", day="2026-03-01", category="documentos")
    out = run(site)
    assert (out / "portfolio/categoria/agentes-rag.html").exists() and (out / "portfolio/categoria/agentes-rag-pagina-2.html").exists()
    assert not (out / "portfolio/categoria/observabilidade.html").exists()
    pills = re.search(r'<div class="filter-pills".*?</div>', read(out, "portfolio/index.html"), re.S).group(0)
    assert "Agentes e RAG" in pills and "Documentos e OCR" in pills and "Observabilidade" not in pills


def test_sidebar_is_a_flat_list_that_highlights_the_current_entry(site):
    write_entry(site / "content" / "portfolio", "a", day="2026-02-01", category="agentes-rag")
    write_entry(site / "content" / "portfolio", "b", day="2026-02-02", category="documentos")
    html = read(run(site), "portfolio/a.html")
    assert re.search(r'<a href="../portfolio/a.html" aria-current="page">a</a>', html)
    assert 'href="../portfolio/b.html">b</a>' in html
    assert "<details" not in re.search(r'<aside class="side">.*?</aside>', html, re.S).group(0)


def test_entry_page_links_to_newer_and_older(site):
    for i, slug in enumerate(["um", "dois", "tres"], 1):
        write_entry(site / "content" / "portfolio", slug, day=f"2026-02-{i:02d}", category="agentes-rag")
    html = read(run(site), "portfolio/dois.html")
    assert 'rel="prev"' in html and "tres.html" in html and 'rel="next"' in html and "um.html" in html


def test_home_has_no_product_cards_and_blog_only_appears_when_it_exists(site):
    for i in range(5):
        write_entry(site / "content" / "portfolio", f"p-{i}", day=f"2026-03-{i + 1:02d}", category="agentes-rag")
    home = read(run(site), "index.html")
    assert "p-4.html" not in home and "ultimos-artigos" not in home
    assert "Blog" not in home and "Em breve" not in home

    # quando blog_external.url for preenchida, vira link externo na navbar e no hero
    cfg_path = site / "content" / "site.yml"
    cfg_path.write_text(cfg_path.read_text(encoding="utf-8").replace('url: ""', 'url: "https://blog.exemplo.com"', 1), encoding="utf-8")
    home_ext = read(run(site), "index.html")
    assert 'href="https://blog.exemplo.com"' in home_ext and "Acessar Blog ↗" in home_ext


def test_drafts_and_underscore_files_are_skipped(site):
    write_entry(site / "content" / "portfolio", "visivel", day="2026-02-01", category="agentes-rag")
    write_entry(site / "content" / "portfolio", "_modelo", day="2026-02-02", category="agentes-rag")
    (site / "content" / "portfolio" / "rascunho.md").write_text(
        "---\ntitle: R\ndate: 2026-02-03\ncategory: agentes-rag\nsummary: s\ndraft: true\n---\ncorpo", encoding="utf-8")
    out = run(site)
    assert (out / "portfolio/visivel.html").exists()
    assert not (out / "portfolio/_modelo.html").exists() and not (out / "portfolio/rascunho.html").exists()


def test_html_in_titles_is_escaped(site):
    write_entry(site / "content" / "portfolio", "x", day="2026-02-01", category="agentes-rag", title='"<script>alert(1)</script>"')
    assert "<script>alert(1)</script>" not in read(run(site), "portfolio/index.html")


# ---------- erros de conteúdo ----------

@pytest.mark.parametrize("text, message", [
    ("sem cabeçalho", "falta o cabeçalho YAML"),
    ("---\ntitle: T\ndate: 2026-01-01\ncategory: agentes-rag\n---\nx", "faltam os campos summary"),
    ("---\ntitle: T\ndate: 2026-01-01\ncategory: nao-existe\nsummary: s\n---\nx", "categoria 'nao-existe'"),
    ("---\ntitle: T\ndate: ontem\ncategory: agentes-rag\nsummary: s\n---\nx", "AAAA-MM-DD"),
])
def test_invalid_content_gives_a_clear_error(site, text, message):
    (site / "content" / "portfolio" / "ruim.md").write_text(text, encoding="utf-8")
    with pytest.raises(build.BuildError, match=message):
        run(site)


def test_bad_file_name_is_rejected(site):
    write_entry(site / "content" / "portfolio", "Nome Ruim", day="2026-02-01", category="agentes-rag")
    with pytest.raises(build.BuildError, match="minúsculas"):
        run(site)


def test_helpers():
    assert build.fmt_date(date(2026, 11, 1)) == "01 nov 2026"
    assert build.list_path("blog", 1) == "blog/index.html" and build.list_path("blog", 3) == "blog/pagina-3.html"
    assert build.list_path("blog", 2, "papers") == "blog/categoria/papers-pagina-2.html"
    assert build.paginate([], 6) == [[]] and len(build.paginate(list(range(13)), 6)) == 3


# ---------- monitoramento ----------

WEBSITE_ID = "0f8fad5b-d9cb-469f-a165-70867728950e"


def test_no_tracker_without_website_id(tmp_path, monkeypatch):
    monkeypatch.delenv("ANALYTICS_WEBSITE_ID", raising=False)
    for page in build.build_site(ROOT, tmp_path):
        assert "/_m/script.js" not in (tmp_path / page).read_text(encoding="utf-8"), page


def test_tracker_is_on_every_page_when_website_id_is_set(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYTICS_WEBSITE_ID", WEBSITE_ID)
    for page in build.build_site(ROOT, tmp_path):
        html = (tmp_path / page).read_text(encoding="utf-8")
        assert html.count('src="/_m/script.js"') == 1 and f'data-website-id="{WEBSITE_ID}"' in html, page
    assert 'data-umami-event="clique-github"' in (tmp_path / "index.html").read_text(encoding="utf-8")


def test_invalid_website_id_stops_the_build(tmp_path, monkeypatch):
    monkeypatch.setenv("ANALYTICS_WEBSITE_ID", '"><script>')
    with pytest.raises(build.BuildError):
        build.build_site(ROOT, tmp_path)


# ---------------------------------------------------------------- SEO técnico
def test_every_page_has_canonical_open_graph_and_twitter_tags(tmp_path):
    pages = build.build_site(ROOT, tmp_path)
    base = "https://heribertomarcio.tech"
    for page in pages:
        html = (tmp_path / page).read_text(encoding="utf-8")
        canon = re.findall(r'<link rel="canonical" href="([^"]+)">', html)
        assert len(canon) == 1 and canon[0].startswith(base + "/"), page
        assert "index.html" not in canon[0], f"{page}: o canônico não deve terminar em index.html"
        assert f'<meta property="og:url" content="{canon[0]}">' in html
        for tag in ('og:title', 'og:description', 'og:image', 'twitter:card'):
            assert re.search(rf'<meta (?:property|name)="{tag}"', html), f"{page}: falta {tag}"
    assert 'rel="canonical" href="https://heribertomarcio.tech/"' in (tmp_path / "index.html").read_text(encoding="utf-8")


def jpeg_size(path: Path) -> tuple[int, int]:
    """Largura e altura de um JPEG lendo o cabeçalho (sem depender do Pillow)."""
    data = path.read_bytes()
    i = 2
    while i < len(data):
        marker = data[i + 1]
        length = int.from_bytes(data[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + length
    raise AssertionError("JPEG sem cabeçalho de tamanho")


def test_sharing_image_exists_and_is_light(tmp_path):
    build.build_site(ROOT, tmp_path)
    card = tmp_path / "assets" / "images" / "og-card.jpg"
    assert jpeg_size(card) == (1200, 630)
    assert card.stat().st_size < 300 * 1024  # o WhatsApp ignora imagens maiores


def test_json_ld_person_only_on_the_homes(tmp_path):
    import json
    pages = build.build_site(ROOT, tmp_path)
    home = (tmp_path / "index.html").read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)
    assert len(blocks) == 1
    dados = json.loads(blocks[0])
    assert dados["@type"] == "Person" and dados["url"] == "https://heribertomarcio.tech/"
    assert "https://github.com/hmarcio2" in dados["sameAs"] and dados["jobTitle"] == "Engenheiro de IA"
    home_en = (tmp_path / "en/index.html").read_text(encoding="utf-8")
    dados_en = json.loads(re.findall(r'<script type="application/ld\+json">(.*?)</script>', home_en, re.S)[0])
    assert dados_en["url"] == "https://heribertomarcio.tech/en/" and dados_en["jobTitle"] == "AI Engineer"
    outras = [p for p in pages if p not in ("index.html", "en/index.html") and "ld+json" in (tmp_path / p).read_text(encoding="utf-8")]
    assert not outras


def test_sitemap_lists_every_page_and_robots_points_to_it(tmp_path):
    pages = build.build_site(ROOT, tmp_path)
    sitemap = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    assert len(urls) == len(pages) == len(set(urls))
    assert "https://heribertomarcio.tech/" in urls and "https://heribertomarcio.tech/portfolio/" in urls
    assert "https://heribertomarcio.tech/en/" in urls and "https://heribertomarcio.tech/en/portfolio/" in urls
    assert 'hreflang="en" href="https://heribertomarcio.tech/en/portfolio/"' in sitemap
    assert all(u.startswith("https://heribertomarcio.tech/") and "index.html" not in u for u in urls)
    robots = (tmp_path / "robots.txt").read_text(encoding="utf-8")
    assert "Allow: /" in robots and "Sitemap: https://heribertomarcio.tech/sitemap.xml" in robots
    assert "sitemap.xml" not in pages and "robots.txt" not in pages


def test_site_url_is_required_and_validated(site):
    cfg = (site / "content" / "site.yml").read_text(encoding="utf-8")
    (site / "content" / "site.yml").write_text(cfg.replace("url: https://heribertomarcio.tech\n", ""), encoding="utf-8")
    with pytest.raises(build.BuildError, match="falta a chave 'url'"):
        run(site)
    (site / "content" / "site.yml").write_text(cfg.replace("url: https://heribertomarcio.tech", "url: http://x.com/"), encoding="utf-8")
    with pytest.raises(build.BuildError, match="sem barra no fim"):
        run(site)
