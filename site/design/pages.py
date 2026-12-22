"""Words and drawings for the landing, theme index, ICASSP map, evidence and course pages.

Every count comes from the repository's data files (named in each caption); every other number is worked out on the
page from a formula the page states. Sentences were written to analysis/clarity rules: plain words, terms defined on
first use, at most 20 words.
"""
import json
from pathlib import Path
import components as C
import art

ROOT = Path(__file__).resolve().parents[2]
T = json.loads((ROOT / "data" / "icassp-2026-themes.json").read_text())
PLAIN_METHOD = {"efficiency / on-device": "small, fast, on-device", "adversarial / robust / privacy": "attacks, robustness, privacy", "LLM-based": "large language models",
                "diffusion / flow-based": "diffusion or flow models", "self-supervised / pretrained": "self-supervised or pretrained"}
for _m in T["speech_methods"]: _m["method"] = PLAIN_METHOD.get(_m["method"], _m["method"])

# ----------------------------------------------------------------------------- shared

THEMES = {
    "question": "How does the atlas sort speech research?",
    "answer": "By the job a paper does along the path from a talker's body to a listener's reply.",
    "lede": "Eight questions, each split into smaller parts. Every reviewed INTERSPEECH 2025 paper is filed under at least one part.",
    "glance": "Each bar counts paper placements. A paper about a child's voice in a noisy clinic can sit in two parts.",
    "doors": [
        "How does a body, a room and a microphone turn speech into numbers?",
        "How can a machine pick one voice out of a noisy room?",
        "How does a stream of sound become the words someone meant?",
        "What does a sentence mean here, and what should happen next?",
        "How can a machine speak while keeping the right things fixed?",
        "How should a system treat differences between people?",
        "How can speech tools serve languages with little data?",
        "What does a test result prove, and who is affected?",
    ],
}

# ----------------------------------------------------------------------------- landing

def _count_jsonl(filename, key):
    counts = {}
    total = 0
    for line in (ROOT / "data" / filename).read_text().splitlines():
        if not line.strip():
            continue
        total += 1
        val = json.loads(line).get(key)
        counts[val] = counts.get(val, 0) + 1
    return total, counts


IS_TOTAL, _is_depth = _count_jsonl("interspeech-2025-paper-evidence.jsonl", "evidence_depth")
_, _is_disp = _count_jsonl("interspeech-2025-semantic-assignments.jsonl", "semantic_disposition")
IS_D3, IS_OK, IS_OUT = _is_depth.get("D3", 0), _is_disp.get("analyst-confirmed", 0), _is_disp.get("analyst-rejected", 0)

IC_TOTAL, _ic_depth = _count_jsonl("icassp-2026-paper-evidence.jsonl", "depth")
_, _ic_disp = _count_jsonl("icassp-2026-semantic-assignments.jsonl", "semantic_disposition")
IC_D2, IC_OK, IC_OUT, IC_UNRES = (
    _ic_depth.get("D2", 0),
    _ic_disp.get("analyst-confirmed", 0),
    _ic_disp.get("analyst-rejected", 0),
    _ic_disp.get("analyst-unresolved", 0),
)

depth_bars = {"panel": "How deeply each paper was read", "chip": "counted",
              "chart": {"type": "bars", "title": "Papers by the deepest text that was read", "unit": " papers",
                        "items": [{"label": "ICASSP 2026: title only", "value": IC_TOTAL - IC_D2},
                                  {"label": "ICASSP 2026: abstract read", "value": IC_D2},
                                  {"label": "INTERSPEECH 2025: abstract read", "value": IS_TOTAL - IS_D3},
                                  {"label": "INTERSPEECH 2025: full paper read", "value": IS_D3, "em": True}]},
              "caption": "ICASSP 2026: 3,181 titles only and 683 abstracts, out of 3,864. INTERSPEECH 2025: 710 abstracts only and 469 full papers, out of 1,179."}

