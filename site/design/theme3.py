"""Theme 3 · From sound to words and structured speech. Words rewritten from the taxonomy and essay 03."""
import art

BOOSTS = [0.0, 0.1, 0.2, 0.3]
BASE = {"“miss win”": 0.55, "“Ms Nguyen”": 0.40}


def bias_chart():
    frames = []
    for b in BOOSTS:
        a, n = BASE["“miss win”"], BASE["“Ms Nguyen”"] + b
        win = "“Ms Nguyen”" if n > a else "“miss win”"
        sh = [art.box(0.3, 0, 1.3, a, "soft", "ink"), art.box(1.7, 0, 2.7, BASE["“Ms Nguyen”"], "rust", "rust")]
        if b: sh.append(art.box(1.7, BASE["“Ms Nguyen”"], 2.7, n, "peach", "rust", "dashed"))
        frames.append({"shapes": sh, "reads": [{"label": "“miss win”", "value": f"{a:.2f}"}, {"label": "“Ms Nguyen”", "value": f"{n:.2f}"}, {"label": "Picked", "value": win, "on": win == "“Ms Nguyen”"}]})
    return art.plane("Boosting a name from the contact list", "Two bars: the score for the phrase miss win and the score for the name Ms Nguyen. The dashed top on the name's bar is the boost from the contact list. Past a boost of 0.15 the name wins.",
                     {"min": 0, "max": 3}, {"min": 0, "max": 0.8, "label": "score"},
                     [art.text([0.8, 0], "“miss win”", "middle", dy=18), art.text([2.2, 0], "“Ms Nguyen”", "middle", dy=18)], 0.55, frames=frames,
                     slider={"label": "Boost for contact names", "min": 0, "max": 3, "step": 1, "value": 0, "labels": [f"{b:.1f}" for b in BOOSTS]})


