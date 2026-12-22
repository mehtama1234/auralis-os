#!/usr/bin/env python3
"""First-Principles Research + Mental-Model-Lab (MML) 5-Rung Why-Ladder CLI.

Implements the repeatable workflow from the first-principles-research-mml skill:
  - scaffold: create a provenance-pinned draft packet JSON
  - validate: enforce provenance, 5-Rung Why-Ladder, 6 fundamental limits, and 3 MML layers
  - render:   produce a reader-facing Markdown brief from a validated packet

Uses only the Python 3 standard library.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

FUNDAMENTAL_LIMITS = {
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
}

VALID_INSPECTION_SCOPES = {
    "complete_source_read",
    "selected_sections_read",
}

CIRCULAR_WHY_PHRASES = [
    "more robust",
    "more efficient",
    "works better",
    "better performance",
    "higher accuracy",
    "more scalable",
]

BANNED_CLICHES = [
    "revolutionary",
    "paradigm shift",
    "state-of-the-art",
    "holistic",
    "unlocks",
    "seamless",
    "game-changer",
    "synergy",
]

LAYER1_JARGON = [
    "autoregressive",
    "spectrogram",
    "transducer",
    "beamformer",
    "diarization",
    "quantization",
    "paralinguistic",
    "perceptual",
    "rvq",
    "codec",
    "wer",
    "eer",
    "ttfa",
    "vad",
    "llm",
    "asr",
    "tts",
]


def _sha256_source(source: str) -> str:
    p = Path(source)
    if p.exists() and p.is_file():
        return hashlib.sha256(p.read_bytes()).hexdigest()
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def _avg_sentence_words(text: str) -> float:
    sents = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    if not sents:
        return 0.0
    return sum(len(s.split()) for s in sents) / len(sents)


def cmd_scaffold(args: argparse.Namespace) -> int:
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    packet = {
        "schema_version": "1.0",
        "id": args.id,
        "title": args.title,
        "kind": args.kind,
        "created_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
        "provenance": {
            "source": args.source,
            "source_sha256": _sha256_source(args.source),
            "inspection_scope": "unavailable",
            "sections_inspected": [],
        },
        "why_ladder": {
            "what_changed": "",
            "why_it_helps": "",
            "why_that_matters": "",
            "fundamental_limit": "",
            "simple_picture": "",
            "disproof_test": "",
        },
        "mml": {
            "layer_1": {
                "everyday_words": [],
                "question_and_purpose": "",
                "layer_1_plain_answer": "",
                "answer_changing_condition": "",
            },
            "layer_2": {
                "familiar_situation": "",
                "what_analogy_does_not_preserve": "",
                "transfer_puzzle": "",
                "rubric": {
                    "strong": "",
                    "partial": "",
                    "misconception": "",
                },
            },
            "layer_3": {
                "precise_terms": [],
                "evidence": {
                    "claim_boundary": "",
                    "key_records": [],
                    "verification_script": "",
                },
            },
        },
    }
    out.write_text(json.dumps(packet, indent=2) + "\n")
    print(f"scaffolded {out} (sha256={packet['provenance']['source_sha256'][:12]}...)")
    return 0


def _max_sentence_words(text: str) -> int:
    sents = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    return max((len(s.split()) for s in sents), default=0)


def _word_used(word: str, text_lower: str) -> bool:
    stem = word.lower().strip()
    if len(stem) >= 5 and stem.endswith("s"):
        stem = stem[:-1]
    return bool(re.search(rf"\b{re.escape(stem)}", text_lower))


def _audit_packet(path: Path) -> tuple[dict, list[str]]:
    p = json.loads(path.read_text())
    errors: list[str] = []

    if p.get("review_status") != "draft_awaiting_meaning_review":
        errors.append("review_status must remain 'draft_awaiting_meaning_review' until human review")
    if p.get("claims_allowed") is not False:
        errors.append("claims_allowed must remain false until human review")

    prov = p.get("provenance") or {}
    for req in ("source", "source_sha256"):
        if not prov.get(req):
            errors.append(f"provenance.{req} is required")
    if prov.get("inspection_scope") not in VALID_INSPECTION_SCOPES:
        errors.append(f"provenance.inspection_scope must be one of {sorted(VALID_INSPECTION_SCOPES)}")
    src_path = Path(prov.get("source", ""))
    if src_path.exists() and src_path.is_file():
        actual = _sha256_source(str(src_path))
        if prov.get("source_sha256") != actual:
            errors.append(f"provenance.source_sha256 mismatch (expected {actual})")

    wl = p.get("why_ladder") or {}
    max_wl_sent = 0
    for rung in ("what_changed", "why_it_helps", "why_that_matters", "fundamental_limit", "simple_picture", "disproof_test"):
        val = str(wl.get(rung, "")).strip()
        if not val:
            errors.append(f"why_ladder.{rung} is empty")
        elif rung != "fundamental_limit":
            mw = _max_sentence_words(val)
            max_wl_sent = max(max_wl_sent, mw)
            if mw > 32:
                errors.append(f"why_ladder.{rung} has a {mw}-word sentence (max 32)")
    if wl.get("fundamental_limit") not in FUNDAMENTAL_LIMITS:
        errors.append(f"why_ladder.fundamental_limit must be one of {sorted(FUNDAMENTAL_LIMITS)}")
    for rung in ("why_it_helps", "why_that_matters"):
        low_why = str(wl.get(rung, "")).lower()
        for phrase in CIRCULAR_WHY_PHRASES:
            if phrase in low_why:
                errors.append(f"why_ladder.{rung} uses circular phrase {phrase!r}")
    dt_low = str(wl.get("disproof_test", "")).lower()
    if dt_low:
        has_cond = any(k in dt_low for k in ("if ", "when ", "test ", "compare ", "deploy ", "subtract ", "cut ", "pair ", "predict ", "raise "))
        has_outcome = any(k in dt_low for k in ("fail", "disprov", "refut", "falsif", "unneeded", "unnecessary", "add nothing", "not ", "n't"))
        if not (has_cond and has_outcome):
            errors.append("why_ladder.disproof_test must state both a testable condition and a falsifying outcome")

    mml = p.get("mml") or {}
    l1 = mml.get("layer_1") or {}
    ew = l1.get("everyday_words") or []
    if not (4 <= len(ew) <= 6):
        errors.append(f"mml.layer_1.everyday_words must declare 4-6 ordinary words (got {len(ew)})")
    l1_combined = " ".join(str(l1.get(f, "")) for f in ("question_and_purpose", "layer_1_plain_answer", "answer_changing_condition")).lower()
    unused_ew = [w for w in ew if not _word_used(w, l1_combined)]
    if unused_ew:
        errors.append(f"mml.layer_1.everyday_words declared but unused in Layer 1: {unused_ew}")

    max_l1_sent = 0
    for field in ("question_and_purpose", "layer_1_plain_answer", "answer_changing_condition"):
        val = str(l1.get(field, "")).strip()
        if not val:
            errors.append(f"mml.layer_1.{field} is empty")
            continue
        avg = _avg_sentence_words(val)
        mw = _max_sentence_words(val)
        max_l1_sent = max(max_l1_sent, mw)
        if avg > 26.0:
            errors.append(f"mml.layer_1.{field} average sentence length {avg:.1f} exceeds 26 words")
        if mw > 28:
            errors.append(f"mml.layer_1.{field} has a {mw}-word sentence (max 28)")
        low = val.lower()
        for c in BANNED_CLICHES:
            if c in low:
                errors.append(f"mml.layer_1.{field} contains banned cliché {c!r}")
        for j in LAYER1_JARGON:
            if re.search(rf"\b{re.escape(j)}\b", low):
                errors.append(f"mml.layer_1.{field} contains technical jargon {j!r}")

    l2 = mml.get("layer_2") or {}
    for field in ("familiar_situation", "what_analogy_does_not_preserve", "transfer_puzzle"):
        if not str(l2.get(field, "")).strip():
            errors.append(f"mml.layer_2.{field} is empty")
    rubric = l2.get("rubric") or {}
    for level in ("strong", "partial", "misconception"):
        if not str(rubric.get(level, "")).strip():
            errors.append(f"mml.layer_2.rubric.{level} is empty")

    l3 = mml.get("layer_3") or {}
    terms = l3.get("precise_terms") or []
    if not terms:
        errors.append("mml.layer_3.precise_terms must include at least one anchored term")
    anchored_count = 0
    for i, t in enumerate(terms):
        if not (t.get("term") and t.get("plain_anchor")):
            errors.append(f"mml.layer_3.precise_terms[{i}] requires 'term' and 'plain_anchor'")
        elif any(_word_used(w, t["plain_anchor"].lower()) for w in ew):
            anchored_count += 1
    bridge_ratio = (anchored_count / len(terms)) if terms else 0.0
    if terms and bridge_ratio < 0.6:
        errors.append(f"mml.layer_3.precise_terms bridge ratio {anchored_count}/{len(terms)} ({bridge_ratio:.0%}) is below 60% minimum to Layer 1 everyday_words")

    ev = l3.get("evidence") or {}
    if not str(ev.get("claim_boundary", "")).strip():
        errors.append("mml.layer_3.evidence.claim_boundary is empty")
    if not (ev.get("key_records") or []):
        errors.append("mml.layer_3.evidence.key_records must list at least one record")

    metrics = {
        "packet": str(path),
        "fundamental_limit": wl.get("fundamental_limit", ""),
        "unused_everyday_words": unused_ew,
        "l3_bridge": f"{anchored_count}/{len(terms)}",
        "max_l1_sentence_words": max_l1_sent,
        "max_wl_sentence_words": max_wl_sent,
        "has_verification_script": bool(ev.get("verification_script")),
        "status": "pass" if not errors else "fail",
    }
    return metrics, errors


def cmd_validate(args: argparse.Namespace) -> int:
    path = Path(args.packet)
    metrics, errors = _audit_packet(path)
    result = {"status": metrics["status"], "packet": str(path), "metrics": metrics, "errors": errors}
    print(json.dumps(result, indent=2))
    return 0 if not errors else 1


def cmd_audit(args: argparse.Namespace) -> int:
    rows = []
    failed = 0
    limits: dict[str, int] = {}
    for p_str in args.packets:
        m, errs = _audit_packet(Path(p_str))
        m["error_count"] = len(errs)
        if errs:
            m["errors"] = errs
            failed += 1
        lim = m["fundamental_limit"]
        limits[lim] = limits.get(lim, 0) + 1
        rows.append(m)
    summary = {
        "status": "pass" if failed == 0 else "fail",
        "total_packets": len(rows),
        "passed": len(rows) - failed,
        "failed": failed,
        "fundamental_limit_distribution": limits,
        "packets": rows,
    }
    print(json.dumps(summary, indent=2))
    return 0 if failed == 0 else 1


def cmd_render(args: argparse.Namespace) -> int:
    p = json.loads(Path(args.packet).read_text())
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    prov = p["provenance"]
    wl = p["why_ladder"]
    l1 = p["mml"]["layer_1"]
    l2 = p["mml"]["layer_2"]
    l3 = p["mml"]["layer_3"]

    lines = [
        f"# First-Principles MML Brief: {p['title']}",
        "",
        f"> **Review status:** `{p['review_status']}` · **Claims allowed:** `{str(p['claims_allowed']).lower()}`  ",
        f"> **Packet ID:** `{p['id']}` · **Kind:** `{p['kind']}`  ",
        f"> **Source:** `{prov['source']}` (`sha256: {prov['source_sha256'][:16]}...`) · **Inspection scope:** `{prov['inspection_scope']}`",
        "",
        "---",
        "",
        "## 5-Rung Why-Ladder",
        "",
        f"1. **What changed:** {wl['what_changed']}",
        f"2. **Why it helps:** {wl['why_it_helps']}",
        f"3. **Why that matters (`{wl['fundamental_limit']}`):** {wl['why_that_matters']}",
        f"4. **Simple picture:** {wl['simple_picture']}",
        f"5. **Disproof test:** {wl['disproof_test']}",
        "",
        "---",
        "",
        "## Layer 1 — Everyday Words First",
        "",
        f"**Declared ordinary words:** {', '.join(f'`{w}`' for w in l1['everyday_words'])}",
        "",
        f"**Question & purpose:** {l1['question_and_purpose']}",
        "",
        f"**Plain answer:** {l1['layer_1_plain_answer']}",
        "",
        f"**Answer-changing condition:** {l1['answer_changing_condition']}",
        "",
        "---",
        "",
        "## Layer 2 — Familiar Analogy & Transfer Practice",
        "",
        f"**Familiar situation:** {l2['familiar_situation']}",
        "",
        f"**What the analogy does NOT preserve:** {l2['what_analogy_does_not_preserve']}",
        "",
        f"**Unfamiliar transfer puzzle:** {l2['transfer_puzzle']}",
        "",
        "### Transfer Rubric",
        f"- **Strong:** {l2['rubric']['strong']}",
        f"- **Partial:** {l2['rubric']['partial']}",
        f"- **Misconception:** {l2['rubric']['misconception']}",
        "",
        "---",
        "",
        "## Layer 3 — Precise Terms & Evidence Boundaries",
        "",
        "| Technical Term | Plain-Language Anchor |",
        "|---|---|",
    ]
    for t in l3["precise_terms"]:
        lines.append(f"| `{t['term']}` | {t['plain_anchor']} |")
    lines.extend([
        "",
        f"**Evidence boundary:** {l3['evidence']['claim_boundary']}",
        "",
    ])
    if l3["evidence"].get("verification_script"):
        lines.append(f"**Deterministic verification:** `{l3['evidence']['verification_script']}`")
        lines.append("")
    lines.append("**Pinned source records:**")
    for rec in l3["evidence"]["key_records"]:
        lines.append(f"- {rec}")
    lines.append("")

    out.write_text("\n".join(lines))
    print(f"rendered {out}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="First-Principles 5-Rung Why-Ladder + MML CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("scaffold")
    sp.add_argument("--id", required=True)
    sp.add_argument("--title", required=True)
    sp.add_argument("--source", required=True)
    sp.add_argument("--kind", default="research_paper")
    sp.add_argument("--out", required=True)
    sp.set_defaults(func=cmd_scaffold)

    vp = sub.add_parser("validate")
    vp.add_argument("packet")
    vp.set_defaults(func=cmd_validate)

    ap = sub.add_parser("audit")
    ap.add_argument("packets", nargs="+")
    ap.set_defaults(func=cmd_audit)

    rp = sub.add_parser("render")
    rp.add_argument("packet")
    rp.add_argument("--out", required=True)
    rp.set_defaults(func=cmd_render)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
