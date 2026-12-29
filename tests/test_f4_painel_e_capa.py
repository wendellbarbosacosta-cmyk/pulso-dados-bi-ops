"""Testes da Fase 4: base sintética determinística, painel seguro e capa 1280x769 (stdlib)."""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path

from src.synthetic_analytics import gerar_leads_completos, gerar_resumo_sintetico

ROOT = Path(__file__).resolve().parent.parent
JSON_OUT = ROOT / "outputs" / "pulso_conversao_resumo.json"
JS_DATA = ROOT / "site" / "assets" / "js" / "synthetic_data.js"
PANEL_HTML = ROOT / "site" / "painel_conversao.html"
DASH_JS = ROOT / "site" / "assets" / "js" / "dashboard.js"
COVER_PNG = ROOT / "outputs" / "capa_pulso_dados_1280x769.png"


def test_gerador_sintetico_deterministico_e_somas_por_canal() -> None:
    r1 = gerar_resumo_sintetico(seed=42)
    r2 = gerar_resumo_sintetico(seed=42)
    assert r1 == r2

    kpis = r1["kpis"]
    assert kpis["visitas"] == 1300
    assert kpis["diagnosticos"] == 410
    assert kpis["leads_lgpd"] == 85
    assert kpis["taxa_conversao_pct"] == 6.5
    assert kpis["telefones_brutos_expostos"] == 0

    assert sum(c["visitas"] for c in r1["canais"]) == 1300
    assert sum(c["diagnosticos"] for c in r1["canais"]) == 410
    assert sum(c["leads"] for c in r1["canais"]) == 85
    assert sum(c["pipeline_potencial_brl"] for c in r1["canais"]) == kpis["pipeline_potencial_brl"]
    assert sum(v["pipeline"] for v in r1["por_trilha"].values()) == kpis["pipeline_potencial_brl"]

    for canal in r1["canais"]:
        assert sum(v["leads"] for v in canal["por_trilha"].values()) == canal["leads"]
        assert (
            sum(v["pipeline"] for v in canal["por_trilha"].values())
            == canal["pipeline_potencial_brl"]
        )

    todos = gerar_leads_completos(seed=42)
    assert len(todos) == 85
    for lead in todos:
        assert re.fullmatch(r"\(\d{2}\) \*{4,5}-\d{4}", lead["whatsapp_mascarado"])
        assert re.fullmatch(r"[a-f0-9]{64}", lead["contato_hash_sha256"])
        assert "90000-" not in json.dumps(lead)


def test_sincronia_json_e_synthetic_data_js() -> None:
    assert JSON_OUT.exists()
    assert JS_DATA.exists()
    raw_json = json.loads(JSON_OUT.read_text(encoding="utf-8"))
    raw_js = JS_DATA.read_text(encoding="utf-8")
    m = re.search(r"Object\.freeze\((\{.*\})\);", raw_js, flags=re.DOTALL)
    assert m is not None
    assert json.loads(m.group(1)) == raw_json
    assert raw_json == gerar_resumo_sintetico(seed=42)


def test_painel_html_csp_e_scripts() -> None:
    html = PANEL_HTML.read_text(encoding="utf-8")
    for diretiva in (
        "default-src 'self'",
        "style-src 'self'",
        "script-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
    ):
        assert diretiva in html
    assert "style=" not in html.lower()
    assert not re.search(r"\bon[a-z]+\s*=", html, flags=re.IGNORECASE)
    scripts = re.findall(r'<script\s+src="([^"]+)"\s*></script>', html)
    assert scripts == [
        "assets/js/config.js",
        "assets/js/synthetic_data.js",
        "assets/js/dashboard.js",
    ]


def test_dashboard_js_seguro_sem_style_inline() -> None:
    js = DASH_JS.read_text(encoding="utf-8")
    assert "progress" in js
    for proibido in (".innerHTML", ".outerHTML", ".style.", "eval(", "new Function"):
        assert proibido not in js
    assert "Webhook OK" in js
    assert "sincronizarOpcoesCanal" in js


def test_capa_png_exata_1280x769() -> None:
    assert COVER_PNG.exists()
    data = COVER_PNG.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    largura, altura, bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    assert (largura, altura) == (1280, 769)
    assert bit_depth == 8 and color_type == 2
