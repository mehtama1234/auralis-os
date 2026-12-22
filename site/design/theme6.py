"""Theme 6 · Speakers as changing people, not nuisance variables. Words rewritten from the taxonomy and essay 06."""
import math
import art

SAME, DIFF = (0.75, 0.08), (0.45, 0.10)   # made-up score spreads: mean, spread
TS = [0.5, 0.6, 0.7]


def phi(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))
def pdf(x, m, s): return math.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * math.pi))
def rates(t): return (1 - phi((t - DIFF[0]) / DIFF[1])) * 100, phi((t - SAME[0]) / SAME[1]) * 100


def eer():
    t = (SAME[0] * DIFF[1] + DIFF[0] * SAME[1]) / (SAME[1] + DIFF[1])
    return t, rates(t)[0]


def verify_chart():
    xs = [i / 200 for i in range(201)]
    base = [art.path([(x, pdf(x, *DIFF)) for x in xs], "ink", "dashed"), art.path([(x, pdf(x, *SAME)) for x in xs], "rust"),
            art.text([0.3, 4.2], "different people", "middle"), art.text([0.88, 5.2], "same person", "middle")]
    frames = []
    for t in TS:
        fa, fr = rates(t)
        fr_pts = [(x, pdf(x, *SAME)) for x in xs if x <= t]
        fa_pts = [(x, pdf(x, *DIFF)) for x in xs if x >= t]
        sh = [{"k": "poly", "pts": [[t, 0]] + [[round(a, 3), round(b, 3)] for a, b in fa_pts] + [[1, 0]], "fill": "soft", "color": "ink", "thin": True},
              {"k": "poly", "pts": [[0, 0]] + [[round(a, 3), round(b, 3)] for a, b in fr_pts] + [[t, 0]], "fill": "rust", "color": "rust", "thin": True},
              art.path([(t, 0), (t, 5.6)], "ink")]
        frames.append({"shapes": sh, "reads": [{"label": "Threshold", "value": f"{t:.1f}"}, {"label": "Strangers let in", "value": f"{fa:.1f}%"},
                                               {"label": "Owners turned away", "value": f"{fr:.1f}%"}]})
    return art.plane("Two spreads of similarity scores and one threshold", "The dashed bell is scores for pairs from different people, centred at 0.45. The solid rust bell is pairs from the same person, centred at 0.75. The vertical line is the threshold. Grey shading right of it: strangers let in. Rust shading left of it: owners turned away.",
                     {"min": 0, "max": 1, "label": "similarity score"}, {"min": 0, "max": 5.8, "label": "how often"}, base, 0.55, frames=frames,
                     slider={"label": "Threshold", "min": 0, "max": 2, "step": 1, "value": 1, "labels": [f"{t:.1f}" for t in TS]})


def verify_worked():
    out = ["Same-person scores centre on 0.75; different-person scores on 0.45 (made-up spreads)"]
    for t in TS:
        fa, fr = rates(t)
        out.append(f"Threshold {t:.1f}: {fa:.1f}% of strangers let in, {fr:.1f}% of owners turned away")
    t, e = eer()
    out.append(f"The two error rates are equal near threshold {t:.2f}, at {e:.1f}%: the equal error rate")
    return out


L_CHILD, L_ADULT = 12, 17
F_CHILD, F_ADULT = 343 / (4 * L_CHILD / 100), 343 / (4 * L_ADULT / 100)

