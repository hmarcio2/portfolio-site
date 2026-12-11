#!/usr/bin/env python3
"""Gerador do site estático do portfólio e blog.

Lê o conteúdo em Markdown (``content/``), aplica os templates (``templates/``) e escreve HTML puro em ``dist/``:

    content/home.md, content/curriculo.yml     -> index.html (apresentação, ciclo do papel à produção, stack, currículo e canais)
    content/blog/*.md                          -> blog/index.html (cards paginados, do mais recente ao mais antigo),
                                                  uma página por artigo e uma página por categoria
    content/portfolio/*.md                     -> portfolio/index.html (cards paginados) e uma página por projeto
    content/portfolio/<projeto>/index.md       -> página de apresentação do produto (pitch de venda)
    content/portfolio/<projeto>/<pagina>.md       outros .md só viram páginas de documentação técnica com ``technical_docs: true``
                                                  no site.yml (hoje a documentação técnica fica no GitHub de cada projeto)
    content/en/...                             -> versão em inglês (mesma estrutura; só os textos traduzidos) em /en/
    content/roadmap.md                         -> portfolio/roadmap.html (projetos planejados)

Cada ``.md`` começa com um cabeçalho YAML (title, date, category, summary...). Veja o README para publicar um artigo
no blog ou documentar um projeto novo. Uso:

    python build.py            # gera dist/
    python build.py --out ../public
"""

from __future__ import annotations

import argparse
import hashlib
import math
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent
OVERVIEW_LABEL = "Visão geral"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
SECTIONS = ("portfolio",)
DEFAULT_LANG = "pt"
LANGS = ("pt", "en")
LANG_META = {
    "pt": {"html": "pt-BR", "og": "pt_BR", "hreflang": "pt-BR", "prefix": "", "name": "Português"},
    "en": {"html": "en", "og": "en_US", "hreflang": "en", "prefix": "en/", "name": "English"},
}
REQUIRED = ("title", "date", "category", "summary")
_FRONT = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.DOTALL)
_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_UUID = re.compile(r"^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$", re.IGNORECASE)


class BuildError(Exception):
    """Conteúdo inválido; a mensagem diz qual arquivo e o que corrigir."""


@dataclass
class DocPage:
    """Uma página da documentação de um projeto (content/portfolio/<projeto>/<pagina>.md)."""
    project: str
    slug: str
    title: str
    order: int
    summary: str
    body: str

    @property
    def path(self) -> str:
        return f"portfolio/{self.project}/{self.slug}.html"

    @property
    def minutes(self) -> int:
        return max(1, math.ceil(len(self.body.split()) / 200))


@dataclass
class Entry:
    section: str
    slug: str
    title: str
    date: date
    seq: int
    category: str
    summary: str
    tags: list[str]
    body: str                      # Markdown (convertido para HTML na hora de gerar a página, com o prefixo certo)
    meta: dict[str, Any] = field(default_factory=dict)
    docs: list[DocPage] = field(default_factory=list)   # só nos projetos em pasta
    folder: bool = False

    @property
    def path(self) -> str:         # caminho relativo à raiz do site
        return f"{self.section}/{self.slug}/index.html" if self.folder else f"{self.section}/{self.slug}.html"

    @property
    def minutes(self) -> int:
        words = len(self.body.split()) + sum(len(d.body.split()) for d in self.docs)
        return max(1, math.ceil(words / 200))

    @property
    def docs_url(self) -> str | None:
        return self.docs[0].path if self.docs else None

    @property
    def tier(self) -> str:
        raw = self.meta.get("tier")
        if raw in ("produto", "plataforma"):
            return str(raw)
        return "plataforma" if self.category in {"plataforma", "observabilidade"} else "produto"

    @property
    def pages(self) -> int:        # páginas de documentação técnica
        return len(self.docs) if self.docs else 1

    @property
    def stage_num(self) -> int:
        """Etapa atual (1..5) no ciclo Do Papel à Produção."""
        raw = self.meta.get("stage")
        if raw is not None:
            try:
                return max(1, min(5, int(raw)))
            except (TypeError, ValueError):
                pass
        status = self.meta.get("status", "")
        return {"no-ar": 5, "local": 4, "em-construcao": 3, "planejado": 1}.get(status, 3)


