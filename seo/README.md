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

`pages.py` gera, a partir do `index.html`, uma página por idioma e por case (`/`, `/pt/`,
`/cases/<case>/`, `/pt/cases/<case>/`), cada uma com título, descrição, canonical e hreflang.
`changelog.json` registra cada correção de SEO com o porquê; o painel mostra esse histórico.

A rodada semanal é uma tarefa agendada no projeto do Claude (sem API paga): roda `weekly.py`,
abre um PR com as correções explicadas e atualiza o painel. Próximo passo: dados do Google
Search Console (variável `GSC_SERVICE_ACCOUNT_JSON`).