chain_flow = {"panel": "The eight themes, placed along the speech chain", "chip": "illustration",
              "chart": {"type": "flow", "title": "From a talker's body to a listener's reply", "cols": 4, "rows": 2,
                        "desc": "Body and room make sound. Listening pulls one voice out. Recognition turns it into words. Meaning decides what to do. Generation speaks back. People, languages and evidence apply all along the chain.",
                        "nodes": [{"id": "a", "label": "1 · Body and room", "col": 0, "row": 0},
                                  {"id": "b", "label": "2 · One voice", "col": 1, "row": 0},
                                  {"id": "c", "label": "3 · Sound to words", "col": 2, "row": 0},
                                  {"id": "d", "label": "4 · Meaning", "col": 3, "row": 0, "em": True},
                                  {"id": "e", "label": "5 · Speaking back", "col": 3, "row": 1, "dark": True},
                                  {"id": "f", "label": "6 · People", "col": 0, "row": 1, "dashed": True},
                                  {"id": "g", "label": "7 · Languages", "col": 1, "row": 1, "dashed": True},
                                  {"id": "h", "label": "8 · Evidence", "col": 2, "row": 1, "dashed": True}],
                        "edges": [{"from": "a", "to": "b", "route": "h"}, {"from": "b", "to": "c", "route": "h"}, {"from": "c", "to": "d", "route": "h"},
                                  {"from": "d", "to": "e", "route": "v", "color": "rust", "label": "reply"}]},
              "caption": "The top row follows one utterance. The dashed boxes, themes 6 to 8, apply at every step of that row."}

LANDING = {
    "question": "What is speech research working on, and how sure can we be?",
    "answer": "Eight jobs along one chain, read from 469 full papers and thousands of titles.",
    "lede": "A reader's map of two conferences. **ICASSP 2026** is a broad signal conference. **INTERSPEECH 2025** is a speech-only conference.",
    "cards": [{"label": "INTERSPEECH 2025", "value": "1,179", "note": "papers, all abstracts read"},
              {"label": "Read in full", "value": "469", "note": "INTERSPEECH full papers"},
              {"label": "ICASSP 2026", "value": "3,864", "note": "papers, mostly titles"},
              {"label": "Speech share", "value": "15.3%", "note": "590 of 3,864 titles"}],
    "context": [{"label": "Conferences", "value": "ICASSP 2026 (Barcelona) · INTERSPEECH 2025"},
                {"label": "Themes", "value": "8 questions, 34 parts"},
                {"label": "Read in full", "value": "469 INTERSPEECH papers"},
                {"label": "Rerun by us", "value": "none: results are as the papers report them"}],
    "sections": [
        {"eyebrow": "The path of one sentence", "heading": "Speech travels a chain; each theme works on one link",
         "blocks": [
             {"type": "p", "text": "A person decides to say something. Their body pushes air, and the air carries a pattern of pressure."},
             {"type": "p", "text": "A room bends that pattern. A microphone turns it into a long list of numbers."},
             {"type": "p", "text": "Software must pull out one voice, find the words, work out the meaning, and maybe speak back."},
             {"type": "p", "text": "The atlas names one theme for each of those jobs. Three more themes cover every step: people, languages, and evidence."},
             {"type": "p", "text": "This chain comes from Gunnar Fant's *speech chain*: the path from a speaker's intent to a listener's understanding."}],
         "drawing": [chain_flow]},
        {"eyebrow": "How sure the atlas is", "heading": "Most papers were read only in part; the page says which",
         "blocks": [
             {"type": "p", "text": "A paper can be read at three depths. The atlas labels each record with its depth."},
             {"type": "list", "items": ["**D1, title only.** The title says the topic, nothing more.",
                                        "**D2, abstract read.** The abstract is the paper's own short summary. It states the problem and the approach.",
                                        "**D3, full paper read.** The method and the reported tests were read in the paper itself."]},
             {"type": "p", "text": "ICASSP posts full papers behind a paywall. So 3,181 of its 3,864 records are titles only."},
             {"type": "p", "text": "INTERSPEECH posts every paper openly. All 1,179 abstracts were read, and 469 papers were read in full."},
             {"type": "careful", "text": "Even a D3 record is the authors' own report. Nobody here reran their code or repeated their tests."}],
         "drawing": [depth_bars]},
        {"eyebrow": "The bigger conference", "heading": "At ICASSP, speech is one slice of a larger signal world",
         "blocks": [
             {"type": "p", "text": "A *signal* is any measurement that changes over time or space: sound, light, radio, heartbeats."},
             {"type": "p", "text": "ICASSP covers all of them. By title keywords, 590 of its 3,864 papers are about speech or audio."},
             {"type": "p", "text": "That is 590 ÷ 3,864 = 15.3%. Image and video papers alone number 874, more than speech."},
             {"type": "p", "text": "[Open the ICASSP 2026 map](icassp.html) for the full split and its limits."}],
         "drawing": [{"panel": "ICASSP 2026 papers by main area", "chip": "counted",
                      "chart": {"type": "bars", "title": "ICASSP 2026 papers by their best-matching area", "unit": " papers",
                                "items": [{"label": d["domain"], "value": d["n"], "em": d["domain"] in ("Speech & Spoken Language", "Audio & Music")} for d in T["domains"]]},
                      "caption": "Keyword match on titles, one area per paper: " + "; ".join(f'{d["domain"]} {d["n"]:,}' for d in T["domains"]) + ". Speech 391 plus audio 199 makes 590."}]},
    ],
    "source": "Counts from `data/icassp-2026-themes.json`, the INTERSPEECH semantic assignments and the subtheme syntheses in `data/`. Paper pages: ISCA archive (INTERSPEECH) and IEEE Xplore titles (ICASSP).",
    "close": "Start with the chain's first link: a body moving air. <i>Then follow the sentence to its reply.</i>",
}

