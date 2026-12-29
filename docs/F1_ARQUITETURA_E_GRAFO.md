# F1 — Arquitetura, Engenharia de Grafos & Design System

Projeto: **`pulso-dados-bi-ops`** (*Consultoria/Estúdio fictício **Pulso Dados & BI** — Projeto #4, 100% focado em Dados, BI, SQL, Python & IA, elegível para o portfólio principal do LinkedIn*)

A arquitetura foi estruturada em **grafos textuais (Mermaid)** e contratos determinísticos antes da implementação visual.

---

## 1. Grafo de Jornada Dados/BI, Maturidade, Captação & Pipeline

```mermaid
flowchart LR
    V["Líder de Dados/Gestor (LinkedIn / Google Ads / Organico / Direto)"] --> LP["Landing Page de Dados & BI (Mobile-First + SEO + LGPD)"]
    LP --> MAT["Diagnosticador de Maturidade em Dados (Score + Payback)"]
    LP --> UTM["Tracker de UTMs e Eventos (dataLayer / GA4 / Meta Pixel)"]
    LP --> CTA_W["Botao WhatsApp (Contato Demo)"]
    MAT --> FORM["Formulario de Diagnostico LGPD"]
    CTA_W --> DEMO["Fallback Modo Demo (localStorage)"]
    FORM --> HOOK["Webhook Desacoplado (Google Sheets / n8n)"]
    FORM --> DEMO
    UTM --> DASH["Painel de Pipeline & Maturidade de Leads"]
    DEMO --> DASH
```

---

## 2. Grafo de Módulos e Dependências de Arquivos (F1–F5)

```mermaid
flowchart TD
    INDEX["site/index.html"] --> CSS["site/assets/css/styles.css"]
    INDEX --> CFG["site/assets/js/config.js"]
    INDEX --> MATJS["site/assets/js/maturity_calculator.js"]
    INDEX --> TRK["site/assets/js/tracker.js"]
    INDEX --> LFRM["site/assets/js/lead_form.js"]
    INDEX --> UI["site/assets/js/ui.js"]
    INDEX --> HERO["site/assets/img/hero-pulso-dados.png"]
    PANEL["site/painel_conversao.html"] --> CSS
    PANEL --> CFG
    PANEL --> SYNDATA["site/assets/js/synthetic_data.js"]
    PANEL --> DASHJS["site/assets/js/dashboard.js"]
    MATJS --> LFRM
    LFRM --> TRK
    LFRM --> CFG
    LFRM --> INT_GS["integrations/google_sheets_apps_script.gs"]
    LFRM --> INT_N8N["integrations/n8n_lead_capture_workflow.json"]
    INT_DOC["integrations/README_INTEGRACOES.md"] --> INT_GS
    INT_DOC --> INT_N8N
    PY_MAT["src/maturity_engine.py"] --> T1["tests/test_f1_arquitetura_e_contratos.py"]
    PY_CON["src/contracts.py"] --> T1
    PY_SYN["src/synthetic_analytics.py"] --> RES["outputs/pulso_conversao_resumo.json"]
    PY_SYN --> SYNDATA
    PY_COV["src/generate_cover.py"] --> CAPA["outputs/capa_pulso_dados_1280x769.png"]
    ENV[".env.example"] --> T1
    INDEX --> T2["tests/test_f2_landing_page.py"]
    MATJS --> T3["tests/test_f3_diagnosticador_e_integracoes.py"]
    LFRM --> T3
    INT_GS --> T3
    INT_N8N --> T3
    DASHJS --> T4["tests/test_f4_painel_e_capa.py"]
    CAPA --> T4
    CI[".github/workflows/ci.yml"] --> T5["tests/test_f5_e2e_e_pages.py"]
    PAGES[".github/workflows/pages.yml"] --> T5
```

---

## 3. Wireframe das 9 Seções da Landing Page Analítica

| # | Seção | Objetivo | Elementos Principais |
|---|-------|----------|----------------------|
| 1 | **Header Sticky** | Navegação técnica clara | Marca `Pulso Dados & BI`, âncoras (`Pacotes`, `Diagnosticador`, `Arquitetura`, `FAQ`, `Contato`), botão WhatsApp |
| 2 | **Hero Analítico** | Proposta de valor em até 5 s | Selo `Estúdio fictício · Portfólio Dados & IA`, H1 focado em BI/SQL/Python/n8n, 2 CTAs (`Avaliar maturidade` + `Falar no WhatsApp`), imagem editorial analítica |
| 3 | **Faixa de Stack & Garantias** | Ancorar domínio técnico | `Python · SQL · Power BI · Looker · n8n`, `Payback auditável`, `Zero PII bruto` |
| 4 | **Pacotes de Dados & BI (`#pacotes`)** | Escopo modular | **Diagnóstico & Saneamento de Planilhas/SQL** (R$ 4.800), **Dashboard Executivo (Power BI / Looker + ETL)** (R$ 9.500), **Central de Dados, Alertas & IA Operacional** (R$ 18.000) |
| 5 | **Diagnosticador de Maturidade (`#diagnostico-maturidade`)** | Qualificar dor e maturidade | Fontes (`1–20`), horas/semana (`1–80`), custo/hora (`R$ 30–400`), automação/qualidade/decisão (`1–5`), score `0–100`, estágio, trilha recomendada, economia/mês e payback |
| 6 | **Arquitetura de Entregáveis (`#arquitetura`)** | Transparência técnica | Fluxo visual `Fontes → ETL Python/SQL → Modelagem BI → Alertas & IA (n8n)` |
| 7 | **FAQ Técnico & LGPD (`#faq`)** | Reduzir objeções | Propriedade do código/credenciais, segurança/LGPD, fontes suportadas e prazos |
| 8 | **Solicitação de Diagnóstico (`#contato`)** | Captura B2B qualificada | Nome, cargo, empresa, WhatsApp, trilha, stack atual, resumo automático do score, **checkbox LGPD obrigatório** |
| 9 | **Footer LGPD & Painel** | Conformidade e BI | Aviso de projeto fictício, link para `painel_conversao.html` e credencial do autor |

---

## 4. Design System Analítico (Azul Petróleo & Turquesa)

Pensado para se destacar com clareza tanto dos dashboards escuros quanto das 3 landing pages comerciais anteriores:

- **Azul Petróleo (`--color-primary`):** `#0B3B49`
- **Turquesa Analítico (`--color-accent`):** `#0E9AA7`
- **Gelo Mineral (`--color-bg`):** `#F2F7F8`
- **Branco (`--color-surface`):** `#FFFFFF`
- **Ardósia Escura (`--color-ink`):** `#0F1B24`
- **Verde SLA (`--color-success`):** `#15803D`
- **Âmbar Alerta (`--color-warn`):** `#B45309`
- **Tipografia:** sans geométrica/sistema para leitura técnica + `tabular-nums` em todos os indicadores.
- **Breakpoints:** `375px` (mobile), `768px` (tablet) e `1024px`/`1440px` (desktop).

---

## 5. Variáveis de Configuração (`.env.example`)

- `SITE_ENV`
- `BRAND_NAME`
- `WHATSAPP_DEMO_NUMBER`
- `GOOGLE_SHEETS_WEBHOOK_URL`
- `N8N_WEBHOOK_URL`
- `GA4_MEASUREMENT_ID`
- `META_PIXEL_ID`
- `PRIVACY_SALT`