THEME = {
    "question": "How should a system treat differences between people?",
    "answer": "As information to measure and test, not noise to average away.",
    "lede": "Four parts: identity and age, health signs, speech that works differently, and whether a tool helps.",
    "cards": [{"label": "Papers reviewed", "value": "202", "note": "INTERSPEECH 2025"},
              {"label": "Read in full", "value": "56", "note": "the rest from abstracts"},
              {"label": "Child tube tone", "value": f"{F_CHILD:.0f} Hz", "note": "12 cm vocal tract"},
              {"label": "Adult tube tone", "value": f"{F_ADULT:.0f} Hz", "note": "17 cm vocal tract"}],
    "intro_heading": "Voices differ by body, age, health and history, and each difference matters",
    "intro": [
        {"type": "p", "text": "A voice depends on body size, age, health, mood, language history, setting and microphone."},
        {"type": "p", "text": "The shortcut treats these differences as noise and trains on whoever is easiest to record."},
        {"type": "p", "text": "Systems then work best for a narrow group of people. Worse, a health sign can become a hidden shortcut for age or gender."},
        {"type": "p", "text": "So papers measure which differences matter for the task, model them openly, and test across groups."},
        {"type": "careful", "text": "A difference that helps prediction may be private or harmful to expose. Personal tuning can help access and also raise privacy risk."}],
    "words": [("Vocal tract", "the air tube from the vocal folds to the lips; about 17 cm in an adult (illustration)."),
              ("Speaker verification", "checking whether two recordings come from the same person."),
              ("Marker", "a measurable feature linked to a health condition, not proof of it."),
              ("Dysarthria", "unclear speech caused by weak or poorly controlled speech muscles.")],
    "scene": {"scene": "three_voices", "panel": "The running example: three people, one microphone", "chip": "worked out",
              "caption": "A tube closed at one end rings lowest at 343 ÷ (4 × length). For a 17 cm adult tract: 343 ÷ 0.68 = 504 Hz. For a 12 cm child tract: 343 ÷ 0.48 = 715 Hz. A simple tube model; real tracts bend and change shape."},
    "subs": {
        "identity-and-life-stage": {
            "heading": "Checking a voice is a trade between two kinds of mistake",
            "point": "Raise the bar and fewer strangers get in, but more real owners get turned away.",
            "blocks": [
                {"type": "p", "text": "A verifier compares two recordings and gives a *similarity score*. Above a threshold, it says “same person”."},
                {"type": "p", "text": "Scores spread out. A tired or ill owner scores lower; a similar-sounding stranger scores higher."},
                {"type": "worked", "kind": "filled", "title": "Moving the threshold in the drawing", "lines": verify_worked()},
                {"type": "p", "text": "Voices also change over a life. Children's tracts are shorter, so their voices ring higher, as the scene shows."},
                {"type": "p", "text": "One paper tunes the check per person and adds synthetic emotional speech, so moods do not fool it."}],
            "words": [("Threshold", "the score above which the system says “same person”."), ("Equal error rate", "the error rate where strangers let in and owners turned away are equal.")],
            "drawing": [{"panel": "Where to set the bar", "chip": "worked out", "chart": verify_chart(),
                         "caption": "Made-up bell-shaped spreads: same person centred at 0.75 (spread 0.08), different people at 0.45 (spread 0.10). Shaded areas are the two error rates."}]},
        "clinical-markers": {
            "heading": "Speech can carry health signs, mixed with age, device and language",
            "point": "A speech marker is only useful if it still tracks the condition once age, microphone and language are accounted for.",
            "blocks": [
                {"type": "p", "text": "Illness can change speech: slower talk, longer pauses, a shakier voice, simpler words."},
                {"type": "p", "text": "A *marker* is a measurable speech feature linked to a condition. It is a clue, not a diagnosis."},
                {"type": "p", "text": "The trap: older people pause more anyway, and clinics may use different microphones."},
                {"type": "p", "text": "A model can then learn age or microphone and look like it detects illness."},
                {"type": "p", "text": "One paper checks an automatic dementia test by subgroup and transcript quality, and finds where it fails."}],
            "words": [("Confound", "a third factor that changes both the measure and the outcome, faking a link."), ("Dementia", "a decline in memory and thinking that disrupts daily life.")],
            "drawing": [{"panel": "Three things that can fake a health signal", "chip": "illustration",
                         "chart": {"type": "flow", "title": "Confounds around a speech health marker", "cols": 3, "rows": 2,
                                   "desc": "The condition changes the speech measure. Age, the recording device and the language also change it, so they must be separated out.",
                                   "nodes": [{"id": "cond", "label": "Health condition", "col": 0, "row": 0, "em": True}, {"id": "m", "label": "Speech measure: pauses", "col": 1, "row": 0, "dark": True},
                                             {"id": "out", "label": "Flag for a doctor", "col": 2, "row": 0, "dashed": True},
                                             {"id": "age", "label": "Age", "col": 0, "row": 1}, {"id": "dev", "label": "Microphone", "col": 1, "row": 1}, {"id": "lang", "label": "Language", "col": 2, "row": 1}],
                                   "edges": [{"from": "cond", "to": "m", "route": "h", "color": "rust"}, {"from": "m", "to": "out", "route": "h"},
                                             {"from": "age", "to": "m", "route": "v"}, {"from": "dev", "to": "m", "route": "v"}, {"from": "lang", "to": "m", "route": "v"}]},
                         "caption": "Only the rust arrow is the signal wanted. The three bottom arrows must be measured and removed."}]},
        "atypical-and-assistive-speech": {
            "heading": "Speech that works differently is the target, not an error",
            "point": "Systems should recognise or rebuild speech that differs from the training majority, or bypass the voice entirely.",
            "blocks": [
                {"type": "p", "text": "In *dysarthria*, speech muscles are weak or poorly controlled. Sounds blur and timing changes."},
                {"type": "p", "text": "Most recognisers treat such speech as noise and fail. Papers here train on it directly."},
                {"type": "p", "text": "Some people cannot speak aloud at all. *Augmentative communication* turns other signals into words."},
                {"type": "p", "text": "Papers here read brain signals (EEG) or face muscle signals (EMG) to decode silent speech."}],
            "words": [("EEG", "electrical activity of the brain, measured on the scalp."), ("EMG", "electrical activity of muscles, here the face and throat.")],
            "drawing": [{"panel": "Ways in when the voice does not work", "chip": "illustration",
                         "chart": {"type": "dots", "title": "Input signals for assistive speech", "cols": ["Needs any sound", "Needs muscle movement", "Needs a scalp cap"],
                                   "rows": [{"label": "Residual speech", "cells": [1, 1, 0]}, {"label": "Silent mouthing (EMG)", "cells": [0, 1, 0], "em": True},
                                            {"label": "Brain signals (EEG)", "cells": [0, 0, 1]}, {"label": "Typing", "cells": [0, 1, 0]}],
                                   "legend": [{"name": "yes", "cls": "f-ink", "mark": "dot"}, {"name": "no", "cls": "f-none s thin s-line", "mark": "dot"}]},
                         "caption": "Each route asks something different of the person."}]},
        "human-centered-accessibility": {
            "heading": "Does the tool actually help the person using it?",
            "point": "A better score is not the same as less effort, more control, or a tool that fits someone's day.",
            "blocks": [
                {"type": "p", "text": "A lower error count does not show that a listener works less hard to follow speech."},
                {"type": "p", "text": "*Listener effort* counts concentration, repeats and repairs needed."},
                {"type": "p", "text": "Control matters too. Speakers should decide how their voice is recorded, changed and shared."},
                {"type": "p", "text": "One paper checks whether free voice-measuring tools give the same numbers. They do not always, which changes conclusions."}],
            "words": [("Listener effort", "how hard someone must work to understand speech."), ("Consent", "a person's informed permission to record or use their voice.")],
            "drawing": [{"panel": "What each kind of test captures", "chip": "illustration",
                         "chart": {"type": "dots", "title": "What different measures of a speech tool capture", "cols": ["Words right", "Effort", "Fits daily life"],
                                   "rows": [{"label": "Word error rate", "cells": [1, 0, 0]}, {"label": "Listener effort test", "cells": ["part", 1, 0]},
                                            {"label": "Trial at home", "cells": ["part", "part", 1], "em": True}],
                                   "legend": [{"name": "yes", "cls": "f-ink", "mark": "dot"}, {"name": "partly", "cls": "f-peach", "mark": "dot"}, {"name": "no", "cls": "f-none s thin s-line", "mark": "dot"}]},
                         "caption": "Our reading of the theme. A full answer needs all three columns."}]},
    },
    "check": [
        {"q": "Raising the threshold from 0.6 to 0.7 in the drawing: what improves and what gets worse?", "a": "Fewer strangers get in (6.7% to 0.6%), but far more owners are turned away (3.0% to 26.6%)."},
        {"q": "A pause-length marker separates patients from healthy people. Name one way it could be fooled.", "a": "If patients are older or recorded on different microphones, the marker may be picking up age or device instead."},
        {"q": "Why does a child's voice ring higher than an adult's by the tube rule?", "a": "A shorter tube rings higher: 343 ÷ (4 × 0.12) = 715 Hz against 504 Hz for 17 cm."}],
    "close": "Differences between people are the subject, not the noise. <i>Test every claim across the people it will serve.</i>",
    "plain": {
        "Agent-based modelling, sound change": "Simulates talkers copying each other to see how a vowel change spread in Southern Italian dialects.",
        "Pitch Target Realization in Putonghua": "Studies how children from different dialect areas hit the pitch targets of Mandarin tones.",
        "Towards Robust Speaker Recognition": "Tunes a voice check per person and adds synthetic emotional speech so moods do not fool it.",
        "Pushing the Frontiers of Self-Distillation": "Improves voice fingerprints learned without labels, closing the gap to labelled training.",
        "Subtyping Speech Errors": "Estimates tongue and lip movement from sound to sort children's speech disorders into types.",
        "Acoustic and Linguistic Biomarkers": "Combines voice and word features to flag thinking problems from speech.",
        "Pitfalls and Limits in Automatic Dementia": "Checks an automatic dementia test by subgroup and transcript quality, and shows where it fails.",
        "Perception of Emotional Speech": "Tests how people with strong borderline-personality traits hear emotions in Mandarin speech.",
        "Pathology-Aware Speech Encoding": "Trains a speech model on disordered speech and picks matching extra examples for training.",
        "EEG-based Voice Conversion": "Turns brain signals into a voice that sounds like the person.",
        "A Silent Speech Decoding System": "Decodes silent speech from brain and face-muscle signals, across people and languages.",
        "EEG-based Speech Decoding": "Decodes speech from brain signals, then shrinks the model to use fewer sensors.",
        "A Study on Speech Assessment with Visual Cues": "Predicts speech quality scores from sound plus video of the face.",
        "Can We Trust Machine Learning?": "Compares free voice-measuring tools on the same people and finds they disagree.",
        "EAA: Emotion-Aware Audio": "An audio-and-text model trained to notice emotion when it answers.",
        "Speech stimulus design": "Builds test speech whose fine detail can be changed step by step, for hearing research.",
    },
}
