"""Testes da Fase 5: workflow GitHub Pages, README final e fluxo E2E completo em Node VM."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PAGES_YML = ROOT / ".github" / "workflows" / "pages.yml"
README = ROOT / "README.md"


def test_workflow_github_pages_valido() -> None:
    assert PAGES_YML.exists()
    conteudo = PAGES_YML.read_text(encoding="utf-8")
    assert "pages: write" in conteudo
    assert "id-token: write" in conteudo
    assert "actions/upload-pages-artifact@v3" in conteudo
    assert "path: site" in conteudo
    assert "actions/deploy-pages@v4" in conteudo


def test_readme_final_documenta_fases_kpis_e_pages() -> None:
    texto = README.read_text(encoding="utf-8")
    for marcador in (
        "F1:",
        "F2:",
        "F3:",
        "F4:",
        "F5:",
        "1.300",
        "410",
        "85",
        "6,5%",
        "828.000",
        "R$ 828 mil",
        "0",
        "https://wendellbarbosacosta-cmyk.github.io/pulso-dados-bi-ops/",
        "painel_conversao.html",
        "canva.link/4c0ircit6fdmlpt",
        "integrations/README_INTEGRACOES.md",
    ):
        assert marcador in texto, f"Marcador ausente no README.md: {marcador}"


def test_e2e_fluxo_completo_maturidade_lead_form_e_dashboard() -> None:
    if shutil.which("node") is None:
        pytest.skip("Node.js não disponível no ambiente")

    script_node = r"""
const fs = require("fs");
const vm = require("vm");
const assert = require("assert");

function makeStorage() {
  const data = new Map();
  return {
    getItem: (k) => (data.has(k) ? data.get(k) : null),
    setItem: (k, v) => data.set(k, String(v)),
    removeItem: (k) => data.delete(k),
    clear: () => data.clear()
  };
}

function makeElement(tag = "div") {
  const listeners = {};
  const attrs = {};
  return {
    tagName: tag.toUpperCase(),
    id: "",
    className: "",
    textContent: "",
    value: "",
    checked: false,
    disabled: false,
    colSpan: 1,
    max: 1,
    children: [],
    get options() { return this.children; },
    get firstChild() { return this.children[0] || null; },
    appendChild(child) { this.children.push(child); return child; },
    removeChild(child) {
      const idx = this.children.indexOf(child);
      if (idx >= 0) this.children.splice(idx, 1);
      return child;
    },
    addEventListener(ev, fn) { listeners[ev] = listeners[ev] || []; listeners[ev].push(fn); },
    async dispatch(ev, evtObj) {
      for (const fn of (listeners[ev] || [])) {
        await fn(evtObj || { preventDefault() {} });
      }
    },
    setAttribute(k, v) { attrs[k] = String(v); },
    getAttribute(k) { return attrs[k] || null; },
    querySelector(sel) {
      if (sel === 'button[type="submit"]') return submitBtn;
      return null;
    },
    querySelectorAll() { return []; },
    closest() { return { id: "hero" }; },
    focus() {},
    reset() {
      this.nome.value = "";
      this.cargo.value = "";
      this.empresa.value = "";
      this.whatsapp.value = "";
      this.trilha.value = "";
      this.stack_atual.value = "";
      this.mensagem.value = "";
      this.consentimento_lgpd.checked = false;
    }
  };
}

const submitBtn = makeElement("button");
const form = makeElement("form");
form.nome = makeElement("input");
form.cargo = makeElement("input");
form.empresa = makeElement("input");
form.whatsapp = makeElement("input");
form.trilha = makeElement("select");
form.stack_atual = makeElement("select");
form.mensagem = makeElement("textarea");
form.consentimento_lgpd = makeElement("input");
const feedback = makeElement("div");

const matFontes = Object.assign(makeElement("input"), { value: "5" });
const matHoras = Object.assign(makeElement("input"), { value: "14" });
const matCusto = Object.assign(makeElement("input"), { value: "70" });
const matAuto = Object.assign(makeElement("input"), { value: "4" });
const matQual = Object.assign(makeElement("input"), { value: "4" });
const matDec = Object.assign(makeElement("input"), { value: "5" });
const btnAvaliar = makeElement("button");
const btnLevar = makeElement("button");

