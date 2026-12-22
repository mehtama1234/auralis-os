"""Theme 7 · Many languages, accents and unequal evidence. Words rewritten from the taxonomy and essay 07."""
import art

CONF = [0.05 + 0.1 * k for k in range(10)]   # ten bins of 100 machine-labelled clips each (made up)
CUTS = [0.5, 0.7, 0.9]


def kept(t):
    ks = [c for c in CONF if c > t]
    n = 100 * len(ks)
    wrong = sum(100 * (1 - c) for c in ks)
    return n, round(wrong), round(wrong / n * 100)


def selftrain_chart():
    base = [art.box(c - 0.04, 0, c + 0.04, 100 * (1 - c), "soft", "ink") for c in CONF]
    frames = []
    for t in CUTS:
        n, w, pct = kept(t)
        sh = [art.box(c - 0.04, 0, c + 0.04, 100 * (1 - c), "rust", "rust") for c in CONF if c > t] + [art.path([(t, 0), (t, 100)], "ink", "dashed")]
        frames.append({"shapes": sh, "reads": [{"label": "Clips kept", "value": f"{n:,}"}, {"label": "Wrong labels kept", "value": str(w)}, {"label": "Share wrong", "value": f"{pct}%"}]})
    return art.plane("Keeping only the machine labels the model is sure of", "Ten bars, one per confidence level from 0.05 to 0.95. Each bar's height is how many of its 100 clips are wrongly labelled. Bars right of the dashed line are kept, in rust.",
                     {"min": 0, "max": 1, "label": "model's confidence"}, {"min": 0, "max": 100, "label": "wrong labels per 100 clips"}, base, 0.5, frames=frames,
                     slider={"label": "Keep labels with confidence above", "min": 0, "max": 2, "step": 1, "value": 1, "labels": [f"{t}" for t in CUTS]})


def selftrain_worked():
    out = ["1,000 clips in ten groups of 100, confidence 0.05, 0.15 … 0.95", "Assume a group with confidence c has 100 × (1 − c) wrong labels"]
    for t in CUTS:
        n, w, pct = kept(t)
        out.append(f"Keep above {t}: {n:,} clips, {w} wrong, {pct}% wrong")
    out.append("A higher bar gives cleaner labels and far fewer of them")
    return out


GROUPS = [("Group A", 400, 8), ("Group B", 300, 9), ("Group C", 250, 10), ("Group D", 50, 30)]
AVG = sum(n * e for _, n, e in GROUPS) / sum(n for _, n, _ in GROUPS)

