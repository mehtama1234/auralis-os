#!/usr/bin/env python3
"""Query the live arXiv API for longitudinal speech/audio preprint velocity (2024-2026).

Captures exact opensearch:totalResults counts per calendar year across 8 speech topic slices
aligned with the atlas's 8 themes, plus representative recent papers, and writes:
  - data/arxiv-speech-velocity.json
  - reports/ARXIV_SPEECH_VELOCITY.md

Uses only the Python 3 standard library. Run: python3 scripts/ingest_arxiv_velocity.py
"""
from __future__ import annotations

import datetime as dt
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_OUT = ROOT / "data" / "arxiv-speech-velocity.json"
REPORT_OUT = ROOT / "reports" / "ARXIV_SPEECH_VELOCITY.md"

ARXIV_API = "https://export.arxiv.org/api/query"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "opensearch": "http://a9.com/-/spec/opensearch/1.1/",
}
BASE_CAT = "(cat:eess.AS OR cat:cs.SD)"
YEARS = [2024, 2025, 2026]

SLICES = [
    {
        "id": "all-speech-audio",
        "theme_id": None,
        "label": "All eess.AS + cs.SD preprints",
        "query": BASE_CAT,
    },
    {
        "id": "acoustics-and-frontends",
        "theme_id": "sound-and-production",
        "label": "Acoustics, rooms, and front-ends",
        "query": f'{BASE_CAT} AND (all:"room acoustics" OR all:"impulse response" OR all:"articulatory" OR all:"microphone array")',
    },
    {
        "id": "enhancement-and-separation",
        "theme_id": "listening-and-separation",
        "label": "Speech enhancement and separation",
        "query": f'{BASE_CAT} AND (all:"speech enhancement" OR all:"speech separation" OR all:"target speaker extraction")',
    },
    {
        "id": "speech-recognition-asr",
        "theme_id": "recognition-and-alignment",
        "label": "Speech recognition (ASR)",
        "query": f'{BASE_CAT} AND (all:"speech recognition" OR all:"automatic speech recognition")',
    },
    {
        "id": "speech-llm-and-dialogue",
        "theme_id": "meaning-and-interaction",
        "label": "Speech LLMs and spoken dialogue",
        "query": f'{BASE_CAT} AND (abs:"speech language model" OR abs:"audio language model" OR abs:"spoken dialogue" OR abs:"spoken language model")',
    },
    {
        "id": "tts-and-audio-codecs",
        "theme_id": "voice-generation-and-control",
        "label": "TTS, voice cloning, and neural codecs",
        "query": f'{BASE_CAT} AND (all:"text-to-speech" OR all:"speech synthesis" OR all:"neural audio codec" OR all:"voice cloning")',
    },
    {
        "id": "speaker-clinical-health",
        "theme_id": "people-variation-and-health",
        "label": "Clinical, dysarthric, and speaker modeling",
        "query": f'{BASE_CAT} AND (all:"dysarthric" OR all:"clinical speech" OR all:"speaker diarization" OR all:"voice biomarker")',
    },
    {
        "id": "multilingual-low-resource",
        "theme_id": "languages-accents-and-resources",
        "label": "Multilingual, accents, and low-resource",
        "query": f'{BASE_CAT} AND (all:"multilingual speech" OR all:"low-resource speech" OR all:"code-switching" OR all:"accented speech")',
    },
    {
        "id": "deepfake-and-evaluation",
        "theme_id": "evaluation-deployment-and-consequence",
        "label": "Audio deepfake, watermarking, and safety",
        "query": f'{BASE_CAT} AND (all:"audio deepfake" OR all:"anti-spoofing" OR all:"audio watermarking" OR all:"speech watermark")',
    },
]


