"""Testes da Fase 1: grafos, .env.example, maturidade em dados, contratos LGPD e higiene."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from src.contracts import (
    EVENTOS_VALIDOS,
    STACKS_ATUAIS,
    anonimizar_contato_sha256,
    validar_lead_dados,
    validar_tracking_event,
)
from src.maturity_engine import (
    TRILHAS_DADOS,
    avaliar_maturidade_dados,
    classificar_maturidade,
)

ROOT = Path(__file__).resolve().parent.parent
TEST_SALT = "salt-pulso-teste"


def test_documentacao_f1_grafos_e_contratos() -> None:
    arq_grafo = ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md"
    arq_contratos = ROOT / "docs" / "F1_CONTRATOS_DADOS_E_SEGURANCA.md"

    txt_grafo = arq_grafo.read_text(encoding="utf-8")
    assert txt_grafo.count("```mermaid") >= 2
    assert "Pulso Dados & BI" in txt_grafo
    for trilha in TRILHAS_DADOS:
        assert trilha in txt_grafo

    txt_con = arq_contratos.read_text(encoding="utf-8")
    assert "AvaliacaoMaturidadeDados" in txt_con
    assert "LeadDadosPayload" in txt_con
    assert "TrackingEvent" in txt_con
    for ev in EVENTOS_VALIDOS:
        assert ev in txt_con


def test_paridade_env_example_com_docs() -> None:
    env_txt = (ROOT / ".env.example").read_text(encoding="utf-8")
    doc_txt = (ROOT / "docs" / "F1_ARQUITETURA_E_GRAFO.md").read_text(encoding="utf-8")
    chaves = [
        linha.split("=", 1)[0].strip()
        for linha in env_txt.splitlines()
        if linha.strip() and not linha.strip().startswith("#")
    ]
    assert len(chaves) == 8
    for chave in chaves:
        assert chave in doc_txt


def test_motor_maturidade_tres_estagios_e_cenario_padrao() -> None:
    padrao = avaliar_maturidade_dados(
        fontes_dados=5,
        horas_relatorios_semana=14,
        custo_hora_analista_brl=70,
        nivel_automacao=2,
        nivel_qualidade=2,
        nivel_decisao=3,
    )
    assert padrao["score_maturidade"] == 45.0
    assert padrao["estagio_maturidade"] == "Em Estruturação (BI & ETL)"
    assert padrao["trilha_recomendada"] == "Dashboard Executivo (Power BI / Looker + ETL)"
    assert padrao["reducao_retrabalho_pct"] == 62.0
    assert padrao["horas_economizadas_mes"] == 37.6
    assert padrao["economia_mensal_brl"] == 2630.91
    assert padrao["payback_meses"] == 3.6

    inicial = avaliar_maturidade_dados(8, 20, 60, 1, 1, 2)
    assert inicial["score_maturidade"] < 40.0
    assert inicial["estagio_maturidade"] == "Inicial (Planilhas Dispersas)"
    assert inicial["trilha_recomendada"] == "Diagnóstico & Saneamento de Planilhas/SQL"

    avancado = avaliar_maturidade_dados(10, 18, 90, 4, 4, 5)
    assert avancado["score_maturidade"] >= 70.0
    assert avancado["estagio_maturidade"] == "Orientado a Dados (IA & Alertas)"
    assert avancado["trilha_recomendada"] == "Central de Dados, Alertas & IA Operacional"

    assert classificar_maturidade(39.9)[0].startswith("Inicial")
    assert classificar_maturidade(40.0)[0].startswith("Em Estruturação")
    assert classificar_maturidade(70.0)[0].startswith("Orientado")


def test_motor_maturidade_rejeita_invalidos_e_bool() -> None:
    with pytest.raises(ValueError, match="booleano"):
        avaliar_maturidade_dados(True, 14, 70, 2, 2, 3)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="booleano"):
        avaliar_maturidade_dados(5, 14, 70, False, 2, 3)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="fontes_dados"):
        avaliar_maturidade_dados(0, 14, 70, 2, 2, 3)
    with pytest.raises(ValueError, match="horas_relatorios_semana"):
        avaliar_maturidade_dados(5, 100, 70, 2, 2, 3)
    with pytest.raises(ValueError, match="custo_hora_analista_brl"):
        avaliar_maturidade_dados(5, 14, 15, 2, 2, 3)
    with pytest.raises(ValueError, match="nivel_automacao"):
        avaliar_maturidade_dados(5, 14, 70, 6, 2, 3)
    with pytest.raises(ValueError, match="score"):
        classificar_maturidade(105.0)


def test_validar_lead_dados_valido_e_xss() -> None:
    bruto = "(61) 98765-4321"
    trilha = "Dashboard Executivo (Power BI / Looker + ETL)"
    res = validar_lead_dados(
        {
            "nome": "<script>alert(1)</script><b>Renata Camargo</b>",
            "cargo": "&lt;b&gt;Coordenadora&lt;/b&gt; de BI",
            "empresa": "Vetor Analytics Demo",
            "whatsapp": bruto,
            "trilha": trilha,
            "stack_atual": STACKS_ATUAIS[1],
            "mensagem": "Consolidar 5 planilhas semanais em BI.",
            "consentimento_lgpd": True,
            "utm": {"utm_source": "LinkedIn Ads", "utm_medium": "CPC", "utm_campaign": "BI Q1"},
        },
        salt=TEST_SALT,
    )
    assert res["nome"] == "Renata Camargo"
    assert res["cargo"] == "Coordenadora de BI"
    assert res["pipeline_potencial_brl"] == TRILHAS_DADOS[trilha]
    assert res["whatsapp_mascarado"] == "(61) *****-4321"
    assert res["contato_hash_sha256"] == anonimizar_contato_sha256(bruto, TEST_SALT)
    assert res["utm_source"] == "linkedin_ads"
    assert "987654321" not in str(res)
    assert "98765-4321" not in str(res)


def test_validar_lead_dados_rejeicoes() -> None:
    base = {
        "nome": "Renata Demo",
        "cargo": "Analista",
        "empresa": "Vetor Demo",
        "whatsapp": "(61) 90000-0010",
        "trilha": "Diagnóstico & Saneamento de Planilhas/SQL",
        "stack_atual": STACKS_ATUAIS[0],
        "consentimento_lgpd": True,
    }
    with pytest.raises(ValueError, match="LGPD"):
        validar_lead_dados({**base, "consentimento_lgpd": False}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="LGPD"):
        validar_lead_dados({**base, "consentimento_lgpd": "true"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Trilha"):
        validar_lead_dados({**base, "trilha": "Outra"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Stack"):
        validar_lead_dados({**base, "stack_atual": "Desconhecida"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="Telefone"):
        validar_lead_dados({**base, "whatsapp": "123"}, salt=TEST_SALT)
    with pytest.raises(ValueError, match="salt"):
        validar_lead_dados(base, salt="  ")


def test_validar_tracking_event() -> None:
    ev = validar_tracking_event(
        {
            "event_name": "maturity_assessment_run",
            "page_path": "/",
            "section": "diagnostico-maturidade",
            "metadata": {"score": "45.0"},
        }
    )
    assert ev["event_name"] == "maturity_assessment_run"
    assert ev["utm_source"] == "direto"

    with pytest.raises(ValueError, match="event_name"):
        validar_tracking_event({"event_name": "evento_invalido"})


def test_higiene_privacidade_no_repositorio() -> None:
    termos = (
        "996" + "88",
        "Bach" + "arelado",
        "PR" + "AF",
        "sk" + "-",
        "ghp" + "_",
        "AK" + "IA",
        "AI" + "za",
        "script.google.com/mac" + "ros/",
    )
    padrao_cpf = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
    padrao_email = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
    extensoes = {
        ".md",
        ".py",
        ".yml",
        ".yaml",
        ".toml",
        ".example",
        ".html",
        ".js",
        ".css",
        ".json",
        ".gs",
    }
    ignorar = {".git", ".pytest_cache", ".ruff_cache", "__pycache__", ".venv"}

    for caminho in ROOT.rglob("*"):
        if not caminho.is_file() or any(p in ignorar for p in caminho.parts):
            continue
        if caminho.suffix not in extensoes and caminho.name not in {".env.example", ".gitignore"}:
            continue
        txt = caminho.read_text(encoding="utf-8", errors="ignore")
        rel = caminho.relative_to(ROOT)
        for termo in termos:
            assert termo not in txt, f"Termo proibido em {rel}"
        assert not padrao_cpf.search(txt), f"Possível CPF em {rel}"
        assert not padrao_email.search(txt), f"Possível email em {rel}"
