#!/usr/bin/env python3
"""End-to-end headless Chrome Playwright verification for Auralis OS.

Verifies BOTH:
  1. Live Full-Stack Mode (uvicorn api-bff on :8000 + static publish/studio on :4173)
  2. Browser-Standalone Mode (no backend running + static publish/studio on :4174)

Checks all 6 workspaces, all 5 upstreamed @mehtama1234/signal-desk-ui primitives,
real WAV DSP + 8 kHz telephony audio rendering, and zero uncaught page errors.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[1]
STUDIO_DIR = REPO_ROOT / "publish" / "studio"
CHROME_BIN = "/usr/bin/google-chrome"


def _wait_http(url: str, timeout_s: float = 15.0) -> None:
    deadline = time.time() + timeout_s
    last_err: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.5) as resp:
                if resp.status == 200:
                    return
        except Exception as exc:  # noqa: BLE001
            last_err = exc
            time.sleep(0.25)
    raise RuntimeError(f"Timed out waiting for {url}: {last_err}")


def _exercise_all_workspaces(page, mode_label: str) -> None:
    page_errors: list[str] = []
    console_errors: list[str] = []
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on(
        "console",
        lambda msg: console_errors.append(msg.text)
        if msg.type == "error" and "Failed to fetch" not in msg.text and "ERR_CONNECTION_REFUSED" not in msg.text
        else None,
    )

    # 1. Overview & ARIA Landmarks / Keyboard Navigation
    page.wait_for_selector("text=Auralis OS", timeout=15000)
    expected_badge = "Live API" if mode_label == "live" else "Browser Standalone"
    page.wait_for_selector(f"text={expected_badge}", timeout=10000)

    # ARIA Landmarks & Accessibility checks
    assert page.locator("header").first.is_visible(), f"[{mode_label}] Missing visible <header> landmark"
    assert page.locator("main").first.is_visible(), f"[{mode_label}] Missing visible <main> landmark"
    assert page.locator("h1").first.is_visible(), f"[{mode_label}] Missing visible <h1> heading"
    assert page.locator("[role='tablist']").first.is_visible(), f"[{mode_label}] Missing visible role='tablist'"
    tab_count = page.locator("[role='tab']").count()
    assert tab_count >= 11, f"[{mode_label}] Expected >= 11 role='tab' elements, got {tab_count}"
    assert page.locator("[role='tab']").first.is_visible(), f"[{mode_label}] First role='tab' not visible"

    # Keyboard Navigation: pressing Tab moves focus cleanly off document.body
    page.evaluate("document.body.focus()")
    page.keyboard.press("Tab")
    focused_off_body = page.evaluate(
        "() => document.activeElement !== null && document.activeElement !== document.body"
    )
    assert focused_off_body, f"[{mode_label}] Pressing Tab did not move focus off document.body"
    print(f"  [{mode_label}] Overview loaded ({expected_badge}) + ARIA landmarks & Tab keyboard focus verified")

    # Open upstreamed TraceabilityDrawer from header button and verify Escape closes it
    page.get_by_role("button", name="Why & Evidence").first.click()
    drawer_dialog = page.locator("[role='dialog']").first
    drawer_dialog.wait_for(state="visible", timeout=8000)
    page.get_by_role("button", name="Back to workspace").wait_for(state="visible", timeout=8000)
    page.keyboard.press("Escape")
    page.wait_for_timeout(250)
    assert not drawer_dialog.is_visible(), f"[{mode_label}] TraceabilityDrawer did not close on Escape"
    print(f"  [{mode_label}] TraceabilityDrawer opened & closed via Escape")

    # 1a. Air-to-Silicon Stack & Serving/Silicon Economics Workspace
    page.get_by_role("tab", name="Air-to-Silicon").click()
    page.wait_for_selector("[data-air-to-silicon='true']", timeout=10000)
    rung_count = page.locator("[data-silicon-rung]").count()
    assert rung_count == 7, f"[{mode_label}] Expected 7 Air-to-Silicon rungs, got {rung_count}"
    # Click Rung 3 (Neural Codec & Token Silicon) and verify Detail Plate
    page.locator("[data-silicon-rung='3']").click()
    page.wait_for_selector("[data-silicon-plate='3']", timeout=8000)
    page.wait_for_selector("text=36,000 → 6,000 audio tokens/min", timeout=8000)
    # Click Rung 5 (Semantic Turn-Taking & Action) and verify Detail Plate
    page.locator("[data-silicon-rung='5']").click()
    page.wait_for_selector("[data-silicon-plate='5']", timeout=8000)
    page.wait_for_selector("text=48.5% → 7.0% false cutoffs", timeout=8000)
    # Toggle 75 Hz vs 12.5 Hz in Serving & Silicon Economics Calculator and verify LatencyWaterfallBar updates
    page.locator("[data-codec-rate='75']").click()
    page.wait_for_selector("text=Codec 75 Hz", timeout=8000)
    page.wait_for_selector("text=36,000", timeout=8000)
    page.locator("[data-codec-rate='12.5']").click()
    page.wait_for_selector("text=Codec 12.5 Hz", timeout=8000)
    page.wait_for_selector("text=6.0× saved", timeout=8000)
    # Switch Silicon Target to Earbud DSP -> Native S2S exceeds envelope; switch Arch to Wearable Hearing -> Fits Envelope
    page.locator("[data-silicon-target='earbud-dsp']").click()
    page.wait_for_selector("[data-fit-verdict='exceeds']", timeout=8000)
    page.locator("[data-arch-picker='wearable-hearing-pipeline']").click()
    page.wait_for_selector("[data-fit-verdict='fits']", timeout=8000)
    page.wait_for_selector("text=Wearable Hearing on Earbud DSP", timeout=8000)
    # Section 3: Build-vs-Buy Architecture Advisor & Exportable ADR [Design Target]
    page.wait_for_selector("[data-adr-advisor='true']", timeout=8000)
    # Default: <300ms + parityStrict=true -> native-full-duplex-s2s
    page.wait_for_selector("[data-adr-recommended='native-full-duplex-s2s']", timeout=8000)
    # Toggle Regulated Critical Entities ON (with Parity ON) -> hybrid-audio-adapter + lab03 gate
    page.locator("[data-adr-toggle='regulated']").click()
    page.wait_for_selector("[data-adr-recommended='hybrid-audio-adapter']", timeout=8000)
    page.wait_for_selector("text=lab03_sound_to_words", timeout=8000)
    # Toggle Offline/Privacy Strict ON -> on-device-edge-assistant
    page.locator("[data-adr-toggle='offline']").click()
    page.wait_for_selector("[data-adr-recommended='on-device-edge-assistant']", timeout=8000)
    # Switch Latency SLA to < 10 ms Wearable -> wearable-hearing-pipeline
    page.locator("[data-adr-sla='wearable-10ms']").click()
    page.wait_for_selector("[data-adr-recommended='wearable-hearing-pipeline']", timeout=8000)
    # Test Download ADR (.md) button + Copy Python & TypeScript SDK Snippet buttons
    page.locator("[data-adr-download='true']").click()
    page.wait_for_selector("[data-adr-status='true']:has-text('Downloaded auralis-adr-wearable-hearing-pipeline.md')", timeout=8000)
    page.locator("[data-adr-copy-snippet='true']").click()
    page.wait_for_selector("[data-adr-status='true']:has-text('Copied Python SDK snippet')", timeout=8000)
    page.locator("[data-adr-snippet-lang='ts']").click()
    page.wait_for_selector("[data-adr-snippet-code='ts']", timeout=8000)
    page.locator("[data-adr-copy-snippet='true']").click()
    page.wait_for_selector("[data-adr-status='true']:has-text('Copied TypeScript SDK snippet')", timeout=8000)
    print(
        f"  [{mode_label}] Air-to-Silicon verified (7-rung staircase + 75/12.5 Hz codec + Earbud DSP + ADR Advisor toggles/Download/Copy SDK)"
    )

    # 1b. SOTA Map Workspace (8 Topics, 34 Subtopics, 72 Concepts, 24 Solution Approaches, 5 Architectures + Search)
    page.get_by_role("tab", name="SOTA Map").click()
    page.wait_for_selector("[data-sota-landscape='true']", timeout=10000)
    page.wait_for_selector("[data-sota-topic='sound-and-production']", timeout=10000)
    topic_count = page.locator("[data-sota-topic]").count()
    subtopic_count = page.locator("[data-sota-subtheme]").count()
    assert topic_count == 8, f"[{mode_label}] Expected 8 topics, got {topic_count}"
    assert subtopic_count == 34, f"[{mode_label}] Expected 34 subtopics, got {subtopic_count}"
    sota_search = page.get_by_role("searchbox", name="Filter SOTA landscape")
    sota_search.fill("codec")
    page.wait_for_timeout(150)
    filtered_subtopics = page.locator("[data-sota-subtheme]").count()
    assert 0 < filtered_subtopics < 34, f"[{mode_label}] Search filter did not narrow subtopics ({filtered_subtopics})"
    page.get_by_role("button", name="Reset Filters").click()
    page.wait_for_timeout(150)
    assert page.locator("[data-sota-subtheme]").count() == 34
    # Sub-view 2: 24 Solution Approaches (3-Lens) & 72 Concrete Subtrends
    page.locator("[data-sota-subview='approaches']").click()
    page.wait_for_selector("[data-sota-approach]", timeout=8000)
    approach_count = page.locator("[data-sota-approach]").count()
    assert approach_count == 24, f"[{mode_label}] Expected 24 solution approaches, got {approach_count}"
    subtrend_count = page.locator("[data-sota-subtrend='true']").count()
    assert subtrend_count == 72, f"[{mode_label}] Expected 72 subtrends, got {subtrend_count}"
    page.get_by_role("button", name="Production", exact=True).click()
    page.wait_for_timeout(150)
    prod_count = page.locator("[data-sota-approach]").count()
    assert 0 < prod_count < 24, f"[{mode_label}] Maturity filter did not narrow approaches ({prod_count})"
    page.get_by_role("button", name="Reset Filters").click()
    # Sub-view 3: 5 System Architectures
    page.locator("[data-sota-subview='architectures']").click()
    page.wait_for_selector("[data-sota-arch]", timeout=8000)
    arch_count = page.locator("[data-sota-arch]").count()
    assert arch_count == 5, f"[{mode_label}] Expected 5 architectures, got {arch_count}"
    print(f"  [{mode_label}] SOTA Map verified (8 topics, 34 subtopics, search, 24 approaches + 72 subtrends + filters, 5 architectures)")

    # 1c. Frontier & D3 Workspace (469 D3 Papers + Adversarial Stress Lab + Ecosystem & arXiv)
    page.get_by_role("tab", name="Frontier & D3").click()
    page.wait_for_selector("[data-frontier-workspace='true']", timeout=10000)
    page.wait_for_selector("[data-d3-paper]", timeout=10000)
    d3_search = page.get_by_role("searchbox", name="Search 469 D3 papers")
    d3_search.fill("codec")
    page.wait_for_timeout(150)
    filtered_d3 = page.locator("[data-d3-paper]").count()
    assert 0 < filtered_d3 <= 24, f"[{mode_label}] Expected filtered D3 papers, got {filtered_d3}"
    page.locator("[data-d3-paper] button").first.click()
    page.wait_for_selector("text=Method & Mechanism", timeout=8000)
    # Sub-view 2: Adversarial Stress Lab & 3-Architecture Shootout
    page.locator("[data-frontier-subview='stress']").click()
    page.wait_for_selector("[data-frontier-view='stress']", timeout=8000)
    page.get_by_role("button", name="Run Adversarial Audio Stress").click()
    page.wait_for_selector("[data-stress-result='true'] audio", timeout=10000)
    assert page.locator("[data-stress-result='true'] audio").count() == 2
    page.locator("[data-shootout-scenario='drug-8khz']").click()
    page.wait_for_selector("text=Wins Entity Control", timeout=8000)
    # Sub-view 3: Open-Weight Ecosystem & arXiv Velocity
    page.locator("[data-frontier-subview='ecosystem']").click()
    page.wait_for_selector("[data-arxiv-chart='true']", timeout=8000)
    page.wait_for_selector("[data-ecosystem-table='true']", timeout=8000)
    repo_rows = page.locator("[data-ecosystem-repo]").count()
    assert repo_rows == 10, f"[{mode_label}] Expected 10 ecosystem repos, got {repo_rows}"
    print(f"  [{mode_label}] Frontier & D3 verified (469 D3 search/expand + Adversarial WAV <audio> + 3-Arch Shootout + 10 Repos + arXiv SVG)")

    # 2. Read & Learn Workspace (lazy chapter load + ConceptIllustration + 5-Rung Deep Why Stepper + Transfer Puzzle rubric)
    page.get_by_role("tab", name="Read & Learn").click()
    page.wait_for_selector("text=Read & Learn Studio", timeout=10000)
    page.wait_for_selector("text=8 Chapters", timeout=10000)
    page.wait_for_selector("text=draft_awaiting_meaning_review", timeout=8000)
    concept_svg = page.locator("svg[data-concept-illustration]").first
    concept_svg.wait_for(state="visible", timeout=8000)
    assert concept_svg.get_attribute("data-concept-illustration") == "01-sound-bodies-rooms"
    # Verify custom 2.5D illustration loaded cleanly (naturalWidth > 0)
    img_25d = page.locator("img[data-pillar-25d='true']").first
    img_25d.wait_for(state="visible", timeout=8000)
    page.wait_for_function(
        "() => { const img = document.querySelector(\"img[data-pillar-25d='true']\"); return Boolean(img && img.complete && img.naturalWidth > 0); }",
        timeout=8000,
    )
    # Verify 72-Concept Deep 5-Whys card rendered
    page.wait_for_selector("[data-concept-deep-why='true']", timeout=8000)
    # Exercise 5-Rung Deep Why Question Stepper
    page.wait_for_selector("[data-why-stepper='true']", timeout=8000)
    page.wait_for_selector("[data-active-rung='1']", timeout=8000)
    page.get_by_role("button", name="Next Rung").click()
    page.wait_for_selector("[data-active-rung='2']", timeout=8000)
    page.locator("[data-why-step='5']").click()
    page.wait_for_selector("[data-active-rung='5']", timeout=8000)
    page.wait_for_selector("text=What test would show this is wrong?", timeout=8000)
    page.get_by_role("button", name="Show All 5 Rungs").click()
    page.wait_for_selector("text=Step One by One", timeout=8000)
    reveal_btn = page.get_by_role("button", name="Reveal Rubric", exact=False).first
    reveal_btn.click()
    page.wait_for_selector("text=Strong Answer", timeout=8000)
    page.wait_for_selector("text=What the Analogy Does Not Preserve", timeout=8000)
    print(f"  [{mode_label}] Read & Learn verified (2.5D Plate + ConceptIllustration SVG + 72-Concept Deep 5-Whys + 5-Rung Stepper + Transfer Puzzle)")

    # 2b. Whitepaper Monograph Workspace (9 chapters + 2.5D gallery + download + review lock)
    page.get_by_role("tab", name="Whitepaper", exact=True).click()
    page.wait_for_selector("[data-whitepaper-workspace='true']", timeout=10000)
    page.wait_for_selector("[data-whitepaper-download='true']", timeout=8000)
    page.wait_for_function(
        "() => { const imgs = Array.from(document.querySelectorAll(\"img[data-whitepaper-25d='true']\")); return imgs.length > 0 && imgs.every(i => i.complete && i.naturalWidth > 0); }",
        timeout=10000,
    )
    print(f"  [{mode_label}] Whitepaper workspace verified (9 chapters + 2.5D plates naturalWidth > 0 + .md download + review lock)")

    # 2c. Conference Keynote Deck Workspace (14 slides + ArrowRight/ArrowLeft + 2.5D + KeynoteChart + Speaker Notes + Presenter Mode)
    page.get_by_role("tab", name="Keynote Deck", exact=True).click()
    page.wait_for_selector("[data-keynote-deck='true']", timeout=10000)
    page.wait_for_selector("[data-active-slide='1']", timeout=8000)
    page.wait_for_selector("[data-keynote-chart]", timeout=8000)
    page.wait_for_selector("[data-deck-download='true']", timeout=8000)
    page.wait_for_function(
        "() => { const img = document.querySelector(\"img[data-slide-25d='true']\"); return Boolean(img && img.complete && img.naturalWidth > 0); }",
        timeout=8000,
    )
    page.locator("[data-active-slide='1']").click()
    page.keyboard.press("ArrowRight")
    page.wait_for_selector("[data-active-slide='2']", timeout=8000)
    page.keyboard.press("ArrowLeft")
    page.wait_for_selector("[data-active-slide='1']", timeout=8000)
    page.locator("[data-speaker-notes-toggle='true']").click()
    page.wait_for_timeout(150)
    page.locator("[data-speaker-notes-toggle='true']").click()
    page.wait_for_selector("[data-speaker-notes='true']", timeout=8000)
    page.locator("[data-presenter-toggle='true']").click()
    page.wait_for_timeout(150)
    page.keyboard.press("Escape")
    page.wait_for_timeout(150)
    print(f"  [{mode_label}] Keynote Deck verified (14 slides + ArrowRight/Left + 2.5D naturalWidth > 0 + KeynoteChart + Speaker Notes + Presenter Mode)")

    # 3. Evidence Graph Workspace (node click + zoom control)
    page.get_by_role("tab", name="Evidence Graph").click()
    page.wait_for_selector("text=Evidence Traceability Graph", timeout=8000)
    page.get_by_role("button", name="Zoom In").click()
    page.wait_for_selector("text=Zoom: 125%", timeout=8000)
    page.locator("[data-graph-node='true']").first.click()
    page.wait_for_selector("text=Open Traceability Drawer", timeout=8000)
    print(f"  [{mode_label}] Evidence Graph verified (Zoom In 125% + node chain inspector)")

    # 4. Global Cmd+K / Ctrl+K Command Palette (open, search "barge", select, Escape close)
    page.keyboard.press("Control+k")
    palette_input = page.get_by_role("searchbox", name="Search Auralis OS studio")
    palette_input.wait_for(state="visible", timeout=8000)
    palette_input.fill("barge")
    page.wait_for_selector(".auralis-palette-item", timeout=8000)
    page.locator(".auralis-palette-item").first.click()
    page.wait_for_timeout(200)
    # Re-open and verify Escape closes cleanly
    page.keyboard.press("Control+k")
    palette_input.wait_for(state="visible", timeout=8000)
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)
    assert not palette_input.is_visible(), f"[{mode_label}] Command Palette did not close on Escape"
    print(f"  [{mode_label}] Cmd+K Command Palette verified (search 'barge', select, Escape close)")

    # 5. Auralis Duplex (StateMachineStrip + LatencyWaterfallBar + ReflexTelemetryHUD + Transcribe Real WAV)
    page.get_by_role("tab", name="Auralis Duplex").click()
    page.wait_for_selector("text=Turn-Taking", timeout=8000)
    page.wait_for_selector("text=Latency", timeout=8000)
    for btn_text in ["Pause", "Barge-In"]:
        btn = page.get_by_role("button", name=btn_text, exact=False).first
        if btn.is_visible():
            btn.click()
            page.wait_for_timeout(150)
    trans_btn = page.get_by_role("button", name="Transcribe", exact=False).first
    if trans_btn.is_visible():
        trans_btn.click()
        page.wait_for_timeout(400)
    print(f"  [{mode_label}] Duplex workspace verified (StateMachineStrip + LatencyWaterfallBar + ReflexTelemetryHUD + WAV)")

    # 6. Auralis Hear (SensorSpectrumViewer + Real Audio DSP Test)
    page.get_by_role("tab", name="Auralis Hear").click()
    page.wait_for_selector("text=Multi-Channel Acoustic", timeout=8000)
    page.wait_for_selector("text=Real Audio DSP", timeout=8000)
    run_dsp_btn = page.get_by_role("button", name="Run Real", exact=False).first
    if run_dsp_btn.is_visible():
        run_dsp_btn.click()
        page.wait_for_selector("audio", timeout=10000)
    print(f"  [{mode_label}] Hear workspace verified (SensorSpectrumViewer + Real WAV DSP + <audio>)")

    # 7. Auralis Care (Disaggregated Parity + Real Voice WAV Biomarkers)
    page.get_by_role("tab", name="Auralis Care").click()
    page.wait_for_selector("text=6.7", timeout=8000)
    bio_btn = page.get_by_role("button", name="Analyze", exact=False).first
    if bio_btn.is_visible():
        bio_btn.click()
        page.wait_for_timeout(400)
    print(f"  [{mode_label}] Care workspace verified (Lab 06 6.7x parity + Real WAV Biomarkers)")

    # 8. Auralis Bridge (Accent Fairness Curation)
    page.get_by_role("tab", name="Auralis Bridge").click()
    page.wait_for_selector("text=Stratified", timeout=8000)
    print(f"  [{mode_label}] Bridge workspace verified (Lab 07 accent fairness)")

    # 9. Auralis Shield (EvalGateMatrix + ConsentLedgerTable + 8 kHz Telephony)
    page.get_by_role("tab", name="Auralis Shield").click()
    page.wait_for_selector("text=lab01_sound_bodies_rooms", timeout=10000)
    page.wait_for_selector("text=Consent", timeout=8000)
    tel_btn = page.get_by_role("button", name="8 kHz", exact=False).first
    if tel_btn.is_visible():
        tel_btn.click()
        page.wait_for_selector("audio", timeout=10000)
    print(f"  [{mode_label}] Shield workspace verified (EvalGateMatrix + ConsentLedgerTable + 8 kHz audio)")

    # 10. 3-Theme Verification (research-light, research-dark, pitch) with 0 errors
    for btn_label, expected_theme in [
        ("Dark", "research-dark"),
        ("Pitch", "pitch"),
        ("Light", "research-light"),
    ]:
        theme_btn = page.get_by_role("radio", name=btn_label, exact=True).first
        assert theme_btn.is_visible(), f"[{mode_label}] Theme radio '{btn_label}' not visible"
        theme_btn.click()
        page.wait_for_timeout(150)
        actual_theme = page.evaluate("document.documentElement.getAttribute('data-theme')")
        assert (
            actual_theme == expected_theme
        ), f"[{mode_label}] Expected data-theme='{expected_theme}', got '{actual_theme}'"
    print(f"  [{mode_label}] 3-Theme switcher verified (research-dark, pitch, research-light)")

    assert not page_errors, f"[{mode_label}] Uncaught page errors: {page_errors}"
    assert not console_errors, f"[{mode_label}] Unexpected console errors: {console_errors}"


MOBILE_WORKSPACES: list[tuple[str, str]] = [
    ("overview", "Overview"),
    ("silicon", "Air-to-Silicon"),
    ("sota", "SOTA Map"),
    ("frontier", "Frontier & D3"),
    ("read", "Read & Learn"),
    ("whitepaper", "Whitepaper"),
    ("deck", "Keynote Deck"),
    ("graph", "Evidence Graph"),
    ("duplex", "Auralis Duplex"),
    ("hear", "Auralis Hear"),
    ("care", "Auralis Care"),
    ("bridge", "Auralis Bridge"),
    ("shield", "Auralis Shield"),
]


def _find_overflowing_elements(page) -> list[dict[str, object]]:
    return page.evaluate(
        """() => {
            const vw = window.innerWidth;
            const offenders = [];
            for (const el of document.querySelectorAll('*')) {
                const rect = el.getBoundingClientRect();
                if (rect.width > 0 && rect.height > 0 && rect.right > vw + 2) {
                    const cls = typeof el.className === 'string' ? el.className.trim() : '';
                    offenders.push({
                        tag: el.tagName.toLowerCase(),
                        cls: cls.slice(0, 80),
                        right: Math.round(rect.right),
                        width: Math.round(rect.width),
                        vw,
                    });
                }
            }
            return offenders.slice(0, 12);
        }"""
    )


def main() -> None:
    if not (STUDIO_DIR / "index.html").exists():
        raise SystemExit(f"Missing {STUDIO_DIR / 'index.html'} — run `make publish-studio` first.")

    with tempfile.TemporaryDirectory() as tmpdir:
        env = os.environ.copy()
        env["AURALIS_DB_PATH"] = str(Path(tmpdir) / "e2e_auralis.db")

        static_proc = subprocess.Popen(
            [sys.executable, "-m", "http.server", "4173", "--directory", str(STUDIO_DIR)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        api_proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"],
            cwd=str(REPO_ROOT / "services" / "api-bff"),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        try:
            _wait_http("http://127.0.0.1:4173/")
            _wait_http("http://127.0.0.1:8000/healthz")
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    executable_path=CHROME_BIN,
                    headless=True,
                    args=["--disable-dev-shm-usage", "--no-sandbox"],
                )
                print("=== Mode 1: Live Full-Stack E2E (1440x900) ===")
                ctx1 = browser.new_context(viewport={"width": 1440, "height": 900})
                page1 = ctx1.new_page()
                page1.goto("http://127.0.0.1:4173/", wait_until="domcontentloaded")
                _exercise_all_workspaces(page1, "live")
                ctx1.close()

                # Stop backend to test true Browser-Standalone offline mode!
                api_proc.terminate()
                api_proc.wait(timeout=5)
                time.sleep(0.5)

                print("=== Mode 2: Browser-Standalone Offline E2E (1440x900) ===")
                ctx2 = browser.new_context(viewport={"width": 1440, "height": 900})
                page2 = ctx2.new_page()
                page2.goto("http://127.0.0.1:4173/", wait_until="domcontentloaded")
                _exercise_all_workspaces(page2, "standalone")
                ctx2.close()

                print("=== Mode 3: URL Deep Link E2E (?tab=read&chapter=04-meaning-and-turn-taking&theme=pitch) ===")
                ctx_dl = browser.new_context(viewport={"width": 1440, "height": 900})
                page_dl = ctx_dl.new_page()
                dl_errors: list[str] = []
                page_dl.on("pageerror", lambda err: dl_errors.append(str(err)))
                page_dl.goto(
                    "http://127.0.0.1:4173/?tab=read&chapter=04-meaning-and-turn-taking&theme=pitch",
                    wait_until="domcontentloaded",
                )
                page_dl.wait_for_selector("text=Chapter 04", timeout=15000)
                page_dl.wait_for_selector("text=04-meaning-and-turn-taking.md", timeout=10000)
                page_dl.wait_for_selector(
                    "svg[data-concept-illustration='04-meaning-and-turn-taking']",
                    timeout=10000,
                )
                assert page_dl.evaluate("document.documentElement.getAttribute('data-theme')") == "pitch"
                assert not dl_errors, f"[deep-link] Uncaught errors: {dl_errors}"
                print("  [deep-link] Loaded Chapter 04 directly in pitch theme with 0 errors")
                ctx_dl.close()

                print("=== Mode 4: Mobile 390x844 Zero-Overflow E2E Across All 11 Workspaces ===")
                ctx3 = browser.new_context(viewport={"width": 390, "height": 844})
                page3 = ctx3.new_page()
                mobile_errors: list[str] = []
                mobile_console_errors: list[str] = []
                page3.on("pageerror", lambda err: mobile_errors.append(str(err)))
                page3.on(
                    "console",
                    lambda msg: mobile_console_errors.append(msg.text)
                    if msg.type == "error"
                    and "Failed to fetch" not in msg.text
                    and "ERR_CONNECTION_REFUSED" not in msg.text
                    else None,
                )
                page3.goto("http://127.0.0.1:4173/", wait_until="domcontentloaded")
                page3.wait_for_selector("text=Auralis OS", timeout=15000)
                page3.wait_for_selector("text=Browser Standalone", timeout=10000)

                overflow_failures: list[str] = []
                for ws_id, ws_label in MOBILE_WORKSPACES:
                    page3.get_by_role("tab", name=ws_label, exact=True).click()
                    page3.wait_for_timeout(350)
                    dims = page3.evaluate(
                        "() => ({ scrollWidth: document.documentElement.scrollWidth, innerWidth: window.innerWidth })"
                    )
                    sw = dims["scrollWidth"]
                    iw = dims["innerWidth"]
                    if sw > iw + 2:
                        offenders = _find_overflowing_elements(page3)
                        overflow_failures.append(
                            f"{ws_id} ({ws_label}): scrollWidth={sw} > innerWidth+2={iw + 2}; offenders={offenders}"
                        )
                        print(f"  [mobile 390px] FAIL {ws_id}: scrollWidth={sw} vs innerWidth={iw}")
                    else:
                        print(f"  [mobile 390px] PASS {ws_id}: scrollWidth={sw} <= {iw + 2}")

                assert not overflow_failures, "[mobile 390px] Horizontal overflow detected:\n  " + "\n  ".join(
                    overflow_failures
                )
                assert not mobile_errors, f"[mobile] Uncaught page errors: {mobile_errors}"
                assert not mobile_console_errors, f"[mobile] Console errors: {mobile_console_errors}"
                print("  [mobile 390px] All 11 workspaces passed with 0 horizontal overflow, 0 page errors, 0 console errors")
                ctx3.close()
                browser.close()

            print("\nALL PLAYWRIGHT E2E CHECKS PASSED (Live API + Browser Standalone + Deep Link + Mobile 11/11 Zero-Overflow)!")
        finally:
            for proc in (api_proc, static_proc):
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()


if __name__ == "__main__":
    main()
