# Pulso Dados & BI — Landing Page Analítica, Diagnosticador de Maturidade & Pipeline

> Projeto autoral de portfólio **100% com dados sintéticos** para o estúdio fictício **Pulso Dados & BI** (**Projeto #4** — 100% focado em Dados, BI, SQL, Python, Automação e IA, elegível para o portfólio principal do **LinkedIn**).

## Objetivo

Demonstrar uma **Landing Page analítica orientada a diagnóstico de maturidade em dados**, combinando engenharia de dados, visualização executiva e governança LGPD:

1. **Vitrine técnica de Dados & BI** (mobile-first, paleta azul petróleo `#0B3B49`, turquesa `#0E9AA7` e gelo mineral `#F2F7F8`) com 3 pacotes: *Diagnóstico & Saneamento de Planilhas/SQL*, *Dashboard Executivo (Power BI / Looker + ETL)* e *Central de Dados, Alertas & IA Operacional*.
2. **Diagnosticador de Maturidade em Dados:** calcula score `0–100`, estágio analítico, trilha recomendada, horas economizadas/mês, economia mensal/anual e payback estimado.
3. **Captação qualificada LGPD + Painel de Pipeline:** captura UTMs (`LinkedIn Ads`, `Google Ads`, `Orgânico`, `Direto`), valida consentimento explícito LGPD, anonimiza contatos com máscara + SHA-256 (com rehash server-side), oferece templates exportáveis (**Google Sheets** e **n8n**) e consolida pipeline potencial.

## Roadmap em Fases (F1–F5)

- **F1: (Concluída)** Arquitetura em grafos (Mermaid em texto), Design System analítico, contratos JSON/LGPD/segurança, motor de **Maturidade em Dados** (`src/maturity_engine.py`), validadores (`src/contracts.py`), testes e CI.
- **F2: (Planejada)** Landing Page completa (`375 px` / `1440 px`) + foto editorial analítica + arte editável no Canva + SEO/JSON-LD/CSP.
- **F3: (Planejada)** Diagnosticador interativo (`maturity_calculator.js`), tracker UTM/eventos (`tracker.js`), formulário LGPD (`lead_form.js`) e templates Sheets/n8n endurecidos.
- **F4: (Planejada)** Gerador sintético (`seed=42`), Painel de Pipeline & Maturidade (`painel_conversao.html`) e capa `1280×769`.
- **F5: (Planejada)** Testes E2E (Node VM + navegador real), auditoria independente, deploy GitHub Pages e publicação nos canais de portfólio (incluindo LinkedIn).

## Documentação da F1

- [Arquitetura e Engenharia de Grafos](docs/F1_ARQUITETURA_E_GRAFO.md)
- [Contratos de Dados, Maturidade Analítica, Segurança e LGPD](docs/F1_CONTRATOS_DADOS_E_SEGURANCA.md)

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
