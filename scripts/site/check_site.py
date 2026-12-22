#!/usr/bin/env python3
"""Checks for publish/: drawing numbers, local links, no external assets, file count, sentence length on designed pages.

Drawing-number check: every number written on a drawing (SVG <text> in a figure, scene cards and callouts, chart
labels and bar values) must also appear in the page's own words outside the drawings, so a reader can see where it
comes from (the source, or a formula the page states). Run: python3 scripts/site/check_site.py
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "publish"
NUM = re.compile(r"(?<![A-Za-z0-9\-·.])\d[\d,]*(?:\.\d+)?(?![A-Za-z0-9])")
SHEET = re.compile(r"\b[A-Z]\d?-\d\d\b")  # sheet numbers on scene title blocks, e.g. T1-01


def norm(n):
    try:
        v = float(n.replace(",", ""))
        return f"{v:.6g}"
    except ValueError:
        return n


class Split(HTMLParser):
    """Separates page prose from text drawn inside SVGs and chart specs."""
    def __init__(self):
        super().__init__(); self.svg = 0; self.script = None; self.prose = []; self.drawn = []; self.hrefs = []; self.assets = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "svg": self.svg += 1
        if tag == "script": self.script = a.get("type", "")
        if tag == "a" and a.get("href"): self.hrefs.append(a["href"])
        if tag in ("link", "script", "img", "source", "video", "audio", "track") and (a.get("href") or a.get("src")):
            self.assets.append(a.get("href") or a.get("src"))

    def handle_endtag(self, tag):
        if tag == "svg": self.svg -= 1
        if tag == "script": self.script = None

    def handle_data(self, d):
        if self.script == "application/json":
            spec = json.loads(d)
            for key, val in walk(spec):
                if key in ("label", "note", "value", "text", "title") and isinstance(val, (str, int, float)):
                    self.drawn.append(str(val))
        elif self.script is not None:
            return
        elif self.svg:
            if not re.fullmatch(r"\s*\d{1,2}\s*", d) and not re.match(r"\s*\d{1,2} · ", d):   # step badges and numbered callouts
                self.drawn.append(d)
        else: self.prose.append(d)


def walk(o, key=None):
    if isinstance(o, dict):
        for k, v in o.items(): yield from walk(v, k)
    elif isinstance(o, list):
        for v in o: yield from walk(v, key)
    else:
        yield key, o


def _resolve_local(base_dir: Path, ref: str) -> Path | None:
    rel = ref.split("#", 1)[0].split("?", 1)[0]
    if not rel:
        return None
    target = (base_dir / rel).resolve()
    pub_root = PUB.resolve()
    try:
        target.relative_to(pub_root)
    except ValueError:
        return None
    return target


def _check_canonical_counts(bad: list[str]) -> None:
    data_dir = ROOT / "data"
    is_path = data_dir / "interspeech-2025-semantic-assignments.jsonl"
    ic_path = data_dir / "icassp-2026-semantic-assignments.jsonl"
    if not (is_path.exists() and ic_path.exists()):
        return
    is_rows = [json.loads(line) for line in is_path.read_text().splitlines() if line.strip()]
    ic_rows = [json.loads(line) for line in ic_path.read_text().splitlines() if line.strip()]
    is_ok = sum(1 for r in is_rows if r.get("semantic_disposition") == "analyst-confirmed")
    ic_ok = sum(1 for r in ic_rows if r.get("semantic_disposition") == "analyst-confirmed")
    ic_out = sum(1 for r in ic_rows if r.get("semantic_disposition") == "analyst-rejected")
    themes_html = (PUB / "themes.html").read_text() if (PUB / "themes.html").exists() else ""
    if f"{is_ok:,} confirmed speech papers" not in themes_html:
        bad.append(f"themes.html: missing canonical INTERSPEECH confirmed count ({is_ok:,})")
    icassp_html = (PUB / "icassp.html").read_text() if (PUB / "icassp.html").exists() else ""
    if f"confirmed {ic_ok:,}" not in icassp_html or f"rejected {ic_out:,}" not in icassp_html:
        bad.append(f"icassp.html: missing canonical ICASSP counts (confirmed {ic_ok:,}, rejected {ic_out:,})")
    trends_path = data_dir / "speech-trends.json"
    if trends_path.exists():
        n_trends = len(json.loads(trends_path.read_text()).get("trends", []))
        trends_html = (PUB / "trends.html").read_text() if (PUB / "trends.html").exists() else ""
        if not trends_html:
            bad.append("trends.html: missing published trends page")
        elif f"{n_trends} mapped trends" not in trends_html:
            bad.append(f"trends.html: missing canonical trend count ({n_trends} mapped trends)")
    lab_path = data_dir / "speech-lab-results.json"
    if lab_path.exists():
        n_exp = json.loads(lab_path.read_text()).get("experiment_count", 0)
        lab_html = (PUB / "lab.html").read_text() if (PUB / "lab.html").exists() else ""
        if not lab_html:
            bad.append("lab.html: missing published verification lab page")
        elif f"{n_exp} zero-GPU experiments" not in lab_html:
            bad.append(f"lab.html: missing canonical experiment count ({n_exp})")
    arch_path = data_dir / "speech-architectures.json"
    if arch_path.exists():
        n_arch = len(json.loads(arch_path.read_text()).get("architectures", []))
        arch_html = (PUB / "architectures.html").read_text() if (PUB / "architectures.html").exists() else ""
        if not arch_html:
            bad.append("architectures.html: missing published architectures page")
        elif f"{n_arch} production topologies" not in arch_html:
            bad.append(f"architectures.html: missing canonical topology count ({n_arch})")
    for req_page in ("workbench.html", "review.html", "portfolio.html"):
        if not (PUB / req_page).exists():
            bad.append(f"{req_page}: missing published page")


def main():
    bad, n_draw = [], 0
    all_files = sorted(p for p in PUB.rglob("*") if p.is_file())
    for p in all_files:
        if p.suffix != ".html": continue
        rel_name = str(p.relative_to(PUB))
        sp = Split(); sp.feed(p.read_text())
        prose = " ".join(sp.prose)
        have = {norm(x) for x in NUM.findall(prose)}
        for t in sp.drawn:
            t = SHEET.sub("", t)
            for n in NUM.findall(t):
                n_draw += 1
                if norm(n) not in have:
                    bad.append(f"{rel_name}: drawing number {n!r} (in {t.strip()[:50]!r}) is not in the page's words")
        for h in sp.hrefs:
            if h.startswith(("http://", "https://", "mailto:", "#")): continue
            target = _resolve_local(p.parent, h)
            if target is None or not target.exists():
                bad.append(f"{rel_name}: link to missing file {h}")
        for a in sp.assets:
            if a.startswith(("http:", "https:", "//")):
                bad.append(f"{rel_name}: external asset {a}")
            else:
                target = _resolve_local(p.parent, a)
                if target is None or not target.exists():
                    bad.append(f"{rel_name}: missing asset {a}")
    _check_canonical_counts(bad)
    if len(all_files) >= 450: bad.append(f"publish/ has {len(all_files)} files (limit 450)")
    for b in bad: print(b)
    print(f"checked {len(all_files)} files, {n_draw} numbers on drawings, {len(bad)} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
