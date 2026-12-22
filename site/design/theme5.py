"""Theme 5 · Creating speech while keeping the right things fixed. Words rewritten from the taxonomy and essay 05."""
import art

RAW = 16000 * 16 / 1000  # kbit/s for 16,000 readings a second at 16 bits each = 256
RATES = [1.5, 3, 6, 12]


def codec_chart():
    frames = []
    for r in RATES:
        frames.append({"shapes": [art.box(0, 1.6, RAW, 2.4, "soft", "ink"), art.box(0, 0.1, r, 0.9, "rust", "rust"),
                                  art.text([RAW, 2], "raw: 256 kbit/s", "end", dy=-26), art.text([r, 0.5], f"codec: {r:g} kbit/s", dx=10, dy=5)],
                       "reads": [{"label": "Codec rate", "value": f"{r:g} kbit/s"}, {"label": "Smaller by", "value": f"{RAW / r:.0f}×"},
                                 {"label": "One minute", "value": f"{r * 60 / 8:g} kB"}]})
    return art.plane("Raw speech against a speech codec", "Two bars on one scale. The top bar is raw audio at 256 kilobits a second. The rust bar is the codec at the chosen rate, a sliver of the raw bar.",
                     {"min": 0, "max": 270, "label": "kilobits per second"}, {"min": 0, "max": 2.6}, [], 0.4, frames=frames,
                     slider={"label": "Codec rate", "min": 0, "max": 3, "step": 1, "value": 2, "labels": [f"{r:g} kbit/s" for r in RATES]})


def codec_worked():
    out = ["Raw: 16,000 readings a second × 16 bits = 256,000 bits = 256 kbit/s",
           "One raw minute: 256 × 60 ÷ 8 = 1,920 kB"]
    out += [f"Codec at {r:g} kbit/s: {RAW / r:.0f}× smaller, {r * 60 / 8:g} kB a minute" for r in RATES]
    return out


CHUNKS = [80, 160, 320, 640]
COMPUTE = 50  # ms, assumed


def latency_chart():
    frames = []
    for c in CHUNKS:
        frames.append({"shapes": [art.box(0, 1.1, c, 1.9, "soft", "ink"), art.box(c, 1.1, c + COMPUTE, 1.9, "rust", "rust"),
                                  {"k": "pt", "at": [c + COMPUTE, 1.5], "r": 6, "color": "rust", "label": f"first sound at {c + COMPUTE} ms"}],
                       "reads": [{"label": "Chunk", "value": f"{c} ms"}, {"label": "First sound after", "value": f"{c + COMPUTE} ms"}]})
    return art.plane("Waiting for a chunk of text before speaking", "A grey bar is the wait for one chunk; a short rust bar is the computing time. The dot marks when the first sound plays. Bigger chunks mean a later first sound.",
                     {"min": 0, "max": 760, "label": "milliseconds after the reply starts"}, {"min": 0.6, "max": 2.6}, [], 0.36, frames=frames,
                     slider={"label": "Chunk length", "min": 0, "max": 3, "step": 1, "value": 1, "labels": [f"{c} ms" for c in CHUNKS]})


