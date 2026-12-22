#!/usr/bin/env python3
"""Build the speech-conferences site on the board kit (site/kit, vendored from course-concept-library 9fcb0c2).

Sources (read only): data/speech-first-principles-taxonomy.json (8 themes, 34 subthemes, concepts),
data/speech-subtheme-syntheses.json (paper counts per subtheme), reports/blogs/*.md (the four paper records shown
per subtheme), data/icassp-2026-themes.json (ICASSP title map), course_spine.py (the plain course).
Words and drawings written for the site: site/design/*.py. Output: publish/ (one flat folder, self-contained).
Run: python3 scripts/site/build_site.py
"""
import html, importlib, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "site"
KIT = SITE / "kit"
DESIGN = SITE / "design"
DATA = ROOT / "data"
OUT = ROOT / "publish"
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(DESIGN))
sys.path.insert(0, str(ROOT / "scripts" / "site"))
import render_lecture as R  # noqa: E402
import components as C  # noqa: E402
import scenes as SC  # noqa: E402
import art  # noqa: E402

SC.BUILDERS.update(speech_chain=art.speech_chain, busy_room=art.busy_room, three_voices=art.three_voices, voice_lock=art.voice_lock, recording_session=art.recording_session)

esc = html.escape
R.CHIPS.update({"from the source": "t-le", "from the paper": "t-le", "from the data": "t-le", "counted": "t-wo"})
BRAND, MARK = "Speech research atlas", "s."
GLYPH = ["more/microphone", "more/sound-waves", "more/speech-bubble", "more/people", "more/speaker", "more/hearing-aid-ear", "more/globe", "more/scales-outline"]
SHORT = ["Sound, bodies and rooms", "Listening through noise", "From sound to words", "From words to meaning",
         "Making speech", "People, not noise", "Many languages", "Evidence and consequences"]
BLOGS = sorted((ROOT / "reports" / "blogs").glob("*.md"))
REPO = "https://github.com/mehtama1234/speech-conferences-2026/blob/master/"


# ----------------------------------------------------------------------------- sources

def load_sources():
    tx = json.loads((DATA / "speech-first-principles-taxonomy.json").read_text())
    syn = {r["subtheme_id"]: r for r in json.loads((DATA / "speech-subtheme-syntheses.json").read_text())["records"]}
    themes = tx["themes"]
    for i, t in enumerate(themes):
        md = BLOGS[i].read_text()
        t["blog"] = BLOGS[i].name
        for s in t["subthemes"]:
            s["syn"] = syn[s["id"]]
            body = md.split(f"## {s['name']}\n", 1)[1].split("\n## ", 1)[0]
            s["papers"] = []
            for title, url, depth, rest in re.findall(r"^- \[(.+?)\]\((.+?)\) \((D\d)\): (.*)$", body, re.M):
                did, rest = rest.split(" **Measured or tested:** ", 1)
                meas, lim = rest.split(" **Limit:** ", 1)
                s["papers"].append({"title": title, "url": url, "depth": depth, "did": did, "measured": meas, "limit": lim})
    return themes


def load_trends():
    tr_path = DATA / "speech-trends.json"
    src_path = DATA / "speech-cross-arena-sources.json"
    if not (tr_path.exists() and src_path.exists()):
        return {}, {}
    trends = json.loads(tr_path.read_text())["trends"]
    sources = {s["id"]: s for s in json.loads(src_path.read_text())["sources"]}
    by_theme = {}
    for tr in trends:
        by_theme.setdefault(tr["theme_id"], []).append(tr)
    return by_theme, sources


def _trend_source_links(sids, sources):
    links = []
    for sid in sids:
        s = sources.get(sid)
        if not s:
            continue
        links.append(f'<a href="{esc(s["url"])}" rel="noopener">{esc(s["org"])} ({s["year"]})</a>')
    return ", ".join(links)