def fetch_arxiv(search_query: str, max_results: int = 0) -> tuple[int, list[dict]]:
    params = urllib.parse.urlencode({
        "search_query": search_query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    })
    url = f"{ARXIV_API}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "speech-conferences-2026-atlas/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                xml_bytes = resp.read()
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2.0 * (attempt + 1))
    root = ET.fromstring(xml_bytes)
    total_el = root.find("opensearch:totalResults", NS)
    total = int(total_el.text.strip()) if total_el is not None and total_el.text else 0
    entries: list[dict] = []
    for entry in root.findall("atom:entry", NS):
        aid = (entry.findtext("atom:id", "", NS) or "").strip()
        title = " ".join((entry.findtext("atom:title", "", NS) or "").split())
        published = (entry.findtext("atom:published", "", NS) or "").strip()[:10]
        if aid and title:
            entries.append({"id": aid.rsplit("/", 1)[-1], "title": title, "published": published, "url": aid})
    return total, entries


def pct_change(old: int, new: int) -> float | None:
    if old <= 0:
        return None
    return round(((new - old) / old) * 100.0, 1)


def write_report(payload: dict) -> None:
    lines = [
        "# arXiv Speech & Audio Preprint Velocity (2024–2026)",
        "",
        f"**Captured:** {payload['captured_at']}  ",
        f"**Scope:** `{BASE_CAT}` via official arXiv API (`opensearch:totalResults`).",
        "",
        "> **Evidence boundary:** arXiv counts measure preprint submission volume by topic query. They do not measure peer-reviewed acceptance, quality, or production deployment.",
        "",
        "## Yearly Preprint Counts by Speech Slice",
        "",
        "| Slice | 2024 | 2025 | 2026 (YTD) | 2024→2025 | 2025→2026 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for s in payload["slices"]:
        c = s["counts"]
        g25 = f"{s['yoy_2024_2025_pct']:+.1f}%" if s["yoy_2024_2025_pct"] is not None else "n/a"
        g26 = f"{s['yoy_2025_2026_pct']:+.1f}%" if s["yoy_2025_2026_pct"] is not None else "n/a"
        lines.append(f"| {s['label']} | {c['2024']:,} | {c['2025']:,} | {c['2026']:,} | {g25} | {g26} |")

    lines.extend(["", "## Recent Sample Preprints (2026)", ""])
    for s in payload["slices"]:
        if s["id"] == "all-speech-audio":
            continue
        lines.append(f"### {s['label']}")
        lines.append("")
        for p in s["recent_examples"]:
            lines.append(f"- [{p['title']}]({p['url']}) (`{p['id']}`, {p['published']})")
        lines.append("")

    REPORT_OUT.write_text("\n".join(lines))


def main() -> None:
    captured_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    results = []
    for sl in SLICES:
        counts: dict[str, int] = {}
        recent: list[dict] = []
        for yr in YEARS:
            date_filter = f"submittedDate:[{yr}01010000 TO {yr}12312359]"
            q = f"({sl['query']}) AND {date_filter}"
            max_r = 3 if (yr == 2026 and sl["id"] != "all-speech-audio") else 1
            total, entries = fetch_arxiv(q, max_results=max_r)
            counts[str(yr)] = total
            if yr == 2026 and sl["id"] != "all-speech-audio" and entries:
                recent = entries
            time.sleep(0.6)
        row = {
            "id": sl["id"],
            "theme_id": sl["theme_id"],
            "label": sl["label"],
            "query": sl["query"],
            "counts": counts,
            "yoy_2024_2025_pct": pct_change(counts["2024"], counts["2025"]),
            "yoy_2025_2026_pct": pct_change(counts["2025"], counts["2026"]),
            "recent_examples": recent,
        }
        results.append(row)
        print(f"{sl['id']:30s} 2024={counts['2024']:5d}  2025={counts['2025']:5d}  2026={counts['2026']:5d}", flush=True)

    payload = {
        "schema_version": "1.0",
        "captured_at": captured_at,
        "source": "arXiv API (https://export.arxiv.org/api/query)",
        "base_category": BASE_CAT,
        "years": YEARS,
        "claim_boundary": "Counts reflect arXiv preprint submissions matching each topic query in eess.AS or cs.SD; they are not peer-reviewed acceptance rates or production adoption.",
        "slices": results,
    }
    DATA_OUT.write_text(json.dumps(payload, indent=2) + "\n")
    write_report(payload)
    print(f"wrote {DATA_OUT.relative_to(ROOT)} and {REPORT_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