# ----------------------------------------------------------------------------- ICASSP map

sub_items = [{"label": d["theme"], "value": d["n"], "em": d["n"] == T["speech_subthemes"][0]["n"]} for d in T["speech_subthemes"]]
review_bars = {"panel": "Two ways of finding the speech papers", "chip": "counted",
               "chart": {"type": "bars", "title": "Speech papers at ICASSP 2026, found two ways", "unit": " papers",
                         "items": [{"label": "Title keywords: speech or audio area", "value": 590},
                                   {"label": "Analyst review: confirmed speech", "value": IC_OK, "em": True},
                                   {"label": "Analyst review: not speech", "value": IC_OUT}]},
               "caption": f"Keywords put 590 papers in speech or audio. An analyst checking each record confirmed {IC_OK:,} as speech, rejected {IC_OUT:,} and left {IC_UNRES:,} unresolved."}

ICASSP = {
    "question": "What is ICASSP 2026 about, judged by its titles?",
    "answer": "Mostly not speech: 590 of 3,864 titles are speech or audio.",
    "lede": "ICASSP stands for Acoustics, Speech and Signal Processing. It met in Barcelona, 4-8 May 2026.",
    "cards": [{"label": "Papers", "value": "3,864", "note": "every accepted title"},
              {"label": "Speech or audio", "value": "590", "note": "by title keywords"},
              {"label": "Share", "value": "15.3%", "note": "590 ÷ 3,864"},
              {"label": "Abstracts read", "value": "683", "note": "the rest: titles only"}],
    "context": [{"label": "Venue", "value": "ICASSP 2026, Barcelona"}, {"label": "Evidence", "value": "titles for 3,181 papers; abstracts for 683"},
                {"label": "Method", "value": "title keywords, then analyst review"}],
    "sections": [
        {"eyebrow": "The whole conference", "heading": "Speech and audio are 15% of the papers; image and video are 23%",
         "blocks": [
             {"type": "p", "text": "Each title was matched against keyword lists, one list per area. The best match decides the paper's single area."},
             {"type": "p", "text": "The largest group, 1,471 papers, is general signal processing: radar, sensors, health signals, theory."},
             {"type": "p", "text": "Image and video come next with 874 papers, 22.6%. Speech has 391, audio and music 199."},
             {"type": "careful", "text": "A keyword match reads only the title. A paper titled with “audio” may be about something else."}],
         "drawing": [{"panel": "ICASSP 2026 by main area", "chip": "counted",
                      "chart": {"type": "bars", "title": "Share of ICASSP 2026 papers in each area", "unit": "%",
                                "items": [{"label": d["domain"], "value": d["pct"], "em": d["domain"].startswith(("Speech", "Audio"))} for d in T["domains"]]},
                      "caption": "Percent of 3,864 papers: " + "; ".join(f'{d["domain"]} {d["pct"]}%' for d in T["domains"]) + "."}]},
        {"eyebrow": "Inside the speech slice", "heading": "Speech recognition leads; sound events and noise removal follow",
         "blocks": [
             {"type": "p", "text": "The 590 speech and audio titles were split again into 16 topics, by the same keyword method."},
             {"type": "p", "text": "*Speech recognition*, turning speech into written words, has the most: 89 papers, 15.1% of the slice."},
             {"type": "p", "text": "Music and sound events have 68. *Speech enhancement*, cleaning noise out of a recording, has 64."},
             {"type": "p", "text": "*Self-supervised* models learn from audio with no human labels; 53 titles name them."},
             {"type": "p", "text": "Checking a speaker's identity, and catching fake voices, accounts for 50."}],
         "drawing": [{"panel": "The speech slice, by topic", "chip": "counted",
                      "chart": {"type": "bars", "title": "ICASSP 2026 speech and audio titles by topic", "unit": " papers", "items": sub_items},
                      "caption": "Topic counts: " + "; ".join(f'{d["theme"]} {d["n"]}' for d in T["speech_subthemes"]) + "."}]},
        {"eyebrow": "How the work is done", "heading": "One speech paper in eight names running on small devices",
         "blocks": [
             {"type": "p", "text": "Titles also name methods. The most named goal is speed or small size, so a model fits a phone."},
             {"type": "p", "text": "That is 72 papers, 12.2% of the 590. Attacks, robustness or privacy come next with 49."},
             {"type": "p", "text": "A *large language model* (LLM) is a text model trained on huge amounts of writing. 32 titles use one."},
             {"type": "p", "text": "*Diffusion* models build a signal by removing noise step by step; 28 titles use them."}],
         "drawing": [{"panel": "Methods named in speech titles", "chip": "counted",
                      "chart": {"type": "bars", "title": "Methods named in ICASSP 2026 speech and audio titles", "unit": " papers",
                                "items": [{"label": m["method"], "value": m["n"]} for m in T["speech_methods"]]},
                      "caption": "Counts out of 590: " + "; ".join(f'{m["method"]} {m["n"]} ({m["pct"]}%)' for m in T["speech_methods"]) + "."}]},
        {"eyebrow": "What a title can prove", "heading": f"A person checked every record; the count moved from 590 to {IC_OK:,}",
         "blocks": [
             {"type": "p", "text": f"Keywords are quick but crude. So an analyst read each of the {IC_TOTAL:,} records, title or abstract."},
             {"type": "p", "text": f"The analyst confirmed {IC_OK:,} as speech, rejected {IC_OUT:,}, and left {IC_UNRES:,} that the record could not settle."},
             {"type": "p", "text": f"{IC_OK:,} + {IC_OUT:,} + {IC_UNRES:,} = {IC_TOTAL:,}. Rejected papers stay in the count, so the total never shrinks."},
             {"type": "p", "text": "Keywords catch broader audio and music papers, while the analyst kept only speech."}],
         "drawing": [review_bars]},
    ],
    "source": "Counts from `data/icassp-2026-themes.json` and `data/icassp-2026-semantic-assignments.jsonl`. Titles from the ICASSP 2026 programme on IEEE Xplore.",
    "close": "Titles show where the conference spends its effort. <i>The INTERSPEECH themes show how the speech work is done.</i>",
}

