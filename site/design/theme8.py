"""Theme 8 · Evidence, practical systems and consequences. Words rewritten from the taxonomy and essay 08."""
import art

CLAIM = [0.5, 0.6, 0.7, 0.8, 0.9]
ACTUAL = [0.45, 0.5, 0.55, 0.6, 0.65]   # made-up: an over-confident system


def calib_chart():
    sh = [art.path([(0.4, 0.4), (1, 1)], "soft", "dashed", thin=True), art.text([0.92, 0.95], "honest", "end"),
          art.path(list(zip(CLAIM, ACTUAL)), "rust", dots=True)]
    sh += [{"k": "pt", "at": [0.9, 0.65], "r": 6, "color": "rust", "label": "says 0.9, right 0.65", "anchor": "end", "dy": 20}]
    return art.plane("Stated confidence against how often the system was right", "The dashed diagonal is an honest system: when it says 0.7 it is right 7 times in 10. The rust line sits below it: this system says 0.9 but is right only 0.65 of the time.",
                     {"min": 0.4, "max": 1, "label": "confidence the system states"}, {"min": 0.4, "max": 1, "label": "share actually right"}, sh, 0.62)


AUDIO = 10
PROC = [2, 5, 10, 15]


def rtf_chart():
    frames = []
    for p in PROC:
        r = p / AUDIO
        frames.append({"shapes": [art.box(0, 1.1, AUDIO, 1.9, "soft", "ink"), art.box(0, 0.1, p, 0.9, "rust" if r > 1 else "peach", "ink"),
                                  art.text([AUDIO, 1.5], "10 s of speech", dx=8, dy=5), art.text([p, 0.5], f"{p} s to process", dx=8, dy=5)],
                       "reads": [{"label": "Real-time factor", "value": f"{r:.1f}"}, {"label": "Keeps up live?", "value": "yes" if r < 1 else "only just" if r == 1 else "no", "on": r > 1},
                                 {"label": "Falls behind per 10 s", "value": f"{max(0, p - AUDIO)} s"}]})
    return art.plane("Processing time against the length of the speech", "The grey bar is 10 seconds of speech. The second bar is the time the device needs to process it. Longer than the grey bar means the system falls behind.",
                     {"min": 0, "max": 18, "label": "seconds"}, {"min": 0, "max": 2.4}, [], 0.36, frames=frames,
                     slider={"label": "Processing time for 10 s", "min": 0, "max": 3, "step": 1, "value": 1, "labels": [f"{p} s" for p in PROC]})


SCORES = [("Owner", 0.82), ("Replay of owner", 0.74), ("Stranger", 0.45)]


def spoof_chart():
    sh = []
    for k, (n, v) in enumerate(SCORES):
        y = 2 - k
        sh.append(art.box(0, y - 0.3, v, y + 0.3, "rust" if v > 0.7 else "soft", "ink"))
        sh.append(art.text([0, y], n, dy=-24))
        sh.append(art.text([v, y], f"{v}", dx=8, dy=5))
    sh.append(art.path([(0.7, -0.5), (0.7, 2.6)], "ink", "dashed"))
    sh.append(art.text([0.7, 2.6], "threshold 0.7", "middle", dy=-6))
    return art.plane("Three callers scored by a voice check", "Three bars: the owner scores 0.82, a replayed recording of the owner 0.74, a stranger 0.45. A dashed threshold at 0.7: both the owner and the replay pass.",
                     {"min": 0, "max": 1, "label": "similarity score"}, {"min": -0.6, "max": 2.9}, sh, 0.5)