def trend_cards_html(t_trends, sources, sub_names, compact=False):
    cards = []
    for tr in t_trends:
        subs = ", ".join(esc(sub_names[sid]) for sid in tr["subtheme_ids"] if sid in sub_names)
        lab_links = _trend_source_links(tr["lab_signal"].get("source_ids", []), sources)
        ind_links = _trend_source_links(tr["industry_signal"].get("source_ids", []), sources)
        src_parts = [p for p in (lab_links, ind_links) if p]
        src_line = f'<p class="sp-note"><b>Sources:</b> {"; ".join(src_parts)}.</p>' if src_parts else ""
        if compact:
            cards.append(
                f'<article class="card"><p class="rs-k">{esc(tr["maturity"].replace("-", " "))} · {esc(tr["direction"])}</p>'
                f'<h3>{esc(tr["name"])}</h3>'
                f'<p><b>Academia.</b> {tr["academia_signal"]["summary"]}</p>'
                f'<p><b>Labs.</b> {tr["lab_signal"]["summary"]}</p>'
                f'<p><b>Industry.</b> {tr["industry_signal"]["summary"]}</p>'
                f'<p><b>Gap.</b> {tr["academia_vs_industry_gap"]}</p>{src_line}</article>'
            )
        else:
            cards.append(
                f'<article class="card"><p class="rs-k">{esc(tr["maturity"].replace("-", " "))} · {esc(tr["direction"])}</p>'
                f'<h3>{esc(tr["name"])}</h3>'
                f'<p class="sp-note"><b>Subthemes:</b> {subs}.</p>'
                f'<p><b>Bottleneck.</b> {tr["bottleneck_solved"]}</p>'
                f'<p><b>Academia.</b> {tr["academia_signal"]["summary"]}</p>'
                f'<p><b>Labs.</b> {tr["lab_signal"]["summary"]}</p>'
                f'<p><b>Industry.</b> {tr["industry_signal"]["summary"]}</p>'
                f'<p><b>Where they diverge.</b> {tr["academia_vs_industry_gap"]}</p>'
                f'<p><b>Open limit.</b> {tr["open_limits"]}</p>{src_line}</article>'
            )
    return f'<div class="sp-papers">{"".join(cards)}</div>'


