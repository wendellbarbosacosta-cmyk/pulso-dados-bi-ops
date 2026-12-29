# Guia de Integrações — Pulso Dados & BI (F3)

Estes templates operam **sem credenciais fixas no código** e sem dependência da conta do autor.

## 1. Google Sheets via Apps Script

1. Crie uma planilha no Google Sheets e copie o `SPREADSHEET_ID`.
2. Em **Extensões → Apps Script**, cole `integrations/google_sheets_apps_script.gs`.
3. Em **Configurações do Projeto → Propriedades do Script**, defina:
   - `SPREADSHEET_ID` (obrigatório)
   - `SHEET_NAME` (opcional, padrão `Leads_Pulso`)
   - `PRIVACY_SALT` (recomendado — ativa rehash SHA-256 server-side sobre `contato_hash_sha256`)
4. Implante como **App da Web** e configure a URL HTTPS em `GOOGLE_SHEETS_WEBHOOK_URL` (`site/assets/js/config.js`, com `SITE_ENV: "production"`).

## 2. Automação via n8n

1. Importe `integrations/n8n_lead_capture_workflow.json`.
2. Configure `PRIVACY_SALT`, `GOOGLE_SHEETS_SPREADSHEET_ID` e `CRM_WEBHOOK_URL`.
3. O nó `Notificar CRM / Analista` envia apenas metadados operacionais sem PII (`lead_id`, `trilha`, `pipeline_potencial_brl`, `stack_atual`, `utm_source`).

## Controles de Segurança

- Consentimento LGPD booleano estrito (`=== true`).
- Formato obrigatório de máscara `/^\(\d{2}\) \*{4,5}-\d{4}$/` no servidor.
- Remoção de caracteres de controle, anti-XSS e bloqueio de Formula Injection.
- Derivação server-side de `pipeline_potencial_brl` e `modo_envio: "webhook_ok"`.
