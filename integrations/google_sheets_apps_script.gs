/**
 * Template Google Apps Script — Diagnóstico Pulso Dados & BI (F3)
 *
 * Configure nas Propriedades do Script:
 *   - SPREADSHEET_ID: ID da planilha do cliente (nunca hardcode no código).
 *   - SHEET_NAME (opcional): padrão "Leads_Pulso".
 *   - PRIVACY_SALT (recomendado): salt secreto para rehash SHA-256 server-side
 *     sobre o hash do cliente (telefone bruto nunca é aceito nem persistido).
 */

var TRILHAS_DADOS = {
  "Diagnóstico & Saneamento de Planilhas/SQL": 4800,
  "Dashboard Executivo (Power BI / Looker + ETL)": 9500,
  "Central de Dados, Alertas & IA Operacional": 18000
};

var STACKS_VALIDAS = [
  "Excel / Google Sheets",
  "ERP + Planilhas",
  "Banco SQL + Power BI / Looker",
  "Múltiplas APIs / Data Warehouse"
];

var CABECALHO_PADRAO = [
  "lead_id",
  "timestamp_iso",
  "nome",
  "cargo",
  "empresa",
  "whatsapp_mascarado",
  "contato_hash_sha256",
  "trilha",
  "pipeline_potencial_brl",
  "stack_atual",
  "mensagem",
  "consentimento_lgpd",
  "utm_source",
  "utm_medium",
  "utm_campaign",
  "modo_envio"
];

function sanitizarCelula(valor, maxLen) {
  var limite = typeof maxLen === "number" ? maxLen : 500;
  var texto = String(valor || "")
    .replace(/<(script|style)\b[^>]*>[\s\S]*?<\/\1>/gi, " ")
    .replace(/<[^>]+>/g, " ")
    .replace(/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/g, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, limite);

  if (/^[=+\-@\t\r]/.test(texto)) {
    return "'" + texto;
  }
  return texto;
}

function normalizarUtm(valor, padrao) {
  var limpo = String(valor || "")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9_-]+/g, "_")
    .replace(/^_+|_+$/g, "");
  return (limpo || padrao).slice(0, 64);
}

function sha256Hex(texto) {
  var bytes = Utilities.computeDigest(
    Utilities.DigestAlgorithm.SHA_256,
    texto,
    Utilities.Charset.UTF_8
  );
  return bytes
    .map(function (b) {
      var v = (b < 0 ? b + 256 : b).toString(16);
      return v.length === 1 ? "0" + v : v;
    })
    .join("");
}

function responderJson(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj))
    .setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) {
    return responderJson({ ok: false, error: "Servidor ocupado. Tente novamente." });
  }

  try {
    if (!e || !e.postData || !e.postData.contents) {
      return responderJson({ ok: false, error: "Corpo JSON ausente." });
    }

    var payload = JSON.parse(e.postData.contents);
    if (payload.consentimento_lgpd !== true) {
      return responderJson({ ok: false, error: "Consentimento LGPD obrigatório." });
    }

    var nome = sanitizarCelula(payload.nome, 100);
    var cargo = sanitizarCelula(payload.cargo, 80);
    var empresa = sanitizarCelula(payload.empresa, 100);
    var mascara = sanitizarCelula(payload.whatsapp_mascarado, 30);
    var trilha = sanitizarCelula(payload.trilha, 80);
    var stack = sanitizarCelula(payload.stack_atual, 60);
    var clientHash = String(payload.contato_hash_sha256 || "").trim().toLowerCase();

    if (nome.length < 2 || cargo.length < 2 || empresa.length < 2) {
      return responderJson({ ok: false, error: "Nome, cargo e empresa são obrigatórios." });
    }
    if (!/^\(\d{2}\) \*{4,5}-\d{4}$/.test(mascara)) {
      return responderJson({ ok: false, error: "WhatsApp deve estar mascarado (LGPD)." });
    }
    if (!Object.prototype.hasOwnProperty.call(TRILHAS_DADOS, trilha)) {
      return responderJson({ ok: false, error: "Trilha inválida." });
    }
    if (STACKS_VALIDAS.indexOf(stack) === -1) {
      return responderJson({ ok: false, error: "Stack atual inválida." });
    }
    if (!/^[a-f0-9]{64}$/.test(clientHash)) {
      return responderJson({ ok: false, error: "Hash de contato inválido." });
    }

    var props = PropertiesService.getScriptProperties();
    var spreadsheetId = props.getProperty("SPREADSHEET_ID");
    var sheetName = props.getProperty("SHEET_NAME") || "Leads_Pulso";
    var serverSalt = props.getProperty("PRIVACY_SALT") || "";
    if (!spreadsheetId) {
      return responderJson({ ok: false, error: "SPREADSHEET_ID não configurado." });
    }

    var hashFinal = serverSalt ? sha256Hex(serverSalt + ":" + clientHash) : clientHash;

    var ss = SpreadsheetApp.openById(spreadsheetId);
    var sheet = ss.getSheetByName(sheetName) || ss.insertSheet(sheetName);
    if (sheet.getLastRow() === 0) {
      sheet.appendRow(CABECALHO_PADRAO);
    }

    var leadId = sanitizarCelula(payload.lead_id || "PUL-" + Date.now(), 40);
    sheet.appendRow([
      leadId,
      sanitizarCelula(payload.timestamp_iso || new Date().toISOString(), 40),
      nome,
      cargo,
      empresa,
      mascara,
      hashFinal,
      trilha,
      TRILHAS_DADOS[trilha],
      stack,
      sanitizarCelula(payload.mensagem, 500),
      true,
      normalizarUtm(payload.utm_source, "direto"),
      normalizarUtm(payload.utm_medium, "organico"),
      normalizarUtm(payload.utm_campaign, "diagnostico_dados"),
      "webhook_ok"
    ]);

    return responderJson({ ok: true, lead_id: leadId });
  } catch (err) {
    return responderJson({ ok: false, error: "Falha ao processar lead." });
  } finally {
    lock.releaseLock();
  }
}