def design(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError:
        return None


# ----------------------------------------------------------------------------- page parts

def page(title, desc, body):
    return R.page_shell(title, desc, body, kit=".", extra_head='<link rel="stylesheet" href="site.css">\n')


def footer(eb, line, buttons, nx=""):
    btns = "".join(f'<a class="ck-btn{" pri" if i == 0 else ""}" href="{h}">{esc(t)}</a>' for i, (t, h) in enumerate(buttons))
    return f'<footer class="rs-close"><p class="eb">{esc(eb)}</p><p class="rs-h2" style="max-width:26em">{line}</p>{nx}<div class="rs-btns">{btns}</div></footer>'


def sec(eyebrow, heading, inner, intro="", sid=""):
    i = f' id="{sid}"' if sid else ""
    return f'<section class="ck-sec"{i}>{R.section_head(eyebrow, heading, intro)}{inner}</section>'


def blocks_html(blocks):
    out = []
    for b in blocks or []:
        t = b["type"]
        if t == "h3": out.append(f'<h3 class="ck-h3">{R.inline(b["text"])}</h3>')
        elif t == "raw": out.append(b["html"])
        elif t in ("panel", "drawing"): out.append(R.panel_html(b["d"]))
        elif t == "ladder": out.append(C.ladder(b["rungs"], b.get("at")))
        elif t == "compare": out.append(C.compare_table(b["head"], b["rows"], b.get("pick"), b.get("caption", "")))
        elif t == "meaning": out.append(C.meaning_strip([tuple(x) for x in b["pairs"]]))
        elif t == "words": out.append(words_html(b["items"]))
        else: out.append(R.block_html(b))
    return "".join(out)


def words_html(items):
    lis = "".join(f'<div><dt>{esc(w)}</dt><dd>{R.inline(m)}</dd></div>' for w, m in items)
    return f'<dl class="sp-words">{lis}</dl>'


def plate(eyebrow, heading, blocks, side=None, wide=None, sid="", point=""):
    side = side or []
    side = side if isinstance(side, list) else [side]
    head = f'<p class="eb">{esc(eyebrow)}</p><h2 class="rs-h2">{R.turn_html(heading)}</h2>' + (f'<p class="ck-point">{R.inline(point)}</p>' if point else "")
    w = "".join(R.scene_block(x) if (x.get("scene") or x.get("board")) else R.panel_html(x) for x in (wide or []))
    i = f' id="{sid}"' if sid else ""
    if side:
        sh = "".join(R.panel_html(d) for d in side)
        return f'<section class="ck-plate"{i}><div class="ck-prose">{head}{blocks_html(blocks)}</div><div class="ck-side">{sh}</div>{w}</section>'
    return f'<section class="ck-plate"{i} style="grid-template-columns:minmax(0,1fr)"><div class="ck-prose">{head}{blocks_html(blocks)}</div>{w}</section>'


def papers_html(papers, sub_name, plain=None):
    cards = []
    for p in papers:
        pl = next((v for k, v in (plain or {}).items() if p["title"].startswith(k)), "")
        cards.append(
            f'<article class="sp-paper"><p class="rs-k">{p["depth"]} · {"full paper read" if p["depth"] == "D3" else "abstract read"}</p>'
            f'<h3><a href="{esc(p["url"])}" rel="noopener">{esc(p["title"])}</a></h3>'
            + (f'<p class="sp-plain"><b>In plain words.</b> {esc(pl)}</p>' if pl else "") +
            f'<p><b>What they did.</b> {esc(p["did"])}</p><p><b>Where it stops.</b> {esc(p["limit"])}</p>'
            f'<details><summary>The sentence the record took from the paper</summary><p>{esc(p["measured"])}</p></details></article>')
    return (f'<div class="sp-papers-h"><p class="lab">Four papers filed under “{esc(sub_name)}”</p>'
            f'<p class="sp-note">“In plain words” is our summary. The other lines are the record’s own words. INTERSPEECH 2025.</p></div><div class="sp-papers">{"".join(cards)}</div>')


def counts_panel(t, i):
    rows = [(s["name"], s["syn"]["d3_paper_count"], s["syn"]["d2_paper_count"]) for s in t["subthemes"]]
    total = sum(a + b for _, a, b in rows)
    items = [{"label": n, "value": a + b, "em": a + b == max(x + y for _, x, y in rows)} for n, a, b in rows]
    return {"panel": "How many reviewed papers sit under each part", "chip": "counted",
            "chart": {"type": "bars", "title": f"Reviewed INTERSPEECH 2025 papers per part of theme {i + 1}", "items": items, "unit": " papers"},
            "caption": f"{total} reviewed papers in all. " + "; ".join(f"{n}: {a + b} ({a} read in full, {b} from the abstract)" for n, a, b in rows) + ". Counted from the subtheme syntheses file."}


# ----------------------------------------------------------------------------- theme page

def load_mml_packet(rel_path):
    pkt_path = ROOT / rel_path
    if not pkt_path.exists():
        return None
    return json.loads(pkt_path.read_text())


def mml_section(pkt_rel, brief_rel, pkt):
    wl = pkt["why_ladder"]
    l1 = pkt["mml"]["layer_1"]
    l2 = pkt["mml"]["layer_2"]
    rungs = [
        {"title": "1 · What changed", "text": wl["what_changed"]},
        {"title": "2 · Why it helps", "text": wl["why_it_helps"]},
        {"title": f"3 · Fundamental limit ({wl['fundamental_limit'].replace('_', ' ')})", "text": wl["why_that_matters"]},
        {"title": "4 · Simple picture", "text": wl["simple_picture"]},
        {"title": "5 · Disproof test", "text": wl["disproof_test"]},
    ]
    words = ", ".join(esc(w) for w in l1["everyday_words"])
    ladder_html = C.ladder(rungs, at=2)
    transfer_html = (
        f'<div class="sp-papers">'
        f'<article class="card"><p class="rs-k">Layer 1 · Everyday words ({words})</p>'
        f'<h3>{esc(l1["question_and_purpose"])}</h3>'
        f'<p>{esc(l1["layer_1_plain_answer"])}</p>'
        f'<p><b>When the answer changes.</b> {esc(l1["answer_changing_condition"])}</p></article>'
        f'<article class="card"><p class="rs-k">Layer 2 · Analogy and transfer puzzle</p>'
        f'<h3>Check if the mechanism transfers</h3>'
        f'<p><b>Familiar scene.</b> {esc(l2["familiar_situation"])}</p>'
        f'<p><b>Where the analogy breaks.</b> {esc(l2["what_analogy_does_not_preserve"])}</p>'
        f'<p><b>Transfer puzzle.</b> {esc(l2["transfer_puzzle"])}</p>'
        f'<details class="ck-reveal"><summary><span>Open transfer rubric (strong / partial / misconception)</span></summary>'
        f'<div><p><b>Strong.</b> {esc(l2["rubric"]["strong"])}</p>'
        f'<p><b>Partial.</b> {esc(l2["rubric"]["partial"])}</p>'
        f'<p><b>Misconception.</b> {esc(l2["rubric"]["misconception"])}</p></div></details></article>'
        f'</div>'
        f'<p class="sp-note" style="margin-top:12px">Status: <code>{esc(pkt["review_status"])}</code> · '
        f'Packet: <a href="{REPO}{esc(pkt_rel)}">{esc(Path(pkt_rel).name)}</a> · '
        f'Brief: <a href="{REPO}{esc(brief_rel)}">{esc(Path(brief_rel).name)}</a>.</p>'
    )
    return sec("First-principles Why-Ladder & MML", "Five rungs to the limit, plus a transfer puzzle", ladder_html + transfer_html, sid="why-ladder")


def load_theme_mml(i):
    return load_mml_packet(f"analysis/mml/theme-{i + 1}.packet.json")


def mml_theme_section(i, pkt):
    return mml_section(f"analysis/mml/theme-{i + 1}.packet.json", f"reports/MML_THEME_{i + 1}_BRIEF.md", pkt)


def theme_page(i, t, themes, trends_by_theme=None, sources=None):
    d = design(f"theme{i + 1}")
    D = d.THEME if d else {}
    n_rev = sum(s["syn"]["reviewed_paper_count"] for s in t["subthemes"])
    n_d3 = sum(s["syn"]["d3_paper_count"] for s in t["subthemes"])
    cards = D.get("cards") or [{"label": "Papers reviewed", "value": str(n_rev), "note": "INTERSPEECH 2025"},
                               {"label": "Read in full", "value": str(n_d3), "note": "the rest from abstracts"},
                               {"label": "Parts", "value": str(len(t["subthemes"])), "note": "subthemes"}]
    q = D.get("question", t["question"])
    a = D.get("answer", t["recurring_move"])
    body = [R.hero_html(BRAND, MARK, f"Theme {i + 1} of 8", f"Theme {i + 1} · {SHORT[i]}", f"{esc(q)} <i>{esc(a)}</i>",
                        R.inline(D.get("lede", "")), cards, long=True),
            '<main id="main" style="display:contents">',
            R.strip_html([{"label": "Theme", "value": f"{i + 1} of 8"}, {"label": "Papers reviewed", "value": f"{n_rev} (subtheme files; a paper can sit in two)"},
                          {"label": "Read in full", "value": str(n_d3)}, {"label": "Treatment", "value": "designed drawings, clarity pass" if d else "kit layout, source text"}], "Theme page")]
    if D:
        left = R.section_head("The problem in plain words", D["intro_heading"]) + '<div class="ck-prose" style="margin-top:16px">' + blocks_html(D["intro"]) + "</div>"
        right = f'<aside class="card" aria-label="Words this page uses"><p class="rs-k">Words this page uses</p><h3>Read these first</h3>{words_html(D["words"])}</aside>'
        body.append(f'<section class="ck-concept ck-intro"><div>{left}</div><div>{right}</div></section>')
        if D.get("scene"):
            body.append('<section class="ck-sec" aria-label="The running example">' + R.scene_block(D["scene"]) + "</section>")
    else:
        body.append(sec("The problem", t["question"], f'<div class="ck-prose"><p>{esc(t["ordinary_problem"])}</p><p>{esc(t["naive_failure"])}</p><p>{esc(t["tradeoff"])}</p></div>'))
    subs = t["subthemes"]
    heads = [(D.get("subs", {}).get(s["id"], {}).get("heading") or s["name"]) for s in subs]
    jump = "".join(f'<li><a href="#idea-{k + 1}"><i>{k + 1}</i><span>{esc(R.split_turn(h)[0])}</span></a></li>' for k, h in enumerate(heads))
    body.append(f'<nav class="ck-jump" aria-label="Jump to a part"><b>Parts</b><ol>{jump}</ol></nav>')
    rail = "".join(f'<li><a href="#idea-{k + 1}"><span class="lab">Part {k + 1} of {len(subs)}</span><span>{esc(h)}</span></a></li>' for k, h in enumerate(heads))
    body.append(f'<nav aria-label="The parts of this theme"><p class="eb" style="margin:8px 0 12px">The parts</p><ol class="ck-rail" style="--n:{len(subs) if len(subs) <= 5 else 3}">{rail}</ol></nav>')
    for k, s in enumerate(subs):
        S = D.get("subs", {}).get(s["id"])
        if S:
            blocks = list(S["blocks"]) + [{"type": "words", "items": S["words"]}]
            body.append(plate(f"Part {k + 1} of {len(subs)} · {s['syn']['reviewed_paper_count']} papers", S["heading"], blocks, S.get("drawing"), S.get("wide"), f"idea-{k + 1}", S.get("point", "")))
        else:
            blocks = [{"type": "p", "text": s["derivation_boundary"]}, {"type": "words", "items": [(c["name"], c["definition"]) for c in s["concepts"]]}]
            body.append(plate(f"Part {k + 1} of {len(subs)}", s["name"], blocks, None, None, f"idea-{k + 1}"))
        body.append(f'<section class="ck-sec sp-ev">{papers_html(s["papers"], s["name"], D.get("plain"))}</section>')
    mml_pkt = load_theme_mml(i)
    if mml_pkt:
        body.append(mml_theme_section(i, mml_pkt))
    t_trends = (trends_by_theme or {}).get(t["id"], [])
    if t_trends:
        sub_names = {s["id"]: s["name"] for s in subs}
        trend_inner = (
            trend_cards_html(t_trends, sources or {}, sub_names, compact=True)
            + f'<p class="sp-note" style="margin-top:12px"><a href="trends.html#theme-{i + 1}">Open the full cross-arena trends radar</a> for all eight themes.</p>'
        )
        body.append(sec("Where this theme is moving", "Academia, industrial labs, and production side by side", trend_inner, sid="trends"))
    body.append(sec("How much evidence", "Where the reviewed papers fall in this theme", R.panel_html(counts_panel(t, i))))
    if D.get("check"):
        qs = "".join(f'<details class="ck-reveal"><summary><span class="rs-n">{k + 1}</span><span>{R.inline(c["q"])}</span></summary><div>{R.inline(c["a"])}</div></details>' for k, c in enumerate(D["check"]))
        body.append(sec("Check yourself", "Try these before you open the answers", f'<div style="display:flex;flex-direction:column;gap:10px">{qs}</div>'))
    body.append(f'<p class="rs-src">Sources: the taxonomy file <code>data/speech-first-principles-taxonomy.json</code>, the essay <a href="{REPO}reports/blogs/{t["blog"]}">{esc(t["name"])}</a> and its paper records. INTERSPEECH 2025 papers from the ISCA archive.</p>')
    body.append("</main>")
    nx = ""
    if i > 0: nx += f'<a href="theme-{i}.html"><span class="rs-k" style="color:var(--peach)">Previous</span><b>{esc(SHORT[i - 1])}</b></a>'
    if i < 7: nx += f'<a class="r" href="theme-{i + 2}.html"><span class="rs-k" style="color:var(--peach)">Next</span><b>{esc(SHORT[i + 1])}</b></a>'
    nx = f'<div class="ck-next">{nx}</div>'
    body.append(footer(f"Theme {i + 1}, in one line", D.get("close") or esc(t["recurring_move"]), [("All themes", "themes.html"), ("Trends radar", "trends.html"), ("Atlas home", "index.html")], nx))
    return page(f"{SHORT[i]} · Speech research atlas", q, "\n".join(body))


# ----------------------------------------------------------------------------- other pages

def themes_index(themes):
    d = design("pages").THEMES
    rows = []
    for i, t in enumerate(themes):
        n = sum(s["syn"]["reviewed_paper_count"] for s in t["subthemes"])
        rows.append(f'<a class="ck-lec" href="theme-{i + 1}.html"><div class="ck-tile">{R.glyph(GLYPH[i])}</div><div class="q"><span class="rs-k">Theme {i + 1} · {esc(SHORT[i])}</span><b>{esc(d["doors"][i])}</b></div>'
                    f'<p class="a">{"; ".join(esc(s["name"]) for s in t["subthemes"])}.</p><span class="go">{n} papers →</span></a>')
    counts = [sum(s["syn"]["reviewed_paper_count"] for s in t["subthemes"]) for t in themes]
    is_ok = design("pages").IS_OK
    bars = {"panel": "Reviewed papers per theme", "chip": "counted",
            "chart": {"type": "bars", "title": "Reviewed INTERSPEECH 2025 papers under each theme", "items": [{"label": f"{i + 1} · {SHORT[i]}", "value": c, "em": c == max(counts)} for i, c in enumerate(counts)], "unit": " papers"},
            "caption": "Counts per theme: " + "; ".join(f"{SHORT[i]} {c}" for i, c in enumerate(counts)) + f". Total {sum(counts)} placements. One paper can be filed under two subthemes, so placements exceed the {is_ok:,} confirmed speech papers."}
    body = [R.hero_html(BRAND, MARK, "Theme index", "Eight questions, 34 parts",
                        f"{esc(d['question'])} <i>{esc(d['answer'])}</i>", R.inline(d["lede"]),
                        [{"label": "Themes", "value": "8", "note": "big questions"}, {"label": "Parts", "value": "34", "note": "smaller questions"},
                         {"label": "Placements", "value": f"{sum(counts):,}", "note": "paper-to-part links"}]),
            '<main id="main" style="display:contents">',
            sec("The themes", "Pick a question; each opens its parts and papers", f"<div>{''.join(rows)}</div>"),
            sec("At a glance", "Voices and health draw the most papers", R.panel_html(bars), R.inline(d["glance"])),
            "</main>", footer("Start here", "Theme 1 starts where speech starts: a body moving air. <i>Each later theme builds on it.</i>", [("Open theme 1", "theme-1.html"), ("Trends radar", "trends.html"), ("Atlas home", "index.html")])]
    return page("Themes · Speech research atlas", d["question"], "\n".join(body))


def designed_page(key, crumb, right, eyebrow, title, extra_btns=None, buttons=None, mod="pages"):
    P = getattr(design(mod), key)
    body = [R.hero_html(BRAND, MARK, right, eyebrow, f'{esc(P["question"])} <i>{esc(P["answer"])}</i>', R.inline(P.get("lede", "")), P["cards"],
                        extra=extra_btns or "", long=True),
            '<main id="main" style="display:contents">', R.strip_html(P["context"], crumb)]
    if P.get("scene"):
        body.append('<section class="ck-sec" aria-label="The picture">' + R.scene_block(P["scene"]) + "</section>")
    for k, b in enumerate(P["sections"]):
        body.append(plate(b["eyebrow"], b["heading"], b["blocks"], b.get("drawing"), b.get("wide"), b.get("id", f"idea-{k + 1}"), b.get("point", "")))
    if P.get("doors"):
        body.append(P["doors"])
    if P.get("source"):
        body.append(f'<p class="rs-src">{R.inline(P["source"])}</p>')
    body.append("</main>")
    body.append(footer("Next", P["close"], buttons or [("See the eight themes", "themes.html"), ("Atlas home", "index.html")]))
    return page(title, P["question"], "\n".join(body))


def trends_page(themes, trends_by_theme, sources):
    mod = design("trends")
    P = dict(mod.TRENDS_PAGE)
    sub_names = {s["id"]: s["name"] for t in themes for s in t["subthemes"]}
    jump = "".join(
        f'<li><a href="#theme-{i + 1}"><i>{i + 1}</i><span>{esc(SHORT[i])}</span></a></li>'
        for i in range(len(themes))
    )
    sections_html = [f'<nav class="ck-jump" aria-label="Jump to a theme"><b>Themes</b><ol>{jump}</ol></nav>']
    for i, t in enumerate(themes):
        t_trends = trends_by_theme.get(t["id"], [])
        n_rev = sum(s["syn"]["reviewed_paper_count"] for s in t["subthemes"])
        intro = f'{n_rev} INTERSPEECH 2025 placements. <a href="theme-{i + 1}.html">Open theme {i + 1}</a> for papers and drawings.'
        sections_html.append(
            sec(f"Theme {i + 1} · {SHORT[i]}", t["name"], trend_cards_html(t_trends, sources, sub_names, compact=False), intro=intro, sid=f"theme-{i + 1}")
        )
    trends_mml = load_mml_packet("analysis/mml/speech-cross-arena-trends-2026.packet.json")
    if trends_mml:
        sections_html.append(mml_section("analysis/mml/speech-cross-arena-trends-2026.packet.json", "reports/MML_SPEECH_CROSS_ARENA_TRENDS_BRIEF.md", trends_mml))
    mod.TRENDS_PAGE["doors"] = "".join(sections_html)
    return designed_page(
        "TRENDS_PAGE",
        "Trends radar",
        "Trends radar · Academia, labs, and production",
        "Cross-arena speech trends · 24 trends, 8 themes",
        "Trends radar · Speech research atlas",
        buttons=[("See the eight themes", "themes.html"), ("What was checked", "evidence.html"), ("Atlas home", "index.html")],
        mod="trends",
    )


def landing(themes):
    pages = design("pages")
    counts = [sum(s["syn"]["reviewed_paper_count"] for s in t["subthemes"]) for t in themes]
    doors = "".join(f'<a class="card ck-door" href="theme-{i + 1}.html"><div class="rs-pic">{R.glyph(GLYPH[i])}</div><p class="rs-k">Theme {i + 1} · {counts[i]} papers</p>'
                    f'<h3>{esc(pages.THEMES["doors"][i])}</h3><p class="rs-ans">{esc(SHORT[i])}</p></a>' for i in range(8))
    pages.LANDING["doors"] = sec("Eight doors", "Pick a question: each opens a theme", f'<div class="g4">{doors}</div>')
    btns = '<div class="rs-btns"><a class="ck-btn pri" href="themes.html">See the eight themes</a><a class="ck-btn" href="trends.html">Trends radar</a><a class="ck-btn" href="workbench.html">Interactive workbench</a><a class="ck-btn" href="review.html">Transfer &amp; review</a><a class="ck-btn" href="lab.html">Verification lab</a><a class="ck-btn" href="architectures.html">Architectures</a><a class="ck-btn" href="portfolio.html">9-repo hub</a><a class="ck-btn" href="icassp.html">ICASSP 2026 map</a><a class="ck-btn" href="evidence.html">What was checked</a><a class="ck-btn" href="presentation/index.html">Slides</a><a class="ck-btn" href="video/index.html">Narrated video</a></div>'
    return designed_page("LANDING", "Atlas home", "Atlas home · ICASSP 2026 and INTERSPEECH 2025", "Speech conferences · a reader's atlas", "Speech research atlas", btns,
                         [("Open the theme index", "themes.html"), ("Interactive workbench", "workbench.html"), ("Transfer & review", "review.html"), ("Trends radar", "trends.html"), ("9-repo hub", "portfolio.html")])


def architectures_page(sources):
    mod = design("architectures")
    archs = mod.ARCHS
    cards = []
    for a in archs:
        l = a["latency_ms"]
        refs = _trend_source_links(a.get("reference_stacks", []), sources)
        fms = "".join(f"<li>{esc(f)}</li>" for f in a["failure_modes"])
        cards.append(
            f'<article class="card"><p class="rs-k">{l["total_ttfa"]} ms TTFA · {esc(a["cost_band"])}</p>'
            f'<h3>{esc(a["name"])}</h3>'
            f'<p><b>Best for.</b> {esc(a["best_for"])}</p>'
            f'<p><b>Pipeline.</b> <code>{esc(a["pipeline"])}</code></p>'
            f'<p><b>Barge-in.</b> {esc(a["barge_in"])}.</p>'
            f'<p><b>Latency split.</b> Capture {l["capture_and_network"]} ms, turn {l["vad_and_turn"]} ms, encode {l["stt_or_encode"]} ms, reasoning {l["reasoning"]} ms, decode {l["tts_or_decode"]} ms.</p>'
            f'<ul>{fms}</ul>'
            + (f'<p class="sp-note"><b>Reference stacks:</b> {refs}.</p>' if refs else "")
            + "</article>"
        )
    arch_doors = sec("Topology cards", "Latency budgets, stacks, and failure modes", f'<div class="sp-papers">{"".join(cards)}</div>')
    arch_mml = load_mml_packet("analysis/mml/architectures.packet.json")
    if arch_mml:
        arch_doors += mml_section("analysis/mml/architectures.packet.json", "reports/MML_ARCHITECTURES_BRIEF.md", arch_mml)
    mod.ARCH_PAGE["doors"] = arch_doors
    return designed_page(
        "ARCH_PAGE",
        "Architectures",
        "Architectures · 5 production topologies",
        "End-to-end speech systems · delay, cost, and failure modes",
        "Architectures · Speech research atlas",
        buttons=[("Interactive workbench", "workbench.html"), ("Trends radar", "trends.html"), ("Verification lab", "lab.html"), ("Atlas home", "index.html")],
        mod="architectures",
    )


def workbench_page():
    html_str = designed_page(
        "WORKBENCH_PAGE",
        "Interactive workbench",
        "Interactive workbench · 3 live simulators",
        "Turn the knobs · latency, codecs, and fairness",
        "Interactive workbench · Speech research atlas",
        buttons=[("Transfer & review", "review.html"), ("Architectures", "architectures.html"), ("Verification lab", "lab.html"), ("Atlas home", "index.html")],
        mod="workbench",
    )
    return html_str.replace("</body>", '<script src="workbench.js"></script>\n</body>')


def review_page():
    mod = design("review")
    html_str = designed_page(
        "REVIEW_PAGE",
        "Transfer & meaning review",
        f"Transfer & review · {mod.N_PKTS} MML packets",
        "Recall-first transfer practice & human meaning review",
        "Transfer & review · Speech research atlas",
        buttons=[("Interactive workbench", "workbench.html"), ("9-repo hub", "portfolio.html"), ("See the eight themes", "themes.html"), ("Atlas home", "index.html")],
        mod="review",
    )
    safe_json = json.dumps(mod.PKTS).replace("</", "<\\/")
    embed = f'<script id="mml-packets-data" type="application/x-mml-packets">{safe_json}</script>\n<script src="review.js"></script>\n</body>'
    return html_str.replace("</body>", embed)


def portfolio_page():
    mod = design("portfolio")
    by_limit = {k: [] for k in mod.LIMIT_LABELS}
    for e in mod.ENTRIES:
        by_limit.setdefault(e["fundamental_limit"], []).append(e)
    blocks = []
    for lim, label in mod.LIMIT_LABELS.items():
        cards = []
        for e in by_limit[lim]:
            cards.append(
                f'<article class="card"><p class="rs-k">{esc(e["domain"])} · {esc(e["repo"])}</p>'
                f'<h3><a href="{esc(e["url"])}" rel="noopener">{esc(e["title"])}</a></h3>'
                f'<p><b>Question.</b> {esc(e["question"])}</p>'
                f'<p><b>Simple picture.</b> {esc(e["simple_picture"])}</p></article>'
            )
        blocks.append(sec(lim.replace("_", " "), f"{label} ({len(cards)} packets)", f'<div class="sp-papers">{"".join(cards)}</div>', sid=lim))
    mod.PORTFOLIO_PAGE["doors"] = "".join(blocks)
    return designed_page(
        "PORTFOLIO_PAGE",
        "9-repo hub",
        f"9-repo hub · {mod.N_PKTS} packets, 6 limits",
        "Cross-portfolio fundamental-limits hub · 9 conference repositories",
        "9-repo hub · Speech research atlas",
        buttons=[("Transfer & review", "review.html"), ("Trends radar", "trends.html"), ("Atlas home", "index.html")],
        mod="portfolio",
    )


def redirect(target):
    return (f'<!doctype html><meta charset="utf-8"><title>Speech research atlas</title><meta http-equiv="refresh" content="0; url={target}">'
            f'<link rel="canonical" href="{target}"><p>This page moved: <a href="{target}">{target}</a></p>\n')


# ----------------------------------------------------------------------------- build

def build():
    themes = load_sources()
    trends_by_theme, sources = load_trends()
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    for i, t in enumerate(themes):
        (OUT / f"theme-{i + 1}.html").write_text(theme_page(i, t, themes, trends_by_theme, sources))
    (OUT / "themes.html").write_text(themes_index(themes))
    if trends_by_theme:
        (OUT / "trends.html").write_text(trends_page(themes, trends_by_theme, sources))
    if (DATA / "speech-lab-results.json").exists():
        (OUT / "lab.html").write_text(designed_page(
            "LAB_PAGE", "Verification lab", "Verification lab · 8 zero-GPU experiments",
            "Reproducible speech verification lab · 1 experiment per theme",
            "Verification lab · Speech research atlas",
            buttons=[("Interactive workbench", "workbench.html"), ("Trends radar", "trends.html"), ("Architectures", "architectures.html"), ("Atlas home", "index.html")],
            mod="lab",
        ))
    if (DATA / "speech-architectures.json").exists():
        (OUT / "architectures.html").write_text(architectures_page(sources))
    if (SITE / "workbench.js").exists():
        (OUT / "workbench.html").write_text(workbench_page())
        shutil.copy(SITE / "workbench.js", OUT / "workbench.js")
    if (SITE / "review.js").exists():
        (OUT / "review.html").write_text(review_page())
        shutil.copy(SITE / "review.js", OUT / "review.js")
    if (DATA / "cross-portfolio-limits.json").exists():
        (OUT / "portfolio.html").write_text(portfolio_page())
    (OUT / "index.html").write_text(landing(themes))
    (OUT / "icassp.html").write_text(designed_page("ICASSP", "ICASSP 2026 map", "ICASSP 2026 · title map", "ICASSP 2026 · Barcelona, 4-8 May 2026", "ICASSP 2026 map · Speech research atlas",
                                                   buttons=[("What was checked", "evidence.html"), ("Trends radar", "trends.html"), ("Atlas home", "index.html")]))
    (OUT / "evidence.html").write_text(designed_page("EVIDENCE", "What was checked", "What was checked", "Evidence behind the atlas", "What was checked · Speech research atlas",
                                                     buttons=[("Verification lab", "lab.html"), ("Transfer & review", "review.html"), ("Atlas home", "index.html")]))
    (OUT / "course.html").write_text(designed_page("COURSE", "The plain course", "The plain course · 9 ideas", "A course in nine ideas", "The plain course · Speech research atlas",
                                                   buttons=[("See the eight themes", "themes.html"), ("Interactive workbench", "workbench.html"), ("Trends radar", "trends.html"), ("Slides", "presentation/index.html"), ("Narrated video", "video/index.html"), ("Atlas home", "index.html")]))
    for f in ("boards.css", "course.css", "slides.css", "charts.js", "course.js"):
        shutil.copy(KIT / f, OUT / f)
    shutil.copy(SITE / "site.css", OUT / "site.css")
    (OUT / "tokens.css").write_text((KIT / "tokens.css").read_text().replace("url(fonts/", "url("))
    (OUT / "katex.min.css").write_text((KIT / "math" / "katex.min.css").read_text().replace("url(fonts/", "url("))
    for f in list((KIT / "fonts").glob("*.woff2")) + list((KIT / "math" / "fonts").glob("*.woff2")):
        shutil.copy(f, OUT / f.name)
    for folder in ("presentation", "video"):
        src = SITE / folder
        if src.exists():
            shutil.copytree(src, OUT / folder, ignore=shutil.ignore_patterns("_src"))
    for p in OUT.glob("*.html"):
        p.write_text(p.read_text().replace('href="./math/katex.min.css"', 'href="./katex.min.css"'))
    # the old addresses keep working: they forward to the rebuilt pages
    for old, new in (("index.html", "publish/index.html"), ("course.html", "publish/course.html"),
                     ("site/index.html", "../publish/index.html"), ("site/course.html", "../publish/course.html")):
        (ROOT / old).write_text(redirect(new))
    print(f"built {len(list(OUT.iterdir()))} files in publish/")


if __name__ == "__main__":
    build()
