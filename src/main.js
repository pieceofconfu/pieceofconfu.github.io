/* Interactive UI controller for Erim Onay's portfolio. */
(function () {
  "use strict";

  const DATA = window.PORTFOLIO_DATA;
  const LOGIC = window.PORTFOLIO_LOGIC;

  function escapeHtml(text) {
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderArchitectureDetail(container, node) {
    if (!container || !node) {
      return;
    }
    const specsMarkup = node.specs
      .map(
        (spec) =>
          `<div><dt>${escapeHtml(spec.label)}</dt><dd><code>${escapeHtml(spec.value)}</code></dd></div>`
      )
      .join("");

    container.innerHTML = [
      `<div class="arch-detail-head">`,
      `  <div>`,
      `    <p class="detail-layer">${escapeHtml(node.layer)}</p>`,
      `    <h3>${escapeHtml(node.title)}</h3>`,
      `  </div>`,
      `  <span class="signal-pill">Active Stage</span>`,
      `</div>`,
      `<p class="detail-summary">${escapeHtml(node.summary)}</p>`,
      `<dl class="spec-grid">${specsMarkup}</dl>`,
      `<p class="detail-rationale"><strong>Engineering rationale:</strong> ${escapeHtml(node.rationale)}</p>`,
    ].join("");
  }

  function initArchitectureExplorer() {
    const buttons = Array.from(document.querySelectorAll("[data-arch-node]"));
    const detail = document.querySelector("[data-arch-detail]");
    if (!buttons.length || !detail || !DATA || !LOGIC) {
      return;
    }

    function selectNode(nodeId) {
      const node = LOGIC.getArchitectureNode(DATA.architectureNodes, nodeId);
      if (!node) {
        return;
      }
      buttons.forEach((btn) => {
        const active = btn.getAttribute("data-arch-node") === nodeId;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-pressed", String(active));
      });
      renderArchitectureDetail(detail, node);
    }

    buttons.forEach((btn) => {
      btn.addEventListener("click", () => {
        selectNode(btn.getAttribute("data-arch-node"));
      });
    });
  }

  function renderControllerPanel(panel, spec) {
    if (!panel || !spec) {
      return;
    }
    panel.innerHTML = [
      `<div class="ctrl-summary"><p>${escapeHtml(spec.summary)}</p></div>`,
      `<dl class="ctrl-specs">`,
      `  <div><dt>Source File</dt><dd><code>${escapeHtml(spec.file)}</code></dd></div>`,
      `  <div><dt>ROS Node</dt><dd><code>${escapeHtml(spec.rosNode)}</code></dd></div>`,
      `  <div><dt>Parameters</dt><dd><code>${escapeHtml(spec.gains)}</code></dd></div>`,
      `  <div><dt>Camera FOV</dt><dd><code>${escapeHtml(spec.fov)}</code></dd></div>`,
      `  <div><dt>Deadband</dt><dd><code>${escapeHtml(spec.deadband)}</code></dd></div>`,
      `  <div><dt>Telemetry Topics</dt><dd><code>${escapeHtml(spec.extraTopics)}</code></dd></div>`,
      `</dl>`,
    ].join("");
  }

  function initControllerTabs() {
    const tabs = Array.from(document.querySelectorAll("[data-controller-tab]"));
    const panel = document.querySelector("[data-controller-panel]");
    if (!tabs.length || !panel || !DATA || !LOGIC) {
      return;
    }

    function selectMode(modeId, moveFocus) {
      const spec = LOGIC.getControllerSpec(DATA.controllers, modeId);
      if (!spec) {
        return;
      }
      tabs.forEach((tab) => {
        const active = tab.getAttribute("data-controller-tab") === modeId;
        tab.classList.toggle("is-active", active);
        tab.setAttribute("aria-selected", String(active));
        tab.setAttribute("tabindex", active ? "0" : "-1");
        if (active && tab.id) {
          panel.setAttribute("aria-labelledby", tab.id);
        }
        if (active && moveFocus) {
          tab.focus();
        }
      });
      renderControllerPanel(panel, spec);
    }

    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => {
        selectMode(tab.getAttribute("data-controller-tab"), false);
      });

      tab.addEventListener("keydown", (event) => {
        let nextIdx = -1;
        if (event.key === "ArrowRight") {
          nextIdx = (idx + 1) % tabs.length;
        } else if (event.key === "ArrowLeft") {
          nextIdx = (idx - 1 + tabs.length) % tabs.length;
        } else if (event.key === "Home") {
          nextIdx = 0;
        } else if (event.key === "End") {
          nextIdx = tabs.length - 1;
        }
        if (nextIdx < 0) {
          return;
        }
        event.preventDefault();
        selectMode(tabs[nextIdx].getAttribute("data-controller-tab"), true);
      });
    });
  }

  function fallbackCopyText(text) {
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    let copied = false;
    try {
      copied = Boolean(document.execCommand("copy"));
    } catch (_err) {
      copied = false;
    }
    document.body.removeChild(area);
    return copied;
  }

  async function copyEmailAddress(email) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      try {
        await navigator.clipboard.writeText(email);
        return true;
      } catch (_err) {
        return fallbackCopyText(email);
      }
    }
    return fallbackCopyText(email);
  }

  function initCopyEmail() {
    const button = document.querySelector("[data-copy-email]");
    const status = document.querySelector("[data-copy-status]");
    if (!button || !status || !LOGIC) {
      return;
    }

    button.addEventListener("click", async () => {
      const email = button.getAttribute("data-copy-email") || "";
      const copied = await copyEmailAddress(email);
      status.textContent = LOGIC.formatCopyStatus(copied, email);
    });
  }

  function initGalleryLightbox() {
    const triggers = Array.from(document.querySelectorAll("[data-gallery-item]"));
    const lightbox = document.querySelector("[data-lightbox]");
    if (!triggers.length || !lightbox || !DATA || !LOGIC) {
      return;
    }

    const imgEl = lightbox.querySelector("[data-lightbox-img]");
    const titleEl = lightbox.querySelector("[data-lightbox-title]");
    const contextEl = lightbox.querySelector("[data-lightbox-context]");
    const prevBtn = lightbox.querySelector("[data-lightbox-prev]");
    const nextBtn = lightbox.querySelector("[data-lightbox-next]");
    const closeBtn = lightbox.querySelector(".lightbox-close");
    const closeEls = Array.from(lightbox.querySelectorAll("[data-lightbox-close]"));
    const focusableControls = [prevBtn, nextBtn, closeBtn].filter(Boolean);
    const backgroundLandmarks = Array.from(document.querySelectorAll("header, main, footer"));

    let activeIndex = 0;
    let lastFocused = null;

    function setBackgroundInert(isInert) {
      backgroundLandmarks.forEach((el) => {
        el.inert = isInert;
      });
    }

    function showSlide(index) {
      const total = DATA.gallery.length;
      const safeIndex = LOGIC.getNextGalleryIndex(index, 0, total);
      if (safeIndex < 0) {
        return;
      }
      const item = DATA.gallery[safeIndex];
      activeIndex = safeIndex;
      if (imgEl) {
        imgEl.src = item.src;
        imgEl.alt = item.alt;
      }
      if (titleEl) {
        titleEl.textContent = item.title;
      }
      if (contextEl) {
        contextEl.textContent = item.context;
      }
    }

    function openLightbox(index, triggerEl) {
      lastFocused = triggerEl || document.activeElement;
      showSlide(index);
      lightbox.hidden = false;
      setBackgroundInert(true);
      if (closeBtn) {
        closeBtn.focus();
      }
    }

    function closeLightbox() {
      if (lightbox.hidden) {
        return;
      }
      lightbox.hidden = true;
      setBackgroundInert(false);
      if (lastFocused && typeof lastFocused.focus === "function") {
        lastFocused.focus();
      }
    }

    function trapTabKey(event) {
      if (!focusableControls.length) {
        return;
      }
      const currentIdx = focusableControls.indexOf(document.activeElement);
      const step = event.shiftKey ? -1 : 1;
      const nextIdx =
        currentIdx < 0
          ? 0
          : (currentIdx + step + focusableControls.length) % focusableControls.length;
      event.preventDefault();
      focusableControls[nextIdx].focus();
    }

    triggers.forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number.parseInt(btn.getAttribute("data-gallery-item") || "0", 10);
        openLightbox(Number.isNaN(idx) ? 0 : idx, btn);
      });
    });

    if (prevBtn) {
      prevBtn.addEventListener("click", () => {
        showSlide(LOGIC.getNextGalleryIndex(activeIndex, -1, DATA.gallery.length));
      });
    }
    if (nextBtn) {
      nextBtn.addEventListener("click", () => {
        showSlide(LOGIC.getNextGalleryIndex(activeIndex, 1, DATA.gallery.length));
      });
    }
    closeEls.forEach((el) => el.addEventListener("click", closeLightbox));

    document.addEventListener("keydown", (event) => {
      if (lightbox.hidden) {
        return;
      }
      if (event.key === "Escape") {
        closeLightbox();
        return;
      }
      if (event.key === "Tab") {
        trapTabKey(event);
        return;
      }
      if (event.key === "ArrowLeft") {
        showSlide(LOGIC.getNextGalleryIndex(activeIndex, -1, DATA.gallery.length));
        return;
      }
      if (event.key === "ArrowRight") {
        showSlide(LOGIC.getNextGalleryIndex(activeIndex, 1, DATA.gallery.length));
      }
    });
  }

  function initMobileNav() {
    const toggle = document.querySelector("[data-nav-toggle]");
    const menu = document.querySelector("[data-nav-menu]");
    if (!toggle || !menu) {
      return;
    }

    function setOpen(open) {
      menu.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", String(open));
    }

    toggle.addEventListener("click", () => {
      const next = toggle.getAttribute("aria-expanded") !== "true";
      setOpen(next);
    });

    menu.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => setOpen(false));
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initArchitectureExplorer();
    initControllerTabs();
    initCopyEmail();
    initGalleryLightbox();
    initMobileNav();
  });
})();
