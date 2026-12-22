/* Recall-first transfer practice and Meaning-Review workflow for publish/review.html */
(function () {
  var dataEl = document.getElementById("mml-packets-data");
  var root = document.getElementById("review-root");
  if (!dataEl || !root) return;

  var packets = JSON.parse(dataEl.textContent);
  var state = {};
  var STORAGE_KEY = "speech-atlas-meaning-review-v1";
  try {
    state = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
  } catch (e) {
    state = {};
  }

  function save() {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); } catch (e) {}
    updateSummary();
  }

  function updateSummary() {
    var accepted = 0, revised = 0, rejected = 0;
    packets.forEach(function (p) {
      var d = (state[p.id] || {}).decision;
      if (d === "accept") accepted++;
      else if (d === "revise") revised++;
      else if (d === "reject") rejected++;
    });
    var el = document.getElementById("rv-summary");
    if (el) {
      el.textContent = "Reviewed " + (accepted + revised + rejected) + " of " + packets.length +
        " (" + accepted + " accept, " + revised + " revise, " + rejected + " reject).";
    }
  }

  function esc(s) {
    return String(s || "").replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  packets.forEach(function (p, idx) {
    var cur = state[p.id] || { recall: "", decision: "", note: "", unlocked: false };
    var card = document.createElement("article");
    card.className = "card";
    card.style.marginBottom = "18px";
    card.innerHTML =
      '<p class="rs-k">Packet ' + (idx + 1) + ' of ' + packets.length + ' · ' + esc(p.why_ladder.fundamental_limit.replace(/_/g, " ")) + ' · ' + esc(p.review_status) + '</p>' +
      '<h3>' + esc(p.title) + '</h3>' +
      '<p><b>Transfer puzzle.</b> ' + esc(p.mml.layer_2.transfer_puzzle) + '</p>' +
      '<label style="display:block;margin:10px 0 4px;font-weight:600">Your answer (write at least 15 characters before opening the rubric)</label>' +
      '<textarea data-recall rows="3" style="width:100%;padding:8px;font:inherit;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)">' + esc(cur.recall) + '</textarea>' +
      '<div style="margin-top:8px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">' +
      '<button type="button" class="ck-btn pri" data-unlock>' + (cur.unlocked ? "Hide rubric" : "Check answer & open rubric") + '</button>' +
      '<span class="sp-note" data-hint></span></div>' +
      '<div data-rubric style="margin-top:12px;' + (cur.unlocked ? "" : "display:none") + '">' +
      '<p><b>Strong.</b> ' + esc(p.mml.layer_2.rubric.strong) + '</p>' +
      '<p><b>Partial.</b> ' + esc(p.mml.layer_2.rubric.partial) + '</p>' +
      '<p><b>Misconception.</b> ' + esc(p.mml.layer_2.rubric.misconception) + '</p>' +
      '<p><b>Disproof test.</b> ' + esc(p.why_ladder.disproof_test) + '</p>' +
      '<div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap;align-items:center">' +
      '<b>Meaning review:</b>' +
      '<button type="button" class="ck-btn" data-dec="accept">Accept</button>' +
      '<button type="button" class="ck-btn" data-dec="revise">Revise</button>' +
      '<button type="button" class="ck-btn" data-dec="reject">Reject</button>' +
      '<span class="sp-note" data-dec-status>' + (cur.decision ? "Marked: " + cur.decision : "Pending") + '</span></div>' +
      '<input type="text" data-note placeholder="Optional reviewer note..." value="' + esc(cur.note) + '" style="margin-top:8px;width:100%;padding:6px 8px;font:inherit;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--ink)">' +
      '</div>';

    var ta = card.querySelector("[data-recall]");
    var btn = card.querySelector("[data-unlock]");
    var hint = card.querySelector("[data-hint]");
    var rub = card.querySelector("[data-rubric]");
    var st = card.querySelector("[data-dec-status]");
    var note = card.querySelector("[data-note]");

    ta.addEventListener("input", function () {
      cur.recall = ta.value;
      state[p.id] = cur;
      save();
    });
    btn.addEventListener("click", function () {
      if (!cur.unlocked && (ta.value || "").trim().length < 15) {
        hint.textContent = "Write a brief attempt first (recall-first rule: >= 15 chars).";
        return;
      }
      hint.textContent = "";
      cur.unlocked = !cur.unlocked;
      rub.style.display = cur.unlocked ? "" : "none";
      btn.textContent = cur.unlocked ? "Hide rubric" : "Check answer & open rubric";
      state[p.id] = cur;
      save();
    });
    card.querySelectorAll("[data-dec]").forEach(function (db) {
      db.addEventListener("click", function () {
        cur.decision = db.getAttribute("data-dec");
        st.textContent = "Marked: " + cur.decision;
        state[p.id] = cur;
        save();
      });
    });
    note.addEventListener("input", function () {
      cur.note = note.value;
      state[p.id] = cur;
      save();
    });

    root.appendChild(card);
  });

  var exportBtn = document.getElementById("rv-export");
  if (exportBtn) {
    exportBtn.addEventListener("click", function () {
      var payload = {
        schema_version: "1.0",
        exported_at: new Date().toISOString(),
        decisions: packets.map(function (p) {
          var s = state[p.id] || {};
          return {
            packet_id: p.id,
            decision: s.decision || "pending",
            reviewer_note: s.note || "",
            recall_attempt_chars: (s.recall || "").trim().length
          };
        })
      };
      var blob = new Blob([JSON.stringify(payload, null, 2) + "\n"], { type: "application/json" });
      var a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = "meaning-review-decisions.json";
      a.click();
    });
  }

  updateSummary();
})();