THEME = {
    "question": "How can a machine speak while keeping the right things fixed?",
    "answer": "By planning words, voice, timing and style as separate controls, then testing each one on its own.",
    "lede": "Four parts: a timed plan, the fine sound, whose voice it is, and style and speed.",
    "cards": [{"label": "Papers reviewed", "value": "95", "note": "INTERSPEECH 2025"},
              {"label": "Read in full", "value": "55", "note": "the rest from abstracts"},
              {"label": "Raw speech", "value": "256 kbit/s", "note": "16,000 × 16 bits"},
              {"label": "A codec", "value": "6 kbit/s", "note": "43× smaller"}],
    "intro_heading": "A synthetic voice must get the words, the voice and the timing right at once",
    "intro": [
        {"type": "p", "text": "A useful synthetic voice says the requested words, sounds like the intended person, and stays clear throughout."},
        {"type": "p", "text": "The shortcut copies recordings or predicts sound readings directly."},
        {"type": "p", "text": "That ties the words to one voice, one pitch, one rhythm and one room. Changing one changes all."},
        {"type": "p", "text": "So papers keep separate controls for content, voice, timing and style. They test each control separately."},
        {"type": "careful", "text": "The split is never perfect. Changing the voice can blur words, and a convincing voice can be misused."}],
    "words": [("TTS", "text-to-speech: software that reads written text aloud."),
              ("Vocoder", "the last stage, which turns a coarse sound plan into the actual wave."),
              ("Codec", "a coder that squeezes audio into fewer bits and expands it again."),
              ("kbit/s", "thousands of bits per second, a measure of data rate.")],
    "scene": {"scene": "pipeline", "args": {"uid": "t5-pipe", "title": "From written words to a voice you can hear", "no": "T5-01",
                                            "stages": [("Text", "the words to say", "“Good morning”"), ("Plan", "sounds, lengths,", "pitch targets"),
                                                       ("Sound plan", "tone strengths", "every 10 ms"), ("Vocoder", "16,000 readings", "every second"),
                                                       ("Listen", "people rate it", "and transcribe it")],
                                            "cards": [("Raw speech", "256 kbit/s", "16,000 × 16 bits"), ("A codec", "6 kbit/s", "43× smaller")]},
              "panel": "The running example: saying “Good morning”", "chip": "worked out",
              "caption": "Raw audio at 16,000 readings a second and 16 bits each is 256 kbit/s. A codec at 6 kbit/s is 256 ÷ 6 = 43 times smaller."},
    "subs": {
        "content-planning": {
            "heading": "First, plan which sounds to make, how long, and at what pitch",
            "point": "Text has no timing; the system must decide each sound's length and pitch before making audio.",
            "blocks": [
                {"type": "p", "text": "Text says which words, not how long each sound lasts or where the voice rises."},
                {"type": "p", "text": "So TTS first writes a plan: the sounds, each one's length, and pitch targets."},
                {"type": "worked", "kind": "illustration", "title": "A plan for “morning” (made-up numbers)", "lines": [
                    "“m” 70 ms, “or” 160 ms, “n” 60 ms, “ing” 150 ms",
                    "Total 70 + 160 + 60 + 150 = 440 ms",
                    "Pitch target: rise to 230 Hz on “or”, fall to 170 Hz by the end"]},
                {"type": "p", "text": "Accents change the plan. One paper borrows pronunciations from a large many-accent model for a less common accent."},
                {"type": "p", "text": "Another reads text that mixes languages, such as Hindi and English in one sentence."}],
            "words": [("Pronunciation plan", "the list of speech sounds the text should become."), ("Duration", "how long one sound lasts.")],
            "drawing": [{"panel": "The plan for “morning”", "chip": "illustration",
                         "chart": {"type": "timeline", "title": "Sound lengths planned for the word morning", "min": 0, "max": 440,
                                   "desc": "Four sounds in a row: m to 70 ms, or to 230 ms, n to 290 ms, ing to 440 ms. The pitch peaks on or.",
                                   "rows": [{"label": "Sounds", "note": "“m” · “or” · “n” · “ing”", "segments": [{"from": 0, "to": 70}, {"from": 70, "to": 230, "look": True}, {"from": 230, "to": 290}, {"from": 290, "to": 440}]},
                                            {"label": "Pitch target", "note": "up to 230 Hz on “or”, down to 170 Hz", "segments": [{"from": 70, "to": 230, "look": True}]}],
                                   "ticks": [{"at": 0, "label": "0 ms"}, {"at": 70, "label": "70"}, {"at": 230, "label": "230"}, {"at": 290, "label": "290"}, {"at": 440, "label": "440 ms"}]},
                         "caption": "Boundaries at 70, 70 + 160 = 230, 230 + 60 = 290 and 290 + 150 = 440 ms. Made-up lengths."}]},
        "waveform-and-codec-generation": {
            "heading": "Then make the fine detail of the wave, or squeeze it small",
            "point": "A vocoder fills in thousands of readings a second; a codec stores them in a few bits.",
            "blocks": [
                {"type": "p", "text": "The plan is coarse: tone strengths every 10 ms. A listener needs 16,000 readings a second."},
                {"type": "p", "text": "The *vocoder* fills that gap. It must rebuild the buzz, the hiss and the breath."},
                {"type": "p", "text": "A *codec* does a related job: it stores speech in few bits and rebuilds it."},
                {"type": "worked", "kind": "filled", "title": "How small is small? (the slider's numbers)", "lines": codec_worked()},
                {"type": "p", "text": "One paper adds a filter that blocks the vocoder's buzzy errors. Another stores a TTS model's settings in about 1.58 bits each."},
                {"type": "careful", "text": "Easy to understand and human-like are different targets. A voice can be perfectly clear and still sound robotic."}],
            "words": [("Bit", "one yes-or-no digit; 8 bits make a byte."), ("Artifact", "an unwanted sound added by processing, such as a buzz.")],
            "drawing": [{"panel": "How much a codec saves", "chip": "worked out", "chart": codec_chart(),
                         "caption": "Raw rate: 16,000 × 16 bits = 256 kbit/s. Smaller by = 256 ÷ codec rate. One minute = rate × 60 ÷ 8 kB."}]},
        "identity-and-conversion": {
            "heading": "Swap whose voice it is, and keep what is said",
            "point": "Voice conversion keeps the words and timing of one recording and changes the speaker.",
            "blocks": [
                {"type": "p", "text": "A *voice fingerprint* is a short list of numbers that stays similar for one person across different sentences."},
                {"type": "p", "text": "*Voice conversion* takes speech from one person and makes it sound like another, keeping the words."},
                {"type": "p", "text": "*Zero-shot* systems copy a new voice from a few seconds of it, with no training on that voice."},
                {"type": "p", "text": "One paper plays speech backwards as training data. Backwards speech loses the words but keeps much of the voice."},
                {"type": "p", "text": "Another follows the same speakers over years to see how ageing changes their voice."}],
            "words": [("Voice fingerprint", "numbers that describe a voice, also called a speaker embedding."), ("Zero-shot", "working on a new case with no extra training for it.")],
            "drawing": [{"panel": "Words from one recording, voice from another", "chip": "illustration",
                         "chart": {"type": "flow", "title": "Voice conversion", "cols": 3, "rows": 2,
                                   "desc": "A source recording supplies words and timing. A short sample of the target speaker supplies a voice fingerprint. The generator combines them into the target voice saying the source words.",
                                   "nodes": [{"id": "src", "label": "Source: Ana says it", "col": 0, "row": 0}, {"id": "words", "label": "Words and timing", "col": 1, "row": 0},
                                             {"id": "tgt", "label": "3 s sample of Ben", "col": 0, "row": 1, "dashed": True}, {"id": "fp", "label": "Ben's fingerprint", "col": 1, "row": 1},
                                             {"id": "gen", "label": "Ben says Ana's words", "col": 2, "row": 0, "dark": True}],
                                   "edges": [{"from": "src", "to": "words", "route": "h"}, {"from": "tgt", "to": "fp", "route": "h"}, {"from": "words", "to": "gen", "route": "h"},
                                             {"from": "fp", "to": "gen", "route": "h", "color": "rust"}]},
                         "caption": "Ana and Ben are made-up names. The 3 s sample is typical of zero-shot systems."}]},
        "expression-and-interactive-control": {
            "heading": "Set the style, and answer fast enough for a conversation",
            "point": "Style controls change how the words sound; streaming controls when the first sound plays.",
            "blocks": [
                {"type": "p", "text": "The same words can sound calm, urgent or questioning. Systems expose pitch, length, loudness and pauses as controls."},
                {"type": "p", "text": "Emotion is harder to control without changing the voice. One paper learns emotion separately from speaker identity."},
                {"type": "p", "text": "Another pulls out a singer's *vibrato*, the fast wobble in pitch, so it can be copied or changed."},
                {"type": "p", "text": "In conversation, speed matters. A voice assistant speaks while it is still writing its reply."},
                {"type": "worked", "kind": "illustration", "title": "Chunk length against the first sound (computing assumed 50 ms)", "lines": [
                    "First sound = chunk length + 50 ms",
                    "80 ms chunks: 130 ms. 160 ms chunks: 210 ms",
                    "320 ms chunks: 370 ms. 640 ms chunks: 690 ms",
                    "Shorter chunks start sooner but give the system less to plan the pitch with"]}],
            "words": [("Prosody control", "settings for pitch, length, loudness and pauses."), ("Latency", "the wait before something happens, here the first sound.")],
            "drawing": [{"panel": "Chunk size sets the first-sound delay", "chip": "assumed", "chart": latency_chart(),
                         "caption": "Assumed 50 ms of computing per chunk. First sound = chunk + 50 ms."}]},
    },
    "check": [
        {"q": "A codec runs at 3 kbit/s. How much smaller is it than raw 256 kbit/s speech?", "a": "256 ÷ 3 = about 85 times smaller. One minute takes 3 × 60 ÷ 8 = 22.5 kB."},
        {"q": "Why test intelligibility and naturalness separately?", "a": "They can disagree. A voice can be perfectly understandable and still sound like a machine."},
        {"q": "Why does voice conversion need a fingerprint and a source recording?", "a": "The fingerprint says whose voice to use; the recording says which words and timing to keep."}],
    "close": "Good synthetic speech keeps words, voice and timing apart. <i>Each one is tested on its own.</i>",
    "plain": {
        "Non-Standard Accent TTS": "Borrows pronunciations from a large many-accent model to speak a less common accent.",
        "Accelerating Diffusion-based Text-to-Speech": "Speeds up training a noise-to-speech model by guiding it with text and speech at once.",
        "Scheduled Interleaved Speech-Text": "Trains speech-to-speech translation with text mixed in, then slowly removes the text.",
        "Code Mix TTS": "Reads sentences that mix two languages aloud, with no extra training data.",
        "DS-Codec": "Trains a speech codec in two stages so its stored sound units stay stable.",
        "AF-Vocoder": "Adds a learned filter that stops the vocoder adding buzzy errors.",
        "Vocoder-Projected Feature Discriminator": "Judges generated speech in the vocoder's own terms, to make training cheaper.",
        "BitTTS": "A tiny text-to-speech model that stores each setting in about 1.58 bits.",
        "VoxAging": "Recordings of the same people over many years, to see how ageing changes voice checks.",
        "Towards Better Disentanglement": "Changes a voice and its expression from one sample while keeping the words cleaner.",
        "REWIND": "Uses speech played backwards as training data for voice fingerprints.",
        "DAFMSVC": "Converts a singing voice to another singer from one sample.",
        "Finding the Human Voice in AI": "Asks listeners which features make AI voices sound natural or like a person.",
        "Fine-Tuning Text-to-Speech Diffusion Models": "Tunes a speech generator towards higher naturalness ratings, while keeping it close to real speech.",
        "DiEmo-TTS": "Learns emotion separately from the speaker, so one voice can sound happy or sad.",
        "VibE-SVC": "Extracts a singer's vibrato so it can be copied or changed in voice conversion.",
    },
}
