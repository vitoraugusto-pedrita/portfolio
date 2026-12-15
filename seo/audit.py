"""Auditoria técnica de SEO do site publicado (a pasta _netlify/ que o build_netlify.py gera).

É a primeira camada do agente de SEO: tudo aqui tem resposta certa ou errada, então é código,
não IA. A camada do Claude (leitura do conteúdo, PR explicado) entra por cima deste relatório.

Uso:  python build_netlify.py && python seo/audit.py [pasta] [--json saida.json]
Sai com código 1 se houver algum problema de severidade "alta".
"""
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://vitor-augusto.netlify.app"
SKIP = ("copiloto/", "na-pista-demo.html")  # demos embutidos, fora do índice (ver robots.txt)


class Page(HTMLParser):
    """Lê uma página e guarda só o que importa para SEO."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = ""
        self.meta = {}  # nome/propriedade -> lista de valores
        self.links = []  # (rel, href, hreflang)
        self.h1 = []  # (texto, lang do elemento)
        self.imgs = []  # atributos
        self.anchors = []  # (href, texto, aria-label, title)
        self.jsonld = []
        self.lang_blocks = {}  # lang -> quantos elementos marcados com aquele idioma
        self._stack = []
        self._open = []  # pilha de (tag, escondido?) para saber o que está visível
        self._in = None
        self._buf = []
        self._a = None

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def hidden(self):
        return any(h for _, h in self._open)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in self.VOID:
            self._open.append((tag, "hidden" in a))
        if a.get("lang") and tag != "html":
            self.lang_blocks[a["lang"]] = self.lang_blocks.get(a["lang"], 0) + 1
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta.setdefault(key.lower(), []).append(a.get("content", ""))
        elif tag == "link":
            self.links.append((a.get("rel", ""), a.get("href", ""), a.get("hreflang")))
        elif tag == "img":
            self.imgs.append(a)
        elif tag in ("title", "h1") or (tag == "script" and a.get("type") == "application/ld+json"):
            self._in, self._buf = (tag if tag != "script" else "jsonld"), []
            self._h1lang = a.get("lang")
            self._h1hidden = self.hidden()
        elif tag == "a":
            self._a = [a.get("href", ""), [], a.get("aria-label"), a.get("title")]
        if tag == "svg" and self._a is not None:
            self._stack.append("svg")

    def handle_endtag(self, tag):
        for i in range(len(self._open) - 1, -1, -1):
            if self._open[i][0] == tag:
                del self._open[i:]
                break
        if self._in and tag in ("title", "h1", "script"):
            text = " ".join("".join(self._buf).split())
            if self._in == "title":
                self.title = text
            elif self._in == "h1":
                self.h1.append((text, self._h1lang, self._h1hidden))
            elif self._in == "jsonld":
                self.jsonld.append("".join(self._buf))
            self._in = None
        if tag == "a" and self._a is not None:
            href, buf, aria, title = self._a
            self.anchors.append((href, " ".join("".join(buf).split()), aria, title))
            self._a = None

    def handle_data(self, data):
        if self._in:
            self._buf.append(data)
        if self._a is not None:
            self._a[1].append(data)


def audit_page(rel, html):
    p = Page()
    p.feed(html)
    out = []

    def add(sev, check, msg, why):
        out.append({"page": rel, "severity": sev, "check": check, "message": msg, "why": why})

    # título e descrição: o que aparece no resultado da busca
    if not p.title:
        add("alta", "title", "Página sem <title>.", "O título é a linha azul clicável no resultado do Google.")
    elif not 30 <= len(p.title) <= 60:
        add("baixa", "title", f"Título com {len(p.title)} caracteres (ideal 30 a 60).",
            "Curto demais desperdiça espaço para dizer do que se trata; acima de ~60 o Google corta.")
    desc = p.meta.get("description", [])
    if len(desc) != 1:
        add("alta", "description", f"{len(desc)} meta descriptions (deveria ser 1).",
            "Com zero, o Google inventa um resumo; com duas, escolhe uma sem avisar.")
    elif not 70 <= len(desc[0]) <= 160:
        add("baixa", "description", f"Descrição com {len(desc[0])} caracteres (ideal 70 a 160).",
            "É o texto cinza abaixo do título no resultado; longa demais é cortada.")
    for key in ("og:title", "og:description", "og:image"):
        if len(p.meta.get(key, [])) != 1:
            add("media", "open-graph", f"{key}: {len(p.meta.get(key, []))} ocorrências (deveria ser 1).",
                "As tags og: controlam a prévia do link no LinkedIn, WhatsApp e Slack.")

    # endereço oficial e idiomas
    canon = [h for r, h, _ in p.links if r == "canonical"]
    if len(canon) != 1:
        add("media", "canonical", f"{len(canon)} links canonical (deveria ser 1).",
            "O canonical diz ao Google qual é o endereço oficial da página e evita duplicatas.")
    elif rel and SITE + "/" + rel.removesuffix("index.html") != canon[0]:
        add("media", "canonical", f"canonical aponta para {canon[0]}, não para a própria página.",
            "Se o canonical aponta para outra página, o Google entende que esta é uma cópia e não a mostra.")
    if not p.lang:
        add("media", "lang", "<html> sem atributo lang.", "Ajuda o Google a saber para quem mostrar a página.")
    hreflang = [h for _, _, h in p.links if h]
    langs = {k for k, v in p.lang_blocks.items() if v >= 5}
    if len(langs) > 1 and not hreflang:
        add("alta", "idiomas", f"Conteúdo em {sorted(langs)} na mesma URL, trocado por CSS, sem hreflang.",
            "O Google lê a página num idioma só e tende a ignorar o texto escondido. "
            "Uma URL por idioma, ligadas por hreflang, deixa cada versão aparecer para o seu público.")

    # estrutura do conteúdo
    h1_visible = [t for t, lang, hid in p.h1 if not hid and (lang is None or (p.lang or "").startswith(lang))]
    if len(h1_visible) != 1:
        add("media", "h1", f"{len(h1_visible)} títulos h1 visíveis na página (ideal 1).",
            "O h1 é o principal sinal de \"do que esta página trata\". Vários diluem o sinal.")
    hash_pages = sorted({h for h, *_ in p.anchors if re.fullmatch(r"#[a-z][\w-]+", h or "")})
    sections = set(re.findall(r'id="([\w-]+)"', html))
    routes = [h for h in hash_pages if h[1:] not in sections]
    if routes:
        add("alta", "rotas-hash", f"{len(routes)} páginas abertas por # sem URL própria: {', '.join(routes)}.",
            "O Google ignora tudo depois do #. Para ele essas páginas não existem: "
            "nenhuma delas pode aparecer sozinha numa busca.")

    # imagens e links
    no_alt = [i.get("src", "")[:60] for i in p.imgs if "alt" not in i]
    if no_alt:
        add("media", "alt", f"{len(no_alt)} imagens sem alt: {no_alt[:3]}",
            "O alt descreve a imagem para o Google Imagens e para leitores de tela.")
    empty = [h for h, text, aria, title in p.anchors if not (text or aria or title)]
    if empty:
        add("baixa", "link-sem-texto", f"{len(empty)} links sem texto nem aria-label: {empty[:4]}",
            "O texto do link diz ao Google (e a quem usa leitor de tela) para onde ele leva.")

    # dados estruturados
    if not p.jsonld:
        add("media", "dados-estruturados", "Nenhum JSON-LD.",
            "Dados estruturados dizem explicitamente quem é a pessoa, o que faz e onde mais encontrá-la.")
    for block in p.jsonld:
        try:
            json.loads(block)
        except ValueError as e:
            add("alta", "dados-estruturados", f"JSON-LD inválido: {e}", "Um JSON quebrado é ignorado inteiro.")
    return out, p


def audit_site(folder):
    findings, pages = [], {}
    for f in sorted(folder.rglob("*.html")):
        rel = f.relative_to(folder).as_posix()
        if rel.startswith(SKIP):
            continue
        res, p = audit_page(rel, f.read_text(encoding="utf-8", errors="replace"))
        findings += res
        pages[rel] = {"title": p.title, "description": (p.meta.get("description") or [""])[0]}

    def site(sev, check, msg, why):
        findings.append({"page": "(site)", "severity": sev, "check": check, "message": msg, "why": why})

    robots = folder / "robots.txt"
    if not robots.exists():
        site("media", "robots", "Sem robots.txt na raiz.", "É o primeiro arquivo que o robô do Google procura.")
    elif "sitemap:" not in robots.read_text().lower():
        site("baixa", "robots", "robots.txt não aponta o sitemap.", "Facilita o Google achar a lista de páginas.")
    sm = folder / "sitemap.xml"
    if not sm.exists():
        site("media", "sitemap", "Sem sitemap.xml.", "O sitemap é a lista de páginas que você quer no Google.")
    else:
        locs = re.findall(r"<loc>(.*?)</loc>", sm.read_text())
        listed = {l.removeprefix(SITE).lstrip("/") for l in locs}
        listed = {l + "index.html" if (l.endswith("/") or not l) else l for l in listed}
        missing = [r for r in pages if r not in listed]
        if missing:
            site("baixa", "sitemap", f"Páginas fora do sitemap: {missing}", "Página fora do sitemap demora mais a ser achada.")
    return findings, pages


SEV = {"alta": 0, "media": 1, "baixa": 2}


def report(findings, pages):
    lines = ["# Auditoria de SEO", ""]
    counts = {s: sum(f["severity"] == s for f in findings) for s in SEV}
    lines.append(f"{len(pages)} páginas · {counts['alta']} alta · {counts['media']} média · {counts['baixa']} baixa")
    lines.append("")
    for f in sorted(findings, key=lambda f: (SEV[f["severity"]], f["page"])):
        lines.append(f"- **[{f['severity']}] {f['check']}** ({f['page']}): {f['message']}  \n  _Por quê:_ {f['why']}")
    return "\n".join(lines)


if __name__ == "__main__":
    args = sys.argv[1:]
    out_json = None
    if "--json" in args:
        i = args.index("--json")
        out_json = args[i + 1]
        del args[i:i + 2]
    folder = Path(args[0]) if args else ROOT / "_netlify"
    if not folder.exists():
        sys.exit(f"{folder} não existe. Rode antes: python build_netlify.py")
    findings, pages = audit_site(folder)
    print(report(findings, pages))
    if out_json:
        Path(out_json).write_text(json.dumps({"pages": pages, "findings": findings}, ensure_ascii=False, indent=2))
    sys.exit(1 if any(f["severity"] == "alta" for f in findings) else 0)
