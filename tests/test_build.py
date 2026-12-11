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
    build.build_site(site, site / "dist")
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
    assert not (tmp_path / "blog").exists()
    broken = []
    for page in pages:
        html = (tmp_path / page).read_text(encoding="utf-8")
        assert "@root/" not in html, f"{page}: link interno sem resolver"
        for target in re.findall(r'(?:href|src)="([^"#]+)"', html):
            if re.match(r"^(https?:|mailto:)", target):
                continue
            if not (tmp_path / page).parent.joinpath(target).resolve().exists():
                broken.append(f"{page} -> {target}")
    assert not broken, broken


def test_linkedin_and_github_are_in_the_header_of_every_page(tmp_path):
    cfg = build.load_site(ROOT / "content")
    for page in build.build_site(ROOT, tmp_path):
        header = re.search(r"<header.*?</header>", (tmp_path / page).read_text(encoding="utf-8"), re.S).group(0)
        assert cfg["linkedin"] in header and cfg["github"] in header, page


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


def test_real_content_renders_mermaid_diagrams(tmp_path):
    build.build_site(ROOT, tmp_path)
    home_html = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert "SFORUM 2024" in home_html and "sforum-2024-poster.jpg" in home_html
    pages_with_mermaid = [
        "index.html",
        "portfolio/agente-de-planilhas/documentacao.html",
        "portfolio/chat-do-portfolio/documentacao.html",
        "portfolio/chat-do-portfolio/arquitetura.html",
        "portfolio/conversor-ocr-markdown/arquitetura.html",
        "portfolio/observabilidade-langfuse/documentacao.html",
        "portfolio/observabilidade-langfuse/servidor.html",
        "portfolio/plataforma-docker-cicd/documentacao.html",
        "portfolio/plataforma-docker-cicd/edge-caddy.html",
        "portfolio/recomendador-de-filmes/documentacao.html",
    ]
    for rel in pages_with_mermaid:
        html = (tmp_path / rel).read_text(encoding="utf-8")
        assert 'class="language-mermaid"' in html and "classDef " in html, rel


def test_real_portfolio_separates_pitch_and_docs_and_groups_tiers(tmp_path):
    build.build_site(ROOT, tmp_path)
    listing_html = (tmp_path / "portfolio/index.html").read_text(encoding="utf-8")
    assert "Produtos &amp; Aplicações de IA" in listing_html
    assert "Plataforma &amp; Observabilidade" in listing_html
    assert 'data-tier-group="produto"' in listing_html
    assert 'data-tier-group="plataforma"' in listing_html

    for project in sorted((ROOT / "content" / "portfolio").iterdir()):
        if not project.is_dir():
            continue
        pitch_html = (tmp_path / "portfolio" / project.name / "index.html").read_text(encoding="utf-8")
        docs_html = (tmp_path / "portfolio" / project.name / "documentacao.html").read_text(encoding="utf-8")
        assert 'class="product-page"' in pitch_html
        assert '<aside class="side">' not in pitch_html
        assert f"portfolio/{project.name}/documentacao.html" in pitch_html
        assert "Abrir documentação técnica" in pitch_html
        assert '<aside class="side">' in docs_html
        assert "Voltar à apresentação do produto" in docs_html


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
    """Toda página de um projeto (visão geral e subpáginas) mostra o botão do repositório quando o projeto tem
    ``repo`` no cabeçalho, e o aviso "Repositório a publicar" quando ainda não tem."""
    build.build_site(ROOT, tmp_path)
    checked = 0
    for project in sorted((ROOT / "content" / "portfolio").iterdir()):
        if not project.is_dir():
            continue
        meta, _ = build.split_front_matter((project / "index.md").read_text(encoding="utf-8"), project.name)
        expected = "Código no GitHub" if meta.get("repo") else "Repositório a publicar"
        for page in (tmp_path / "portfolio" / project.name).glob("*.html"):
            assert expected in page.read_text(encoding="utf-8"), str(page.relative_to(tmp_path))
            checked += 1
    assert checked > 10, "poucas páginas de projeto conferidas"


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
    sidebar = re.search(r'<aside class="side">.*?</aside>', read(out, "portfolio/index.html"), re.S).group(0)
    assert "Agentes e RAG" in sidebar and "Documentos e OCR" in sidebar and "Observabilidade" not in sidebar


def test_sidebar_highlights_the_current_entry_and_opens_its_category(site):
    write_entry(site / "content" / "portfolio", "a", day="2026-02-01", category="agentes-rag")
    write_entry(site / "content" / "portfolio", "b", day="2026-02-02", category="documentos")
    html = read(run(site), "portfolio/a.html")
    assert re.search(r'<a href="../portfolio/a.html" aria-current="page">a</a>', html)
    assert re.search(r"<details open>\s*<summary>Agentes e RAG", html)
    assert re.search(r"<details>\s*<summary>Documentos e OCR", html)


def test_entry_page_links_to_newer_and_older(site):
    for i, slug in enumerate(["um", "dois", "tres"], 1):
        write_entry(site / "content" / "portfolio", slug, day=f"2026-02-{i:02d}", category="agentes-rag")
    html = read(run(site), "portfolio/dois.html")
    assert 'rel="prev"' in html and "tres.html" in html and 'rel="next"' in html and "um.html" in html


def test_home_shows_latest_three_projects_and_external_blog_button(site):
    for i in range(5):
        write_entry(site / "content" / "portfolio", f"p-{i}", day=f"2026-03-{i + 1:02d}", category="agentes-rag")
    home = read(run(site), "index.html")
    for shown in ("p-4", "p-3", "p-2"):
        assert f"{shown}.html" in home
    assert "p-1.html" not in home
    assert "Todos os projetos (5)" in home
    assert "ultimos-artigos" not in home
    assert "Blog · Em breve" in home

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


def test_json_ld_person_only_on_the_home(tmp_path):
    import json
    pages = build.build_site(ROOT, tmp_path)
    home = (tmp_path / "index.html").read_text(encoding="utf-8")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)
    assert len(blocks) == 1
    dados = json.loads(blocks[0])
    assert dados["@type"] == "Person" and dados["url"] == "https://heribertomarcio.tech/"
    assert "https://github.com/hmarcio2" in dados["sameAs"] and dados["jobTitle"] == "Engenheiro de IA"
    outras = [p for p in pages if p != "index.html" and "ld+json" in (tmp_path / p).read_text(encoding="utf-8")]
    assert not outras


def test_sitemap_lists_every_page_and_robots_points_to_it(tmp_path):
    pages = build.build_site(ROOT, tmp_path)
    sitemap = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>([^<]+)</loc>", sitemap)
    assert len(urls) == len(pages) == len(set(urls))
    assert "https://heribertomarcio.tech/" in urls and "https://heribertomarcio.tech/portfolio/" in urls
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
