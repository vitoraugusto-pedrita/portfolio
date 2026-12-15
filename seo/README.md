# Agente de SEO

Primeira camada do agente: `audit.py`, uma auditoria técnica do site que vai para a Netlify.
Cada problema vem com severidade e um "por quê" em linguagem simples.

```
python build_netlify.py
python seo/audit.py                 # relatório em Markdown
python seo/audit.py --json a.json   # o mesmo em JSON, para a camada do Claude
```

Sai com código 1 quando há problema de severidade alta, para poder travar um build no futuro.

Próximas camadas: uma página por case e uma versão por idioma (`/pt/`), o Claude lendo o
conteúdo e abrindo um PR explicado toda semana, e os dados do Google Search Console.
