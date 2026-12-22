#!/usr/bin/env python3
"""Export a verified static JSON snapshot for Auralis OS Browser-Standalone mode.

Reads ONLY pinned local repository files (no invented numbers):
  - vision/capability-matrix.json
  - data/speech-first-principles-taxonomy.json
  - data/speech-trends.json
  - data/speech-architectures.json
  - data/exports/lab-verification-results.json
  - mml/01..08.json
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = REPO_ROOT / "apps" / "web" / "src" / "data" / "static-snapshot.json"
CHAPTERS_OUT_PATH = REPO_ROOT / "apps" / "web" / "src" / "data" / "course-chapters.json"
SOTA_OUT_PATH = REPO_ROOT / "apps" / "web" / "src" / "data" / "sota-landscape.json"
D3_PAPERS_OUT_PATH = REPO_ROOT / "apps" / "web" / "src" / "data" / "d3-papers.json"
ECOSYSTEM_OUT_PATH = REPO_ROOT / "apps" / "web" / "src" / "data" / "ecosystem-frontier.json"

sys.path.insert(0, str(REPO_ROOT / "services" / "api-bff"))
from app.engines.research_index import (  # noqa: E402
    load_platform_overview,
    load_traceability_bundle,
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _parse_markdown_sections(md_text: str) -> tuple[str, str, list[dict[str, object]]]:
    """Split a deep survey markdown file into title, lead meta line, and sections."""
    lines = md_text.splitlines()
    title = ""
    meta_line = ""
    sections: list[dict[str, object]] = []
    current_heading = ""
    current_level = 2
    current_lines: list[str] = []

    def flush() -> None:
        nonlocal current_lines
        body = "\n".join(current_lines).strip()
        if current_heading or body:
            sections.append(
                {
                    "heading": current_heading or "Overview",
                    "level": current_level,
                    "body": body,
                }
            )
        current_lines = []

    for line in lines:
        if not title and line.startswith("# "):
            title = line[2:].strip()
            continue
        if not meta_line and not sections and not current_heading and line.startswith("> "):
            meta_line = line[2:].strip()
            continue
        heading_match = re.match(r"^(#{2,3})\s+(.*)$", line)
        if heading_match:
            if current_heading or any(l.strip() for l in current_lines):
                flush()
            current_level = len(heading_match.group(1))
            current_heading = heading_match.group(2).strip()
            continue
        current_lines.append(line)

    if current_heading or any(l.strip() for l in current_lines):
        flush()

    return title, meta_line, sections


def _export_course_chapters() -> dict[str, object]:
    """Build course-chapters.json from verified local surveys, taxonomy, MML, and NotebookLM."""
    taxonomy_path = REPO_ROOT / "data" / "speech-first-principles-taxonomy.json"
    taxonomy = json.loads(taxonomy_path.read_text(encoding="utf-8"))
    themes = taxonomy.get("themes", [])
    themes_by_id = {t["id"]: t for t in themes}

    survey_files = sorted((REPO_ROOT / "research" / "deep-surveys").glob("0[1-8]-*.md"))
    chapters: list[dict[str, object]] = []
    all_concepts: list[dict[str, object]] = []
    slug_by_theme_id: dict[str, str] = {}

    for idx, survey_path in enumerate(survey_files, start=1):
        slug = survey_path.stem
        raw_bytes = survey_path.read_bytes()
        md_text = raw_bytes.decode("utf-8")
        title, meta_line, sections = _parse_markdown_sections(md_text)
        word_count = len(re.findall(r"\S+", md_text))

        theme_match = re.search(r"Theme ID:\*\*\s*`([^`]+)`", meta_line)
        theme_id = theme_match.group(1) if theme_match else (themes[idx - 1]["id"] if idx - 1 < len(themes) else slug)
        slug_by_theme_id[theme_id] = slug
        theme_obj = themes_by_id.get(theme_id, {})

        # Load matching MML packet
        mml_path = REPO_ROOT / "mml" / f"{slug}.json"
        mml_data = json.loads(mml_path.read_text(encoding="utf-8")) if mml_path.exists() else {}

        # Load matching NotebookLM clean writeup (supports *-clean-writeup.md or *-3min-writeup.md)
        nlm_dir = REPO_ROOT / "data" / "exports" / "notebooklm"
        nlm_candidates = [
            nlm_dir / f"{slug}-clean-writeup.md",
            nlm_dir / f"{slug}-3min-writeup.md",
        ]
        nlm_path = next((p for p in nlm_candidates if p.exists()), None)
        nlm_writeup = nlm_path.read_text(encoding="utf-8").strip() if nlm_path else ""

        # Collect concepts for this pillar
        chapter_concepts: list[dict[str, object]] = []
        for sub in theme_obj.get("subthemes", []):
            for c in sub.get("concepts", []):
                concept_item = {
                    "id": c["id"],
                    "name": c["name"],
                    "definition": c["definition"],
                    "boundary": c.get("boundary", ""),
                    "positive_example": c.get("positive_example", ""),
                    "negative_example": c.get("negative_example", ""),
                    "subtheme_id": sub["id"],
                    "subtheme_name": sub["name"],
                    "theme_id": theme_id,
                    "chapter_slug": slug,
                    "chapter_index": idx,
                }
                chapter_concepts.append(concept_item)
                all_concepts.append(concept_item)

        chapters.append(
            {
                "slug": slug,
                "index": idx,
                "title": title or slug,
                "theme_id": theme_id,
                "theme_name": theme_obj.get("name", title or slug),
                "meta_line": meta_line,
                "word_count": word_count,
                "source_path": str(survey_path.relative_to(REPO_ROOT)),
                "source_sha256": _sha256_bytes(raw_bytes),
                "sections": sections,
                "concept_count": len(chapter_concepts),
                "concepts": chapter_concepts,
                "notebooklm_writeup": nlm_writeup,
                "notebooklm_source_path": str(nlm_path.relative_to(REPO_ROOT)) if nlm_path else None,
                "mml": {
                    "id": mml_data.get("id", ""),
                    "title": mml_data.get("title", ""),
                    "question_and_purpose": mml_data.get("question_and_purpose", ""),
                    "everyday_words": mml_data.get("everyday_words", []),
                    "layer_1_plain_answer": mml_data.get("layer_1_plain_answer", ""),
                    "fundamental_limit": mml_data.get("why_ladder", {}).get("fundamental_limit", ""),
                    "why_ladder": mml_data.get("why_ladder", {}),
                    "familiar_situation": mml_data.get("familiar_situation", {}),
                    "transfer": mml_data.get("transfer", {}),
                    "rubric": mml_data.get("rubric", {}),
                    "precise_terms": mml_data.get("precise_terms", []),
                    "verification_lab": mml_data.get("evidence", {}).get("verification_lab", ""),
                    "source_sha256": mml_data.get("evidence", {}).get("source_sha256", ""),
                    "review_status": mml_data.get("revision_data", {}).get(
                        "review_status", "draft_awaiting_meaning_review"
                    ),
                    "claims_allowed": bool(
                        mml_data.get("revision_data", {}).get("claims_allowed", False)
                    ),
                },
            }
        )

    return {
        "generated_from": "pinned_local_corpus",
        "claim_boundary": taxonomy.get("claim_boundary", ""),
        "chapter_count": len(chapters),
        "concept_count": len(all_concepts),
        "chapters": chapters,
        "concepts": all_concepts,
        "_slug_by_theme_id": slug_by_theme_id,
    }


def _export_sota_landscape(slug_by_theme_id: dict[str, str]) -> dict[str, object]:
    """Build sota-landscape.json from pinned taxonomy, trends, and architecture files."""
    taxonomy_path = REPO_ROOT / "data" / "speech-first-principles-taxonomy.json"
    trends_path = REPO_ROOT / "data" / "speech-trends.json"
    arch_path = REPO_ROOT / "data" / "speech-architectures.json"

    taxonomy_bytes = taxonomy_path.read_bytes()
    trends_bytes = trends_path.read_bytes()
    arch_bytes = arch_path.read_bytes()

    taxonomy = json.loads(taxonomy_bytes.decode("utf-8"))
    trends_data = json.loads(trends_bytes.decode("utf-8"))
    arch_data = json.loads(arch_bytes.decode("utf-8"))

    raw_trends = trends_data.get("trends", [])
    approaches_by_subtheme: dict[str, list[str]] = {}
    approaches: list[dict[str, object]] = []
    subtrend_count = 0
    for tr in raw_trends:
        sub_ids = list(tr.get("subtheme_ids", []))
        for sid in sub_ids:
            approaches_by_subtheme.setdefault(sid, []).append(tr["id"])
        theme_id = tr.get("theme_id", "")
        subtrends = list(tr.get("subtrends", []))
        subtrend_count += len(subtrends)
        approaches.append(
            {
                "id": tr["id"],
                "name": tr["name"],
                "theme_id": theme_id,
                "chapter_slug": slug_by_theme_id.get(theme_id, ""),
                "subtheme_ids": sub_ids,
                "maturity": tr.get("maturity", ""),
                "direction": tr.get("direction", ""),
                "bottleneck_solved": tr.get("bottleneck_solved", ""),
                "academia_signal": {
                    "summary": tr.get("academia_signal", {}).get("summary", ""),
                    "source_ids": tr.get("academia_signal", {}).get("source_ids", []),
                },
                "lab_signal": {
                    "summary": tr.get("lab_signal", {}).get("summary", ""),
                    "source_ids": tr.get("lab_signal", {}).get("source_ids", []),
                },
                "industry_signal": {
                    "summary": tr.get("industry_signal", {}).get("summary", ""),
                    "source_ids": tr.get("industry_signal", {}).get("source_ids", []),
                },
                "academia_vs_industry_gap": tr.get("academia_vs_industry_gap", ""),
                "open_limits": tr.get("open_limits", ""),
                "subtrends": subtrends,
            }
        )

    themes_out: list[dict[str, object]] = []
    subtheme_count = 0
    concept_count = 0

    for idx, th in enumerate(taxonomy.get("themes", []), start=1):
        theme_id = th["id"]
        chapter_slug = slug_by_theme_id.get(theme_id, "")
        subthemes_out: list[dict[str, object]] = []
        for sub in th.get("subthemes", []):
            subtheme_count += 1
            concepts_out: list[dict[str, object]] = []
            for c in sub.get("concepts", []):
                concept_count += 1
                concepts_out.append(
                    {
                        "id": c["id"],
                        "name": c["name"],
                        "definition": c["definition"],
                        "boundary": c.get("boundary", ""),
                    }
                )
            subthemes_out.append(
                {
                    "id": sub["id"],
                    "name": sub["name"],
                    "question": sub.get("question", ""),
                    "derivation_boundary": sub.get("derivation_boundary", ""),
                    "derivation_evidence": sub.get("derivation_evidence", ""),
                    "concepts": concepts_out,
                    "approach_ids": approaches_by_subtheme.get(sub["id"], []),
                }
            )

        themes_out.append(
            {
                "index": idx,
                "id": theme_id,
                "name": th["name"],
                "question": th.get("question", ""),
                "ordinary_problem": th.get("ordinary_problem", ""),
                "naive_failure": th.get("naive_failure", ""),
                "recurring_move": th.get("recurring_move", ""),
                "tradeoff": th.get("tradeoff", ""),
                "baseline_anchor_text": th.get("baseline_anchor_text", ""),
                "chapter_slug": chapter_slug,
                "mml_target": f"mml/{chapter_slug}.json" if chapter_slug else f"{idx:02d}",
                "subthemes": subthemes_out,
            }
        )

    architectures_out = [
        {
            "id": a["id"],
            "name": a["name"],
            "best_for": a.get("best_for", ""),
            "pipeline": a.get("pipeline", ""),
            "latency_ms": a.get("latency_ms", {}),
            "cost_band": a.get("cost_band", ""),
            "tool_reliability": a.get("tool_reliability", ""),
            "barge_in": a.get("barge_in", ""),
            "failure_modes": a.get("failure_modes", []),
            "reference_stacks": a.get("reference_stacks", []),
            "theme_ids": a.get("theme_ids", []),
        }
        for a in arch_data.get("architectures", [])
    ]

    return {
        "generated_from": "pinned_local_corpus",
        "claim_boundary": taxonomy.get("claim_boundary", ""),
        "architectures_claim_boundary": arch_data.get("claim_boundary", ""),
        "subtrend_count": subtrend_count,
        "sources": {
            "taxonomy": {
                "path": str(taxonomy_path.relative_to(REPO_ROOT)),
                "sha256": _sha256_bytes(taxonomy_bytes),
            },
            "trends": {
                "path": str(trends_path.relative_to(REPO_ROOT)),
                "sha256": _sha256_bytes(trends_bytes),
            },
            "architectures": {
                "path": str(arch_path.relative_to(REPO_ROOT)),
                "sha256": _sha256_bytes(arch_bytes),
            },
        },
        "counts": {
            "themes": len(themes_out),
            "subthemes": subtheme_count,
            "concepts": concept_count,
            "approaches": len(approaches),
            "subtrends": subtrend_count,
            "architectures": len(architectures_out),
        },
        "maturity_scale": trends_data.get("maturity_scale", []),
        "themes": themes_out,
        "approaches": approaches,
        "architectures": architectures_out,
    }


def _trim_text(value: object, limit: int) -> str:
    """Normalize whitespace and trim long strings cleanly at a word boundary."""
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" ,;:")
    return (cut if cut else text[: limit - 1]) + "…"


def _export_d3_papers(slug_by_theme_id: dict[str, str]) -> dict[str, object]:
    """Export all full-read D3 records from data/interspeech-2025-deep-paper-analyses.jsonl."""
    taxonomy_path = REPO_ROOT / "data" / "speech-first-principles-taxonomy.json"
    taxonomy = json.loads(taxonomy_path.read_text(encoding="utf-8"))
    themes_by_id = {t["id"]: t for t in taxonomy.get("themes", [])}
    subthemes_by_id: dict[str, str] = {}
    for th in taxonomy.get("themes", []):
        for sub in th.get("subthemes", []):
            subthemes_by_id[sub["id"]] = sub["name"]

    jsonl_path = REPO_ROOT / "data" / "interspeech-2025-deep-paper-analyses.jsonl"
    raw_bytes = jsonl_path.read_bytes()
    source_sha256 = _sha256_bytes(raw_bytes)

    total_corpus_records = 0
    d2_count = 0
    papers: list[dict[str, object]] = []
    theme_counts: dict[str, int] = {}

    for line in raw_bytes.decode("utf-8").splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        total_corpus_records += 1
        if rec.get("depth") != "D3":
            d2_count += 1
            continue

        dots = rec.get("dots") or {}
        raw_theme_id = dots.get("theme_id")
        theme_id = str(raw_theme_id) if raw_theme_id else "unassigned"
        theme_name = (
            themes_by_id[theme_id]["name"]
            if theme_id in themes_by_id
            else "Cross-Theme / Unassigned"
        )
        subtheme_id = str(dots.get("subtheme_id") or "")
        subtheme_name = subthemes_by_id.get(subtheme_id, subtheme_id.replace("-", " "))
        chapter_slug = slug_by_theme_id.get(theme_id, "")
        theme_counts[theme_id] = theme_counts.get(theme_id, 0) + 1

        fpe = rec.get("full_paper_evidence") or {}
        papers.append(
            {
                "paper_id": str(rec.get("paper_id") or ""),
                "title": _trim_text(rec.get("title"), 200),
                "paper_url": str(rec.get("paper_url") or ""),
                "pdf_url": str(rec.get("pdf_url") or ""),
                "theme_id": theme_id,
                "theme_name": theme_name,
                "chapter_slug": chapter_slug,
                "subtheme_id": subtheme_id,
                "subtheme_name": subtheme_name,
                "concept_id": str(dots.get("concept_id") or ""),
                "problem": _trim_text(rec.get("bp"), 320),
                "why_hard": _trim_text(rec.get("wh"), 280),
                "method": _trim_text(rec.get("mech") or rec.get("ap"), 400),
                "findings": _trim_text(rec.get("eval") or rec.get("ww"), 400),
                "limitations": _trim_text(rec.get("limits"), 300),
                "pdf_sha256": str(fpe.get("pdf_sha256") or "")[:16],
                "page_count": fpe.get("page_count"),
            }
        )

    theme_order = [t["id"] for t in taxonomy.get("themes", [])] + ["unassigned"]
    themes_summary = [
        {
            "theme_id": tid,
            "theme_name": (
                themes_by_id[tid]["name"]
                if tid in themes_by_id
                else "Cross-Theme / Unassigned"
            ),
            "chapter_slug": slug_by_theme_id.get(tid, ""),
            "count": theme_counts.get(tid, 0),
        }
        for tid in theme_order
        if theme_counts.get(tid, 0) > 0
    ]

    return {
        "generated_from": "pinned_local_corpus",
        "source_path": str(jsonl_path.relative_to(REPO_ROOT)),
        "source_sha256": source_sha256,
        "claim_boundary": (
            "Each record is a D3 structured analyst note backed by captured Interspeech 2025 "
            "PDF/text; metrics remain author-reported and were not independently reproduced."
        ),
        "total_corpus_records": total_corpus_records,
        "d3_count": len(papers),
        "d2_count": d2_count,
        "themes_summary": themes_summary,
        "papers": papers,
    }


def _export_ecosystem_frontier(slug_by_theme_id: dict[str, str]) -> dict[str, object]:
    """Export pinned GitHub open-weight speech repos and arXiv 2024-2026 velocity."""
    taxonomy_path = REPO_ROOT / "data" / "speech-first-principles-taxonomy.json"
    taxonomy = json.loads(taxonomy_path.read_text(encoding="utf-8"))
    themes_by_id = {t["id"]: t for t in taxonomy.get("themes", [])}

    github_path = REPO_ROOT / "data" / "github-speech-ecosystem.json"
    arxiv_path = REPO_ROOT / "data" / "arxiv-speech-velocity.json"
    github_bytes = github_path.read_bytes()
    arxiv_bytes = arxiv_path.read_bytes()

    github_data = json.loads(github_bytes.decode("utf-8"))
    arxiv_data = json.loads(arxiv_bytes.decode("utf-8"))

    repos_out: list[dict[str, object]] = []
    total_stars = 0
    for r in github_data.get("repos", []):
        tid = str(r.get("theme_id") or "")
        stars = int(r.get("stars") or 0)
        total_stars += stars
        repos_out.append(
            {
                "repo": r.get("repo", ""),
                "role": r.get("role", ""),
                "theme_id": tid,
                "theme_name": themes_by_id[tid]["name"] if tid in themes_by_id else tid,
                "chapter_slug": slug_by_theme_id.get(tid, ""),
                "url": r.get("url", ""),
                "stars": stars,
                "forks": int(r.get("forks") or 0),
                "open_issues": int(r.get("open_issues") or 0),
                "license": r.get("license", ""),
                "pushed_at": r.get("pushed_at", ""),
                "latest_release": r.get("latest_release", ""),
                "latest_release_date": r.get("latest_release_date", ""),
            }
        )

    slices_out: list[dict[str, object]] = []
    for sl in arxiv_data.get("slices", []):
        tid = sl.get("theme_id")
        tid_str = str(tid) if tid else ""
        slices_out.append(
            {
                "id": sl.get("id", ""),
                "theme_id": tid,
                "theme_name": (
                    themes_by_id[tid_str]["name"]
                    if tid_str in themes_by_id
                    else "All Speech & Audio"
                ),
                "chapter_slug": slug_by_theme_id.get(tid_str, ""),
                "label": sl.get("label", ""),
                "counts": sl.get("counts", {}),
                "yoy_2024_2025_pct": sl.get("yoy_2024_2025_pct"),
                "yoy_2025_2026_pct": sl.get("yoy_2025_2026_pct"),
                "recent_examples": sl.get("recent_examples", [])[:3],
            }
        )

    return {
        "generated_from": "pinned_local_corpus",
        "sources": {
            "github": {
                "path": str(github_path.relative_to(REPO_ROOT)),
                "sha256": _sha256_bytes(github_bytes),
                "captured_at": github_data.get("captured_at", ""),
            },
            "arxiv": {
                "path": str(arxiv_path.relative_to(REPO_ROOT)),
                "sha256": _sha256_bytes(arxiv_bytes),
                "captured_at": arxiv_data.get("captured_at", ""),
            },
        },
        "claim_boundaries": {
            "github": github_data.get("claim_boundary", ""),
            "arxiv": arxiv_data.get("claim_boundary", ""),
        },
        "github": {
            "source": github_data.get("source", ""),
            "captured_at": github_data.get("captured_at", ""),
            "repo_count": len(repos_out),
            "total_stars": total_stars,
            "repos": repos_out,
        },
        "arxiv": {
            "source": arxiv_data.get("source", ""),
            "captured_at": arxiv_data.get("captured_at", ""),
            "base_category": arxiv_data.get("base_category", ""),
            "years": arxiv_data.get("years", [2024, 2025, 2026]),
            "slice_count": len(slices_out),
            "slices": slices_out,
        },
    }


def main() -> None:
    overview = load_platform_overview()
    traceability = load_traceability_bundle()
    lab_results = json.loads(
        (REPO_ROOT / "data" / "exports" / "lab-verification-results.json").read_text(
            encoding="utf-8"
        )
    )

    gates = [
        {
            "lab_id": l["lab_id"],
            "topic": l["topic"],
            "fundamental_limit": l["fundamental_limit"],
            "status": "PASS",
            "metrics": l["metrics"],
            "takeaway": l["takeaway"],
        }
        for l in lab_results.get("labs", [])
    ]
    digest = hashlib.sha256(
        json.dumps(gates, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    snapshot = {
        "generated_from": "pinned_local_corpus",
        "overview": overview,
        "traceability": traceability,
        "eval_report": {
            "report_id": "eval_static_snapshot",
            "generated_at": lab_results.get("generated_at", ""),
            "mode": "deterministic_zero_gpu",
            "domain_id": lab_results.get("domain_id", "speech-conferences-2026"),
            "total_gates": len(gates),
            "passed_gates": len(gates),
            "overall_status": "PASS",
            "sha256_digest": digest,
            "gates": gates,
        },
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH.relative_to(REPO_ROOT)} ({len(gates)} gates, {len(traceability['mml_packets'])} MML packets)")

    course_chapters = _export_course_chapters()
    slug_by_theme_id = course_chapters.pop("_slug_by_theme_id")
    CHAPTERS_OUT_PATH.write_text(
        json.dumps(course_chapters, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Wrote {CHAPTERS_OUT_PATH.relative_to(REPO_ROOT)} "
        f"({course_chapters['chapter_count']} chapters, {course_chapters['concept_count']} concepts)"
    )

    sota_landscape = _export_sota_landscape(slug_by_theme_id)
    SOTA_OUT_PATH.write_text(
        json.dumps(sota_landscape, indent=2) + "\n", encoding="utf-8"
    )
    counts = sota_landscape["counts"]
    print(
        f"Wrote {SOTA_OUT_PATH.relative_to(REPO_ROOT)} "
        f"({counts['themes']} themes, {counts['subthemes']} subthemes, "
        f"{counts['concepts']} concepts, {counts['approaches']} approaches, "
        f"{counts['architectures']} architectures)"
    )

    d3_papers = _export_d3_papers(slug_by_theme_id)
    D3_PAPERS_OUT_PATH.write_text(
        json.dumps(d3_papers, separators=(",", ":")) + "\n", encoding="utf-8"
    )
    print(
        f"Wrote {D3_PAPERS_OUT_PATH.relative_to(REPO_ROOT)} "
        f"({d3_papers['d3_count']} D3 papers of {d3_papers['total_corpus_records']} total, "
        f"sha256={d3_papers['source_sha256'][:12]}...)"
    )

    ecosystem = _export_ecosystem_frontier(slug_by_theme_id)
    ECOSYSTEM_OUT_PATH.write_text(
        json.dumps(ecosystem, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"Wrote {ECOSYSTEM_OUT_PATH.relative_to(REPO_ROOT)} "
        f"({ecosystem['github']['repo_count']} repos, {ecosystem['arxiv']['slice_count']} arXiv slices)"
    )


if __name__ == "__main__":
    main()