# ---------- leitura ----------

def split_front_matter(text: str, source: str) -> tuple[dict, str]:
    m = _FRONT.match(text)
    if not m:
        raise BuildError(f"{source}: falta o cabeçalho YAML entre '---' no início do arquivo")
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as exc:
        raise BuildError(f"{source}: cabeçalho YAML inválido ({exc})") from None
    if not isinstance(meta, dict):
        raise BuildError(f"{source}: o cabeçalho YAML deve ser um conjunto de chaves e valores")
    return meta, text[m.end():]


def deep_merge(base: dict, over: dict) -> dict:
    """``over`` sobrescreve ``base``: dicionários se mesclam chave a chave; listas e valores simples são trocados."""
    out = dict(base)
    for key, value in over.items():
        out[key] = deep_merge(out[key], value) if isinstance(value, dict) and isinstance(out.get(key), dict) else value
    return out


def read_yaml(path: Path, source: str) -> dict:
    if not path.is_file():
        raise BuildError(f"{source}: arquivo não encontrado (toda tradução precisa existir)")
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise BuildError(f"{source}: YAML inválido (textos com ': ' precisam de aspas): {exc}") from None


def lang_dir(content: Path, lang: str) -> Path:
    """Pasta do conteúdo do idioma: o próprio ``content/`` para o padrão, ``content/<idioma>/`` para os demais."""
    return content if lang == DEFAULT_LANG else content / lang


