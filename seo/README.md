# Agente de SEO

Primeira camada do agente: `audit.py`, uma auditoria técnica do site que vai para a Netlify.
Cada problema vem com severidade e um "por quê" em linguagem simples.

```
python build_netlify.py
python seo/audit.py                 # relatório em Markdown
python seo/audit.py --json a.json   # o mesmo em JSON, para a camada do Claude
```

Sai com código 1 quando há problema de severidade alta, para poder travar um build no futuro.

`weekly.py` é a rodada semanal: build, auditoria, Lighthouse e uma linha nova em
`history.json` (mais `findings.json` com os problemas da rodada). São os dados do painel.

```
python seo/weekly.py --label "2026-12-21"
```

Próximas camadas: uma página por case e uma versão por idioma (`/pt/`), o Claude lendo o
conteúdo e abrindo um PR explicado toda semana, e os dados do Google Search Console.
