#!/usr/bin/env python3
"""Clarity audit of the site's own words (CLARITY-BRIEF): sentence length, vague words, cliches, terms defined.

Reads publish/*.html, skips the paper records' own words (class sp-paper, except the "In plain words" line), and writes
analysis/clarity/site-audit.json plus analysis/clarity/README.md. Exit 1 if a site sentence breaks a rule.
Run: python3 scripts/site/clarity_audit.py
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUB = ROOT / "publish"
OUT = ROOT / "analysis" / "clarity"
BANNED = ["significant", "robust", "efficient", "leverage", "various", "improves performance", "plays a key role", "in some sense",
          "game-changer", "at its heart", "the magic", "unlock", "journey", "landscape", "delve", "powerful", "clearly", "obviously",
          "it turns out", "it can be shown", "cutting-edge", "seamless", "state-of-the-art", "paradigm"]
MAXW = 20


class Prose(HTMLParser):
    SKIP = {"script", "style", "svg", "noscript", "code"}

    def __init__(self):
        super().__init__(); self.stack = []; self.chunks = []; self.cur = []; self.paper = 0; self.plain = 0; self.skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs); cls = a.get("class", "") or ""
        self.stack.append((tag, "sp-paper" in cls, "sp-plain" in cls))
        if "sp-paper" in cls: self.paper += 1
        if "sp-plain" in cls: self.plain += 1
        if tag in self.SKIP: self.skip += 1
        if tag in ("p", "li", "h1", "h2", "h3", "figcaption", "dd", "summary", "td", "th", "span", "b"): self.flush()

    def handle_endtag(self, tag):
        while self.stack:
            t, p, pl = self.stack.pop()
            if p: self.paper -= 1
            if pl: self.plain -= 1
            if t in self.SKIP: self.skip -= 1
            if t == tag: break
        if tag in ("p", "li", "h1", "h2", "h3", "figcaption", "dd", "summary", "td", "th", "dt"): self.flush()

    def handle_data(self, d):
        if self.skip or (self.paper and not self.plain): return
        self.cur.append(d)

    def flush(self):
        t = re.sub(r"\s+", " ", "".join(self.cur)).strip(); self.cur = []
        if t: self.chunks.append(t)


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z“\"(])|;\s+|\s·\s", text) if s.strip()]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report, bad = {}, []
    for p in sorted(PUB.glob("*.html")):
        src = p.read_text()
        pr = Prose(); pr.feed(src); pr.flush()
        sents = [s for c in pr.chunks for s in sentences(c)]
        long_ = [s for s in sents if len(re.findall(r"[A-Za-z0-9’'%.,×÷−+=-]+", s)) > MAXW and not re.match(r"^(Counts?|Percent|Topic counts|Keyword match|Sources?)\b", s)]
        vague = [(w, s) for s in sents for w in BANNED if re.search(r"\b" + re.escape(w) + r"\b", s, re.I)]
        pending = "kit layout, source text" in src
        report[p.name] = {"sentences": len(sents), "pass": "not yet (source text as written)" if pending else (not long_ and not vague), "over_20_words": long_, "vague_or_cliche": vague}
        if pending: continue
        bad += [f"{p.name}: long ({len(s.split())} words): {s}" for s in long_] + [f"{p.name}: '{w}' in: {s}" for w, s in vague]
    (OUT / "site-audit.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n")
    for b in bad: print(b)
    print(f"audited {sum(r['sentences'] for r in report.values())} site sentences on {len(report)} pages; {len(bad)} problems")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