# ----------------------------------------------------------------------------- evidence

reach = {"panel": "1,219 links from eight full papers", "chip": "counted",
         "chart": {"type": "bars", "title": "What happened when each link was requested once", "unit": " links",
                   "items": [{"label": "Answered normally", "value": 954, "em": True}, {"label": "Answered with an error", "value": 193},
                             {"label": "Broken or cut off in the text", "value": 72}]},
         "caption": "954 + 193 + 72 = 1,219. Checked on 18 September 2026. An answering link was not opened or run."}

EVIDENCE = {
    "question": "How much of this atlas was actually checked?",
    "answer": "Every INTERSPEECH abstract, 469 full papers, and no reruns of anyone's experiments.",
    "lede": "This page lists each kind of check, how many records got it, and what it cannot show.",
    "cards": [{"label": "Abstracts read", "value": "1,862", "note": "1,179 + 683"},
              {"label": "Full papers", "value": "469", "note": "INTERSPEECH 2025"},
              {"label": "Links checked", "value": "1,219", "note": "from eight papers"},
              {"label": "Reruns", "value": "0", "note": "nothing was executed"}],
    "context": [{"label": "Venues", "value": "INTERSPEECH 2025 · ICASSP 2026"}, {"label": "Deepest check", "value": "full paper read (D3)"},
                {"label": "Never done", "value": "running code, repeating a test"}],
    "sections": [
        {"eyebrow": "The ladder of checks", "heading": "Each rung shows more, and fewer papers reach it",
         "blocks": [
             {"type": "p", "text": "Think of the checks as a ladder. Each rung needs more work and supports a stronger sentence."},
             {"type": "ladder", "rungs": [{"title": "Title read", "text": "says the topic only; ICASSP has 3,181 such records"},
                                          {"title": "Abstract read", "text": "says the problem and approach; 683 ICASSP, 1,179 INTERSPEECH"},
                                          {"title": "Full paper read", "text": "says the method and the reported tests; 469 INTERSPEECH"},
                                          {"title": "Links checked", "text": "a link answered; 1,219 links from eight papers"},
                                          {"title": "Code inspected", "text": "a project was copied and read; 5 of 6 copied"},
                                          {"title": "Experiment rerun", "text": "nobody did this; 0 papers"}], "at": 4},
             {"type": "p", "text": "1,179 + 683 = 1,862 abstracts in all. The atlas never climbs to the last rung."}]},
        {"eyebrow": "Links in the papers", "heading": "A link that answers is not code that works",
         "blocks": [
             {"type": "p", "text": "Full papers cite web links: code, data, demos, other papers. The atlas listed 1,931 links from 389 papers."},
             {"type": "p", "text": "For eight papers, each of their 1,219 distinct links was requested once."},
             {"type": "p", "text": "954 answered normally. 193 answered with an error, such as “forbidden”. 72 were broken."},
             {"type": "p", "text": "Many broken ones were cut short when text was copied out of the PDF file."},
             {"type": "careful", "text": "An answering page does not show the code is complete, licensed, or able to repeat the result."}],
         "drawing": [reach]},
        {"eyebrow": "Code that was looked at", "heading": "Six code links were opened; none was run",
         "blocks": [
             {"type": "p", "text": "Six code links from three papers were copied to a computer and read. Five copies worked; one address did not exist."},
             {"type": "p", "text": "Reading showed blockers before any run. One dataset needs a signed access request."},
             {"type": "p", "text": "Another project holds general recipes, not the paper's own listening test."},
             {"type": "p", "text": "So the atlas reports results as *paper-reported*: true to the paper, not checked against the world."}],
         "drawing": [{"panel": "The six code links", "chip": "counted",
                      "chart": {"type": "dots", "title": "Six code links: copied, ready to run, run",
                                "cols": ["Copied", "Ready to run", "Run"],
                                "rows": [{"label": "VoxAging (voices over years)", "cells": [1, 0, 0]},
                                         {"label": "Replikant (listening tests)", "cells": [1, 0, 0]},
                                         {"label": "3D-Speaker (speaker tools)", "cells": [1, 0, 0]},
                                         {"label": "CommonPhone speech cleaning", "cells": [1, 0, 0]},
                                         {"label": "eSpeak NG (text to sound)", "cells": [1, "part", 0]},
                                         {"label": "One address not found", "cells": [0, 0, 0]}],
                                "legend": [{"name": "yes", "cls": "f-ink", "mark": "dot"}, {"name": "no", "cls": "f-none s thin s-line", "mark": "dot"}, {"name": "not needed for the paper", "cls": "f-peach", "mark": "dot"}]},
                      "caption": "From the execution audit. eSpeak NG copied fine but is a general tool, not the paper's model."}]},
    ],
    "source": "From `reports/INTERSPEECH_2025_ARTIFACT_ACCESS_AUDIT.md`, `reports/INTERSPEECH_2025_EXECUTION_AUDIT.md`, `data/interspeech-2025-artifact-ledger.json` and the semantic assignment files.",
    "close": "Read every result on this site as the authors' own report. <i>The depth label says how far the atlas read.</i>",
}

