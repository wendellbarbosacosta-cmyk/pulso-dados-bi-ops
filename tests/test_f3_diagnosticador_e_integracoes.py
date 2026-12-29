"""Testes da Fase 3: diagnosticador (paridade JS/Python), tracker, LGPD e webhooks."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from src.contracts import (
    EVENTOS_VALIDOS,
    STACKS_ATUAIS,
    anonimizar_contato_sha256,
    mascarar_whatsapp,
    sanitizar_texto,
)
from src.maturity_engine import TRILHAS_DADOS, avaliar_maturidade_dados

ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
INDEX_HTML = SITE_DIR / "index.html"
TRACKER_JS = SITE_DIR / "assets" / "js" / "tracker.js"
MAT_JS = SITE_DIR / "assets" / "js" / "maturity_calculator.js"
LEAD_FORM_JS = SITE_DIR / "assets" / "js" / "lead_form.js"
INT_DIR = ROOT / "integrations"
APPS_SCRIPT = INT_DIR / "google_sheets_apps_script.gs"
N8N_JSON = INT_DIR / "n8n_lead_capture_workflow.json"
INT_README = INT_DIR / "README_INTEGRACOES.md"


def test_arquivos_f3_e_ordem_scripts() -> None:
    for arq in (TRACKER_JS, MAT_JS, LEAD_FORM_JS, APPS_SCRIPT, N8N_JSON, INT_README):
        assert arq.exists(), f"Ausente: {arq.relative_to(ROOT)}"

    html = INDEX_HTML.read_text(encoding="utf-8")
    scripts = re.findall(r'<script\s+src="([^"]+)"\s*></script>', html)
    assert scripts == [
        "assets/js/config.js",
        "assets/js/tracker.js",
        "assets/js/maturity_calculator.js",
        "assets/js/lead_form.js",
        "assets/js/ui.js",
    ]


def test_contratos_tracker_e_lead_form() -> None:
    trk = TRACKER_JS.read_text(encoding="utf-8")
    for ev in EVENTOS_VALIDOS:
        assert f'"{ev}"' in trk
    assert "window.gtag" in trk
    assert "window.fbq" in trk

    lf = LEAD_FORM_JS.read_text(encoding="utf-8")
    for trilha in TRILHAS_DADOS:
        assert f'"{trilha}"' in lf
    for stack in STACKS_ATUAIS:
        assert f'"{stack}"' in lf
    assert "AbortController" in lf
    assert "pulso_demo_leads_v1" in lf


def test_n8n_e_apps_script_hardened_e_executaveis() -> None:
    raw_n8n = N8N_JSON.read_text(encoding="utf-8")
    wf = json.loads(raw_n8n)
    assert wf["meta"]["templateCredsSetupCompleted"] is False
    assert "$env.PRIVACY_SALT" in raw_n8n
    assert "$env.GOOGLE_SHEETS_SPREADSHEET_ID" in raw_n8n
    assert "$env.CRM_WEBHOOK_URL" in raw_n8n

    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    node_code = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");
const crypto = require("crypto");

const wf = JSON.parse(fs.readFileSync("integrations/n8n_lead_capture_workflow.json", "utf8"));
const jsCode = wf.nodes.find((n) => n.id === "node-validate-pulso").parameters.jsCode;
const clientHash = crypto.createHash("sha256").update("salt:61900001234").digest("hex");

function runN8n(body, salt = "server-secret") {
  const fn = new Function("require", "$json", "$env", jsCode);
  return fn(require, { body }, { PRIVACY_SALT: salt })[0].json;
}

const ok = runN8n({
  nome: "=CMD|' /C calc'!A0",
  cargo: "Coordenadora",
  empresa: "Vetor SA",
  whatsapp_mascarado: "(61) *****-1234",
  contato_hash_sha256: clientHash,
  trilha: "Dashboard Executivo (Power BI / Looker + ETL)",
  stack_atual: "ERP + Planilhas",
  mensagem: "+SUM(A1:A2)",
  consentimento_lgpd: true,
  utm_source: "LinkedIn Ads"
});
assert.strictEqual(ok.valido, true);
assert.ok(ok.nome.startsWith("'="));
assert.ok(ok.mensagem.startsWith("'+"));
assert.strictEqual(ok.utm_source, "linkedin_ads");
assert.strictEqual(ok.pipeline_potencial_brl, 9500);
assert.strictEqual(ok.modo_envio, "webhook_ok");
const sheetsNode = wf.nodes.find((n) => n.id === "node-sheets");
assert.strictEqual(sheetsNode.parameters.columns.mappingMode, "defineBelow");
assert.strictEqual(
  Object.prototype.hasOwnProperty.call(sheetsNode.parameters.columns.value, "valido"),
  false
);
assert.strictEqual(sheetsNode.parameters.columns.value.modo_envio, "={{ $json.modo_envio }}");
const expectedRehash = crypto
  .createHash("sha256")
  .update(`server-secret:${clientHash}`)
  .digest("hex");
assert.strictEqual(ok.contato_hash_sha256, expectedRehash);

const base = {
  nome: "Renata", cargo: "BI Lead", empresa: "Vetor SA",
  whatsapp_mascarado: "(61) *****-1234", contato_hash_sha256: clientHash,
  trilha: "Diagnóstico & Saneamento de Planilhas/SQL",
  stack_atual: "Excel / Google Sheets", consentimento_lgpd: true
};
assert.strictEqual(runN8n({ ...base, consentimento_lgpd: false }).valido, false);
assert.strictEqual(runN8n({ ...base, stack_atual: "Invalida" }).valido, false);
assert.strictEqual(runN8n({ ...base, whatsapp_mascarado: "(61) 98765-4321" }).valido, false);
assert.strictEqual(runN8n({ ...base, contato_hash_sha256: "invalido" }).valido, false);

// Executa sanitizarCelula e doPost real do Apps Script com mocks
const gs = fs.readFileSync("integrations/google_sheets_apps_script.gs", "utf8");
const appendedRows = [];
const gsCtx = {
  LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock: () => {} }) },
  PropertiesService: {
    getScriptProperties: () => ({
      getProperty: (k) => ({
        SPREADSHEET_ID: "sheet-demo",
        SHEET_NAME: "Leads_Pulso",
        PRIVACY_SALT: "server-secret"
      })[k] || ""
    })
  },
  Utilities: {
    DigestAlgorithm: { SHA_256: "SHA_256" },
    Charset: { UTF_8: "UTF_8" },
    computeDigest: (_alg, txt) => Array.from(crypto.createHash("sha256").update(txt).digest())
  },
  ContentService: {
    MimeType: { JSON: "JSON" },
    createTextOutput: (txt) => ({ setMimeType: () => JSON.parse(txt) })
  },
  SpreadsheetApp: {
    openById: () => ({
      getSheetByName: () => ({
        getLastRow: () => 1,
        appendRow: (row) => appendedRows.push(row)
      })
    })
  }
};
vm.runInNewContext(gs, gsCtx);
assert.strictEqual(gsCtx.sanitizarCelula("=1+1"), "'=1+1");
assert.strictEqual(gsCtx.sanitizarCelula("a\u0000b"), "ab");

const rejRaw = gsCtx.doPost({
  postData: { contents: JSON.stringify({ ...base, whatsapp_mascarado: "(61) 98765-4321" }) }
});
assert.strictEqual(rejRaw.ok, false);

const okGs = gsCtx.doPost({
  postData: {
    contents: JSON.stringify({
      ...base,
      pipeline_potencial_brl: 999999999,
      utm_source: "LinkedIn Ads",
      modo_envio: "demo_local"
    })
  }
});
assert.strictEqual(okGs.ok, true);
assert.strictEqual(appendedRows.length, 1);
assert.strictEqual(appendedRows[0][6], expectedRehash);
assert.strictEqual(appendedRows[0][8], 4800);
assert.strictEqual(appendedRows[0][12], "linkedin_ads");
assert.strictEqual(appendedRows[0][15], "webhook_ok");
console.log("OK");
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert res.stdout.strip() == "OK"


def test_paridade_exata_js_vs_python_maturidade_e_lgpd() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    py_inicial = avaliar_maturidade_dados(8, 20, 60, 1, 1, 2)
    py_medio = avaliar_maturidade_dados(5, 14, 70, 2, 2, 3)
    py_avancado = avaliar_maturidade_dados(10, 18, 90, 4, 4, 5)
    py_hash = anonimizar_contato_sha256("(61) 90000-2233", "pulso-demo-local-salt")
    py_mask = mascarar_whatsapp("(61) 90000-2233")
    py_clean = sanitizar_texto("<script>alert(1)</script><b>Renata</b>")

    node_code = r"""
