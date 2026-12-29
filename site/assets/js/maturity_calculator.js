/* Diagnosticador de Maturidade em Dados (F3) — paridade com src/maturity_engine.py */
(function () {
  "use strict";

  const SEMANAS_POR_MES = 4.33;

  const TRILHAS_DADOS = {
    "Diagnóstico & Saneamento de Planilhas/SQL": 4800,
    "Dashboard Executivo (Power BI / Looker + ETL)": 9500,
    "Central de Dados, Alertas & IA Operacional": 18000
  };

  function roundHalfToEven(n, casas) {
    const fator = Math.pow(10, casas);
    const scaled = n * fator;
    const floor = Math.floor(scaled);
    const diff = scaled - floor;
    if (Math.abs(diff - 0.5) < 1e-12) {
      return (floor % 2 === 0 ? floor : floor + 1) / fator;
    }
    return Math.round(scaled) / fator;
  }

  function arredondar1(n) {
    return roundHalfToEven(n, 1);
  }

  function arredondar2(n) {
    return roundHalfToEven(n, 2);
  }

  function formatarBrl(valor) {
    return Number(valor || 0).toLocaleString("pt-BR", {
      style: "currency",
      currency: "BRL",
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  function formatarDecimal(valor) {
    return Number(valor || 0).toFixed(1).replace(".", ",");
  }

  function validarNumero(valor, nome, minimo, maximo, inteiro) {
    if (typeof valor === "boolean" || typeof valor !== "number" || !Number.isFinite(valor)) {
      throw new Error(nome + " deve ser numérico.");
    }
    if (inteiro && !Number.isInteger(valor)) {
      throw new Error(nome + " deve ser um número inteiro.");
    }
    if (valor < minimo || valor > maximo) {
      throw new Error(nome + " deve estar entre " + minimo + " e " + maximo + ".");
    }
    return valor;
  }

  function classificarMaturidade(score) {
    if (typeof score === "boolean" || typeof score !== "number" || score < 0 || score > 100) {
      throw new Error("score deve estar entre 0 e 100.");
    }
    if (score < 40.0) {
      return [
        "Inicial (Planilhas Dispersas)",
        "Diagnóstico & Saneamento de Planilhas/SQL"
      ];
    }
    if (score < 70.0) {
      return [
        "Em Estruturação (BI & ETL)",
        "Dashboard Executivo (Power BI / Looker + ETL)"
      ];
    }
    return [
      "Orientado a Dados (IA & Alertas)",
      "Central de Dados, Alertas & IA Operacional"
    ];
  }

  function avaliarMaturidadeDados(
    fontesDados,
    horasRelatoriosSemana,
    custoHoraAnalistaBrl,
    nivelAutomacao,
    nivelQualidade,
    nivelDecisao
  ) {
    const fontes = validarNumero(fontesDados, "fontes_dados", 1, 20, true);
    const horasSem = validarNumero(horasRelatoriosSemana, "horas_relatorios_semana", 1.0, 80.0, false);
    const custoHora = validarNumero(custoHoraAnalistaBrl, "custo_hora_analista_brl", 30.0, 400.0, false);
    const auto = validarNumero(nivelAutomacao, "nivel_automacao", 1, 5, true);
    const qual = validarNumero(nivelQualidade, "nivel_qualidade", 1, 5, true);
    const dec = validarNumero(nivelDecisao, "nivel_decisao", 1, 5, true);

    const scoreMaturidade = arredondar1(((auto * 0.40 + qual * 0.35 + dec * 0.25) / 5.0) * 100.0);
    const par = classificarMaturidade(scoreMaturidade);
    const estagio = par[0];
    const trilhaRec = par[1];

    const reducaoBruta = arredondar1(65.0 - (auto - 1) * 8.0 + Math.min(fontes, 10) * 1.0);
    const reducaoRetrabalhoPct = Math.min(75.0, Math.max(25.0, reducaoBruta));

    const horasEconomizadasMes = horasSem * SEMANAS_POR_MES * (reducaoRetrabalhoPct / 100.0);
    const economiaMensalBrl = horasEconomizadasMes * custoHora;
    const economiaAnualBrl = economiaMensalBrl * 12.0;
    const investimentoReferenciaBrl = TRILHAS_DADOS[trilhaRec];
    const paybackMeses = investimentoReferenciaBrl / economiaMensalBrl;

    return {
      fontes_dados: fontes,
      horas_relatorios_semana: arredondar1(horasSem),
      custo_hora_analista_brl: arredondar2(custoHora),
      nivel_automacao: auto,
      nivel_qualidade: qual,
      nivel_decisao: dec,
      score_maturidade: scoreMaturidade,
      estagio_maturidade: estagio,
      trilha_recomendada: trilhaRec,
      reducao_retrabalho_pct: reducaoRetrabalhoPct,
      horas_economizadas_mes: arredondar1(horasEconomizadasMes),
      economia_mensal_brl: arredondar2(economiaMensalBrl),
      economia_anual_brl: arredondar2(economiaAnualBrl),
      investimento_referencia_brl: arredondar2(investimentoReferenciaBrl),
      payback_meses: arredondar1(paybackMeses)
    };
  }

  let ultimaAvaliacao = null;

  function showFeedback(el, texto, isError) {
    if (!el) return;
    if (!texto) {
      el.textContent = "";
      el.className = "form-feedback";
      return;
    }
    el.textContent = texto;
    el.className = "form-feedback is-visible " + (isError ? "is-error" : "is-success");
  }

  function recalcular(emitirEvento) {
    const inpFontes = document.getElementById("mat-fontes");
    const inpHoras = document.getElementById("mat-horas");
    const inpCusto = document.getElementById("mat-custo");
    const inpAuto = document.getElementById("mat-automacao");
    const inpQual = document.getElementById("mat-qualidade");
    const inpDec = document.getElementById("mat-decisao");
    const feedback = document.getElementById("mat-feedback");

    if (!inpFontes || !inpHoras || !inpCusto || !inpAuto || !inpQual || !inpDec) {
      return null;
    }

    try {
      const res = avaliarMaturidadeDados(
        parseInt(inpFontes.value, 10),
        parseFloat(inpHoras.value),
        parseFloat(inpCusto.value),
        parseInt(inpAuto.value, 10),
        parseInt(inpQual.value, 10),
        parseInt(inpDec.value, 10)
      );
      ultimaAvaliacao = res;

      const elScore = document.getElementById("res-score");
      const elEstagio = document.getElementById("res-estagio-label");
      const elTrilha = document.getElementById("res-trilha");
      const elRed = document.getElementById("res-reducao");
      const elHoras = document.getElementById("res-horas");
      const elMensal = document.getElementById("res-economia-mensal");
      const elAnual = document.getElementById("res-economia-anual");
      const elPayback = document.getElementById("res-payback");

      if (elScore) elScore.textContent = formatarDecimal(res.score_maturidade) + " / 100";
      if (elEstagio) {
        elEstagio.textContent = res.estagio_maturidade;
        elEstagio.className =
          res.score_maturidade < 40
            ? "result-badge is-low"
            : res.score_maturidade >= 70
              ? "result-badge is-high"
              : "result-badge";
      }
      if (elTrilha) elTrilha.textContent = res.trilha_recomendada;
      if (elRed) elRed.textContent = formatarDecimal(res.reducao_retrabalho_pct) + "%";
      if (elHoras) elHoras.textContent = formatarDecimal(res.horas_economizadas_mes) + " h/mês";
      if (elMensal) elMensal.textContent = formatarBrl(res.economia_mensal_brl);
      if (elAnual) elAnual.textContent = formatarBrl(res.economia_anual_brl);
      if (elPayback) elPayback.textContent = formatarDecimal(res.payback_meses) + " meses";

      showFeedback(feedback, "", false);

      if (emitirEvento && window.PulsoTracker) {
        window.PulsoTracker.track("maturity_assessment_run", {
          section: "diagnostico-maturidade",
          metadata: {
            score: String(res.score_maturidade),
            estagio: res.estagio_maturidade,
            payback_meses: String(res.payback_meses)
          }
        });
      }
      return res;
    } catch (err) {
      showFeedback(feedback, err.message || "Verifique os valores informados.", true);
      return null;
    }
  }

  function montarResumoTexto(res) {
    return (
      "Diagnóstico de Maturidade: score " +
      formatarDecimal(res.score_maturidade) +
      "/100 (" +
      res.estagio_maturidade +
      ") — trilha recomendada: " +
      res.trilha_recomendada +
      ", economia estimada de " +
      formatarBrl(res.economia_mensal_brl) +
      "/mês (" +
      formatarDecimal(res.horas_economizadas_mes) +
      " h/mês) e payback de " +
      formatarDecimal(res.payback_meses) +
      " meses."
    );
  }

  window.PulsoMaturity = Object.freeze({
    SEMANAS_POR_MES: SEMANAS_POR_MES,
    TRILHAS_DADOS: TRILHAS_DADOS,
    classificarMaturidade: classificarMaturidade,
    avaliarMaturidadeDados: avaliarMaturidadeDados,
    recalcular: recalcular,
    getUltimaAvaliacao: function () {
      return ultimaAvaliacao;
    }
  });

  document.addEventListener("DOMContentLoaded", function () {
    const btnAvaliar = document.getElementById("btn-avaliar-maturidade");
    const btnLevar = document.getElementById("btn-levar-diagnostico");

    if (btnAvaliar) {
      btnAvaliar.addEventListener("click", function () {
        recalcular(true);
      });
    }

    if (btnLevar) {
      btnLevar.addEventListener("click", function () {
        const res = recalcular(true);
        const leadTrilha = document.getElementById("lead-trilha");
        const leadMsg = document.getElementById("lead-mensagem");
        if (leadTrilha && res) {
          leadTrilha.value = res.trilha_recomendada;
        }
        if (leadMsg && res) {
          leadMsg.value = montarResumoTexto(res);
        }
      });
    }

    recalcular(false);
  });
})();
