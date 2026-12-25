#!/usr/bin/env python3
"""Parse and assemble Auralis OS downstream publications directly from content/handcrafted/*.md.

This script performs ZERO procedural prose generation. It strictly parses the
handcrafted markdown chapters (`content/handcrafted/00..09.md`) and keynote deck
(`content/handcrafted/KEYNOTE_DECK.md`) and syncs them into:
  1. research/whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.md (+ quiet Source Notes Appendix A)
  2. research/decks/AURALIS_CONFERENCE_KEYNOTE_DECK.md
  3. apps/web/src/data/concept-deep-whys.json (preserving concepts/trends/architectures/labs)
  4. apps/web/public/downloads/*.md
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
HANDCRAFTED_DIR = REPO_ROOT / "content" / "handcrafted"
WHITEPAPER_MD = REPO_ROOT / "research" / "whitepapers" / "AURALIS_SPEECH_SOTA_WHITEPAPER.md"
KEYNOTE_MD = REPO_ROOT / "research" / "decks" / "AURALIS_CONFERENCE_KEYNOTE_DECK.md"
BUNDLE_JSON = REPO_ROOT / "apps" / "web" / "src" / "data" / "concept-deep-whys.json"
DOWNLOADS_DIR = REPO_ROOT / "apps" / "web" / "public" / "downloads"

CHAPTER_FILES = [
    (0, "00-why-computers-still-mishear-us.md"),
    (1, "01-why-your-voice-changes-in-a-bathroom.md"),
    (2, "02-why-two-voices-tangle-into-one-wave.md"),
    (3, "03-why-high-accuracy-still-misses-medicine-names.md"),
    (4, "04-why-voice-assistants-interrupt-you-mid-thought.md"),
    (5, "05-why-a-voice-computer-runs-out-of-memory-mid-call.md"),
    (6, "06-why-average-scores-hide-a-sixfold-gap-for-real-speakers.md"),
    (7, "07-why-one-language-model-drops-accents-and-mixed-sentences.md"),
    (8, "08-why-a-detector-that-passes-in-the-lab-fails-on-a-real-phone-call.md"),
    (9, "09-next-five-years-and-real-world-value.md"),
]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _clean_md_inline(text: str) -> str:
    text = text.strip()
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def _extract_section(body: str, heading: str) -> str:
    pattern = rf"^##\s+{re.escape(heading)}\s*$(.*?)(?=^##\s+|\Z)"
    m = re.search(pattern, body, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def _extract_subsection(section: str, prefix: str) -> str:
    pattern = rf"^###\s+{re.escape(prefix)}[^\n]*\n(.*?)(?=^###\s+|\Z)"
    m = re.search(pattern, section, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def parse_handcrafted_chapter(chapter_no: int, path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()

    title = ""
    subtitle = ""
    for line in lines:
        s = line.strip()
        if not title and s.startswith("# "):
            title = _clean_md_inline(s[2:])
        elif title and not subtitle and s.startswith("*") and s.endswith("*"):
            subtitle = _clean_md_inline(s.strip("*"))
            break

    big_question = _clean_md_inline(_extract_section(raw, "The Big Question"))
    plain_sec = _extract_section(raw, "Plain Answer")

    everyday_words: list[str] = []
    ew_match = re.search(r"\*\*Everyday words:\*\*\s*(.+)", plain_sec)
    if ew_match:
        everyday_words = [w.strip(" `") for w in ew_match.group(1).split(",") if w.strip(" `")]

    # Plain answer body paragraphs (excluding the Everyday words line)
    plain_paras = [
        _clean_md_inline(p)
        for p in plain_sec.split("\n\n")
        if p.strip() and not p.strip().startswith("**Everyday words:**")
    ]
    plain_answer = " ".join(plain_paras)

    why_sec = _extract_section(raw, "Why It Works — Five Steps Down")
    what_changed = _clean_md_inline(_extract_subsection(why_sec, "1."))
    why_it_helps = _clean_md_inline(_extract_subsection(why_sec, "2."))
    why_that_matters = _clean_md_inline(_extract_subsection(why_sec, "3."))
    simple_picture = _clean_md_inline(_extract_subsection(why_sec, "4."))
    disproof_test = _clean_md_inline(_extract_subsection(why_sec, "5."))

    limit_match = re.search(r"Fundamental Limit:\s*`([a-z_]+)`", why_sec)
    fundamental_limit = limit_match.group(1) if limit_match else "information"

    case_sec = _extract_section(raw, "Real Everyday Case")
    ex_match = re.search(
        r"\*\*What actually happens:\*\*\s*(.*?)(?=\n\n\*\*What this single case does not cover:|\Z)",
        case_sec,
        flags=re.S,
    )
    cov_match = re.search(
        r"\*\*What this single case does not cover:\*\*\s*(.*)",
        case_sec,
        flags=re.S,
    )
    real_example = _clean_md_inline(ex_match.group(1)) if ex_match else ""
    not_preserved = _clean_md_inline(cov_match.group(1)) if cov_match else ""

    quiz_sec = _extract_section(raw, "Check Your Understanding")

    def _bullet_val(label: str) -> str:
        m = re.search(rf"-\s+\*\*{re.escape(label)}:\*\*\s*(.+)", quiz_sec)
        return _clean_md_inline(m.group(1)) if m else ""

    return {
        "chapter_no": chapter_no,
        "handcrafted_path": str(path.relative_to(REPO_ROOT)),
        "handcrafted_sha256": _sha256(path),
        "raw_md": raw.strip(),
        "title": title,
        "subtitle": subtitle,
        "big_question": big_question,
        "plain_answer": plain_answer,
        "everyday_words": everyday_words,
        "fundamental_limit": fundamental_limit,
        "why_ladder": {
            "what_changed": what_changed,
            "why_it_helps": why_it_helps,
            "why_that_matters": why_that_matters,
            "fundamental_limit": fundamental_limit,
            "simple_picture": simple_picture,
            "disproof_test": disproof_test,
        },
        "analogy": {
            "example": real_example,
            "what_analogy_does_not_preserve": not_preserved,
        },
        "transfer_puzzle": {
            "scenario": _bullet_val("Scenario"),
            "question": _bullet_val("Question"),
            "rubric": {
                "strong": _bullet_val("Strong Answer"),
                "partial": _bullet_val("Partial Answer"),
                "misconception": _bullet_val("Common Misconception"),
            },
        },
    }


def parse_handcrafted_keynote(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8")
    blocks = re.split(r"^##\s+Slide\s+(\d+):\s*", raw, flags=re.M)
    slides: list[dict] = []
    for i in range(1, len(blocks), 2):
        slide_no = int(blocks[i])
        body = blocks[i + 1]
        lines = body.splitlines()
        title = _clean_md_inline(lines[0]) if lines else f"Slide {slide_no}"
        rest = "\n".join(lines[1:])

        def _meta(label: str) -> str:
            m = re.search(rf"-\s+\*\*{re.escape(label)}:\*\*\s*(.+)", rest)
            return _clean_md_inline(m.group(1)) if m else ""

        bullets_sec = re.search(
            r"^###\s+Teaching Bullets\s*$(.*?)(?=^###\s+|\Z)",
            rest,
            flags=re.M | re.S,
        )
        bullets: list[str] = []
        if bullets_sec:
            for ln in bullets_sec.group(1).splitlines():
                s = ln.strip()
                if s.startswith("- "):
                    bullets.append(_clean_md_inline(s[2:]))

        notes_sec = re.search(
            r"^###\s+Speaker Notes\s*$(.*?)(?=^---\s*$|\Z)",
            rest,
            flags=re.M | re.S,
        )
        speaker_notes = _clean_md_inline(notes_sec.group(1)) if notes_sec else ""

        slides.append(
            {
                "slide_no": slide_no,
                "kicker": _meta("Kicker"),
                "title": title,
                "subtitle": _meta("Subtitle"),
                "bullets": bullets,
                "key_figure": {
                    "value": _meta("Key Figure Value"),
                    "label": _meta("Key Figure Label"),
                    "context": _meta("Key Figure Context"),
                },
                "speaker_notes": speaker_notes,
                "verified_source": _meta("Verified Source"),
            }
        )
    return slides


def build_compiled_whitepaper_md(parsed_chapters: list[dict], source_manifest: list[dict]) -> str:
    parts: list[str] = [
        "# Why Computers Still Mishear Us — A Plain-Language Speech Guide",
        "",
        "*How human sound, room echoes, thinking pauses, memory limits, speaker differences, and phone lines shape every voice system — explained from first principles in everyday words.*",
        "",
        "---",
        "",
    ]

    for ch in parsed_chapters:
        ch_no = ch["chapter_no"]
        raw_lines = ch["raw_md"].splitlines()
        # Demote chapter H1 -> H2 and H2 -> H3, H3 -> H4 for unified document hierarchy
        for line in raw_lines:
            if line.startswith("### "):
                parts.append("#### " + line[4:])
            elif line.startswith("## "):
                parts.append("### " + line[3:])
            elif line.startswith("# "):
                parts.append(f"## Chapter 0{ch_no}: " + line[2:])
            else:
                parts.append(line)
        parts.extend(["", "---", ""])

    # Quiet Source Notes Appendix A at the very end
    parts.extend(
        [
            "## Appendix A: Source Notes & Review Lock",
            "",
            "- **Review Status:** `draft_awaiting_meaning_review`",
            "- **Claims Allowed:** `false` (until human meaning review is completed)",
            "- **Inspection Scope:** `complete_source_read`",
            "- **Forward Outlook Scope:** Chapter 09 is explicitly marked Forward Outlook / Market Thesis (`2026–2030`) and is not a guaranteed forecast.",
            "",
            "### Handcrafted Source Files (SHA-256)",
            "",
            "| File | SHA-256 |",
            "|---|---|",
        ]
    )
    for ch in parsed_chapters:
        parts.append(f"| `{ch['handcrafted_path']}` | `{ch['handcrafted_sha256']}` |")

    if source_manifest:
        parts.extend(
            [
                "",
                "### Underlying Pinned Repository Evidence",
                "",
                "| Path | Scope | SHA-256 |",
                "|---|---|---|",
            ]
        )
        for item in source_manifest:
            parts.append(
                f"| `{item.get('path', '')}` | `{item.get('inspection_scope', '')}` | `{item.get('sha256', '')}` |"
            )

    return "\n".join(parts).strip() + "\n"


def main() -> None:
    bundle = json.loads(BUNDLE_JSON.read_text(encoding="utf-8"))
    existing_chapters = {ch["chapter_no"]: ch for ch in bundle.get("whitepaper_chapters", [])}
    existing_slides = {sl["slide_no"]: sl for sl in bundle.get("keynote_slides", [])}

    parsed_chapters = [
        parse_handcrafted_chapter(ch_no, HANDCRAFTED_DIR / fname)
        for ch_no, fname in CHAPTER_FILES
    ]
    parsed_slides = parse_handcrafted_keynote(HANDCRAFTED_DIR / "KEYNOTE_DECK.md")

    assert len(parsed_chapters) == 10, f"Expected 10 chapters, got {len(parsed_chapters)}"
    assert len(parsed_slides) == 14, f"Expected 14 slides, got {len(parsed_slides)}"

    # 1. Compile research/whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.md
    source_manifest = bundle.get("metadata", {}).get("source_manifest", [])
    compiled_wp = build_compiled_whitepaper_md(parsed_chapters, source_manifest)
    WHITEPAPER_MD.parent.mkdir(parents=True, exist_ok=True)
    WHITEPAPER_MD.write_text(compiled_wp, encoding="utf-8")

    # 2. Copy content/handcrafted/KEYNOTE_DECK.md -> research/decks/AURALIS_CONFERENCE_KEYNOTE_DECK.md
    KEYNOTE_MD.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(HANDCRAFTED_DIR / "KEYNOTE_DECK.md", KEYNOTE_MD)

    # 3. Update concept-deep-whys.json (preserving concepts, trends, architectures, labs, metadata schema)
    bundle["metadata"]["title"] = "Why Computers Still Mishear Us — A Plain-Language Speech Guide"
    bundle["metadata"]["claim_boundary"] = (
        "Every physical and human number in Chapters 00–08 traces to a local repeatable check in this repository; "
        "Chapter 09 is explicitly marked Forward Outlook / Market Thesis (2026–2030). "
        "Draft remains locked under human meaning review."
    )

    new_chapters: list[dict] = []
    for ch in parsed_chapters:
        ch_no = ch["chapter_no"]
        prev = existing_chapters.get(ch_no)
        if prev is not None:
            merged = dict(prev)
            merged["title"] = ch["title"]
            merged["subtitle"] = ch["subtitle"]
            merged["big_question"] = ch["big_question"]
            merged["plain_answer"] = ch["plain_answer"]
            merged["everyday_words"] = ch["everyday_words"]
            merged["fundamental_limit"] = ch["fundamental_limit"]
            merged["why_ladder"] = ch["why_ladder"]
            merged["analogy"] = ch["analogy"]
            merged["transfer_puzzle"] = ch["transfer_puzzle"]
            merged["source_sha256"] = ch["handcrafted_sha256"]
            new_chapters.append(merged)
        else:
            # Chapter 09: Forward Outlook / Market Thesis
            new_chapters.append(
                {
                    "chapter_no": 9,
                    "slug": "09-next-five-years-and-real-world-value",
                    "pillar_slug": "09",
                    "theme_id": "forward-outlook-market-thesis",
                    "title": ch["title"],
                    "subtitle": ch["subtitle"],
                    "illustration_path": "./illustrations/25d/08.jpg",
                    "fundamental_limit": ch["fundamental_limit"],
                    "interspeech_2025_placements": 0,
                    "interspeech_2025_d3_full_papers": 0,
                    "concept_count": 0,
                    "big_question": ch["big_question"],
                    "plain_answer": ch["plain_answer"],
                    "everyday_words": ch["everyday_words"],
                    "why_ladder": ch["why_ladder"],
                    "analogy": ch["analogy"],
                    "transfer_puzzle": ch["transfer_puzzle"],
                    "subthemes": [],
                    "lab_proof": None,
                    "sota_trends": [],
                    "source_sha256": ch["handcrafted_sha256"],
                    "claim_boundary": "Forward Outlook / Market Thesis (2026–2030) — not a guaranteed forecast.",
                    "review_status": "draft_awaiting_meaning_review",
                    "claims_allowed": False,
                }
            )

    new_slides: list[dict] = []
    for sl in parsed_slides:
        sl_no = sl["slide_no"]
        prev = existing_slides.get(sl_no, {})
        new_slides.append(
            {
                "slide_no": sl_no,
                "kicker": sl["kicker"],
                "title": sl["title"],
                "subtitle": sl["subtitle"],
                "bullets": sl["bullets"],
                "key_figure": sl["key_figure"],
                "illustration_path": prev.get("illustration_path", "./illustrations/25d/01.jpg"),
                "chart_kind": prev.get("chart_kind", "taxonomy-overview"),
                "speaker_notes": sl["speaker_notes"],
                "verified_source": sl["verified_source"],
            }
        )

    bundle["whitepaper_chapters"] = new_chapters
    bundle["keynote_slides"] = new_slides
    bundle["counts"]["whitepaper_chapters"] = len(new_chapters)
    bundle["counts"]["keynote_slides"] = len(new_slides)

    BUNDLE_JSON.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Copy both .md files into apps/web/public/downloads/
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy2(WHITEPAPER_MD, DOWNLOADS_DIR / WHITEPAPER_MD.name)
    shutil.copy2(KEYNOTE_MD, DOWNLOADS_DIR / KEYNOTE_MD.name)

    print(
        f"Synced {len(new_chapters)} handcrafted chapters & {len(new_slides)} keynote slides -> "
        f"{WHITEPAPER_MD.relative_to(REPO_ROOT)}, {KEYNOTE_MD.relative_to(REPO_ROOT)}, "
        f"{BUNDLE_JSON.relative_to(REPO_ROOT)}, and apps/web/public/downloads/"
    )


if __name__ == "__main__":
    main()
