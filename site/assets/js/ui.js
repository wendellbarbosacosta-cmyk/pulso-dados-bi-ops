/* Interações acessíveis da Landing Page Pulso Dados & BI (F2) — zero HTML dinâmico */
(function () {
  "use strict";

  const PRESETS_TRILHA = {
    "Diagnóstico & Saneamento de Planilhas/SQL": {
      automacao: 1,
      qualidade: 1,
      decisao: 2
    },
    "Dashboard Executivo (Power BI / Looker + ETL)": {
      automacao: 2,
      qualidade: 2,
      decisao: 3
    },
    "Central de Dados, Alertas & IA Operacional": {
      automacao: 4,
      qualidade: 4,
      decisao: 5
    }
  };

  function initMenuMobile() {
    const toggle = document.querySelector(".menu-toggle");
    const nav = document.getElementById("nav-principal");
    if (!toggle || !nav) {
      return;
    }

    toggle.addEventListener("click", function () {
      const expanded = toggle.getAttribute("aria-expanded") === "true";
      toggle.setAttribute("aria-expanded", String(!expanded));
      nav.classList.toggle("is-open", !expanded);
    });

    nav.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        toggle.setAttribute("aria-expanded", "false");
        nav.classList.remove("is-open");
      });
    });
  }

  function initFaqAccordion() {
    document.querySelectorAll(".faq-trigger").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const expanded = btn.getAttribute("aria-expanded") === "true";
        const panelId = btn.getAttribute("aria-controls");
        const panel = panelId ? document.getElementById(panelId) : null;
        const icon = btn.querySelector(".faq-icon");

        btn.setAttribute("aria-expanded", String(!expanded));
        if (panel) {
          panel.hidden = expanded;
        }
        if (icon) {
          icon.textContent = expanded ? "+" : "−";
        }
      });
    });
  }

  function initTrilhaPreselect() {
    const inpAuto = document.getElementById("mat-automacao");
    const inpQual = document.getElementById("mat-qualidade");
    const inpDec = document.getElementById("mat-decisao");
    const leadTrilha = document.getElementById("lead-trilha");

    document.querySelectorAll("[data-select-trilha]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const chosen = btn.getAttribute("data-select-trilha") || "";
        const preset = PRESETS_TRILHA[chosen];
        if (!preset) {
          return;
        }
        if (inpAuto) inpAuto.value = String(preset.automacao);
        if (inpQual) inpQual.value = String(preset.qualidade);
        if (inpDec) inpDec.value = String(preset.decisao);
        if (leadTrilha) leadTrilha.value = chosen;

        if (
          window.PulsoMaturity &&
          typeof window.PulsoMaturity.recalcular === "function"
        ) {
          window.PulsoMaturity.recalcular(true);
        }
        const section = document.getElementById("diagnostico-maturidade");
        if (section) {
          section.scrollIntoView({ behavior: "smooth" });
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMenuMobile();
    initFaqAccordion();
    initTrilhaPreselect();
  });
})();
