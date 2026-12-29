"""Gerador da capa de portfólio 1280x769 — Pulso Dados & BI."""

from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HERO_IMG = ROOT / "site" / "assets" / "img" / "hero-pulso-dados.png"
SUMMARY_JSON = ROOT / "outputs" / "pulso_conversao_resumo.json"
OUTPUT_COVER = ROOT / "outputs" / "capa_pulso_dados_1280x769.png"
DOWNLOADS_COPY = Path.home() / "Downloads" / "capa_pulso_dados_1280x769.png"

COVER_WIDTH = 1280
COVER_HEIGHT = 769


def _encontrar_chrome() -> str:
    candidatos = (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    )
    for caminho in candidatos:
        if Path(caminho).exists():
            return caminho
    raise FileNotFoundError("Chrome/Edge não encontrado para gerar a capa.")


def _fmt_int(valor: int) -> str:
    return f"{int(valor):,}".replace(",", ".")


def _fmt_pipeline_curto(valor: float) -> str:
    if valor >= 1_000_000:
        return f"R$ {valor / 1_000_000:.2f}M".replace(".", ",")
    return f"R$ {valor / 1_000:.0f} mil"


def _montar_html_capa(hero_uri: str, kpis: dict[str, float | int]) -> str:
    visitas = _fmt_int(int(kpis["visitas"]))
    diag = _fmt_int(int(kpis["diagnosticos"]))
    leads = _fmt_int(int(kpis["leads_lgpd"]))
    conv = f"{float(kpis['taxa_conversao_pct']):.1f}%".replace(".", ",")
    pipeline = _fmt_pipeline_curto(float(kpis["pipeline_potencial_brl"]))

    return f"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>Capa — Pulso Dados &amp; BI</title>
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      width: 1280px;
      height: 769px;
      overflow: hidden;
      font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
      background: #0B3B49;
      color: #F2F7F8;
    }}
    .canvas {{
      width: 1280px;
      height: 769px;
      padding: 46px 56px;
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 44px;
      align-items: center;
      background: linear-gradient(135deg, #072833 0%, #0B3B49 58%, #0F4F61 100%);
    }}
    .badge {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      padding: 6px 14px;
      border-radius: 999px;
      background: rgba(56, 211, 223, 0.14);
      border: 1px solid rgba(56, 211, 223, 0.42);
      color: #7CE2EA;
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 18px;
    }}
    .badge-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #38D3DF;
    }}
    h1 {{
      margin: 0 0 16px;
      font-size: 56px;
      font-weight: 800;
      line-height: 1.05;
      letter-spacing: -0.03em;
      color: #FFFFFF;
    }}
    h1 span {{
      color: #38D3DF;
    }}
    .subtitle {{
      margin: 0 0 26px;
      font-size: 19px;
      line-height: 1.48;
      color: #CDE0E6;
      max-width: 520px;
    }}
    .pills {{
      display: flex;
      flex-wrap: nowrap;
      gap: 10px;
      margin-bottom: 30px;
    }}
    .pill {{
      white-space: nowrap;
      padding: 9px 15px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.09);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: #F2F7F8;
      font-size: 14px;
      font-weight: 600;
    }}
    .kpi-strip {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      padding: 16px 18px;
      border-radius: 16px;
      background: rgba(242, 247, 248, 0.08);
      border: 1px solid rgba(56, 211, 223, 0.35);
      margin-bottom: 24px;
    }}
    .kpi strong {{
      display: block;
      font-size: 22px;
      font-weight: 800;
      color: #38D3DF;
      white-space: nowrap;
      font-variant-numeric: tabular-nums;
    }}
    .kpi span {{
      display: block;
      font-size: 12px;
      color: #CDE0E6;
      white-space: nowrap;
    }}
    .signature {{
      font-size: 14px;
      font-weight: 600;
      color: #E2EEF2;
    }}
    .signature span {{
      color: #38D3DF;
    }}
    .browser-mock {{
      width: 100%;
      border-radius: 20px;
      overflow: hidden;
      background: #F2F7F8;
      border: 1px solid rgba(56, 211, 223, 0.45);
      box-shadow: 0 28px 64px rgba(0, 0, 0, 0.42);
    }}
    .browser-bar {{
      height: 36px;
      padding: 0 16px;
      background: #061E26;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .dot {{
      width: 10px;
      height: 10px;
      border-radius: 50%;
    }}
    .dot-r {{ background: #F87171; }}
    .dot-y {{ background: #FBBF24; }}
    .dot-g {{ background: #34D399; }}
    .bar-title {{
      margin-left: 10px;
      font-size: 12px;
      color: #CDE0E6;
    }}
    .hero-photo {{
      width: 100%;
      height: 400px;
      object-fit: cover;
      display: block;
    }}
    .mock-footer {{
      padding: 18px 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: #FFFFFF;
      color: #0F1B24;
    }}
    .mock-footer strong {{
      display: block;
      font-size: 17px;
      font-weight: 800;
      color: #0B3B49;
    }}
    .mock-footer small {{
      display: block;
      font-size: 13px;
      color: #4C626E;
    }}
    .cta-chip {{
      white-space: nowrap;
      padding: 10px 16px;
      border-radius: 999px;
      background: #0E9AA7;
      color: #FFFFFF;
      font-size: 13px;
      font-weight: 700;
    }}
  </style>
</head>
<body>
  <div class="canvas">
    <div>
      <div class="badge"><span class="badge-dot"></span>Dados · BI · Automação com IA</div>
      <h1>Pulso<br><span>Dados &amp; BI</span></h1>
      <p class="subtitle">
        Landing Page analítica com Diagnosticador de Maturidade em Dados, captação LGPD
        (SHA-256) e painel executivo pronto para Google Sheets e n8n.
      </p>
      <div class="pills">
        <span class="pill">Python &amp; SQL</span>
        <span class="pill">Power BI</span>
        <span class="pill">Maturidade</span>
        <span class="pill">n8n &amp; IA</span>
      </div>
      <div class="kpi-strip">
        <div class="kpi"><strong>{visitas}</strong><span>Visitas (30d)</span></div>
        <div class="kpi"><strong>{diag}</strong><span>Diagnósticos</span></div>
        <div class="kpi"><strong>{leads}</strong><span>Leads LGPD</span></div>
        <div class="kpi"><strong>{pipeline}</strong><span>Pipeline</span></div>
      </div>
      <div class="signature">
        Wendell Barbosa Costa <span>·</span> Ciência de Dados, BI &amp; IA
      </div>
    </div>

    <div>
      <div class="browser-mock">
        <div class="browser-bar">
          <span class="dot dot-r"></span>
          <span class="dot dot-y"></span>
          <span class="dot dot-g"></span>
          <span class="bar-title">Pulso Dados &amp; BI · Demo Fictícia</span>
        </div>
        <img class="hero-photo" src="{hero_uri}" alt="Pulso Dados & BI">
        <div class="mock-footer">
          <div>
            <strong>ETL · Dashboards · Alertas &amp; IA</strong>
            <small>{conv} conversão · 0 telefones brutos</small>
          </div>
          <span class="cta-chip">Score 45</span>
        </div>
      </div>
    </div>
  </div>
</body>
</html>
"""


def gerar_capa() -> Path:
    """Renderiza a capa PNG RGB exata 1280x769 sincronizada com o JSON e copia para Downloads."""
    chrome = _encontrar_chrome()
    OUTPUT_COVER.parent.mkdir(parents=True, exist_ok=True)
    resumo = json.loads(SUMMARY_JSON.read_text(encoding="utf-8"))
    hero_uri = HERO_IMG.resolve().as_uri()

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        html_file = tmp_path / "cover.html"
        raw_png = tmp_path / "raw_cover.png"
        profile_dir = tmp_path / "chrome_profile"
        html_file.write_text(_montar_html_capa(hero_uri, resumo["kpis"]), encoding="utf-8")

        subprocess.run(
            [
                chrome,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                f"--user-data-dir={profile_dir}",
                "--hide-scrollbars",
                f"--window-size={COVER_WIDTH},{COVER_HEIGHT}",
                f"--screenshot={raw_png}",
                html_file.as_uri(),
            ],
            check=True,
        )

        with Image.open(raw_png) as img:
            rgb = img.convert("RGB")
            if rgb.size != (COVER_WIDTH, COVER_HEIGHT):
                rgb = rgb.resize((COVER_WIDTH, COVER_HEIGHT), Image.Resampling.LANCZOS)
            rgb.save(OUTPUT_COVER, "PNG", optimize=True)

    if DOWNLOADS_COPY.parent.exists():
        shutil.copy2(OUTPUT_COVER, DOWNLOADS_COPY)

    return OUTPUT_COVER


if __name__ == "__main__":
    destino = gerar_capa()
    with Image.open(destino) as img:
        print(f"COVER={destino} SIZE={img.size} MODE={img.mode} BYTES={destino.stat().st_size}")
