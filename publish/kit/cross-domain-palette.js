/*!
 * Signal Desk UX Kit v2 — Cross-Domain '/' & ⌘K Command Palette
 * Connects all 6 Signal Desk Domain Radars + KineticOS Platform North Star + local pages.
 * Self-contained, zero dependencies, warm Signal Desk palette with dark mode support.
 */
(function () {
  "use strict";

  if (window.__SD_UX_V2_PALETTE_LOADED__) return;
  window.__SD_UX_V2_PALETTE_LOADED__ = true;

  var scriptEl = document.currentScript || document.querySelector('script[src*="cross-domain-palette.js"]');
  var declaredRepo = scriptEl ? (scriptEl.getAttribute("data-sd-repo") || "").trim() : "";

  function detectRepoKey() {
    if (declaredRepo) return declaredRepo;
    var path = (window.location.pathname || "").toLowerCase();
    var title = (document.title || "").toLowerCase();
    if (path.indexOf("recsys-kdd-research") !== -1 || title.indexOf("recsys") !== -1 || title.indexOf("kdd") !== -1) {
      return "recsys-kdd-research";
    }
    if (path.indexOf("speech-conferences-2026") !== -1 || title.indexOf("speech") !== -1 || title.indexOf("icassp") !== -1) {
      return "speech-conferences-2026";
    }
    if (path.indexOf("cvpr-2026-site") !== -1 || title.indexOf("cvpr") !== -1 || title.indexOf("computer vision") !== -1) {
      return "cvpr-2026-site";
    }
    if (path.indexOf("siggraph-2026-analysis") !== -1 || title.indexOf("siggraph") !== -1) {
      return "siggraph-2026-analysis";
    }
    if (path.indexOf("conference-publications-pages") !== -1 || title.indexOf("icml") !== -1 || title.indexOf("iclr") !== -1 || title.indexOf("neurips") !== -1) {
      return "conference-publications-pages";
    }
    return "";
  }

  var LOCAL_PAGES = {
    "recsys-kdd-research": [
      { title: "RecSys & KDD Signal Desk Home", subtitle: "Local landing page", url: "index.html", badge: "Local", keywords: "home recsys kdd landing" },
      { title: "RecSys & KDD Trends Radar", subtitle: "Local trends radar", url: "trends.html", badge: "Local", keywords: "trends radar recsys kdd" },
      { title: "Active Learning Workbench", subtitle: "Local interactive study lab", url: "learn.html", badge: "Local", keywords: "learn workbench study" },
      { title: "Course Map", subtitle: "Local curriculum spine", url: "course-map.html", badge: "Local", keywords: "course map syllabus" }
    ],
    "speech-conferences-2026": [
      { title: "Speech & Audio Signal Desk Home", subtitle: "Local landing page", url: "index.html", badge: "Local", keywords: "home speech audio icassp interspeech" },
      { title: "Speech & Audio Trends Radar", subtitle: "Local trends radar", url: "trends.html", badge: "Local", keywords: "trends radar speech audio" },
      { title: "Theme Index", subtitle: "Local 8-theme index", url: "themes.html", badge: "Local", keywords: "themes speech index" },
      { title: "Interactive Workbench", subtitle: "Local interactive study lab", url: "workbench.html", badge: "Local", keywords: "workbench learn" }
    ],
    "cvpr-2026-site": [
      { title: "CVPR 2026 Signal Desk Home", subtitle: "Local landing page", url: "index.html", badge: "Local", keywords: "home cvpr vision" },
      { title: "Computer Vision Trends Radar", subtitle: "Local trends radar", url: "cv-trends-radar.html", badge: "Local", keywords: "trends radar cv cvpr iccv eccv" },
      { title: "Academia vs. Industry Gap", subtitle: "Local 3-lens gap diagnosis", url: "academia-vs-industry-gap.html", badge: "Local", keywords: "gap academia industry" }
    ],
    "siggraph-2026-analysis": [
      { title: "SIGGRAPH 2026 Signal Desk Home", subtitle: "Local landing page", url: "index.html", badge: "Local", keywords: "home siggraph graphics spatial" },
      { title: "SIGGRAPH Trends Radar", subtitle: "Local trends radar", url: "siggraph-trends-radar.html", badge: "Local", keywords: "trends radar siggraph graphics" },
      { title: "Paper Explorer", subtitle: "Local interactive paper browser", url: "explorer.html", badge: "Local", keywords: "explorer papers search" },
      { title: "Deep-Read Synthesis", subtitle: "Local deep technical reads", url: "deep.html", badge: "Local", keywords: "deep synthesis reads" },
      { title: "Graphics Research Course", subtitle: "Local guided course", url: "course.html", badge: "Local", keywords: "course graphics" }
    ],
    "conference-publications-pages": [
      { title: "ML Foundations Signal Desk Home", subtitle: "Local landing page", url: "index.html", badge: "Local", keywords: "home icml iclr neurips ml foundations" },
      { title: "ML Foundations Trends Radar", subtitle: "Local trends radar", url: "trends.html", badge: "Local", keywords: "trends radar ml foundations" },
      { title: "Mental-Model-Lab Studio", subtitle: "Local MML plain-language studio", url: "mml-studio.html", badge: "Local", keywords: "mml studio plain language" },
      { title: "Paper Atlas", subtitle: "Local paper atlas", url: "paper-atlas.html", badge: "Local", keywords: "atlas papers" },
      { title: "Research Roadmap", subtitle: "Local research roadmap", url: "roadmap.html", badge: "Local", keywords: "roadmap" }
    ]
  };

  var SIX_DOMAIN_RADARS = [
    {
      title: "Robotics & Physical AI Radar",
      subtitle: "ICRA · RSS · CoRL · Humanoids",
      url: "https://mehtama1234.github.io/robotics-2025-site/trends.html",
      badge: "Robotics",
      keywords: "robotics physical ai icra rss corl humanoids embodied"
    },
    {
      title: "6-Domain Cross-Field Hub",
      subtitle: "Unified synthesis across all 6 conference domains",
      url: "https://mehtama1234.github.io/robotics-2025-site/cross-field-hub.html",
      badge: "Hub",
      keywords: "cross field hub portfolio all domains 6-domain"
    },
    {
      title: "ML Foundations Radar",
      subtitle: "ICML · ICLR · NeurIPS",
      url: "https://mehtama1234.github.io/conference-publications-pages/trends.html",
      badge: "ML Core",
      keywords: "ml foundations icml iclr neurips reasoning llm scaling"
    },
    {
      title: "Computer Vision Radar",
      subtitle: "CVPR · ICCV · ECCV",
      url: "https://mehtama1234.github.io/cvpr-2026-site/cv-trends-radar.html",
      badge: "Vision",
      keywords: "computer vision cvpr iccv eccv 3d video multimodal"
    },
    {
      title: "Speech & Audio Radar",
      subtitle: "ICASSP · INTERSPEECH",
      url: "https://mehtama1234.github.io/speech-conferences-2026/trends.html",
      badge: "Speech",
      keywords: "speech audio icassp interspeech voice asr tts codec"
    },
    {
      title: "Graphics & Spatial Radar",
      subtitle: "SIGGRAPH · Spatial Computing",
      url: "https://mehtama1234.github.io/siggraph-2026-analysis/siggraph-trends-radar.html",
      badge: "Graphics",
      keywords: "graphics siggraph rendering gaussian splatting physics simulation"
    },
    {
      title: "RecSys & Data Mining Radar",
      subtitle: "KDD · RecSys · WSDM",
      url: "https://mehtama1234.github.io/recsys-kdd-research/trends.html",
      badge: "RecSys",
      keywords: "recsys kdd wsdm ranking retrieval recommendation data mining"
    }
  ];

  var KINETICOS_NORTH_STAR = [
    {
      title: "KineticOS Platform Overview",
      subtitle: "North Star physical-AI operating system architecture",
      url: "https://mehtama1234.github.io/robotics-2025-site/platform/index.html",
      badge: "KineticOS",
      keywords: "kineticos platform north star overview robotics os"
    },
    {
      title: "KineticOS Assurance & Safety Gate",
      subtitle: "Deterministic verification, CBF envelopes & safety contracts",
      url: "https://mehtama1234.github.io/robotics-2025-site/platform/assurance.html",
      badge: "Assurance",
      keywords: "kineticos assurance safety verification gate contract"
    },
    {
      title: "KineticOS Data Flywheel",
      subtitle: "Teleop, fleet telemetry & closed-loop policy improvement",
      url: "https://mehtama1234.github.io/robotics-2025-site/platform/flywheel.html",
      badge: "Flywheel",
      keywords: "kineticos flywheel data telemetry loop training"
    },
    {
      title: "KineticOS Deal Desk & Unit Economics",
      subtitle: "Deployment ROI, SLA pricing & commercial TCO model",
      url: "https://mehtama1234.github.io/robotics-2025-site/platform/deal-desk.html",
      badge: "Deal Desk",
      keywords: "kineticos deal desk economics roi pricing commercial"
    },
    {
      title: "KineticOS Interactive Fleet Simulator",
      subtitle: "Live scenario simulator for fleet throughput & reliability",
      url: "https://mehtama1234.github.io/robotics-2025-site/platform/simulator.html",
      badge: "Simulator",
      keywords: "kineticos simulator fleet interactive sandbox"
    }
  ];

  var CSS = [
    ":root{--sd-bg:#fbf7f0;--sd-surface:#f3ece1;--sd-accent:#9a4a22;--sd-ink:#2b2622;--sd-muted:#6c6158;--sd-border:rgba(43,38,34,.15);--sd-shadow:0 18px 48px rgba(43,38,34,.22);--sd-backdrop:rgba(28,24,21,.48);--sd-hover:rgba(154,74,34,.11);--sd-kbd-bg:#efe6d9;}",
    "@media (prefers-color-scheme:dark){:root{--sd-bg:#1e1a17;--sd-surface:#29231f;--sd-accent:#e08955;--sd-ink:#f5efe6;--sd-muted:#b5a89d;--sd-border:rgba(245,239,230,.15);--sd-shadow:0 20px 54px rgba(0,0,0,.55);--sd-backdrop:rgba(10,8,7,.68);--sd-hover:rgba(224,137,85,.16);--sd-kbd-bg:#332c27;}}",
    "[data-theme='dark'],.dark{--sd-bg:#1e1a17;--sd-surface:#29231f;--sd-accent:#e08955;--sd-ink:#f5efe6;--sd-muted:#b5a89d;--sd-border:rgba(245,239,230,.15);--sd-shadow:0 20px 54px rgba(0,0,0,.55);--sd-backdrop:rgba(10,8,7,.68);--sd-hover:rgba(224,137,85,.16);--sd-kbd-bg:#332c27;}",
    ".sd-cmd-pill{position:fixed;right:18px;bottom:18px;z-index:2147483000;display:inline-flex;align-items:center;gap:8px;padding:8px 13px;border-radius:999px;border:1px solid var(--sd-border);background:var(--sd-bg);color:var(--sd-ink);font:500 12.5px/1.1 -apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,sans-serif;box-shadow:0 6px 20px rgba(43,38,34,.16);cursor:pointer;transition:transform .14s ease,border-color .14s ease,background .14s ease;backdrop-filter:blur(8px);}",
    ".sd-cmd-pill:hover{transform:translateY(-1px);border-color:var(--sd-accent);background:var(--sd-surface);}",
    ".sd-cmd-pill:focus-visible{outline:2px solid var(--sd-accent);outline-offset:2px;}",
    ".sd-cmd-pill-dot{width:7px;height:7px;border-radius:50%;background:var(--sd-accent);flex-shrink:0;}",
    ".sd-cmd-pill kbd{font:600 11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;padding:2px 6px;border-radius:5px;background:var(--sd-kbd-bg);border:1px solid var(--sd-border);color:var(--sd-ink);}",
    ".sd-cmd-backdrop{position:fixed;inset:0;z-index:2147483001;background:var(--sd-backdrop);display:none;align-items:flex-start;justify-content:center;padding:min(11vh,84px) 16px 24px;backdrop-filter:blur(3px);}",
    ".sd-cmd-backdrop.open{display:flex;}",
    ".sd-cmd-dialog{width:100%;max-width:640px;max-height:min(76vh,620px);display:flex;flex-direction:column;background:var(--sd-bg);color:var(--sd-ink);border:1px solid var(--sd-border);border-radius:14px;box-shadow:var(--sd-shadow);overflow:hidden;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,sans-serif;}",
    ".sd-cmd-head{display:flex;align-items:center;gap:10px;padding:12px 15px;background:var(--sd-surface);border-bottom:1px solid var(--sd-border);}",
    ".sd-cmd-slash{font:700 13px/1 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--sd-accent);padding:4px 7px;border-radius:6px;background:var(--sd-bg);border:1px solid var(--sd-border);}",
    ".sd-cmd-input{flex:1;min-width:0;border:0;background:transparent;color:var(--sd-ink);font:500 15px/1.35 -apple-system,BlinkMacSystemFont,'Segoe UI',system-ui,sans-serif;outline:none;}",
    ".sd-cmd-input::placeholder{color:var(--sd-muted);}",
    ".sd-cmd-close{border:1px solid var(--sd-border);background:var(--sd-bg);color:var(--sd-muted);border-radius:6px;padding:4px 8px;font:600 11px/1 ui-monospace,SFMono-Regular,Menlo,monospace;cursor:pointer;}",
    ".sd-cmd-close:hover{color:var(--sd-ink);border-color:var(--sd-accent);}",
    ".sd-cmd-list{overflow-y:auto;padding:8px 10px 12px;flex:1;}",
    ".sd-cmd-group{font:700 10.5px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--sd-muted);padding:10px 8px 5px;}",
    ".sd-cmd-item{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;text-align:left;padding:9px 10px;border-radius:9px;border:1px solid transparent;background:transparent;color:var(--sd-ink);text-decoration:none;cursor:pointer;box-sizing:border-box;transition:background .1s ease,border-color .1s ease;}",
    ".sd-cmd-item:hover,.sd-cmd-item.active{background:var(--sd-hover);border-color:rgba(154,74,34,.28);text-decoration:none;}",
    ".sd-cmd-item-main{min-width:0;display:flex;flex-direction:column;gap:2px;}",
    ".sd-cmd-item-title{font-size:13.5px;font-weight:600;color:var(--sd-ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}",
    ".sd-cmd-item-sub{font-size:12px;color:var(--sd-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}",
    ".sd-cmd-badge{flex-shrink:0;font:600 10.5px/1 ui-monospace,SFMono-Regular,Menlo,monospace;padding:4px 7px;border-radius:999px;background:var(--sd-surface);border:1px solid var(--sd-border);color:var(--sd-accent);}",
    ".sd-cmd-empty{padding:26px 14px;text-align:center;color:var(--sd-muted);font-size:13.5px;}",
    ".sd-cmd-foot{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;padding:8px 14px;background:var(--sd-surface);border-top:1px solid var(--sd-border);font:500 11.5px/1.2 ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--sd-muted);}",
    ".sd-cmd-foot kbd{padding:1px 5px;border-radius:4px;background:var(--sd-kbd-bg);border:1px solid var(--sd-border);color:var(--sd-ink);}",
    "@media (max-width:560px){.sd-cmd-pill{right:12px;bottom:12px;padding:7px 11px;font-size:12px;}}"
  ].join("\n");

  function injectStyles() {
    if (document.getElementById("sd-ux-v2-palette-style")) return;
    var style = document.createElement("style");
    style.id = "sd-ux-v2-palette-style";
    style.textContent = CSS;
    (document.head || document.documentElement).appendChild(style);
  }

  function isTypingTarget(el) {
    if (!el) return false;
    var tag = (el.tagName || "").toUpperCase();
    if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return true;
    if (el.isContentEditable) return true;
    return false;
  }

  function buildCatalog() {
    var repoKey = detectRepoKey();
    var groups = [];
    if (repoKey && LOCAL_PAGES[repoKey]) {
      groups.push({ label: "This Repository", items: LOCAL_PAGES[repoKey] });
    }
    groups.push({ label: "6-Domain Signal Desk Radars", items: SIX_DOMAIN_RADARS });
    groups.push({ label: "KineticOS Platform North Star", items: KINETICOS_NORTH_STAR });
    return groups;
  }

  function mount() {
    injectStyles();
    var catalog = buildCatalog();

    // Trigger pill
    var pill = document.createElement("button");
    pill.type = "button";
    pill.className = "sd-cmd-pill";
    pill.setAttribute("aria-label", "Open 6-Domain Signal Desk Command Palette");
    pill.setAttribute("aria-haspopup", "dialog");
    pill.innerHTML = '<span class="sd-cmd-pill-dot" aria-hidden="true"></span><span>Press</span><kbd>/</kbd><span>· 6-Domain OS</span>';

    // Modal backdrop & dialog
    var backdrop = document.createElement("div");
    backdrop.className = "sd-cmd-backdrop";
    backdrop.setAttribute("role", "dialog");
    backdrop.setAttribute("aria-modal", "true");
    backdrop.setAttribute("aria-label", "Signal Desk 6-Domain Command Palette");

    var dialog = document.createElement("div");
    dialog.className = "sd-cmd-dialog";

    var head = document.createElement("div");
    head.className = "sd-cmd-head";

    var slashBadge = document.createElement("span");
    slashBadge.className = "sd-cmd-slash";
    slashBadge.textContent = "/";

    var input = document.createElement("input");
    input.type = "search";
    input.className = "sd-cmd-input";
    input.placeholder = "Jump to any of 6 domain radars, KineticOS North Star, or local page…";
    input.setAttribute("autocomplete", "off");
    input.setAttribute("spellcheck", "false");

    var closeBtn = document.createElement("button");
    closeBtn.type = "button";
    closeBtn.className = "sd-cmd-close";
    closeBtn.textContent = "ESC";
    closeBtn.setAttribute("aria-label", "Close command palette");

    head.appendChild(slashBadge);
    head.appendChild(input);
    head.appendChild(closeBtn);

    var list = document.createElement("div");
    list.className = "sd-cmd-list";
    list.setAttribute("role", "listbox");

    var foot = document.createElement("div");
    foot.className = "sd-cmd-foot";
    foot.innerHTML = '<span>Signal Desk UX Kit v2 · North Star Bridge</span><span><kbd>↑</kbd><kbd>↓</kbd> Move · <kbd>↵</kbd> Open · <kbd>⌘K</kbd> / <kbd>/</kbd></span>';

    dialog.appendChild(head);
    dialog.appendChild(list);
    dialog.appendChild(foot);
    backdrop.appendChild(dialog);

    document.body.appendChild(pill);
    document.body.appendChild(backdrop);

    var visibleLinks = [];
    var activeIndex = 0;
    var lastFocused = null;

    function updateActive(idx) {
      if (!visibleLinks.length) {
        activeIndex = -1;
        return;
      }
      activeIndex = (idx + visibleLinks.length) % visibleLinks.length;
      for (var i = 0; i < visibleLinks.length; i++) {
        var isAct = i === activeIndex;
        visibleLinks[i].classList.toggle("active", isAct);
        visibleLinks[i].setAttribute("aria-selected", isAct ? "true" : "false");
        if (isAct && typeof visibleLinks[i].scrollIntoView === "function") {
          visibleLinks[i].scrollIntoView({ block: "nearest" });
        }
      }
    }

    function render(query) {
      var q = (query || "").trim().toLowerCase();
      var tokens = q ? q.split(/\s+/) : [];
      list.textContent = "";
      visibleLinks = [];

      catalog.forEach(function (group) {
        var matched = group.items.filter(function (item) {
          if (!tokens.length) return true;
          var haystack = (group.label + " " + item.title + " " + item.subtitle + " " + item.badge + " " + (item.keywords || "")).toLowerCase();
          return tokens.every(function (t) { return haystack.indexOf(t) !== -1; });
        });
        if (!matched.length) return;

        var gEl = document.createElement("div");
        gEl.className = "sd-cmd-group";
        gEl.textContent = group.label;
        list.appendChild(gEl);

        matched.forEach(function (item) {
          var a = document.createElement("a");
          a.className = "sd-cmd-item";
          a.href = item.url;
          a.setAttribute("role", "option");

          var main = document.createElement("span");
          main.className = "sd-cmd-item-main";

          var titleEl = document.createElement("span");
          titleEl.className = "sd-cmd-item-title";
          titleEl.textContent = item.title;

          var subEl = document.createElement("span");
          subEl.className = "sd-cmd-item-sub";
          subEl.textContent = item.subtitle;

          var badgeEl = document.createElement("span");
          badgeEl.className = "sd-cmd-badge";
          badgeEl.textContent = item.badge;

          main.appendChild(titleEl);
          main.appendChild(subEl);
          a.appendChild(main);
          a.appendChild(badgeEl);

          var itemIdx = visibleLinks.length;
          a.addEventListener("mouseenter", function () {
            updateActive(itemIdx);
          });
          a.addEventListener("click", function () {
            close();
          });

          list.appendChild(a);
          visibleLinks.push(a);
        });
      });

      if (!visibleLinks.length) {
        var empty = document.createElement("div");
        empty.className = "sd-cmd-empty";
        empty.textContent = 'No matching Signal Desk destinations for "' + query + '".';
        list.appendChild(empty);
        activeIndex = -1;
      } else {
        updateActive(0);
      }
    }

    function open() {
      if (backdrop.classList.contains("open")) return;
      lastFocused = document.activeElement;
      backdrop.classList.add("open");
      input.value = "";
      render("");
      setTimeout(function () { input.focus(); }, 0);
    }

    function close() {
      if (!backdrop.classList.contains("open")) return;
      backdrop.classList.remove("open");
      if (lastFocused && typeof lastFocused.focus === "function") {
        lastFocused.focus();
      }
    }

    pill.addEventListener("click", open);
    closeBtn.addEventListener("click", close);
    backdrop.addEventListener("click", function (e) {
      if (e.target === backdrop) close();
    });

    input.addEventListener("input", function () {
      render(input.value);
    });

    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        updateActive(activeIndex + 1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        updateActive(activeIndex - 1);
      } else if (e.key === "Enter" && activeIndex >= 0 && visibleLinks[activeIndex]) {
        e.preventDefault();
        var href = visibleLinks[activeIndex].href;
        if (e.metaKey || e.ctrlKey) {
          window.open(href, "_blank", "noopener,noreferrer");
        } else {
          window.location.href = href;
        }
        close();
      } else if (e.key === "Escape") {
        e.preventDefault();
        close();
      }
    });

    document.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && (e.key === "k" || e.key === "K")) {
        e.preventDefault();
        if (backdrop.classList.contains("open")) close();
        else open();
        return;
      }
      if (e.key === "/" && !e.metaKey && !e.ctrlKey && !e.altKey && !isTypingTarget(document.activeElement)) {
        e.preventDefault();
        open();
        return;
      }
      if (e.key === "Escape" && backdrop.classList.contains("open")) {
        e.preventDefault();
        close();
      }
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
