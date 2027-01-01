# SEO do portfólio

O agente de SEO mora no repositório [`seo-agent`](https://github.com/vitoraugusto-pedrita/seo-agent).
Aqui fica só o que é deste site:

| Arquivo | O que é |
|---|---|
| `site.json` | configuração do site para o agente: URL, build, o que ignorar, painel e notas |
| `pages.py` | gera, a partir do `index.html`, uma página por idioma e por case (`/`, `/pt/`, `/cases/<case>/`, `/pt/cases/<case>/`), com título, descrição, canonical e hreflang. O mesmo `META` monta o `llms.txt`. É parte do build (`build_netlify.py`) |
| `history.json` | uma linha por rodada semanal (os números do painel) |
| `findings.json` | os problemas da última rodada, com o "por quê" |
| `changelog.json` | cada correção de SEO, com o porquê (o painel mostra esse histórico) |
| `gsc.json` | páginas e termos do Search Console da última rodada |

Para rodar o agente à mão, com os dois repositórios lado a lado:

```
python ../seo-agent/agent.py audit  --site .
python ../seo-agent/agent.py weekly --site . --label 2026-12-21
```

A rodada semanal é uma tarefa agendada no projeto do Claude: clona os dois repositórios, segue o
`ROTINA.md` do `seo-agent` e abre um PR aqui com as correções explicadas.
A chave do Search Console fica só na variável de ambiente `GSC_SERVICE_ACCOUNT_JSON`.
