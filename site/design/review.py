"""Words and recall-first transfer practice shell for publish/review.html.

Prose follows clarity_audit.py rules: plain words, at most 20 words per sentence.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKTS = [json.loads(p.read_text()) for p in sorted((ROOT / "analysis" / "mml").glob("*.packet.json"))]
N_PKTS = len(PKTS)

REVIEW_PAGE = {
    "question": "Can you apply each speech mechanism to an unfamiliar problem before checking the rubric?",
    "answer": f"Practice recall-first transfer across all {N_PKTS} packets and export human meaning-review decisions.",
    "lede": "Every packet starts as a draft awaiting human meaning review. Write a brief attempt first to open each rubric.",
    "cards": [
        {"label": "MML packets", "value": str(N_PKTS), "note": "8 themes + trends + architectures"},
        {"label": "Fundamental limits", "value": "6", "note": "all 6 limits represented"},
        {"label": "Rule", "value": "Recall", "note": "attempt before seeing rubric"},
        {"label": "Export", "value": "JSON", "note": "apply with apply_meaning_review.py"},
    ],
    "context": [
        {"label": "Packets", "value": f"{N_PKTS} validated draft packets in analysis/mml/"},
        {"label": "Status", "value": "draft_awaiting_meaning_review (claims_allowed: false)"},
        {"label": "Storage", "value": "saved locally in browser; export JSON anytime"},
        {"label": "CLI", "value": "python3 scripts/apply_meaning_review.py"},
    ],
    "sections": [
        {
            "eyebrow": "How meaning review works",
            "heading": "Write your transfer answer first, then mark Accept, Revise, or Reject",
            "blocks": [
                {"type": "p", "text": "Reading an explanation feels easy until you test it on a fresh scenario."},
                {"type": "p", "text": "Type a short answer to each puzzle below to open the strong, partial, and misconception rubric."},
                {"type": "p", "text": "When finished, export your decisions JSON and run `scripts/apply_meaning_review.py` to record human sign-off."},
                {
                    "type": "raw",
                    "html": (
                        '<div class="card" style="margin-top:12px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap">'
                        '<span id="rv-summary">Loading packets...</span>'
                        '<button type="button" id="rv-export" class="ck-btn pri">Export Meaning-Review JSON</button>'
                        '</div><div id="review-root" style="margin-top:16px"></div>'
                    ),
                },
            ],
        },
    ],
    "source": "Loaded directly from `analysis/mml/*.packet.json` (audited by `scripts/why_ladder.py audit`).",
    "close": "Human meaning review turns a validated draft into a trusted brief. <i>Never skip the recall check.</i>",
}
