(function () {
  "use strict";

  var STORAGE_KEY = "wattwise_render_app_url";

  function sanitizeUrl(raw) {
    if (!raw || typeof raw !== "string") return "";
    var trimmed = raw.trim();
    if (!trimmed) return "";
    try {
      var parsed = new URL(trimmed);
      if (parsed.protocol !== "https:" && parsed.protocol !== "http:") {
        return "";
      }
      return parsed.href.replace(/\/+$/, "");
    } catch (_err) {
      return "";
    }
  }

  function resolveRenderUrl() {
    var params = new URLSearchParams(window.location.search);
    var queryOverride = sanitizeUrl(params.get("backend") || "");
    if (queryOverride) return queryOverride;

    var cfg = window.WATTWISE_CONFIG || {};
    var configured = sanitizeUrl(cfg.RENDER_APP_URL || "");
    if (configured) return configured;

    try {
      var saved = sanitizeUrl(window.localStorage.getItem(STORAGE_KEY) || "");
      if (saved) return saved;
    } catch (_err) {
      // Ignore storage errors in restricted environments
    }

    return "";
  }

  function buildDashboardUrl(baseUrl) {
    try {
      var target = new URL(baseUrl);
      if (!target.searchParams.has("view")) {
        target.searchParams.set("view", "dashboard");
      }
      return target.toString();
    } catch (_err) {
      return baseUrl;
    }
  }

  function openBackendSetupModal() {
    var modal = document.getElementById("backend-setup-modal");
    var input = document.getElementById("backend-url-input");
    var errorEl = document.getElementById("backend-url-error");
    if (!modal) return;
    if (errorEl) errorEl.style.display = "none";
    if (input) input.value = "";
    modal.classList.add("open");
    if (input) input.focus();
  }

  function closeBackendSetupModal() {
    var modal = document.getElementById("backend-setup-modal");
    if (modal) modal.classList.remove("open");
  }

  function launchApp() {
    var baseUrl = resolveRenderUrl();
    if (baseUrl) {
      window.location.href = buildDashboardUrl(baseUrl);
      return;
    }
    openBackendSetupModal();
  }

  function bindLaunchButtons() {
    var triggers = document.querySelectorAll("[data-launch-app]");
    triggers.forEach(function (btn) {
      btn.addEventListener("click", function (event) {
        event.preventDefault();
        launchApp();
      });
    });

    var cancelBtn = document.getElementById("backend-modal-cancel");
    if (cancelBtn) {
      cancelBtn.addEventListener("click", closeBackendSetupModal);
    }

    var saveBtn = document.getElementById("backend-modal-save");
    var input = document.getElementById("backend-url-input");
    var errorEl = document.getElementById("backend-url-error");

    if (saveBtn && input) {
      saveBtn.addEventListener("click", function () {
        var validUrl = sanitizeUrl(input.value);
        if (!validUrl) {
          if (errorEl) errorEl.style.display = "block";
          return;
        }
        try {
          window.localStorage.setItem(STORAGE_KEY, validUrl);
        } catch (_err) {
          // Proceed with direct navigation even if localStorage is blocked
        }
        closeBackendSetupModal();
        window.location.href = buildDashboardUrl(validUrl);
      });
    }

    var modal = document.getElementById("backend-setup-modal");
    if (modal) {
      modal.addEventListener("click", function (event) {
        if (event.target === modal) closeBackendSetupModal();
      });
    }
  }

  document.addEventListener("DOMContentLoaded", bindLaunchButtons);
})();
