"""Gera uma página HTML por idioma e por case a partir do index.html (que continua sendo a fonte única).

Por que (SEO): o Google ignora tudo depois do #, então os cases em #copiloto, #motor... não existiam
para ele; e as duas línguas na mesma URL, trocadas por CSS, faziam o português ficar escondido.
Aqui cada combinação vira um endereço próprio, com o texto só no idioma da página:

    /                    /pt/                   home
    /cases/<case>/       /pt/cases/<case>/      página de cada case

Cada página tem título, descrição, canonical e hreflang próprios (hreflang avisa o Google que a
página em inglês e a em português são traduções uma da outra). O site continua uma página só para
quem navega: o JavaScript é o mesmo, só começa na view certa e troca de idioma mudando de endereço.
"""
import json
import re
from html import escape
from html.parser import HTMLParser

LANGS = {"en": {"html": "en", "prefix": ""}, "pt": {"html": "pt-BR", "prefix": "/pt"}}
CASES = ["medir", "motor", "copiloto", "webinars", "napista", "seo", "orcs"]

META = {
    "home": {
        "en": ("Vitor Augusto · AI Builder & Automation",
               "Internal tools, workflow automations and API integrations built with AI to solve real marketing and sales problems."),
        "pt": ("Vitor Augusto · AI Builder e automação",
               "Ferramentas internas, automações e integrações via API construídas com IA para resolver problemas reais de marketing e vendas."),
    },
    "medir": {
        "en": ("An AI agent writes the ads report · Vitor Augusto",
               "Every sprint an AI agent joins ad and CRM data, reads Slack, remembers past reports and brings insights and next steps."),
        "pt": ("Relatório de anúncios com agente de IA · Vitor Augusto",
               "A cada sprint um agente de IA cruza anúncios e CRM, lê o Slack, lembra o relatório anterior e traz insights e próximos passos."),
    },
    "motor": {
        "en": ("In-house AI video engine · Vitor Augusto",
               "I taught AI to edit the way I edited by hand, then dropped After Effects. Videos rendered in code for B2B marketing."),
        "pt": ("Motor de vídeo próprio com IA · Vitor Augusto",
               "Ensinei a IA a editar do jeito que eu editava à mão e larguei o After Effects. Vídeos renderizados em código para marketing B2B."),
    },
    "copiloto": {
        "en": ("AI demo copilot for sales · Vitor Augusto",
               "An internal React tool that guides live sales demos, integrated with the Notion API through Google Apps Script. 1,611 sessions."),
        "pt": ("Copiloto de demo para vendas · Vitor Augusto",
               "Ferramenta interna em React que guia a demo de vendas, integrada à API do Notion via Google Apps Script. 1.611 sessões."),
    },
    "webinars": {
        "en": ("Webinars run by an AI agent · Vitor Augusto",
               "I run our monthly B2B webinar and turned the process into a playbook that an AI agent executes."),
        "pt": ("Webinars com agente de IA · Vitor Augusto",
               "Coordeno o webinar mensal B2B e transformei o processo num playbook que um agente de IA executa."),
    },
    "seo": {
        "en": ("SEO agent: the site on Google, week by week · Vitor Augusto",
               "An AI agent audits this portfolio every week, fixes what it can and explains each change. First run: 1 to 12 indexable pages."),
        "pt": ("Agente de SEO: o site no Google · Vitor Augusto",
               "Um agente de IA audita este portfolio toda semana, corrige o que pode e explica cada mudança. Primeira rodada: 1 para 12 páginas indexáveis."),
    },
    "orcs": {
        "en": ("Eval agent for AI video: Two Clueless Orcs · Vitor Augusto",
               "AI agents make short Warcraft videos, a separate agent judges every scene, and I measure how reliable that judge is. A v0."),
        "pt": ("Agente de eval para vídeos de IA · Vitor Augusto",
               "Agentes de IA fazem vídeos curtos sobre Warcraft, outro julga cada cena e eu meço a confiabilidade desse juiz. Uma v0."),
    },
    "napista": {
        "en": ("Na Pista: driver training game · Vitor Augusto",
               "A training platform for customers' drivers, opened by link and configured by Customer Success. Training that plays like a game."),
        "pt": ("Na Pista: treino de motoristas em jogo · Vitor Augusto",
               "Plataforma de treino para os motoristas dos clientes, aberta por link e configurada pelo Customer Success. Treino que parece jogo."),
    },
}