def load_site(content: Path, lang: str = DEFAULT_LANG) -> dict:
    try:
        cfg = yaml.safe_load((content / "site.yml").read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise BuildError(f"content/site.yml: YAML inválido (textos com ': ' precisam de aspas): {exc}") from None
    if lang != DEFAULT_LANG:
        cfg = deep_merge(cfg, read_yaml(content / lang / "site.yml", f"content/{lang}/site.yml"))
    for key in ("name", "linkedin", "github", "categories", "url"):
        if key not in cfg:
            raise BuildError(f"content/site.yml: falta a chave '{key}'")
    if not re.fullmatch(r"https://[a-z0-9.-]+", str(cfg["url"])):
        raise BuildError("content/site.yml: 'url' deve ser o endereço oficial sem barra no fim (ex.: https://exemplo.com)")
    return cfg


def analytics_id(cfg: dict) -> str:
    """Website ID do Umami, vindo de ANALYTICS_WEBSITE_ID. Vazio (local e develop) = páginas sem monitoramento."""
    value = os.environ.get("ANALYTICS_WEBSITE_ID", "").strip()
    if not value:
        return ""
    if not _UUID.match(value):
        raise BuildError("ANALYTICS_WEBSITE_ID: use o Website ID do Umami (formato 00000000-0000-0000-0000-000000000000)")
    settings = cfg.get("analytics") or {}
    if not settings.get("script") or not settings.get("domains"):
        raise BuildError("content/site.yml: 'analytics' precisa das chaves 'script' e 'domains'")
    return value


def load_docs(folder: Path, project: str, section: str) -> list[DocPage]:
    docs: list[DocPage] = []
    for path in sorted(folder.glob("*.md")):
        if path.name.startswith("_") or path.name == "index.md":
            continue
        source = f"content/{section}/{project}/{path.name}"
        meta, body = split_front_matter(path.read_text(encoding="utf-8"), source)
        if meta.pop("draft", False):
            continue
        if not meta.get("title"):
            raise BuildError(f"{source}: falta o campo title")
        if not _SLUG.match(path.stem):
            raise BuildError(f"{source}: o nome do arquivo deve usar só letras minúsculas, números e hífens")
        try:
            order = int(meta.get("order", 100))
        except (TypeError, ValueError):
            raise BuildError(f"{source}: 'order' deve ser um número inteiro") from None
        docs.append(DocPage(project, path.stem, str(meta["title"]), order, str(meta.get("summary", "")).strip(), body))
    return sorted(docs, key=lambda d: (d.order, d.slug))


def load_entries(content: Path, section: str, categories: list[dict], docs: bool = False, lang: str = DEFAULT_LANG) -> list[Entry]:
    valid = {c["slug"] for c in categories}
    entries: list[Entry] = []
    seen: set[str] = set()
    base = content / section
    candidates = [p for p in sorted(base.glob("*.md"))] + [p for p in sorted(base.iterdir()) if p.is_dir()]
    for path in candidates:
        if path.name.startswith("_"):
            continue
        folder = path.is_dir()
        if folder and section != "portfolio":
            raise BuildError(f"content/{section}/{path.name}: pastas com várias páginas só existem no portfólio")
        slug = path.name if folder else path.stem
        index = path / "index.md" if folder else path
        source = f"content/{section}/{path.name}" + ("/index.md" if folder else "")
        if not index.is_file():
            raise BuildError(f"{source}: a pasta de um projeto precisa de um index.md (a visão geral)")
        meta, body = split_front_matter(index.read_text(encoding="utf-8"), source)
        if meta.pop("draft", False):
            continue
        missing = [k for k in REQUIRED if not meta.get(k)]
        if missing:
            raise BuildError(f"{source}: faltam os campos {', '.join(missing)}")
        if not _SLUG.match(slug):
            raise BuildError(f"{source}: o nome do arquivo deve usar só letras minúsculas, números e hífens")
        if slug in seen:
            raise BuildError(f"{source}: nome repetido na seção {section} (arquivo e pasta com o mesmo nome?)")
        seen.add(slug)
        if meta["category"] not in valid:
            raise BuildError(f"{source}: categoria '{meta['category']}' não existe (use uma de: {', '.join(sorted(valid))})")
        d = meta["date"]
        if not isinstance(d, date):
            raise BuildError(f"{source}: 'date' deve ser AAAA-MM-DD")
        if lang != DEFAULT_LANG:
            # tradução: só os textos; imagem, repositório, status, datas etc. vêm do original em português
            t_source = f"content/{lang}/{section}/{slug}/index.md"
            t_path = content / lang / section / slug / "index.md"
            if not t_path.is_file():
                raise BuildError(f"{t_source}: falta a tradução deste projeto")
            t_meta, body = split_front_matter(t_path.read_text(encoding="utf-8"), t_source)
            meta = deep_merge(meta, t_meta)
        entries.append(Entry(
            section=section, slug=slug, title=str(meta["title"]), date=d, seq=int(meta.get("seq", 0)),
            category=meta["category"], summary=str(meta["summary"]).strip(), tags=list(meta.get("tags") or []), body=body,
            meta={k: v for k, v in meta.items() if k not in {"title", "date", "seq", "category", "summary", "tags"}},
            docs=load_docs(path, slug, section) if folder and docs else [], folder=folder,
        ))
    return sort_newest_first(entries)


def sort_newest_first(entries: list[Entry]) -> list[Entry]:
    """Do mais recente ao mais antigo; no mesmo dia, o de maior ``seq`` vem primeiro."""
    return sorted(entries, key=lambda e: (e.date, e.seq, e.title), reverse=True)


# ---------- paginação e endereços ----------

def paginate(items: list, size: int) -> list[list]:
    return [items[i:i + size] for i in range(0, len(items), size)] or [[]]


def list_path(section: str, number: int, category: str | None = None) -> str:
    """Caminho relativo da página ``number`` (1 = primeira) da listagem da seção, ou de uma categoria dela."""
    if category is None:
        return f"{section}/index.html" if number == 1 else f"{section}/pagina-{number}.html"
    return f"{section}/categoria/{category}.html" if number == 1 else f"{section}/categoria/{category}-pagina-{number}.html"


def fmt_date(d: date) -> str:
    return f"{d.day:02d} {MESES[d.month - 1]} {d.year}"


# ---------- geração ----------

class Builder:
    def __init__(self, content: Path, templates: Path, assets: Path, out: Path, lang: str = DEFAULT_LANG):
        self.content, self.assets, self.out, self.lang = content, assets, out, lang
        self.prefix = LANG_META[lang]["prefix"]            # "" (padrão) ou "en/": onde as páginas do idioma ficam
        self.src = lang_dir(content, lang)                  # textos do idioma (home.md, curriculo.yml, roadmap.md)
        self.cfg = load_site(content, lang)
        self.cats = {s: self.cfg["categories"][s] for s in SECTIONS}
        self.docs_enabled = bool(self.cfg.get("technical_docs", False))
        self.show_roadmap = bool(self.cfg.get("show_roadmap", False)) and (content / "roadmap.md").exists()
        self.entries = {s: load_entries(content, s, self.cats[s], self.docs_enabled, lang) for s in SECTIONS}
        self.ui: dict[str, str] = {}
        if lang != DEFAULT_LANG:
            self.ui = {str(k): str(v) for k, v in read_yaml(content / lang / "ui.yml", f"content/{lang}/ui.yml").items()}
        self.missing: set[str] = set()
        self.env = Environment(loader=FileSystemLoader(str(templates)), autoescape=select_autoescape(["html"]),
                               trim_blocks=True, lstrip_blocks=True)
        self.env.filters["date_pt"] = fmt_date
        self.env.globals.update(cat_name=self.cat_name, list_path=list_path, analytics_id=analytics_id(self.cfg),
                                page_url=self.page_url, _=self.t, lang=lang, lang_meta=LANG_META[lang],
                                show_roadmap=self.show_roadmap, asset_version=self.asset_version)
        self.written: list[str] = []

    def asset_version(self, name: str) -> str:
        """Versão de um arquivo de assets (CSS, JS) para o endereço: ``style.css?v=<hash do conteúdo>``. Muda sozinha quando
        o arquivo muda, então o navegador não usa a cópia velha guardada em cache depois de uma publicação."""
        return hashlib.sha256((self.assets / name).read_bytes()).hexdigest()[:10]

    def t(self, text: str, **values: Any) -> str:
        """Texto da interface no idioma da página. O original é o português; no inglês vem de content/en/ui.yml
        (se faltar, o build acusa no fim em vez de mostrar português no meio do inglês)."""
        if self.lang != DEFAULT_LANG:
            if text in self.ui:
                text = self.ui[text]
            else:
                self.missing.add(text)
        return text.format(**values) if values else text

    # -- utilidades --
    def md(self, text: str, root: str) -> str:
        return self.md_toc(text, root)[0]

    def md_toc(self, text: str, root: str) -> tuple[str, list[dict]]:
        """HTML da página e o sumário ("nesta página": os títulos ``##`` com os ``###`` dentro de cada um)."""
        converter = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists"],
                                      extension_configs={"toc": {"toc_depth": "2-3"}}, output_format="html")
        html = converter.convert(text)
        toc = [{"id": t["id"], "name": t["name"], "children": [{"id": c["id"], "name": c["name"]} for c in t["children"]]}
               for t in converter.toc_tokens]
        # links internos no Markdown: [texto](@root/portfolio/chat/index.html)
        return html.replace("@root/", root), toc

    def render(self, template: str, path: str, **ctx: Any) -> None:
        """``path`` é relativo ao idioma. ``root`` leva às páginas do mesmo idioma; ``aroot``, aos arquivos
        compartilhados (assets/, imagens), que ficam na raiz do site."""
        full = self.prefix + path
        root = "../" * path.count("/")
        aroot = "../" * full.count("/")
        other = next(code for code in LANGS if code != self.lang)
        alt_target = LANG_META[other]["prefix"] + path
        html = self.env.get_template(template).render(
            site=self.cfg, root=root, aroot=aroot, path=path, fmt_date=fmt_date,
            alt_lang=other, alt_meta=LANG_META[other], alt_url=aroot + alt_target, **ctx)
        target = self.out / full
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8", newline="\n")
        self.written.append(path)

    def page_url(self, path: str, lang: str | None = None) -> str:
        """Endereço oficial da página no idioma (o da página, se não informado): sem ``index.html`` no fim."""
        prefix = LANG_META[lang or self.lang]["prefix"]
        base = self.cfg["url"]
        if path == "index.html":
            return f"{base}/{prefix}"
        return f"{base}/{prefix}{path[:-len('index.html')] if path.endswith('/index.html') else path}"

    def cat_name(self, section: str, slug: str) -> str:
        return next(c["name"] for c in self.cats[section] if c["slug"] == slug)

    def sidebar(self, section: str, *, entry: Entry | None = None, category: str | None = None, roadmap: bool = False) -> dict:
        """Barra lateral fixa do portfólio: só o nome dos projetos (a mesma em todas as páginas da seção, inclusive nas
        de cada projeto, para o visitante ir de um a outro sem voltar à lista)."""
        projects = [{"title": e.title, "url": e.path, "current": entry is not None and e.slug == entry.slug}
                    for e in self.entries[section]]
        return {"section": section, "title": self.cfg["section_titles"][section], "home_url": list_path(section, 1),
                "projects": projects, "extra": self.sidebar_extra(section, roadmap),
                "current_home": entry is None and category is None and not roadmap}

    # -- páginas --
    def build(self) -> list[str]:
        if self.lang == DEFAULT_LANG:
            if self.out.exists():
                shutil.rmtree(self.out)
            self.out.mkdir(parents=True)
            shutil.copytree(self.assets, self.out / "assets")
        self.home()
        for section in SECTIONS:
            self.listings(section)
            for e in self.entries[section]:
                self.project_pages(e) if e.folder else self.entry_page(e)
        if self.show_roadmap:
            self.roadmap()
        if self.missing:
            lista = "\n".join(f"  - {t}" for t in sorted(self.missing))
            raise BuildError(f"content/{self.lang}/ui.yml: faltam traduções da interface:\n{lista}")
        return self.written

    def home(self) -> None:
        home_file = self.src / "home.md"
        if not home_file.is_file():
            raise BuildError(f"{home_file.relative_to(self.content.parent)}: arquivo não encontrado")
        about_text = home_file.read_text(encoding="utf-8")
        cv = read_yaml(self.src / "curriculo.yml", f"content/{'' if self.lang == DEFAULT_LANG else self.lang + '/'}curriculo.yml")
        repo_count = sum(1 for e in self.entries["portfolio"] if e.meta.get("repo"))
        self.render("home.html", "index.html", section="home", title=self.cfg["name"],
                    description=self.cfg.get("description", ""), about=self.md(about_text, ""), cv=cv,
                    counts={s: len(self.entries[s]) for s in SECTIONS},
                    repo_count=repo_count)

    def listings(self, section: str) -> None:
        size = int(self.cfg.get("page_size", {}).get(section, 6))
        scopes: list[tuple[str | None, list[Entry]]] = [(None, self.entries[section])]
        scopes += [(c["slug"], [e for e in self.entries[section] if e.category == c["slug"]]) for c in self.cats[section]]
        active_categories = [
            {
                "slug": c["slug"],
                "name": c["name"],
                "url": list_path(section, 1, c["slug"]),
                "count": sum(1 for e in self.entries[section] if e.category == c["slug"]),
            }
            for c in self.cats[section]
            if any(e.category == c["slug"] for e in self.entries[section])
        ]
        for category, items in scopes:
            if category is not None and not items:
                continue
            pages = paginate(items, size)
            for n, chunk in enumerate(pages, 1):
                title = self.cfg["section_titles"][section] if category is None else self.cat_name(section, category)
                product_groups = None
                if section == "portfolio" and category is None and len(pages) == 1:
                    prods = [e for e in chunk if e.tier == "produto"]
                    infra = [e for e in chunk if e.tier == "plataforma"]
                    if prods and infra:
                        t = self.t
                        product_groups = [
                            {
                                "key": "produto",
                                "eyebrow": t("Produtos & Soluções de IA"),
                                "title": t("Produtos & Aplicações de IA"),
                                "desc": t("Soluções prontas para resolver dores reais de negócio e de usuário, apresentadas pela proposta de valor e pelos resultados medidos."),
                                "entries": prods,
                            },
                            {
                                "key": "plataforma",
                                "eyebrow": t("Engenharia & Infraestrutura"),
                                "title": t("Plataforma & Observabilidade"),
                                "desc": t("A base compartilhada que sustenta os produtos em produção: monitoramento contínuo de LLMs, segurança, containers endurecidos e entrega automatizada."),
                                "entries": infra,
                            },
                        ]
                self.render(
                    "listing.html", list_path(section, n, category), section=section,
                    title=title if n == 1 else f"{title}: página {n}", heading=title,
                    intro=self.cfg["section_intro"][section] if category is None else None,
                    cards=chunk,
                    product_groups=product_groups,
                    sidebar=self.sidebar(section, category=category),
                    pagination=[{"n": i, "url": list_path(section, i, category), "current": i == n} for i in range(1, len(pages) + 1)],
                    prev_url=list_path(section, n - 1, category) if n > 1 else None,
                    next_url=list_path(section, n + 1, category) if n < len(pages) else None,
                    total=len(items), category=category,
                    active_categories=active_categories,
                    has_roadmap=(section == "portfolio" and self.show_roadmap),
                    skills=self.skills(chunk_all=items) if section == "portfolio" and category is None and n == 1 else None,
                )

    @staticmethod
    def skills(chunk_all: list[Entry]) -> list[dict]:
        """Tecnologias usadas nos projetos (campo ``stack`` de cada um) e em quantos aparecem; as mais comuns primeiro."""
        count: dict[str, int] = {}
        for e in chunk_all:
            for name in dict.fromkeys(e.meta.get("stack") or []):
                count[name] = count.get(name, 0) + 1
        return [{"name": n, "count": c} for n, c in sorted(count.items(), key=lambda kv: (-kv[1], kv[0].lower()))]

    def sidebar_extra(self, section: str, current: bool = False) -> list[dict]:
        if section == "portfolio" and self.show_roadmap:
            return [{"title": self.t("Roadmap (planejados)"), "url": "portfolio/roadmap.html", "current": current}]
        return []

    def entry_page(self, e: Entry) -> None:
        ordered = self.entries[e.section]
        i = ordered.index(e)
        html, toc = self.md_toc(e.body, "../")
        self.render(
            "entry.html", e.path, section=e.section, title=e.title, description=e.summary, entry=e,
            body=html, toc=toc if len(toc) >= 3 else [],
            category_name=self.cat_name(e.section, e.category),
            category_url=list_path(e.section, 1, e.category),
            newer=ordered[i - 1] if i > 0 else None, older=ordered[i + 1] if i + 1 < len(ordered) else None,
            sidebar=self.sidebar(e.section, entry=e), section_title=self.cfg["section_titles"][e.section],
        )

    def project_sidebar(self, e: Entry, current: DocPage) -> dict:
        """Barra lateral da documentação técnica de um projeto em pasta."""
        first = e.docs[0]
        rest = [{"title": d.title, "url": d.path, "current": current is d} for d in e.docs[1:]]
        return {
            "section": "portfolio",
            "title": f"Documentação · {e.title}",
            "home_url": first.path,
            "home_label": first.title,
            "groups": [],
            "extra": rest,
            "current_home": current is first,
            "back": {"title": "Voltar à apresentação do produto", "url": e.path},
            "all_url": list_path("portfolio", 1),
        }

    def project_pages(self, e: Entry) -> None:
        """Página de pitch do produto (index.md) e cada página da documentação técnica separada."""
        ordered = self.entries[e.section]
        i = ordered.index(e)

        # 1. Página principal do projeto: Pitch de Produto (sem sidebar de documentação)
        pitch_root = "../" * e.path.count("/")
        pitch_html, pitch_toc = self.md_toc(e.body, pitch_root)
        related = [p for p in ordered if p.slug != e.slug and p.tier == e.tier][:3]
        if len(related) < 2:
            related = [p for p in ordered if p.slug != e.slug][:3]
        self.render(
            "product.html", e.path, section="portfolio", title=e.title,
            description=e.summary, entry=e, doc=None, page_title=e.title,
            body=pitch_html, toc=pitch_toc if len(pitch_toc) >= 3 else [],
            category_name=self.cat_name(e.section, e.category),
            category_url=list_path(e.section, 1, e.category),
            section_title=self.cfg["section_titles"][e.section],
            all_url=list_path("portfolio", 1),
            docs_url=e.docs_url,
            reading_minutes=max(1, math.ceil(len(e.body.split()) / 200)),
            newer=ordered[i - 1] if i > 0 else None,
            older=ordered[i + 1] if i + 1 < len(ordered) else None,
            related_projects=related,
            sidebar=self.sidebar("portfolio", entry=e),
        )

        # 2. Documentação técnica do projeto (área dedicada com sidebar)
        sequence = [(d.title, d.path, d) for d in e.docs]
        for n, (title, path, doc) in enumerate(sequence):
            depth_root = "../" * path.count("/")
            html, toc = self.md_toc(doc.body, depth_root)
            is_docs_home = (n == 0)
            self.render(
                "project.html", path, section="portfolio",
                title=f"{title} · {e.title}",
                description=doc.summary or e.summary,
                entry=e, doc=doc, page_title=title, is_docs_home=is_docs_home,
                body=html, toc=toc if len(toc) >= 3 else [],
                category_name=self.cat_name(e.section, e.category),
                category_url=list_path(e.section, 1, e.category),
                section_title=self.cfg["section_titles"][e.section],
                prev_page=({"title": sequence[n - 1][0], "url": sequence[n - 1][1]} if n > 0 else {"title": "Apresentação do produto", "url": e.path}),
                next_page=({"title": sequence[n + 1][0], "url": sequence[n + 1][1]} if n + 1 < len(sequence) else None),
                sidebar=self.project_sidebar(e, doc),
                reading_minutes=doc.minutes,
                newer=None, older=None,
            )

    def roadmap(self) -> None:
        path = self.src / "roadmap.md"
        if not (self.content / "roadmap.md").exists():
            return
        if not path.is_file():
            raise BuildError(f"content/{self.lang}/roadmap.md: falta a tradução do roadmap")
        meta, body = split_front_matter(path.read_text(encoding="utf-8"), f"content/{self.lang}/roadmap.md")
        self.render("roadmap.html", "portfolio/roadmap.html", section="portfolio", title=meta.get("title", "Roadmap"),
                    description=meta.get("summary", ""), body=self.md(body, "../"),
                    sidebar=self.sidebar("portfolio", roadmap=True))


