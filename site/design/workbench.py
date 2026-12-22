"""Words and interactive simulator shells for publish/workbench.html.

Prose follows clarity_audit.py rules: plain words, at most 20 words per sentence.
"""

_LATENCY_HTML = """
<div class="card" style="margin-top:12px">
  <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:14px">
    <button type="button" class="ck-btn" data-preset="cascaded">Cascaded (920 ms)</button>
    <button type="button" class="ck-btn" data-preset="hybrid">Hybrid (750 ms)</button>
    <button type="button" class="ck-btn" data-preset="edge">On-device (540 ms)</button>
    <button type="button" class="ck-btn" data-preset="s2s">Native S2S (430 ms)</button>
    <button type="button" class="ck-btn" data-preset="hearing">Hearing aid (9 ms)</button>
  </div>
  <div id="wb-bar" style="height:26px;border-radius:6px;overflow:hidden;background:var(--line);margin-bottom:12px;display:flex"></div>
  <p><b>Total time to first audio:</b> <span id="wb-total">920 ms</span>. <span id="wb-verdict"></span></p>
  <p><b>Cost per 1,000 minutes:</b> <span id="wb-cost-1k">$55</span> (<span id="wb-cost-v">$0.055/min</span>).</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-top:12px">
    <label>Capture &amp; network: <b id="wb-net-v">90 ms</b><input id="wb-net" type="range" min="0" max="250" step="1" value="90" style="width:100%"></label>
    <label>Turn / VAD wait: <b id="wb-vad-v">280 ms</b><input id="wb-vad" type="range" min="0" max="1200" step="10" value="280" style="width:100%"></label>
    <label>STT / encode: <b id="wb-stt-v">180 ms</b><input id="wb-stt" type="range" min="0" max="500" step="5" value="180" style="width:100%"></label>
    <label>Reasoning TTFT: <b id="wb-llm-v">260 ms</b><input id="wb-llm" type="range" min="0" max="800" step="10" value="260" style="width:100%"></label>
    <label>TTS / decode: <b id="wb-tts-v">110 ms</b><input id="wb-tts" type="range" min="0" max="400" step="5" value="110" style="width:100%"></label>
    <label>Blended $/min: <input id="wb-cost" type="range" min="0" max="0.40" step="0.005" value="0.055" style="width:100%"></label>
  </div>
</div>
"""

_CODEC_HTML = """
<div class="card" style="margin-top:12px">
  <p><b>Bitrate:</b> <span id="wb-kbps">1.00 kbps</span> · <b>Rate:</b> <span id="wb-tpm">6,000 tokens/min</span> · <b>10-min call:</b> <span id="wb-10m">60,000 tokens</span>.</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin-top:12px">
    <label>Frame rate: <b id="wb-hz-v">12.5 Hz</b><input id="wb-hz" type="range" min="12.5" max="75" step="12.5" value="12.5" style="width:100%"></label>
    <label>RVQ codebooks: <b id="wb-cb-v">8 codebooks</b><input id="wb-cb" type="range" min="1" max="16" step="1" value="8" style="width:100%"></label>
    <label>Bits per token: <b id="wb-bits-v">10 bits</b><input id="wb-bits" type="range" min="8" max="12" step="1" value="10" style="width:100%"></label>
  </div>
</div>
"""

_FAIRNESS_HTML = """
<div class="card" style="margin-top:12px">
  <p><b>Pooled headline error:</b> <span id="wb-pooled">6.5%</span> · <b>Disparity vs. 3.5% standard group:</b> <span id="wb-ratio">6.7x</span>.</p>
  <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin-top:12px">
    <label>Minority group share: <b id="wb-share-v">15%</b><input id="wb-share" type="range" min="5" max="50" step="1" value="15" style="width:100%"></label>
    <label>Minority error rate: <b id="wb-minerr-v">23.3%</b><input id="wb-minerr" type="range" min="5" max="40" step="0.5" value="23.3" style="width:100%"></label>
  </div>
</div>
"""

WORKBENCH_PAGE = {
    "question": "What happens when you actually turn the knobs on a speech system?",
    "answer": "Three live simulators let you feel latency, codec budgets, and subgroup fairness directly.",
    "lede": "Every slider runs locally in your browser with no external calls. Move one knob and watch the trade-off shift.",
    "cards": [
        {"label": "Simulators", "value": "3", "note": "latency, codecs, fairness"},
        {"label": "Presets", "value": "5", "note": "cloud, edge, hearing aid"},
        {"label": "External calls", "value": "0", "note": "runs offline in browser"},
        {"label": "Lab match", "value": "100%", "note": "same formulas as lab/"},
    ],
    "context": [
        {"label": "Script", "value": "publish/workbench.js"},
        {"label": "Formulas", "value": "exact matches to lab/run_speech_lab.py"},
        {"label": "Presets", "value": "from data/speech-architectures.json"},
        {"label": "Rule", "value": "illustrative engineering math, not vendor load tests"},
    ],
    "sections": [
        {
            "eyebrow": "Simulator 1 · Delay & cost",
            "heading": "Test how each pipeline hop drives total turn delay and call cost",
            "blocks": [
                {"type": "p", "text": "Pick a topology preset or drag any stage slider below."},
                {"type": "p", "text": "Notice how silence timers and network hops quickly push cascaded stacks near one second."},
                {"type": "raw", "html": _LATENCY_HTML},
            ],
        },
        {
            "eyebrow": "Simulator 2 · Codec token budget",
            "heading": "See why audio LLMs race from 75 Hz codecs down to 12.5 Hz",
            "blocks": [
                {"type": "p", "text": "Bitrate equals frame rate times codebooks times bits per token."},
                {"type": "p", "text": "Watch a ten-minute conversation shrink from 360,000 tokens to 60,000 tokens at 12.5 Hz."},
                {"type": "raw", "html": _CODEC_HTML},
            ],
        },
        {
            "eyebrow": "Simulator 3 · Subgroup fairness",
            "heading": "Watch a small minority share hide severe errors inside one pooled average",
            "blocks": [
                {"type": "p", "text": "Hold the standard group fixed at 3.5% error and move the minority sliders."},
                {"type": "p", "text": "Even a 23.3% minority error rate hides inside a 6.5% average at 15% share."},
                {"type": "raw", "html": _FAIRNESS_HTML},
            ],
        },
    ],
    "source": "Formulas match `lab/run_speech_lab.py` and presets match `data/speech-architectures.json`.",
    "close": "Once you feel the trade-offs, test your mental model. <i>Open the recall-first review page next.</i>",
}