const elementsById = {
  "lead-form": form,
  "form-feedback": feedback,
  "lead-trilha": form.trilha,
  "lead-mensagem": form.mensagem,
  "mat-fontes": matFontes,
  "mat-horas": matHoras,
  "mat-custo": matCusto,
  "mat-automacao": matAuto,
  "mat-qualidade": matQual,
  "mat-decisao": matDec,
  "mat-feedback": makeElement("p"),
  "btn-avaliar-maturidade": btnAvaliar,
  "btn-levar-diagnostico": btnLevar,
  "res-score": makeElement("strong"),
  "res-estagio-label": makeElement("span"),
  "res-trilha": makeElement("dd"),
  "res-reducao": makeElement("dd"),
  "res-horas": makeElement("dd"),
  "res-economia-mensal": makeElement("dd"),
  "res-economia-anual": makeElement("dd"),
  "res-payback": makeElement("dd"),
  "filter-canal": Object.assign(makeElement("select"), { value: "todos" }),
  "btn-clear-demo": makeElement("button"),
  "kpi-visitas": makeElement("strong"),
  "kpi-diagnosticos": makeElement("strong"),
  "kpi-leads": makeElement("strong"),
  "kpi-conversao": makeElement("span"),
  "kpi-pipeline": makeElement("strong"),
  "demo-counter": makeElement("span"),
  "table-count": makeElement("span"),
  "chart-canais": makeElement("div"),
  "chart-trilhas": makeElement("div"),
  "leads-tbody": makeElement("tbody")
};

const domListeners = [];
const localStorage = makeStorage();
const sessionStorage = makeStorage();

const sandbox = {
  window: {
    location: {
      search: "?utm_source=linkedin_ads&utm_medium=cpc&utm_campaign=e2e_pulso",
      pathname: "/index.html"
    },
    localStorage,
    sessionStorage,
    dataLayer: [],
    setTimeout,
    clearTimeout
  },
  document: {
    addEventListener(ev, fn) { if (ev === "DOMContentLoaded") domListeners.push(fn); },
    getElementById(id) { return elementsById[id] || null; },
    querySelectorAll() { return []; },
    createElement(tag) { return makeElement(tag); }
  },
  URLSearchParams,
  TextEncoder,
  Uint8Array, Uint32Array, DataView, Math, Date, Object, Array, Set, JSON, String, Boolean,
  Error, Number, parseInt, parseFloat, unescape, encodeURIComponent, console
};
sandbox.window.window = sandbox.window;
sandbox.window.document = sandbox.document;

for (const file of [
  "site/assets/js/config.js",
  "site/assets/js/tracker.js",
  "site/assets/js/maturity_calculator.js",
  "site/assets/js/lead_form.js",
  "site/assets/js/synthetic_data.js",
  "site/assets/js/dashboard.js"
]) {
  vm.runInNewContext(fs.readFileSync(file, "utf8"), sandbox);
}

