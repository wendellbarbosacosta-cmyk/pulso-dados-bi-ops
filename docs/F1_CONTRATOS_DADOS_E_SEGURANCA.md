# F1 — Contratos de Dados, Maturidade Analítica, Segurança e LGPD

Projeto: **`pulso-dados-bi-ops`** (*Pulso Dados & BI — Dados 100% Sintéticos*)

---

## 1. Contrato `AvaliacaoMaturidadeDados`

Saída determinística produzida por `src/maturity_engine.py` (`avaliar_maturidade_dados`) e espelhada na F3 em `site/assets/js/maturity_calculator.js`.

```json
{
  "fontes_dados": 5,
  "horas_relatorios_semana": 14.0,
  "custo_hora_analista_brl": 70.0,
  "nivel_automacao": 2,
  "nivel_qualidade": 2,
  "nivel_decisao": 3,
  "score_maturidade": 45.0,
  "estagio_maturidade": "Em Estruturação (BI & ETL)",
  "trilha_recomendada": "Dashboard Executivo (Power BI / Looker + ETL)",
  "reducao_retrabalho_pct": 62.0,
  "horas_economizadas_mes": 37.6,
  "economia_mensal_brl": 2630.91,
  "economia_anual_brl": 31570.9,
  "investimento_referencia_brl": 9500.0,
  "payback_meses": 3.6
}
```

### Regras de validação
- Nenhum parâmetro aceita booleano (`True`/`False`).
- `fontes_dados`: inteiro `[1, 20]`.
- `horas_relatorios_semana`: `[1.0, 80.0]`.
- `custo_hora_analista_brl`: `[30.0, 400.0]`.
- `nivel_automacao`, `nivel_qualidade`, `nivel_decisao`: inteiros `[1, 5]`.
- Faixas de classificação do `score_maturidade`:
  - `< 40.0`: `Inicial (Planilhas Dispersas)` → `Diagnóstico & Saneamento de Planilhas/SQL` (`R$ 4.800`)
  - `< 70.0`: `Em Estruturação (BI & ETL)` → `Dashboard Executivo (Power BI / Looker + ETL)` (`R$ 9.500`)
  - `>= 70.0`: `Orientado a Dados (IA & Alertas)` → `Central de Dados, Alertas & IA Operacional` (`R$ 18.000`)

---

## 2. Contrato `LeadDadosPayload`

Validado por `src/contracts.py` (`validar_lead_dados`) e pelos templates server-side (Apps Script e n8n).

```json
{
  "nome": "Renata Camargo",
  "cargo": "Coordenadora de BI",
  "empresa": "Vetor Analytics Demo",
  "whatsapp_mascarado": "(61) *****-4321",
  "contato_hash_sha256": "<64-hex-sha256>",
  "trilha": "Dashboard Executivo (Power BI / Looker + ETL)",
  "pipeline_potencial_brl": 9500.0,
  "stack_atual": "ERP + Planilhas",
  "mensagem": "Queremos eliminar consolidação manual semanal em 5 planilhas.",
  "consentimento_lgpd": true,
  "utm_source": "linkedin_ads",
  "utm_medium": "cpc",
  "utm_campaign": "diagnostico_dados"
}
```

### Regras obrigatórias
- `nome`, `cargo` e `empresa` sanitizados (mínimo `2` caracteres cada).
- `trilha` em `TRILHAS_DADOS` (derivando `pipeline_potencial_brl` **sempre no servidor**, nunca confiando no valor enviado pelo cliente).
- `stack_atual` em `STACKS_ATUAIS`:
  - `Excel / Google Sheets`
  - `ERP + Planilhas`
  - `Banco SQL + Power BI / Looker`
  - `Múltiplas APIs / Data Warehouse`
- `consentimento_lgpd` estritamente booleano `true` (`=== true` / `is True`).
- `whatsapp_mascarado` validado nos webhooks com `/^\(\d{2}\) \*{4,5}-\d{4}$/` — **telefone bruto nunca é aceito nem persistido**.

---

## 3. Contrato `TrackingEvent`

Eventos válidos (`EVENTOS_VALIDOS`):

1. `page_view`
2. `section_view`
3. `maturity_assessment_run`
4. `cta_whatsapp_click`
5. `form_start`
6. `lead_submit_success`
7. `lead_submit_error`

---

## 4. Política de Segurança & LGPD

- **CSP estrita:** `default-src 'self'; img-src 'self' data: https:; style-src 'self'; script-src 'self'; connect-src 'self' https:; form-action 'self'; base-uri 'self'; object-src 'none'`.
- **Zero código inseguro:** proibido inline `<script>`/`<style>` (exceto `application/ld+json`), `on*=`, `.innerHTML`, `.outerHTML`, `eval`, `new Function`, `document.write`, `insertAdjacentHTML` e `.style.`.
- **Proteção contra Formula Injection e caracteres de controle:** remoção de `[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]` e prefixo `'` para células iniciadas por `=`, `+`, `-`, `@`, `\t` ou `\r`.
- **Rehash server-side com `PRIVACY_SALT`:** `SHA256(PRIVACY_SALT + ":" + client_hash)` nos templates Apps Script e n8n, derivando `pipeline_potencial_brl` no servidor e gravando `modo_envio: "webhook_ok"`.