def seo_files(out: Path, builders: list[Builder]) -> None:
    """robots.txt e sitemap.xml (com as versões de cada página em cada idioma); não são HTML, então ficam fora da lista de páginas."""
    base = builders[0].cfg["url"]
    itens = []
    for b in builders:
        for page in sorted(p for p in b.written if p.endswith(".html")):
            alternates = "".join(
                f'<xhtml:link rel="alternate" hreflang="{LANG_META[o.lang]["hreflang"]}" href="{escape(o.page_url(page))}"/>' for o in builders)
            itens.append(f"  <url><loc>{escape(b.page_url(page))}</loc>{alternates}</url>\n")
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "".join(itens) + "</urlset>\n", encoding="utf-8", newline="\n")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {base}/sitemap.xml\n", encoding="utf-8", newline="\n")


def build_site(root: Path = ROOT, out: Path | None = None, langs: tuple[str, ...] = LANGS) -> list[str]:
    """Gera o site nos idiomas pedidos (por padrão os dois): o padrão na raiz e o inglês em ``en/``. Devolve os
    caminhos das páginas HTML (as do inglês com o prefixo ``en/``). O português tem de vir primeiro: é ele que
    limpa a saída e copia os assets."""
    out = out or root / "dist"
    builders = [Builder(root / "content", root / "templates", root / "assets", out, lang) for lang in langs]
    pages: list[str] = []
    for b in builders:
        pages += [b.prefix + p for p in b.build()]
    seo_files(out, builders)
    return pages


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", default=str(ROOT / "dist"), help="pasta de saída (padrão: dist/)")
    args = p.parse_args(argv)
    try:
        pages = build_site(ROOT, Path(args.out))
    except BuildError as exc:
        print(f"Erro no conteúdo: {exc}", file=sys.stderr)
        return 1
    print(f"{len(pages)} páginas geradas em {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