THEME = {
    "question": "What does a test result prove, and who is affected?",
    "answer": "Only what was measured, under the conditions tested; the people using the system meet everything else.",
    "lede": "Five parts: scores and goals, changing conditions, hardware limits, privacy and fakes, and checkable records.",
    "cards": [{"label": "Papers reviewed", "value": "155", "note": "INTERSPEECH 2025"},
              {"label": "Read in full", "value": "59", "note": "the rest from abstracts"},
              {"label": "Replay's score", "value": "0.74", "note": "passes a 0.7 bar"},
              {"label": "Says 0.9, right", "value": "0.65", "note": "an over-confident system"}],
    "intro_heading": "A benchmark number is one look at a long chain of parts and people",
    "intro": [
        {"type": "p", "text": "A speech system reaches people through microphones, networks, screens, rules and staff."},
        {"type": "p", "text": "A *benchmark* is a fixed test set with a fixed score. Its number covers one slice of that chain."},
        {"type": "p", "text": "The shortcut reports one average on one test set. Readers then take it as general ability."},
        {"type": "p", "text": "That ignores delay, error recovery, privacy and misuse."},
        {"type": "p", "text": "So papers here match the test to the real goal and report by group and condition. They keep a trail from evidence to claim."},
        {"type": "careful", "text": "Wider tests cost time and data. Narrow tests can create false confidence exactly where access, identity or safety are at stake."}],
    "words": [("Benchmark", "a fixed, shared test set used to compare systems."),
              ("Spoofing", "fooling a voice check with a recording or a machine-made voice."),
              ("Real-time factor", "processing time ÷ audio length; below 1 keeps up with live speech."),
              ("Audit trail", "a record of what evidence led to a decision, so it can be checked.")],
    "scene": {"scene": "voice_lock", "panel": "The running example: a bank line that opens to a voice", "chip": "illustration",
              "caption": "Made-up scores. The owner scores 0.82 and a replayed recording of the owner scores 0.74. With the threshold at 0.7, both get in."},
    "subs": {
        "metric-and-human-targets": {
            "heading": "A good score is not the same as a good result for the user",
            "point": "Each score measures one thing; a system should also know when it is unsure.",
            "blocks": [
                {"type": "p", "text": "Word error rate counts word mistakes. It cannot tell a harmless slip from a wrong drug name."},
                {"type": "p", "text": "Listening tests ask people to rate quality, often 1 to 5. A *mean opinion score* averages those ratings."},
                {"type": "p", "text": "One paper trains a model to predict those ratings fast enough for live audio."},
                {"type": "p", "text": "A system should also state honest confidence. Then it can ask or defer when unsure. That honesty is *calibration*."},
                {"type": "worked", "kind": "illustration", "title": "The drawing's over-confident system", "lines": [
                    "Says 0.5, right 0.45 of the time. Says 0.7, right 0.55",
                    "Says 0.9, right only 0.65",
                    "Its answers marked 90% sure are wrong 35 times in 100",
                    "A calibrated system's points would sit on the diagonal"]}],
            "words": [("Mean opinion score", "the average of listeners' quality ratings, often on a 1 to 5 scale."), ("Calibration", "how well stated confidence matches how often the system is right.")],
            "drawing": [{"panel": "Saying sure is not being right", "chip": "illustration", "chart": calib_chart(),
                         "caption": "Made-up points: claimed 0.5, 0.6, 0.7, 0.8, 0.9 against actual 0.45, 0.5, 0.55, 0.6, 0.65."}]},
        "robustness-and-shift": {
            "heading": "Results move when the speakers, rooms or topics change",
            "point": "A test result holds for test-like conditions; new speakers, rooms or slips of the tongue can change it.",
            "blocks": [
                {"type": "p", "text": "Systems are trained and tested on recordings of certain people in certain places."},
                {"type": "p", "text": "Change the people, microphone, room, topic or noise, and errors can rise. This is *distribution shift*."},
                {"type": "p", "text": "One paper sorts a recogniser's errors by the kind of slip a speaker made, such as a restarted word."},
                {"type": "p", "text": "Another tries spoken attacks that trick a speech chatbot, and trains it to refuse."},
                {"type": "p", "text": "Good systems also plan for failure: confirm, allow correction, fall back, and log what happened."}],
            "words": [("Distribution shift", "a change between the conditions a system was tested in and those it meets."), ("Fallback", "a safer path taken when the system is unsure.")],
            "drawing": [{"panel": "Plan for the error, not only against it", "chip": "illustration",
                         "chart": {"type": "flow", "title": "Recovering from a recognition error", "cols": 4, "rows": 1,
                                   "desc": "The system hears a request, confirms it with the user, lets the user correct it, then acts and logs the result.",
                                   "nodes": [{"id": "a", "label": "Hear the request", "col": 0, "row": 0}, {"id": "b", "label": "Confirm it", "col": 1, "row": 0, "em": True},
                                             {"id": "c", "label": "User corrects", "col": 2, "row": 0, "dashed": True}, {"id": "d", "label": "Act and log", "col": 3, "row": 0, "dark": True}],
                                   "edges": [{"from": "a", "to": "b", "route": "h"}, {"from": "b", "to": "c", "route": "h", "color": "rust"}, {"from": "c", "to": "d", "route": "h"}]},
                         "caption": "One wrong word should not become an action that cannot be undone."}]},
        "deployment-cost": {
            "heading": "A system must keep up with live speech on the hardware it gets",
            "point": "If processing takes longer than the audio, a live system falls further behind every second.",
            "blocks": [
                {"type": "p", "text": "Phones and earbuds have little memory and battery. Live use also needs answers within moments."},
                {"type": "p", "text": "The *real-time factor* is processing time ÷ audio length. Below 1, the system keeps up."},
                {"type": "worked", "kind": "filled", "title": "Ten seconds of speech, four devices (the slider)", "lines": [
                    "2 s to process: factor 0.2, keeps up easily",
                    "5 s: factor 0.5. 10 s: factor 1.0, only just",
                    "15 s: factor 1.5, falls 5 s behind for every 10 s of speech"]},
                {"type": "p", "text": "Papers shrink models to fit: fewer settings, smaller numbers, smaller word lists."},
                {"type": "p", "text": "One paper cuts a spoken-command model's word list and layers, then retrains it to recover accuracy."}],
            "words": [("Real-time factor", "processing time ÷ audio length."), ("Pruning", "removing parts of a model that matter least, to make it smaller.")],
            "drawing": [{"panel": "Keeping up with live speech", "chip": "worked out", "chart": rtf_chart(),
                         "caption": "Real-time factor = processing time ÷ 10 s. Behind = processing time − 10 s when positive, otherwise 0 s."}]},
        "privacy-and-security": {
            "heading": "A voice check must tell the real person from a recording or a fake",
            "point": "A replayed or machine-made voice can score like its owner; a separate check must catch it.",
            "blocks": [
                {"type": "p", "text": "Recordings reveal more than words: identity, health, place and mood. Storing them is a risk in itself."},
                {"type": "p", "text": "Voice checks can be fooled. A *replay* plays a recording of the owner; a *deepfake* generates the voice."},
                {"type": "worked", "kind": "illustration", "title": "The scene's three callers, threshold 0.7", "lines": [
                    "Owner: 0.82, above 0.7, let in",
                    "Replay of the owner: 0.74, also above 0.7, let in",
                    "Stranger: 0.45, kept out",
                    "Raising the bar to 0.8 stops this replay, and turns away more real owners"]},
                {"type": "p", "text": "So a second check, *anti-spoofing*, asks whether the sound came from a live person. One paper trains both checks together."},
                {"type": "p", "text": "Another hides private traits, such as gender, inside the voice numbers it shares."}],
            "words": [("Replay attack", "playing a recording of the real person to a voice check."), ("Anti-spoofing", "a check for whether speech is live, not replayed or generated.")],
            "drawing": [{"panel": "A replay can clear the bar", "chip": "illustration", "chart": spoof_chart(),
                         "caption": "Made-up scores 0.82, 0.74 and 0.45 against a threshold of 0.7."}]},
        "auditability-and-accountability": {
            "heading": "Keep a trail so a person can check and challenge a decision",
            "point": "When speech decides something that matters, the evidence and its doubts must be recorded and open to appeal.",
            "blocks": [
                {"type": "p", "text": "A speech system may decide who gets into an account, or flag someone for a doctor."},
                {"type": "p", "text": "The person affected should see what was heard, how sure the system was, and how to challenge it."},
                {"type": "p", "text": "One paper builds a tool that speaks the same request in different voices and compares a chatbot's answers."},
                {"type": "p", "text": "Another tests audio watermarks, hidden marks in a sound file, against everyday edits and compression."},
                {"type": "p", "text": "This atlas follows the same rule: every record shows how deeply it was read."}],
            "words": [("Watermark", "a hidden pattern in audio that marks where it came from."), ("Contest", "to challenge a decision and have it reviewed.")],
            "drawing": [{"panel": "From recording to appeal", "chip": "illustration",
                         "chart": {"type": "flow", "title": "An audit trail for a speech-based decision", "cols": 5, "rows": 1,
                                   "desc": "Recording, transcript, score with its confidence, decision, and an appeal path that can send the case back.",
                                   "nodes": [{"id": "a", "label": "Recording", "col": 0, "row": 0}, {"id": "b", "label": "Transcript", "col": 1, "row": 0},
                                             {"id": "c", "label": "Score + doubt", "col": 2, "row": 0}, {"id": "d", "label": "Decision", "col": 3, "row": 0, "dark": True},
                                             {"id": "e", "label": "Appeal", "col": 4, "row": 0, "em": True}],
                                   "edges": [{"from": "a", "to": "b", "route": "h"}, {"from": "b", "to": "c", "route": "h"}, {"from": "c", "to": "d", "route": "h"},
                                             {"from": "d", "to": "e", "route": "h", "color": "rust"}]},
                         "caption": "Each box is kept, so a reviewer can see where a decision went wrong."}]},
    },
    "check": [
        {"q": "A system processes 30 s of speech in 12 s. Can it run live?", "a": "Yes. Its real-time factor is 12 ÷ 30 = 0.4, below 1."},
        {"q": "Why doesn't raising the voice-check threshold fully solve replay attacks?", "a": "A good replay scores close to the owner. A bar high enough to stop it also turns away many real owners."},
        {"q": "A system says it is 90% sure but is right 65% of the time. What is wrong?", "a": "It is over-confident, or poorly calibrated. Its stated confidence cannot be trusted for deciding when to ask."}],
    "close": "A result proves what was tested, where it was tested. <i>The people using the system meet the rest.</i>",
    "plain": {
        "Optimizing CLAP Reward": "Tunes a sound-captioning model with an automatic judge plus a chatbot's feedback.",
        "SMARTMOS": "Predicts listeners' quality ratings fast enough for live calls.",
        "Intelligibility Prediction for Time-Modified": "Predicts how understandable sped-up or slowed-down speech is.",
        "Benchmarking and Confidence Evaluation": "Tests how well audio-and-text models reason about timing, and how sure they are.",
        "Evaluating ASR Robustness to Spontaneous": "Sorts a recogniser's errors by the kind of slip the speaker made.",
        "Defending Speech-enabled LLMs": "Trains a speech chatbot to refuse spoken tricks that try to draw out harmful answers.",
        "Pushing the Limits of End-to-End Diarization": "One model that works out who spoke when, for up to eight speakers.",
        "Multi-Channel Sequence-to-Sequence": "Improves who-spoke-when by refining guesses with several microphones.",
        "NanoCodec": "A speech codec built for very fast speech chatbots, at a low data rate.",
        "Breaking Resource Barriers": "Shrinks an emotional-speech training set into a small synthetic one that teaches as well.",
        "PruneSLU": "Cuts a spoken-command model's word list and layers to run on a device.",
        "GTA: Towards Generative Text-To-Audio": "Finds sounds from a text description with a model that writes out sound codes.",
        "Collecting, Curating, and Annotating": "A documented recipe for building good deepfake-detection data.",
        "ATMM-SAGA": "Trains a voice check and a fake-voice check together and combines their scores.",
        "WavShape": "Learns voice numbers that keep what a task needs and hide private traits.",
        "PhonemeFake": "Makes realistic partial deepfakes by changing key sounds, and detects them.",
        "Hear Me Out": "A tool that speaks one request in many voices to reveal a chatbot's biases.",
        "FaiST": "A test set for measuring fairness of speech tools across groups.",
        "A Comprehensive Real-World Assessment": "Tests how well hidden audio watermarks survive everyday edits and compression.",
    },
}
