# Pulso Dados & BI — Landing Page Analítica, Diagnosticador de Maturidade & Pipeline

> Projeto autoral de portfólio **100% com dados sintéticos** para o estúdio fictício **Pulso Dados & BI** (**Projeto #4** — 100% focado em Dados, BI, SQL, Python, Automação e IA, elegível para o portfólio principal do **LinkedIn**).

## Links de Demonstração

- **Landing Page (GitHub Pages):** https://wendellbarbosacosta-cmyk.github.io/pulso-dados-bi-ops/
- **Painel de Pipeline & Maturidade:** https://wendellbarbosacosta-cmyk.github.io/pulso-dados-bi-ops/painel_conversao.html
- **Arte editável no Canva:** https://canva.link/4c0ircit6fdmlpt
- **Guia de Integrações (Google Sheets + n8n):** [integrations/README_INTEGRACOES.md](integrations/README_INTEGRACOES.md)

## Objetivo

Demonstrar uma **Landing Page analítica orientada a diagnóstico de maturidade em dados**, combinando engenharia de dados, visualização executiva e governança LGPD:

1. **Vitrine técnica de Dados & BI** (mobile-first, paleta azul petróleo `#0B3B49`, turquesa `#0E9AA7` e gelo mineral `#F2F7F8`) com 3 pacotes: *Diagnóstico & Saneamento de Planilhas/SQL*, *Dashboard Executivo (Power BI / Looker + ETL)* e *Central de Dados, Alertas & IA Operacional*.
2. **Diagnosticador de Maturidade em Dados:** calcula score `0–100`, estágio analítico, trilha recomendada, horas economizadas/mês, economia mensal/anual e payback estimado (com paridade determinística Python ↔ JavaScript via `roundHalfToEven`).
3. **Captação qualificada LGPD + Painel de Pipeline:** captura UTMs (`linkedin_ads`, `google_ads`, `organico`, `direto`), valida consentimento explícito LGPD, anonimiza contatos com máscara + SHA-256 (FIPS 180-4 + rehash server-side via `PRIVACY_SALT`), oferece templates exportáveis (**Google Sheets** e **n8n**) e consolida pipeline potencial.

## KPIs da Base Sintética (`seed=42`, últimos 30 dias)

| Indicador | Valor |
| --- | --- |
| Visitas totais | **1.300** (`linkedin_ads`: 490 · `google_ads`: 390 · `organico`: 280 · `direto`: 140) |
| Diagnósticos de maturidade | **410** |
| Leads LGPD qualificados | **85** (taxa de conversão **6,5%**) |
| Pipeline potencial consolidado | **R$ 828.000** (`R$ 828 mil`) |
| Telefones brutos expostos | **0** (100% mascarados + SHA-256) |

## Fases Entregues (F1–F5)

- **F1: (Concluída)** Arquitetura em grafos (Mermaid em texto), Design System analítico, contratos JSON/LGPD/segurança, motor de **Maturidade em Dados** (`src/maturity_engine.py`), validadores (`src/contracts.py`), testes e CI.
- **F2: (Concluída)** Landing Page completa (`375 px` / `1440 px`) + foto editorial analítica (`1152×864`) + arte editável no Canva + SEO/JSON-LD/CSP estrita.
- **F3: (Concluída)** Diagnosticador interativo (`maturity_calculator.js`), tracker UTM/GA4/Pixel (`tracker.js`), formulário LGPD (`lead_form.js`) e templates Sheets/n8n endurecidos (máscara estrita, anti-Formula Injection, `PRIVACY_SALT` rehash, `modo_envio: "webhook_ok"`).
- **F4: (Concluída)** Gerador sintético (`seed=42`), Painel de Pipeline & Maturidade (`painel_conversao.html` com `<progress>` nativo, zero `.style.`/`innerHTML`, filtro dinâmico `<option>`) e capa `1280×769`.
- **F5: (Concluída)** Testes E2E completos (Node VM + navegador real), auditoria independente de código e segurança, workflow GitHub Pages (`.github/workflows/pages.yml`) e publicação nos canais de portfólio.

## Documentação

- [Arquitetura e Engenharia de Grafos](docs/F1_ARQUITETURA_E_GRAFO.md)
- [Contratos de Dados, Maturidade Analítica, Segurança e LGPD](docs/F1_CONTRATOS_DADOS_E_SEGURANCA.md)
- [Templates e Guia de Integrações (Google Sheets & n8n)](integrations/README_INTEGRACOES.md)

## Como executar lint e testes

```bash
ruff check src tests
python -m pytest -v
```

## Privacidade & Uso de Dados

- Nenhum dado pessoal real ou empresa real é utilizado neste repositório.
- O número de WhatsApp padrão (`5561900000000`) é exclusivamente fictício.
- Segredos e webhooks reais ficam fora do Git via `.env` (consulte `.env.example`).

---

**Autor:** Wendell Barbosa Costa · Tecnólogo em Ciência de Dados e Inteligência Artificial (Instituto Infnet)
