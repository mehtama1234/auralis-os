#!/usr/bin/env python3
"""Fetch live GitHub ecosystem metrics for 10 flagship open-source speech repositories.

Uses `gh api` (when authenticated) with fallback to unauthenticated GitHub REST API via urllib.
Writes:
  - data/github-speech-ecosystem.json
  - reports/GITHUB_SPEECH_ECOSYSTEM.md

Run: python3 scripts/ingest_github_ecosystem.py
"""
from __future__ import annotations

import datetime as dt
import json
import shutil
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_OUT = ROOT / "data" / "github-speech-ecosystem.json"
REPORT_OUT = ROOT / "reports" / "GITHUB_SPEECH_ECOSYSTEM.md"

REPOS = [
    {"repo": "openai/whisper", "role": "Multilingual ASR foundation", "theme_id": "recognition-and-alignment"},
    {"repo": "NVIDIA/NeMo", "role": "ASR/TTS/diarization toolkit", "theme_id": "recognition-and-alignment"},
    {"repo": "livekit/agents", "role": "WebRTC voice-agent orchestration", "theme_id": "meaning-and-interaction"},
    {"repo": "pipecat-ai/pipecat", "role": "Real-time voice-agent pipeline", "theme_id": "meaning-and-interaction"},
    {"repo": "FunAudioLLM/CosyVoice", "role": "Streaming flow-matching TTS", "theme_id": "voice-generation-and-control"},
    {"repo": "kyutai-labs/moshi", "role": "Full-duplex speech-to-speech & Mimi codec", "theme_id": "meaning-and-interaction"},
    {"repo": "pyannote/pyannote-audio", "role": "Neural speaker diarization", "theme_id": "people-variation-and-health"},
    {"repo": "facebookresearch/audioseal", "role": "Proactive audio watermarking", "theme_id": "evaluation-deployment-and-consequence"},
    {"repo": "SWivid/F5-TTS", "role": "Zero-shot flow-matching TTS", "theme_id": "voice-generation-and-control"},
    {"repo": "usefulsensors/moonshine", "role": "Edge live speech recognition", "theme_id": "recognition-and-alignment"},
]


def fetch_json(endpoint: str) -> dict | None:
    if shutil.which("gh"):
        res = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            return json.loads(res.stdout)
    url = f"https://api.github.com/{endpoint.lstrip('/')}"
    req = urllib.request.Request(url, headers={"User-Agent": "speech-conferences-2026-atlas/1.0", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def main() -> None:
    captured_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = []
    for item in REPOS:
        full = item["repo"]
        info = fetch_json(f"repos/{full}")
        if not info:
            raise SystemExit(f"Failed to fetch GitHub metadata for {full}")
        rel = fetch_json(f"repos/{full}/releases/latest")
        rows.append({
            "repo": full,
            "role": item["role"],
            "theme_id": item["theme_id"],
            "url": info.get("html_url", f"https://github.com/{full}"),
            "stars": int(info.get("stargazers_count", 0)),
            "forks": int(info.get("forks_count", 0)),
            "open_issues": int(info.get("open_issues_count", 0)),
            "license": (info.get("license") or {}).get("spdx_id") or "unspecified",
            "pushed_at": (info.get("pushed_at") or "")[:10],
            "latest_release": (rel or {}).get("tag_name") or "none",
            "latest_release_date": ((rel or {}).get("published_at") or "")[:10] or "n/a",
        })
        print(f"{full:30s} stars={rows[-1]['stars']:6d}  pushed={rows[-1]['pushed_at']}  rel={rows[-1]['latest_release']}", flush=True)

    rows.sort(key=lambda r: -r["stars"])
    payload = {
        "schema_version": "1.0",
        "captured_at": captured_at,
        "source": "GitHub REST API (https://api.github.com/repos/...)",
        "claim_boundary": "GitHub stars, forks, and push dates reflect open-source developer attention and maintenance activity, not model accuracy or enterprise deployment share.",
        "repos": rows,
    }
    DATA_OUT.write_text(json.dumps(payload, indent=2) + "\n")

    lines = [
        "# Open-Source Speech Ecosystem Velocity (GitHub)",
        "",
        f"**Captured:** {captured_at}  ",
        f"**Repositories tracked:** {len(rows)}",
        "",
        f"> **Evidence boundary:** {payload['claim_boundary']}",
        "",
        "| Repository | Role | Stars | Forks | Latest Release | Last Push | License |",
        "|---|---|---:|---:|---|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| [{r['repo']}]({r['url']}) | {r['role']} | {r['stars']:,} | {r['forks']:,} | `{r['latest_release']}` ({r['latest_release_date']}) | {r['pushed_at']} | `{r['license']}` |"
        )
    lines.append("")
    REPORT_OUT.write_text("\n".join(lines))
    print(f"wrote {DATA_OUT.relative_to(ROOT)} and {REPORT_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