THEME = {
    "question": "How can speech tools serve languages with little data?",
    "answer": "By sharing what languages have in common, collecting new speech with care, and reporting each group's results.",
    "lede": "Four parts: sharing across languages, learning from few labels, making new data, and respecting accents and dialects.",
    "cards": [{"label": "Papers reviewed", "value": "149", "note": "INTERSPEECH 2025"},
              {"label": "Read in full", "value": "59", "note": "the rest from abstracts"},
              {"label": "Average error", "value": f"{AVG:.1f}%", "note": "hides one group at 30%"},
              {"label": "Labels kept", "value": "300", "note": "of 1,000, 15% wrong"}],
    "intro_heading": "Most of the world's languages have little recorded, labelled speech",
    "intro": [
        {"type": "p", "text": "Languages differ in sounds, writing systems, grammar, melody and how speakers mix them."},
        {"type": "p", "text": "Recorded, transcribed speech is spread very unevenly. A few languages have most of it."},
        {"type": "p", "text": "The shortcut scales an English-first recipe, or translates the labels. That assumes every language works like English."},
        {"type": "p", "text": "So papers share what languages truly have in common, keep what differs, and report who benefits."},
        {"type": "careful", "text": "Borrowing can import the wrong pronunciations or customs. One average over many languages can hide a total failure in a small one."}],
    "words": [("Low-resource language", "a language with little recorded and transcribed speech available."),
              ("Label", "the correct transcript for a recording, usually typed by a person."),
              ("Code-switching", "moving between two languages inside one conversation or sentence."),
              ("Dialect", "a regional or social variety of a language, with its own words and sounds.")],
    "scene": {"scene": "recording_session", "panel": "The running example: building data for a new language", "chip": "illustration",
              "caption": "Made-up numbers carried through part 2. A model labels 1,000 clips. Keeping only labels with confidence above 0.7 leaves 300 clips."},
    "subs": {
        "crosslingual-structure": {
            "heading": "Languages share sounds, so one model can learn from many",
            "point": "Training on many languages lets a small one borrow what it shares with the rest.",
            "blocks": [
                {"type": "p", "text": "Many languages use similar sounds: an “a”, an “m”, a “t”. A model trained on many can reuse them."},
                {"type": "p", "text": "This is *cross-lingual transfer*. It helps most when the languages are close."},
                {"type": "p", "text": "First the system may need to know which language it hears. That is *language identification*."},
                {"type": "p", "text": "People also switch mid-sentence. In “Kal office jaaunga, then meeting hai”, Hindi and English alternate."},
                {"type": "p", "text": "One paper measures how similar Australian Aboriginal languages look to a model trained on big languages."}],
            "words": [("Transfer", "reusing what a model learned on one language for another."), ("Language identification", "deciding which language is being spoken.")],
            "drawing": [{"panel": "One sentence, two languages", "chip": "illustration",
                         "chart": {"type": "timeline", "title": "A Hindi-English sentence by language", "min": 0, "max": 3,
                                   "desc": "Kal office jaaunga, then meeting hai: Hindi from 0 to 0.5 seconds, English office, Hindi jaaunga, English then meeting, Hindi hai.",
                                   "rows": [{"label": "Hindi", "note": "“kal” · “jaaunga” · “hai”", "segments": [{"from": 0, "to": 0.5}, {"from": 1.0, "to": 1.6}, {"from": 2.6, "to": 3}]},
                                            {"label": "English", "note": "“office” · “then meeting”", "segments": [{"from": 0.5, "to": 1.0, "look": True}, {"from": 1.6, "to": 2.6, "look": True}]}],
                                   "ticks": [{"at": 0, "label": "0 s"}, {"at": 3, "label": "3 s"}]},
                         "caption": "Made-up timings for a 3 s sentence meaning “I'll go to the office tomorrow, then there's a meeting”."}]},
        "low-resource-learning": {
            "heading": "With few labels, let the model label more, and keep only what it is sure of",
            "point": "Self-training adds machine labels, but only the confident ones are clean enough to learn from.",
            "blocks": [
                {"type": "p", "text": "A small model trained on a few labelled hours can label many more recordings itself."},
                {"type": "p", "text": "Training again on those machine labels is *self-training*. Wrong labels teach wrong lessons, so most are filtered out."},
                {"type": "worked", "kind": "illustration", "title": "The slider's numbers", "lines": selftrain_worked()},
                {"type": "p", "text": "One paper keeps a label only when several models agree on it."},
                {"type": "p", "text": "Another trains a small self-supervised model on a much wider range of African-language audio."}],
            "words": [("Self-training", "training on the model's own confident guesses as extra labels."), ("Confidence", "the model's own estimate, from 0 to 1, that its label is right.")],
            "drawing": [{"panel": "A stricter filter, cleaner labels, fewer of them", "chip": "illustration", "chart": selftrain_chart(),
                         "caption": "Made-up: 100 clips per confidence group, with 100 × (1 − confidence) of them wrong."}]},
        "data-creation": {
            "heading": "When the speech does not exist yet, record it with care",
            "point": "New data must cover the right speakers and tasks, with consent, or it repeats old gaps.",
            "blocks": [
                {"type": "p", "text": "Some languages have almost no recorded speech. The only fix is to record more."},
                {"type": "p", "text": "That means choosing prompts, speakers, a writing standard for transcripts, and asking consent."},
                {"type": "p", "text": "One paper collects a large Nigerian speech set with culturally local content, and tests it with several recognisers."},
                {"type": "p", "text": "Another asks how little data a speech-plus-text model needs before it works in a new language."},
                {"type": "p", "text": "One builds cheap open hardware to measure how nasal speech sounds."}],
            "words": [("Prompt", "a sentence or question given to a speaker to read or answer."), ("Corpus", "a collection of recordings with their transcripts.")],
            "drawing": [{"panel": "The steps of a new collection", "chip": "illustration",
                         "chart": {"type": "flow", "title": "Making a new speech collection", "cols": 3, "rows": 2,
                                   "desc": "Plan prompts, then find speakers, ask consent, record, transcribe, and check with the community.",
                                   "nodes": [{"id": "a", "label": "Plan prompts", "col": 0, "row": 0}, {"id": "b", "label": "Find speakers", "col": 1, "row": 0},
                                             {"id": "c", "label": "Ask consent", "col": 2, "row": 0, "em": True}, {"id": "d", "label": "Record", "col": 2, "row": 1},
                                             {"id": "e", "label": "Transcribe", "col": 1, "row": 1}, {"id": "f", "label": "Check with speakers", "col": 0, "row": 1, "dark": True}],
                                   "edges": [{"from": "a", "to": "b", "route": "h"}, {"from": "b", "to": "c", "route": "h"}, {"from": "c", "to": "d", "route": "v", "color": "rust"},
                                             {"from": "d", "to": "e", "route": "h"}, {"from": "e", "to": "f", "route": "h"}]},
                         "caption": "Our summary of the steps the dataset papers describe."}]},
        "accent-dialect-and-cultural-meaning": {
            "heading": "An average over everyone can hide a group the system fails",
            "point": "Report each accent or dialect group's result, not only the overall average.",
            "blocks": [
                {"type": "p", "text": "Accents and dialects are full varieties of a language, not mistakes."},
                {"type": "p", "text": "A recogniser trained mostly on one variety does worse on the others. A single average can hide this."},
                {"type": "worked", "kind": "illustration", "title": "Four groups, 1,000 test sentences", "lines": [
                    "Group A: 400 sentences at 8% error. Group B: 300 at 9%",
                    "Group C: 250 at 10%. Group D: 50 at 30%",
                    "Average: (400 × 8 + 300 × 9 + 250 × 10 + 50 × 30) ÷ 1,000 = 9.9%",
                    "The 9.9% looks fine; group D gets three times the error of group A"]},
                {"type": "p", "text": "One paper finds language-identification models really sort accents. Shuffling short speech chunks exposes the shortcut."},
                {"type": "p", "text": "Meaning varies too. Politeness and directness follow local norms, so a system must read them locally."}],
            "words": [("Accent", "a way of pronouncing a language, shared by a group of speakers."), ("Average error", "total errors divided by total words, across all groups together.")],
            "drawing": [{"panel": "Group results against the average", "chip": "illustration",
                         "chart": {"type": "bars", "title": "Word error by group, and the overall average", "unit": "%",
                                   "items": [{"label": f"{g} ({n} sentences)", "value": e, "em": e == 30} for g, n, e in GROUPS] + [{"label": "Average of all 1,000", "value": round(AVG, 1)}]},
                         "caption": "Made-up groups. Group D is small, so its 30% barely moves the 9.9% average."}]},
    },
    "check": [
        {"q": "Why does a stricter confidence filter not solve the low-data problem by itself?", "a": "It keeps cleaner labels but far fewer: at 0.9 only 100 of 1,000 clips remain in the example."},
        {"q": "Group D has 50 of 1,000 test sentences at 30% error. How much does it raise the average?", "a": "Its share is 50 × 30 ÷ 1,000 = 1.5 points. The other three groups give 8.4, so the average is 9.9%."},
        {"q": "What is code-switching, and why does it trouble a recogniser?", "a": "Switching languages inside a sentence. The recogniser must change its sounds, words and spelling mid-stream."}],
    "close": "Share what languages have in common. <i>Report each group's result, not just the average.</i>",
    "plain": {
        "SpokenNativQA": "Spoken everyday questions in several languages, used to test speech-plus-chatbot systems.",
        "TalTech Systems": "A team's entry to a many-language recognition challenge, mixing shared and per-language models.",
        "A Study of Speech Embedding Similarities": "Compares how a model represents Australian Aboriginal languages and large languages.",
        "From Context to Code-switching": "Studies how much and how people switch languages, given their background.",
        "AfriHuBERT": "A small self-supervised speech model trained on audio from many African languages.",
        "Evaluating Large Language Models in Data Generation": "Uses a chatbot to write practice questions and answers for Turkish spoken question answering.",
        "Better Semi-supervised Learning": "Adds related data step by step and keeps machine labels only when several models agree.",
        "MSDA": "Adapts a recogniser to a new setting in two stages: self-supervised tuning, then machine labels.",
        "Nosey": "Open, cheap hardware for measuring how nasal speech sounds.",
        "Transcribing Oral History": "A web tool that combines automatic transcription with human correction for oral histories.",
        "The NaijaVoices Dataset": "A large Nigerian speech collection with culturally local content, tested on several recognisers.",
        "Speech LLMs in Low-Resource Scenarios": "Measures how little data a speech-plus-text model needs in a new language.",
        "Voice Conversion Improves Cross-Domain": "Converts voices during training so an Arabic dialect detector relies less on the speaker.",
        "Is it all about race?": "Studies how Nigerians pronounce “s” in light of language and social background.",
        "LID Models are Actually Accent Classifiers": "Shows language-detection models often sort accents, and offers fixes.",
        "Accent Normalization Using Self-Supervised": "Changes an accent toward another while keeping the speaker's timing.",
    },
}
