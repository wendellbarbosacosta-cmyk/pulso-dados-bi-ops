"""Motor determinístico de Maturidade em Dados & Economia de Retrabalho — Pulso Dados & BI."""

from __future__ import annotations

from typing import Any

SEMANAS_POR_MES = 4.33

TRILHAS_DADOS: dict[str, float] = {
    "Diagnóstico & Saneamento de Planilhas/SQL": 4800.0,
    "Dashboard Executivo (Power BI / Looker + ETL)": 9500.0,
    "Central de Dados, Alertas & IA Operacional": 18000.0,
}


def _validar_numero(
    valor: int | float,
    nome: str,
    minimo: float,
    maximo: float,
    *,
    inteiro: bool = False,
) -> float:
    if isinstance(valor, bool):
        raise ValueError(f"{nome} não pode ser booleano.")
    if inteiro:
        if not isinstance(valor, int):
            raise ValueError(f"{nome} deve ser um número inteiro.")
    elif not isinstance(valor, (int, float)):
        raise ValueError(f"{nome} deve ser numérico.")

    num = float(valor)
    if num < minimo or num > maximo:
        raise ValueError(f"{nome} deve estar entre {minimo:g} e {maximo:g}.")
    return num


def classificar_maturidade(score: float) -> tuple[str, str]:
    """Classifica estágio analítico e trilha recomendada a partir do score (0–100)."""
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("score deve ser numérico.")
    if score < 0.0 or score > 100.0:
        raise ValueError("score deve estar entre 0 e 100.")
    if score < 40.0:
        return (
            "Inicial (Planilhas Dispersas)",
            "Diagnóstico & Saneamento de Planilhas/SQL",
        )
    if score < 70.0:
        return (
            "Em Estruturação (BI & ETL)",
            "Dashboard Executivo (Power BI / Looker + ETL)",
        )
    return (
        "Orientado a Dados (IA & Alertas)",
        "Central de Dados, Alertas & IA Operacional",
    )


def avaliar_maturidade_dados(
    fontes_dados: int,
    horas_relatorios_semana: float,
    custo_hora_analista_brl: float,
    nivel_automacao: int,
    nivel_qualidade: int,
    nivel_decisao: int,
) -> dict[str, Any]:
    """Calcula score de maturidade, economia de horas/BRL e payback estimado."""
    fontes = int(_validar_numero(fontes_dados, "fontes_dados", 1, 20, inteiro=True))
    horas_sem = _validar_numero(horas_relatorios_semana, "horas_relatorios_semana", 1.0, 80.0)
    custo_hora = _validar_numero(custo_hora_analista_brl, "custo_hora_analista_brl", 30.0, 400.0)
    auto = int(_validar_numero(nivel_automacao, "nivel_automacao", 1, 5, inteiro=True))
    qual = int(_validar_numero(nivel_qualidade, "nivel_qualidade", 1, 5, inteiro=True))
    dec = int(_validar_numero(nivel_decisao, "nivel_decisao", 1, 5, inteiro=True))

    score_maturidade = round(((auto * 0.40 + qual * 0.35 + dec * 0.25) / 5.0) * 100.0, 1)
    estagio, trilha_rec = classificar_maturidade(score_maturidade)

    reducao_bruta = round(65.0 - (auto - 1) * 8.0 + min(fontes, 10) * 1.0, 1)
    reducao_retrabalho_pct = min(75.0, max(25.0, reducao_bruta))

    horas_economizadas_mes = horas_sem * SEMANAS_POR_MES * (reducao_retrabalho_pct / 100.0)
    economia_mensal_brl = horas_economizadas_mes * custo_hora
    economia_anual_brl = economia_mensal_brl * 12.0
    investimento_referencia_brl = TRILHAS_DADOS[trilha_rec]
    payback_meses = investimento_referencia_brl / economia_mensal_brl

    return {
        "fontes_dados": fontes,
        "horas_relatorios_semana": round(horas_sem, 1),
        "custo_hora_analista_brl": round(custo_hora, 2),
        "nivel_automacao": auto,
        "nivel_qualidade": qual,
        "nivel_decisao": dec,
        "score_maturidade": score_maturidade,
        "estagio_maturidade": estagio,
        "trilha_recomendada": trilha_rec,
        "reducao_retrabalho_pct": reducao_retrabalho_pct,
        "horas_economizadas_mes": round(horas_economizadas_mes, 1),
        "economia_mensal_brl": round(economia_mensal_brl, 2),
        "economia_anual_brl": round(economia_anual_brl, 2),
        "investimento_referencia_brl": round(investimento_referencia_brl, 2),
        "payback_meses": round(payback_meses, 1),
    }