THEME = {
    "question": "How does a stream of sound become the words someone meant?",
    "answer": "By scoring many possible word strings against the sound and the context, then keeping the best.",
    "lede": "Four parts: reusable sound units, words said many ways, where each word sits in time, and context.",
    "cards": [{"label": "Papers reviewed", "value": "142", "note": "INTERSPEECH 2025"},
              {"label": "Read in full", "value": "55", "note": "the rest from abstracts"},
              {"label": "Word error", "value": "10%", "note": "2 errors in 20 words"},
              {"label": "Frames a second", "value": "100", "note": "one every 10 ms"}],
    "intro_heading": "Speech has no spaces between words, and no word sounds the same twice",
    "intro": [
        {"type": "p", "text": "Written text has spaces. Speech does not: words run into each other."},
        {"type": "p", "text": "The same sentence also varies with speed, accent, noise and hesitation."},
        {"type": "p", "text": "The shortcut is a fixed dictionary sound per word, matched one by one. It breaks on run-together words, new words and “um”."},
        {"type": "p", "text": "So recognisers weigh many possible word strings at once. They keep doubt about boundaries, pronunciation and context."},
        {"type": "p", "text": "Fant (pp. 6-7, 11-12) says the same of people: message units and sound segments do not match one to one."},
        {"type": "careful", "text": "A smooth transcript can be easier to read and less faithful. It may drop the hesitations someone actually made."}],
    "words": [("ASR", "automatic speech recognition: software that writes down spoken words."),
              ("Frame", "a short slice of sound, often 25 ms long, taken every 10 ms."),
              ("Candidate", "one possible word string the recogniser is still considering."),
              ("Word error rate", "(wrong + missing + extra words) ÷ words actually said.")],
    "scene": {"scene": "pipeline", "args": {"uid": "t3-pipe", "title": "From readings to a written sentence", "no": "T3-01",
                                            "stages": [("Sound", "16,000 readings", "every second"), ("Frames", "25 ms slices", "100 a second"),
                                                       ("Units", "likely speech sounds", "for each frame"), ("Words", "candidate sentences", "each with a score"),
                                                       ("Transcript", "the best candidate", "with word timings")],
                                            "cards": [("Frames a second", "100", "1,000 ÷ 10 ms"), ("Word error", "10%", "2 of 20 words")]},
              "panel": "The running example: one sentence through a recogniser", "chip": "worked out",
              "caption": "A frame starts every 10 ms, so 1,000 ÷ 10 = 100 frames a second. If the transcript gets 2 of 20 words wrong, the word error rate is 2 ÷ 20 = 10%."},
    "subs": {
        "acoustic-unit-learning": {
            "heading": "The recogniser scores whole word strings, not single sounds",
            "point": "Each candidate gets two scores: how well it fits the sound, and how likely the words are together.",
            "blocks": [
                {"type": "p", "text": "Some word strings sound almost the same. “Recognise speech” and “wreck a nice beach” are a classic pair."},
                {"type": "p", "text": "The *acoustic score* says how well a candidate fits the sound. The *language score* says how likely its words are together."},
                {"type": "worked", "kind": "illustration", "title": "Two candidates for one sound (made-up scores)", "lines": [
                    "“recognise speech”: sound fit 0.40, word fit 0.30, together 0.40 × 0.30 = 0.12",
                    "“wreck a nice beach”: sound fit 0.45, word fit 0.01, together 0.45 × 0.01 = 0.0045",
                    "The second fits the sound slightly better",
                    "The first wins because its words are far more likely together"]},
                {"type": "p", "text": "Where do the sound units come from? *Self-supervised* models learn them from unlabelled audio by predicting hidden slices."},
                {"type": "p", "text": "One paper trains on 5,000 hours of rough transcripts first, then corrects the model with a smaller, accurate set."}],
            "words": [("Acoustic score", "how well a candidate matches the sound."), ("Language score", "how likely the candidate's words are, in that order.")],
            "drawing": [{"panel": "Two candidates, two scores each", "chip": "illustration",
                         "chart": {"type": "tree", "title": "Scoring two candidates for the same sound", "desc": "The sound branches into two candidates. Recognise speech scores 0.12 in total; wreck a nice beach scores 0.0045.",
                                   "root": {"label": "The sound", "dark": True, "children": [
                                       {"label": "“recognise speech”", "note": "0.40 × 0.30 = 0.12", "em": True},
                                       {"label": "“wreck a nice beach”", "note": "0.45 × 0.01 = 0.0045", "dashed": True}]}},
                         "caption": "Made-up scores. Real systems compare thousands of candidates, usually adding logarithms instead of multiplying."}]},
        "pronunciation-and-variation": {
            "heading": "One word, many ways to say it",
            "point": "Recognition must accept several sound paths for the same intended word.",
            "blocks": [
                {"type": "p", "text": "People shorten, swap and blend sounds. “Going to” often comes out as “gonna”."},
                {"type": "p", "text": "Accents change sounds too. A word list with one pronunciation per word misses these."},
                {"type": "p", "text": "One paper keeps a small add-on per accent. The system mixes the add-ons, even when the accent is not known."},
                {"type": "p", "text": "Another builds the first speech data for Sardinian, with each regional variety labelled."},
                {"type": "p", "text": "Children's speech varies most. One paper trains a model to fix a recogniser's mistakes on children's speech."}],
            "words": [("Pronunciation", "the actual sounds a person makes for a word."), ("Adapter", "a small add-on trained for one case, such as one accent.")],
            "drawing": [{"panel": "Three paths, one word", "chip": "illustration",
                         "chart": {"type": "tree", "title": "Ways people say going to", "desc": "The intended words going to branch into three spoken forms: the full form, gonna, and goin ta.",
                                   "root": {"label": "Intended: going to", "dark": True, "children": [
                                       {"label": "“go-ing to”", "note": "careful speech"}, {"label": "“gonna”", "note": "casual speech", "em": True},
                                       {"label": "“goin' ta”", "note": "fast or accented speech"}]}},
                         "caption": "All three should come out as the same words in the transcript."}]},
        "boundaries-and-alignment": {
            "heading": "Where each word starts and stops, and the “um”s in between",
            "point": "Some uses need the timing and the hesitations, not only the words.",
            "blocks": [
                {"type": "p", "text": "*Alignment* puts each word on the timeline: start and end, to a hundredth of a second."},
                {"type": "p", "text": "Timing matters in clinics. Pauses and fillers like “um” can be part of what a doctor measures."},
                {"type": "p", "text": "One paper tunes a recogniser on speech from people with dementia, and checks that it keeps the fillers."},
                {"type": "p", "text": "Another compares automatic word boundaries in children's speech with boundaries marked by two people."},
                {"type": "worked", "kind": "illustration", "title": "The drawing's sentence, “um, I need the red one”", "lines": [
                    "“um” from 0 to 0.4 s, then a pause to 0.9 s",
                    "“I need” from 0.9 to 1.5 s",
                    "“the red one” from 1.6 to 2.4 s",
                    "A smooth transcript writes “I need the red one” and loses 0.9 s of hesitation"]}],
            "words": [("Alignment", "matching each word to its start and end time in the audio."), ("Filler", "a sound like “um” or “uh” that holds the turn.")],
            "drawing": [{"panel": "One sentence on a timeline", "chip": "illustration",
                         "chart": {"type": "timeline", "title": "Word timings for um, I need the red one", "min": 0, "max": 2.4,
                                   "desc": "A filler um from 0 to 0.4 seconds, a pause, I need from 0.9 to 1.5, the red one from 1.6 to 2.4.",
                                   "rows": [{"label": "Filler", "note": "“um”", "segments": [{"from": 0, "to": 0.4, "look": True}]},
                                            {"label": "Words", "note": "“I need” · “the red one”", "segments": [{"from": 0.9, "to": 1.5}, {"from": 1.6, "to": 2.4}]}],
                                   "ticks": [{"at": 0, "label": "0 s"}, {"at": 0.9, "label": "0.9 s"}, {"at": 2.4, "label": "2.4 s"}]},
                         "caption": "Made-up timings for the example sentence."}]},
        "context-and-open-vocabulary": {
            "heading": "Context helps pick rare words, and can also invent them",
            "point": "A boost for expected words fixes names, but too much boost writes names nobody said.",
            "blocks": [
                {"type": "p", "text": "Names, jargon and new words are rare in training data, so recognisers miss them."},
                {"type": "p", "text": "*Context biasing* gives a bonus to words the situation makes likely: a contact list, a meeting topic."},
                {"type": "worked", "kind": "illustration", "title": "The slider: “miss win” 0.55 against “Ms Nguyen” 0.40", "lines": [
                    "Boost 0.0 or 0.1: the name scores 0.40 or 0.50, so “miss win” is written",
                    "Boost 0.2: the name scores 0.60 and wins",
                    "Boost 0.3: the name scores 0.70",
                    "Any boost above 0.15 flips the result, whatever was actually said"]},
                {"type": "p", "text": "Context also means earlier sentences. Hearing “bank account” earlier helps decode “transfer” later."},
                {"type": "p", "text": "Children's recognisers face a different risk. Training on new batches can erase earlier skills, so one paper protects key settings."}],
            "words": [("Context biasing", "adding a bonus to expected words, such as names in a contact list."), ("Open vocabulary", "handling words that were not in a fixed list.")],
            "drawing": [{"panel": "A boost can flip the winner", "chip": "illustration", "chart": bias_chart(),
                         "caption": "Made-up scores. The boost is added to the name's score only."}]},
    },
    "check": [
        {"q": "A reference has 25 words. The transcript swaps 2 words, drops 1 and adds 2. What is the word error rate?", "a": "(2 + 1 + 2) ÷ 25 = 5 ÷ 25 = 20%."},
        {"q": "Why can a contact-list boost cause harm?", "a": "With a large boost, the name wins even when the person said something else. The transcript then shows words that were never spoken."},
        {"q": "Why would a clinic want the “um”s kept?", "a": "Pauses and fillers can be part of what is measured, for example in studies of dementia."}],
    "close": "A recogniser weighs sound against expectation. <i>Each part decides how much to trust each side.</i>",
    "plain": {
        "Bridging ASR and LLMs": "Compares recognisers, some joined to a large text model, on speech affected by muscle-control disorders.",
        "HuBERT-VIC": "Adds three rules while a self-supervised model learns, so its sound units hold up in noise.",
        "Analysis of Semantic and Acoustic Token": "Compares how often each learned sound unit is used in speech, music and other audio.",
        "From Weak Labels to Strong Results": "Trains first on 5,000 hours of rough transcripts, then corrects with accurate ones.",
        "Mixture of LoRA Experts": "Keeps a small add-on per accent and lets the recogniser blend them.",
        "CHSER": "A large set of recogniser mistakes on children's speech, used to train a fixer model.",
        "SardinianVoxes": "First speech recognition data for Sardinian, with each regional variety labelled.",
        "Using Neurogram Similarity Index": "Models hearing loss by comparing simulated nerve responses to speech sounds.",
        "WhisperD": "Tunes the Whisper recogniser on dementia speech and checks that it keeps filler words.",
        "ASR-based segmentation": "Checks automatic word boundaries in child speech against boundaries marked by people.",
        "Song Form-aware Full-Song": "Writes whole song lyrics that fit a song's structure and syllable counts.",
        "A semi-automatic pipeline": "Fixes the transcript first, then times each word in child speech automatically.",
        "Domain Adaptation Method and Modality Gap": "Adjusts an audio-and-text model to new sound environments with a few examples.",
        "Spot and Merge": "Spots expected rare words inside the recogniser and merges them into its output.",
        "Continuous Learning for Children": "Keeps a children's recogniser from forgetting earlier training when new batches arrive.",
        "NGPU-LM": "A fast word-sequence scorer on graphics chips, used to boost expected words.",
    },
}