def path(lang, view):
    """Endereço (sem o domínio) de uma view num idioma."""
    p = LANGS[lang]["prefix"]
    return f"{p}/" if view == "home" else f"{p}/cases/{view}/"


def out_file(lang, view):
    return path(lang, view).lstrip("/") + "index.html"


class _LangRanges(HTMLParser):
    """Acha, no texto original, os trechos de elementos marcados com lang=<outro idioma>.

    Corta direto no texto em vez de reescrever o HTML com um parser, que mudaria atributos do SVG
    (viewBox vira viewbox) e outras coisas que o navegador não perdoa."""

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self, src, drop):
        super().__init__(convert_charrefs=False)
        self.src, self.drop = src, drop
        self.lines = [0]
        for m in re.finditer("\n", src):
            self.lines.append(m.end())
        self.stack = []  # (tag, start offset or None)
        self.ranges = []

    def _off(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        if tag in self.VOID:
            return
        a = dict(attrs)
        start = self._off() if (tag != "html" and a.get("lang") == self.drop and not self._inside()) else None
        self.stack.append((tag, start))

    def _inside(self):
        return any(s is not None for _, s in self.stack)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                t, start = self.stack[i]
                del self.stack[i:]
                if start is not None:
                    end = self.src.index(">", self._off()) + 1
                    self.ranges.append((start, end))
                return


def drop_lang(src, drop):
    p = _LangRanges(src, drop)
    p.feed(src)
    p.close()
    out, last = [], 0
    for a, b in sorted(p.ranges):
        out.append(src[last:a])
        last = b
    out.append(src[last:])
    return "".join(out), len(p.ranges)


def sub1(s, old, new):
    assert s.count(old) == 1, f"esperava exatamente uma ocorrência de: {old[:70]}"
    return s.replace(old, new, 1)


def make(src, lang, view, site, person, verification):
    other = "en" if lang == "pt" else "pt"
    url = site + path(lang, view)
    alt = path(other, view)
    title, desc = META[view][lang]
    s, n = drop_lang(src, other)
    assert n > 50, "esperava achar os trechos do outro idioma"

    # cabeçalho: idioma, título, descrição, endereço oficial e as versões em outro idioma
    s = sub1(s, '<html lang="en" data-lang="en">', f'<html lang="{LANGS[lang]["html"]}" data-lang="{lang}">')
    s = re.sub(r"<title>.*?</title>", f"<title>{escape(title, quote=False)}</title>", s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{escape(desc)}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{escape(title)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{escape(desc)}">', s, count=1)
    if view == "home":
        ld = person
    else:
        ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": title.split(" · ")[0],
              "description": desc, "url": url, "inLanguage": LANGS[lang]["html"],
              "author": {"@type": "Person", "name": person["name"], "url": person["url"]}}
    head = (
        '<base href="/">\n'
        + "".join(f'<meta name="google-site-verification" content="{v}">\n' for v in verification) +
        f'<link rel="canonical" href="{url}">\n'
        f'<link rel="alternate" hreflang="en" href="{site}{path("en", view)}">\n'
        f'<link rel="alternate" hreflang="pt-BR" href="{site}{path("pt", view)}">\n'
        f'<link rel="alternate" hreflang="x-default" href="{site}{path("en", view)}">\n'
        f'<meta property="og:type" content="{"website" if view == "home" else "article"}">\n'
        f'<meta property="og:locale" content="{"pt_BR" if lang == "pt" else "en_US"}">\n'
        f'<meta property="og:image" content="{site}/thumb{"-pt" if lang == "pt" else ""}.jpg">\n'
        f'<meta property="og:url" content="{url}">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n'
        # quem já escolheu o outro idioma vai direto para a versão dele (o robô do Google não guarda escolha)
        f'<script>window.VA_LANG={json.dumps(lang)};window.VA_VIEW={json.dumps("" if view == "home" else view)};'
        f'window.VA_ALT={json.dumps(alt)};'
        'try{var c=localStorage.getItem("va-lang-choice");if(c&&c!==window.VA_LANG)location.replace(window.VA_ALT+location.search+location.hash)}catch(e){}</script>\n'
    )
    s = sub1(s, "</title>", "</title>\n" + head)

    # links: cases viram endereços de verdade; âncoras da home apontam para a home do mesmo idioma
    home = path(lang, "home")
    s = re.sub(r'href="#(%s)"' % "|".join(CASES), lambda m: f'href="{path(lang, m.group(1))}"', s)
    # "pular para o conteúdo" fica na própria página
    s = sub1(s, 'href="#conteudo"', f'href="{path(lang, view)}#conteudo"')
    s = re.sub(r'href="#([a-z][\w-]*)"', lambda m: f'href="{home}#{m.group(1)}"', s)

    # a view certa já vem visível no HTML (é o que o Google lê), as outras escondidas
    if view != "home":
        s = sub1(s, '<div id="view-home">', '<div id="view-home" hidden>')
        s = re.sub(r'(<article id="view-%s"[^>]*?) hidden>' % view, r"\1>", s, count=1)

    # JavaScript: começa na view da página, troca de idioma mudando de endereço
    s = sub1(s, 'var h = location.hash.slice(1), home', 'var h = location.hash.slice(1) || window.VA_VIEW, home')
    s = sub1(s, 'setLang(saved === "pt" ? "pt" : "en");', 'setLang(window.VA_LANG);')
    s = sub1(s, 'b.addEventListener("click", function () { setLang(b.getAttribute("data-set-lang"), true); });',
             'b.addEventListener("click", function () { var l = b.getAttribute("data-set-lang"); '
             'try { localStorage.setItem("va-lang-choice", l); } catch (e) {} '
             'if (l !== window.VA_LANG) location.href = window.VA_ALT + location.search + location.hash; });')
    s = sub1(s, 'href="#" data-home', f'href="{home}" data-home')
    # no celular o botão de contato mostra só o ícone: sem aria-label ele fica sem nome para leitor de tela
    contact = "Falar comigo" if lang == "pt" else "Get in touch"
    s = sub1(s, f'<a class="btn primary" href="{home}#contato">', f'<a class="btn primary" href="{home}#contato" aria-label="{contact}">')
    s = sub1(s, 'addEventListener("click", function (e) { e.preventDefault(); if (location.hash) location.hash = "";',
             'addEventListener("click", function (e) { if (window.VA_VIEW) return; e.preventDefault(); if (location.hash) location.hash = "";')
    return s


def llms(site):
    """llms.txt: o resumo do site em texto puro para assistentes de IA. Sai do META, então acompanha o site."""
    def link(lang, view):
        title, desc = META[view][lang]
        return f"- [{title.removesuffix(' · Vitor Augusto')}]({site}{path(lang, view)}): {desc}"
    return "\n".join([
        "# Vitor Augusto",
        "",
        f"> AI Builder and Senior Designer at Cobli, in Brazil (UTC-3), open to remote roles. {META['home']['en'][1]}",
        "",
        "## Home",
        "",
        link("en", "home"),
        "",
        "## Projects",
        "",
        *[link("en", v) for v in CASES],
        "",
        "## Português",
        "",
        *[link("pt", v) for v in ["home"] + CASES],
        "",
        "## Contact",
        "",
        "- [LinkedIn](https://www.linkedin.com/in/vitor-augusto-7a34b2143/)",
    ]) + "\n"


def sitemap(site, today):
    rows = []
    for view in ["home"] + CASES:
        for lang in LANGS:
            alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{LANGS[l]["html"]}" href="{site}{path(l, view)}"/>' for l in LANGS)
            rows.append(f"  <url>\n    <loc>{site}{path(lang, view)}</loc>\n    <lastmod>{today}</lastmod>{alts}\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")