const fs = require("fs");
const vm = require("vm");
const sandbox = {
  window: {},
  document: { addEventListener: () => {} },
  TextEncoder, Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON,
  String, Boolean, Error, Number, unescape, encodeURIComponent, console
};
vm.runInNewContext(fs.readFileSync("site/assets/js/maturity_calculator.js", "utf8"), sandbox);
vm.runInNewContext(fs.readFileSync("site/assets/js/lead_form.js", "utf8"), sandbox);
const mat = sandbox.window.PulsoMaturity;
const lf = sandbox.window.PulsoLeadForm;
Promise.resolve(lf.anonimizarContatoSha256("61900002233", "pulso-demo-local-salt")).then(h => {
  console.log(JSON.stringify({
    inicial: mat.avaliarMaturidadeDados(8, 20, 60, 1, 1, 2),
    medio: mat.avaliarMaturidadeDados(5, 14, 70, 2, 2, 3),
    avancado: mat.avaliarMaturidadeDados(10, 18, 90, 4, 4, 5),
    clean: lf.sanitizarTexto("<script>alert(1)</script><b>Renata</b>"),
    mask: lf.mascararWhatsapp("(61) 90000-2233"),
    hash: h
  }));
});
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(res.stdout.strip())

    assert out["inicial"] == py_inicial
    assert out["medio"] == py_medio
    assert out["avancado"] == py_avancado
    assert out["clean"] == py_clean
    assert out["mask"] == py_mask
    assert out["hash"] == py_hash