(async () => {
  for (const fn of domListeners) fn();

  const utm = sandbox.window.PulsoTracker.getUtm();
  assert.strictEqual(utm.utm_source, "linkedin_ads");
  assert.strictEqual(utm.utm_medium, "cpc");
  assert.strictEqual(utm.utm_campaign, "e2e_pulso");

  // 1. Executa diagnóstico 4/4/5 (dispara maturity_assessment_run)
  await btnAvaliar.dispatch("click");
  const aval = sandbox.window.PulsoMaturity.getUltimaAvaliacao();
  assert.strictEqual(aval.score_maturidade, 85.0);
  assert.strictEqual(aval.estagio_maturidade, "Orientado a Dados (IA & Alertas)");
  assert.strictEqual(aval.trilha_recomendada, "Central de Dados, Alertas & IA Operacional");
  assert.strictEqual(elementsById["res-estagio-label"].className, "result-badge is-high");

  // 2. Submissão sem LGPD deve ser rejeitada
  form.nome.value = "Teste Sem LGPD";
  form.cargo.value = "Head de Dados";
  form.empresa.value = "Vetor BI";
  form.whatsapp.value = "(61) 90000-1111";
  form.trilha.value = "Central de Dados, Alertas & IA Operacional";
  form.stack_atual.value = "Banco SQL + Power BI / Looker";
  form.consentimento_lgpd.checked = false;
  await form.dispatch("submit");
  assert.ok(feedback.className.includes("is-error"));
  assert.strictEqual(sandbox.window.PulsoLeadForm.getLeadsDemo().length, 0);

  // 3. Submissão válida com payload XSS deve sanitizar, mascarar e somar pipeline
  form.nome.value = "<script>alert(1)</script>Renata Demo";
  form.cargo.value = "Head de Dados";
  form.empresa.value = "Vetor BI";
  form.whatsapp.value = "(61) 90000-6677";
  form.trilha.value = "Central de Dados, Alertas & IA Operacional";
  form.stack_atual.value = "Banco SQL + Power BI / Looker";
  form.mensagem.value = "Foco em <b>ETL</b> e alertas";
  form.consentimento_lgpd.checked = true;
  await form.dispatch("submit");

  await new Promise((r) => setTimeout(r, 30));

  const leads = sandbox.window.PulsoLeadForm.getLeadsDemo();
  assert.strictEqual(leads.length, 1);
  assert.strictEqual(leads[0].nome, "Renata Demo");
  assert.strictEqual(leads[0].whatsapp_mascarado, "(61) *****-6677");
  assert.strictEqual(leads[0].contato_hash_sha256.length, 64);
  assert.strictEqual(leads[0].pipeline_potencial_brl, 18000);
  assert.strictEqual(leads[0].utm_source, "linkedin_ads");
  assert.strictEqual(leads[0].modo_envio, "demo_local");
  assert.ok(!JSON.stringify(leads[0]).includes("90000-6677"));

  const eventos = sandbox.window.PulsoTracker.getEvents().map((e) => e.event_name);
  assert.ok(eventos.includes("page_view"));
  assert.ok(eventos.includes("maturity_assessment_run"));
  assert.ok(eventos.includes("lead_submit_error"));
  assert.ok(eventos.includes("lead_submit_success"));

  // 4. Atualiza dashboard e valida KPIs consolidados, filtro e canal dinâmico
  await elementsById["filter-canal"].dispatch("change");
  const preVisitas = elementsById["kpi-visitas"].textContent;
  const preDiagnosticos = elementsById["kpi-diagnosticos"].textContent;
  const preLeads = elementsById["kpi-leads"].textContent;
  const prePipeline = elementsById["kpi-pipeline"].textContent;
  const firstRow = elementsById["leads-tbody"].children[0];
  const firstRowText = firstRow.children.map((td) => td.textContent);

  elementsById["filter-canal"].value = "linkedin_ads";
  await elementsById["filter-canal"].dispatch("change");
  const liLeads = elementsById["kpi-leads"].textContent;

  const demoArr = JSON.parse(localStorage.getItem("pulso_demo_leads_v1"));
  demoArr.push({
    lead_id: "PUL-META-01",
    timestamp_iso: new Date().toISOString(),
    nome: "Carlos Canal Novo",
    empresa: "Zeta BI",
    whatsapp_mascarado: "(61) *****-8899",
    trilha: "Diagnóstico & Saneamento de Planilhas/SQL",
    pipeline_potencial_brl: 4800,
    utm_source: "meta_ads",
    modo_envio: "webhook_ok"
  });
  localStorage.setItem("pulso_demo_leads_v1", JSON.stringify(demoArr));
  elementsById["filter-canal"].value = "todos";
  await elementsById["filter-canal"].dispatch("change");
  const hasMetaOpt = elementsById["filter-canal"].options.some(
    (o) => o.value === "meta_ads"
  );
  const badgeWebhook = elementsById["leads-tbody"].children[0].children[7].children[0].textContent;

  await elementsById["btn-clear-demo"].dispatch("click");
  console.log(JSON.stringify({
    preVisitas,
    preDiagnosticos,
    preLeads,
    prePipeline,
    liLeads,
    hasMetaOpt,
    badgeWebhook,
    visitas: elementsById["kpi-visitas"].textContent,
    diagnosticos: elementsById["kpi-diagnosticos"].textContent,
    leads: elementsById["kpi-leads"].textContent,
    pipeline: elementsById["kpi-pipeline"].textContent,
    firstRowNomeEmp: firstRowText[2],
    firstRowMask: firstRowText[3],
    firstRowBadge: firstRow.children[7].children[0].textContent
  }));
})().catch((err) => {
  console.error(err);
  process.exit(1);
});
"""
    res = subprocess.run(
        ["node", "-e", script_node],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    )
    out = json.loads(res.stdout.strip())
    assert out["preVisitas"] in ("1.301", "1,301")
    assert out["preDiagnosticos"] == "411"
    assert out["preLeads"] == "86"
    assert out["prePipeline"] == "R$ 846 mil"
    assert out["liLeads"] == "35"
    assert out["hasMetaOpt"] is True
    assert out["badgeWebhook"] == "Webhook OK"
    assert out["visitas"] in ("1.300", "1,300")
    assert out["diagnosticos"] == "410"
    assert out["leads"] == "85"
    assert out["pipeline"] == "R$ 828 mil"
    assert out["firstRowNomeEmp"] == "Renata Demo · Vetor BI"
    assert out["firstRowMask"] == "(61) *****-6677"
    assert out["firstRowBadge"] == "Demo ao vivo"