# ----------------------------------------------------------------------------- the plain course (course_spine.py, rewritten)

import math
_sine = [[round(t / 100, 3), round(math.sin(2 * math.pi * 3 * t / 100) * (0.6 + 0.4 * math.sin(2 * math.pi * t / 100)), 3)] for t in range(101)]


def _spec_frames():
    """Two views of one sound made of 200 Hz and 600 Hz tones."""
    f = []
    wav = [[round(t / 1000, 4), round(math.sin(2 * math.pi * 200 * t / 1e5) + 0.5 * math.sin(2 * math.pi * 600 * t / 1e5), 3)] for t in range(0, 1001, 4)]
    f.append({"shapes": [art.path([(x * 10, y) for x, y in wav], "ink"), art.text([0.2, 1.4], "Pressure over 10 ms")]})
    f.append({"shapes": [art.box(1.6, 0, 2.4, 1.0, "rust", "rust"), art.box(5.6, 0, 6.4, 0.5, "peach", "ink"),
                         art.text([2, 1.05], "200 Hz", "middle", dy=-8), art.text([6, 0.55], "600 Hz", "middle", dy=-8), art.text([0.2, 1.4], "Strength of each tone")]})
    return f


COURSE = {
    "question": "What do you need to know to read speech research?",
    "answer": "Nine plain ideas, from a measured signal to a fair test.",
    "lede": "A short course in everyday words. It is the spine the eight themes hang on.",
    "cards": [{"label": "Ideas", "value": "9", "note": "one per section"},
              {"label": "A second of audio", "value": "16,000", "note": "readings at a common rate"},
              {"label": "Speech at ICASSP", "value": "15.3%", "note": "590 of 3,864 titles"}],
    "context": [{"label": "Built from", "value": "course_spine.py, rewritten for clarity"}, {"label": "Ideas", "value": "9"}],
    "sections": [
        {"eyebrow": "Idea 1 · Start", "heading": "Everything starts as a measurement that changes",
         "blocks": [
             {"type": "p", "text": "A *signal* is a measurement that changes. A microphone measures air pressure, thousands of times a second."},
             {"type": "p", "text": "A camera measures light on a grid. A heart monitor measures voltage on the skin."},
             {"type": "p", "text": "The wanted part is rarely alone. Traffic, echo and the device's own hiss ride along with it."},
             {"type": "p", "text": "*Signal processing* is the craft of recovering, shrinking, separating and reading such measurements."},
             {"type": "p", "text": "At a common rate of 16,000 readings a second, one second of speech is 16,000 numbers."}],
         "drawing": [{"panel": "A sound as a list of readings", "chip": "illustration",
                      "chart": art.plane("Pressure readings over one second", "A wavy line: three ups and downs whose height swells and fades. Dots mark individual readings.",
                                         {"min": 0, "max": 1, "label": "time, seconds"}, {"min": -1.2, "max": 1.2, "label": "pressure"},
                                         [art.path(_sine, "ink"), {"k": "path", "pts": _sine[::5], "color": "rust", "dots": True, "style": "dotted", "thin": True}], 0.5),
                      "caption": "Each dot is one reading. A real recording has 16,000 per second; the drawing shows 21."}]},
        {"eyebrow": "Idea 2 · Sound", "heading": "Speech is sound with a person inside it",
         "blocks": [
             {"type": "p", "text": "One sentence can be whispered, shouted, rushed, tired, accented or sung. The words stay; the sound changes."},
             {"type": "p", "text": "A listener hears the words, and also who speaks and how they feel."},
             {"type": "p", "text": "So speech systems do many jobs: find words, check a voice, clean noise, spot illness."},
             {"type": "p", "text": "*Speech recognition* (ASR) turns speech into text. It is the largest topic: 89 of 590 ICASSP speech titles."}],
         "drawing": [{"panel": "One recording, many questions", "chip": "illustration",
                      "chart": {"type": "tree", "title": "Questions a system can ask of one recording", "desc": "One recording branches into words, voice, feeling, health and place.",
                                "root": {"label": "One recording", "dark": True, "children": [
                                    {"label": "What words?", "note": "recognition", "em": True}, {"label": "Whose voice?", "note": "speaker check"},
                                    {"label": "What feeling?", "note": "emotion"}, {"label": "Any health signs?", "note": "clinical speech"},
                                    {"label": "What else is in the room?", "note": "noise, other talkers"}]}},
                      "caption": "Each branch is a separate research topic with its own tests."}]},
        {"eyebrow": "Idea 3 · Time", "heading": "In speech, timing is part of the message",
         "blocks": [
             {"type": "p", "text": "A written word sits still. A spoken word unfolds, and pauses and pitch rises carry meaning."},
             {"type": "p", "text": "A *streaming* system answers while the person is still talking. It must guess before the future arrives."},
             {"type": "p", "text": "Delay costs. A caption arriving five seconds late may be right and still useless."},
             {"type": "p", "text": "Waiting longer gives more sound to decide on, so streaming trades speed against accuracy."}],
         "drawing": [{"panel": "Caption delay against a speaker", "chip": "illustration",
                      "chart": {"type": "timeline", "title": "The same sentence captioned by two systems", "min": 0, "max": 10,
                                "desc": "The speaker talks from second 0 to 4. A streaming captioner shows words about one second behind. A batch captioner waits for the end and shows all words at second 9.",
                                "rows": [{"label": "Speaker", "segments": [{"from": 0, "to": 4}]},
                                         {"label": "Streaming captions", "note": "about one second behind, may fix words later", "segments": [{"from": 1, "to": 5, "look": True}]},
                                         {"label": "Waiting captions", "note": "five seconds after the speaker stops", "segments": [{"from": 9, "to": 10}]}],
                                "ticks": [{"at": 0, "label": "0 s"}, {"at": 4, "label": "4 s"}, {"at": 9, "label": "9 s"}]},
                      "caption": "Illustration. The speaker talks from 0 s to 4 s; the waiting system shows text at 9 s."}]},
        {"eyebrow": "Idea 4 · Connections", "heading": "Which pieces belong together: frames, voices, microphones",
         "blocks": [
             {"type": "p", "text": "The old course called this *topology*: the study of what connects to what."},
             {"type": "p", "text": "Do two slices of sound belong to one word? Do two voice clips come from one person?"},
             {"type": "p", "text": "*Diarization* answers “who spoke when” by linking clips that share a voice."},
             {"type": "p", "text": "Two microphones hearing one voice are linked by the delay between them."}],
         "drawing": [{"panel": "Linking clips that share a voice", "chip": "illustration",
                      "chart": {"type": "timeline", "title": "Who spoke when in a short meeting", "min": 0, "max": 60,
                                "desc": "Three talkers over one minute. A and B overlap near 20 seconds. Clips of the same colour row belong to one person.",
                                "rows": [{"label": "Talker A", "segments": [{"from": 0, "to": 18}, {"from": 40, "to": 52}]},
                                         {"label": "Talker B", "segments": [{"from": 16, "to": 30}]},
                                         {"label": "Talker C", "segments": [{"from": 31, "to": 39}, {"from": 52, "to": 60}]}],
                                "ticks": [{"at": 0, "label": "0 s"}, {"at": 30, "label": "30 s"}, {"at": 60, "label": "60 s"}]},
                      "caption": "Illustration of one minute, 0 s to 60 s, marked at 30 s. A and B overlap from 16 s to 18 s; diarization must keep both."}]},
        {"eyebrow": "Idea 5 · A new view", "heading": "Looking at the same sound another way can expose its parts",
         "blocks": [
             {"type": "p", "text": "A waveform shows pressure over time. A *spectrum* shows how strong each tone is."},
             {"type": "p", "text": "Both describe one sound. The switch below mixes a 200 Hz tone with a weaker 600 Hz tone."},
             {"type": "p", "text": "Hz, hertz, means cycles per second. In the waveform the two tones are tangled."},
             {"type": "p", "text": "In the spectrum they are two separate bars. Noise often sits in other bars than speech."}],
         "drawing": [{"panel": "Two views of one sound", "chip": "worked out",
                      "chart": {**art.plane("Waveform or spectrum of a two-tone sound", "Slider at 0: the pressure wave over 10 milliseconds. Slider at 1: two bars, a tall one at 200 Hz and a half-height one at 600 Hz.",
                                            {"min": 0, "max": 10}, {"min": -1.6, "max": 1.6}, [], 0.55, axes=False, frames=_spec_frames(),
                                            slider={"label": "View", "min": 0, "max": 1, "step": 1, "value": 0, "labels": ["waveform", "spectrum"]})},
                      "caption": "The sound is sin(2π·200·t) + 0.5·sin(2π·600·t). The second tone has half the height of the first."}]},
        {"eyebrow": "Idea 6 · Learning", "heading": "Models learn what speech usually looks like from many examples",
         "blocks": [
             {"type": "p", "text": "No hand-written rule covers every voice, room and language. So systems learn from examples."},
             {"type": "p", "text": "Labels, such as typed transcripts, are slow and costly to make."},
             {"type": "p", "text": "*Self-supervised learning* hides part of a recording and trains the model to fill it in. No labels needed."},
             {"type": "p", "text": "*Generative* models learn to make sound: speak, fill gaps, change a voice."}],
         "drawing": [{"panel": "Learning by filling a gap", "chip": "illustration",
                      "chart": {"type": "flow", "title": "Self-supervised learning in four steps", "cols": 4, "rows": 1,
                                "desc": "Take a recording, hide a slice, the model guesses it, the guess is compared with the real slice.",
                                "nodes": [{"id": "a", "label": "Recording", "col": 0, "row": 0}, {"id": "b", "label": "Hide a slice", "col": 1, "row": 0, "dashed": True},
                                          {"id": "c", "label": "Model guesses it", "col": 2, "row": 0, "dark": True}, {"id": "d", "label": "Compare with the real slice", "col": 3, "row": 0, "em": True}],
                                "edges": [{"from": "a", "to": "b", "route": "h"}, {"from": "b", "to": "c", "route": "h"}, {"from": "c", "to": "d", "route": "h", "color": "rust"}]},
                      "caption": "The recording supplies its own answer key, so no person has to label it."}]},
        {"eyebrow": "Idea 7 · Trust", "heading": "Voices are personal and easy to fake",
         "blocks": [
             {"type": "p", "text": "A system can hear wrong words, merge two speakers, miss a quiet voice, or leak private details."},
             {"type": "p", "text": "Voice now opens bank accounts. A *deepfake*, a machine-made copy of a voice, can fool a listener."},
             {"type": "p", "text": "A recording also reveals more than words: identity, place, health and mood."},
             {"type": "p", "text": "So catching fakes and protecting recordings are core problems, not extras. See [theme 8](theme-8.html)."}],
         "drawing": [{"panel": "What one voice clip can reveal", "chip": "illustration",
                      "chart": {"type": "dots", "title": "What a short voice clip can reveal, and to whom",
                                "cols": ["The words", "Who it is", "Health or mood"],
                                "rows": [{"label": "A transcript", "cells": [1, 0, 0]}, {"label": "The audio itself", "cells": [1, 1, 1], "em": True},
                                         {"label": "A voice fingerprint", "cells": [0, 1, "part"]}],
                                "legend": [{"name": "yes", "cls": "f-ink", "mark": "dot"}, {"name": "partly", "cls": "f-peach", "mark": "dot"}, {"name": "no", "cls": "f-none s thin s-line", "mark": "dot"}]},
                      "caption": "Keeping only the transcript removes most of what identifies the speaker."}]},
        {"eyebrow": "Idea 8 · Scores", "heading": "The right score depends on who uses the system",
         "blocks": [
             {"type": "p", "text": "*Word error rate* counts wrong, missing and extra words, divided by the words actually said."},
             {"type": "p", "text": "Say 2 errors in 20 spoken words: 2 ÷ 20 = 10%."},
             {"type": "p", "text": "If both errors hit a drug name, that 10% could be dangerous. If they hit “um”, it is harmless."},
             {"type": "p", "text": "So a good test first names the user: a doctor, a dispatcher, a learner."}],
         "drawing": [{"panel": "Same score, different harm", "chip": "illustration",
                      "chart": {"type": "bars", "title": "Two transcripts with 2 errors in 20 words", "unit": "%",
                                "items": [{"label": "Errors on filler words (um, uh)", "value": 10}, {"label": "Errors on a drug name and a dose", "value": 10, "em": True}]},
                      "caption": "Both score 10%, worked out as 2 ÷ 20. Only one could hurt someone."}]},
        {"eyebrow": "Idea 9 · Beyond speech", "heading": "Every field with messy measurements uses the same moves",
         "blocks": [
             {"type": "p", "text": "Robots read microphones, cameras and touch sensors. Doctors read heart, brain and voice signals."},
             {"type": "p", "text": "Each field cleans, separates, compresses and tests its measurements, like speech does."},
             {"type": "p", "text": "That is why ICASSP mixes so many fields: 9 areas, with speech and audio at 15.3%."},
             {"type": "p", "text": "Before a system can reason about the world, it has to measure it well."}],
         "drawing": [{"panel": "The same four moves, many fields", "chip": "illustration",
                      "chart": {"type": "dots", "title": "Which fields use each signal move", "cols": ["Clean", "Separate", "Compress", "Test"],
                                "rows": [{"label": "Speech", "cells": [1, 1, 1, 1], "em": True}, {"label": "Medicine", "cells": [1, 1, "part", 1]},
                                         {"label": "Radar", "cells": [1, 1, "part", 1]}, {"label": "Music", "cells": [1, 1, 1, "part"]}],
                                "legend": [{"name": "common", "cls": "f-ink", "mark": "dot"}, {"name": "sometimes", "cls": "f-peach", "mark": "dot"}]},
                      "caption": "Our reading of the ICASSP areas; not a count."}]},
    ],
    "close": "These nine ideas are the vocabulary. <i>The eight themes put them to work on real papers.</i>",
}
