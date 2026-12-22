/* Interactive zero-dependency simulators for publish/workbench.html */
(function () {
  function $(id) { return document.getElementById(id); }

  /* 1. Voice-Agent Latency & Cost Waterfall */
  var PRESETS = {
    cascaded: [90, 280, 180, 260, 110, 0.055],
    hybrid:   [90, 220, 90, 240, 110, 0.095],
    edge:     [15, 180, 110, 160, 75, 0.005],
    s2s:      [90, 60, 40, 190, 50, 0.24],
    hearing:  [2, 0, 3, 0, 4, 0.0]
  };
  var IDS = ["wb-net", "wb-vad", "wb-stt", "wb-llm", "wb-tts"];
  var COLORS = ["#5c6f7e", "#c46d3b", "#2e6f5e", "#3d5a80", "#8b4a6b"];

  function updateLatency() {
    var vals = IDS.map(function (id) { return Number($(id).value); });
    var total = vals.reduce(function (a, b) { return a + b; }, 0);
    IDS.forEach(function (id, i) { $(id + "-v").textContent = vals[i] + " ms"; });
    $("wb-total").textContent = total + " ms";
    var verdict = total <= 10 ? "Safe for hearing-aid pass-through (under 10 ms)."
      : total <= 500 ? "Feels quick and conversational."
      : total <= 950 ? "Usable for support calls; pauses feel noticeable."
      : "Feels sluggish; callers may talk over the bot.";
    $("wb-verdict").textContent = verdict;
    var bar = $("wb-bar");
    bar.innerHTML = "";
    var denom = Math.max(total, 1);
    vals.forEach(function (v, i) {
      if (v <= 0) return;
      var seg = document.createElement("span");
      seg.style.width = ((v / denom) * 100).toFixed(1) + "%";
      seg.style.background = COLORS[i];
      seg.style.display = "inline-block";
      seg.style.height = "100%";
      seg.title = v + " ms";
      bar.appendChild(seg);
    });
    var rate = Number($("wb-cost").value);
    $("wb-cost-v").textContent = "$" + rate.toFixed(3) + "/min";
    $("wb-cost-1k").textContent = "$" + (rate * 1000).toFixed(0);
  }

  if ($("wb-net")) {
    IDS.concat(["wb-cost"]).forEach(function (id) { $(id).addEventListener("input", updateLatency); });
    document.querySelectorAll("[data-preset]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var p = PRESETS[btn.getAttribute("data-preset")];
        if (!p) return;
        IDS.forEach(function (id, i) { $(id).value = p[i]; });
        $("wb-cost").value = p[5];
        updateLatency();
      });
    });
    updateLatency();
  }

  /* 2. Codec Frame-Rate & Token Budget */
  function updateCodec() {
    var hz = Number($("wb-hz").value);
    var cb = Number($("wb-cb").value);
    var bits = Number($("wb-bits").value);
    $("wb-hz-v").textContent = hz.toFixed(1) + " Hz";
    $("wb-cb-v").textContent = cb + " codebooks";
    $("wb-bits-v").textContent = bits + " bits";
    var kbps = (hz * cb * bits) / 1000;
    var tpm = Math.round(hz * cb * 60);
    $("wb-kbps").textContent = kbps.toFixed(2) + " kbps";
    $("wb-tpm").textContent = tpm.toLocaleString() + " tokens/min";
    $("wb-10m").textContent = (tpm * 10).toLocaleString() + " tokens";
  }
  if ($("wb-hz")) {
    ["wb-hz", "wb-cb", "wb-bits"].forEach(function (id) { $(id).addEventListener("input", updateCodec); });
    updateCodec();
  }

  /* 3. Subgroup Fairness & Codec-Shift Calibration */
  function updateFairness() {
    var share = Number($("wb-share").value) / 100;
    var minErr = Number($("wb-minerr").value);
    var majErr = 3.5;
    var pooled = (1 - share) * majErr + share * minErr;
    var ratio = minErr / majErr;
    $("wb-share-v").textContent = Math.round(share * 100) + "%";
    $("wb-minerr-v").textContent = minErr.toFixed(1) + "%";
    $("wb-pooled").textContent = pooled.toFixed(1) + "%";
    $("wb-ratio").textContent = ratio.toFixed(1) + "x";
  }
  if ($("wb-share")) {
    ["wb-share", "wb-minerr"].forEach(function (id) { $(id).addEventListener("input", updateFairness); });
    updateFairness();
  }
})();
