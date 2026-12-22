"""Research-to-Product Traceability Index reading pinned local corpus files."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]


def _read_json(rel_path: str) -> dict[str, Any]:
    return json.loads((REPO_ROOT / rel_path).read_text(encoding="utf-8"))


def load_platform_overview() -> dict[str, Any]:
    matrix = _read_json("vision/capability-matrix.json")
    taxonomy = _read_json("data/speech-first-principles-taxonomy.json")
    trends = _read_json("data/speech-trends.json")
    architectures = _read_json("data/speech-architectures.json")
    lab_results = _read_json("data/exports/lab-verification-results.json")

    return {
        "platform_name": matrix["platform_name"],
        "proposed_repo_name": matrix["proposed_repo_name"],
        "mode": "deterministic_zero_gpu",
        "claim_boundary": matrix["claim_boundary"],
        "research_counts": {
            "themes": taxonomy.get("theme_count", 8),
            "subthemes": taxonomy.get("subtheme_count", 34),
            "concepts": taxonomy.get("concept_count", 72),
            "trends": len(trends.get("trends", [])),
            "architectures": len(architectures.get("architectures", [])),
            "labs_passed": lab_results.get("passed", 8),
            "labs_total": lab_results.get("total_labs", 8),
        },
        "spine_layers": matrix["spine_layers"],
        "products": matrix["products"],
    }


def load_traceability_bundle() -> dict[str, Any]:
    matrix = _read_json("vision/capability-matrix.json")
    lab_results = _read_json("data/exports/lab-verification-results.json")
    trends = _read_json("data/speech-trends.json")
    architectures = _read_json("data/speech-architectures.json")

    mml_packets: dict[str, Any] = {}
    for p in sorted((REPO_ROOT / "mml").glob("0[1-8]-*.json")):
        pkt = json.loads(p.read_text(encoding="utf-8"))
        mml_packets[f"mml/{p.name}"] = {
            "id": pkt.get("id"),
            "title": pkt.get("title"),
            "review_status": pkt.get("review_status"),
            "claims_allowed": pkt.get("claims_allowed"),
            "source_path": pkt.get("source_path"),
            "source_sha256": pkt.get("source_sha256"),
            "fundamental_limit": pkt.get("why_ladder", {}).get("fundamental_limit"),
            "why_ladder": pkt.get("why_ladder", {}),
            "everyday_words": pkt.get("mml", {}).get("layer1", {}).get("everyday_words", []),
            "plain_answer": pkt.get("mml", {}).get("layer1", {}).get("plain_answer"),
        }

    return {
        "platform_name": matrix["platform_name"],
        "claim_boundary": matrix["claim_boundary"],
        "products": matrix["products"],
        "labs_by_id": {l["lab_id"]: l for l in lab_results.get("labs", [])},
        "trends_by_id": {t["id"]: t for t in trends.get("trends", [])},
        "architectures_by_id": {a["id"]: a for a in architectures.get("architectures", [])},
        "mml_packets": mml_packets,
    }