def test_lead_form_trata_http_200_ok_false_como_fallback() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível")

    node_code = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

async function runCase(jsonBody) {
  const listeners = {};
  const feedback = { className: "", textContent: "" };
  const storage = new Map();
  const form = {
    nome: { value: "Renata Teste", focus() {} },
    cargo: { value: "Head de Dados", focus() {} },
    empresa: { value: "Vetor BI", focus() {} },
    whatsapp: { value: "(61) 90000-6677", focus() {} },
    trilha: { value: "Dashboard Executivo (Power BI / Looker + ETL)", focus() {} },
    stack_atual: { value: "Banco SQL + Power BI / Looker", focus() {} },
    mensagem: { value: "Teste", focus() {} },
    consentimento_lgpd: { checked: true, focus() {} },
    querySelector: () => ({ disabled: false }),
    addEventListener(ev, fn) { listeners[ev] = fn; },
    reset() {}
  };
  let domReady = null;
  const win = {
    PULSO_CONFIG: {
      SITE_ENV: "production",
      N8N_WEBHOOK_URL: "https://example.invalid/webhook"
    },
    localStorage: {
      getItem: (k) => (storage.has(k) ? storage.get(k) : null),
      setItem: (k, v) => storage.set(k, String(v))
    },
    fetch: async () => ({
      ok: true,
      headers: { get: () => "application/json" },
      json: async () => jsonBody
    }),
    setTimeout,
    clearTimeout
  };
  win.window = win;
  const sandbox = {
    window: win,
    document: {
      addEventListener(ev, fn) { if (ev === "DOMContentLoaded") domReady = fn; },
      getElementById(id) {
        if (id === "lead-form") return form;
        if (id === "form-feedback") return feedback;
        return null;
      }
    },
    TextEncoder, Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON,
    String, Boolean, Error, Number, unescape, encodeURIComponent, console
  };
  vm.runInNewContext(fs.readFileSync("site/assets/js/lead_form.js", "utf8"), sandbox);
  domReady();
  await listeners.submit({ preventDefault() {} });
  await new Promise((r) => setTimeout(r, 30));
  return {
    lead: win.PulsoLeadForm.getLeadsDemo()[0],
    msg: feedback.textContent
  };
}

(async () => {
  const neg = await runCase({ ok: false, error: "SPREADSHEET_ID não configurado." });
  assert.strictEqual(neg.lead.modo_envio, "fallback_local");
  assert.ok(neg.msg.includes("modo demo"));

  const pos = await runCase({ ok: true, lead_id: "PUL-123" });
  assert.strictEqual(pos.lead.modo_envio, "webhook_ok");
  assert.ok(pos.msg.includes("enviada para a equipe"));
  console.log("OK");
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", node_code],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert res.stdout.strip() == "OK"
