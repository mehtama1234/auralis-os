"""Theme 2 · Listening through noise, overlap and missing sound. Words rewritten from the taxonomy and essay 02."""
import math
import art

# Made-up energies in eight tone bands, low to high (illustration).
SPEECH = [2, 8, 9, 6, 3, 1, 0.5, 0.5]
NOISE = [6, 2, 1, 1, 2, 4, 5, 6]
CUTS = [0.15, 0.5, 0.85]


def mask_numbers(c):
    keep = [s / (s + n) > c for s, n in zip(SPEECH, NOISE)]
    sk = sum(s for s, k in zip(SPEECH, keep) if k) / sum(SPEECH) * 100
    nk = sum(n for n, k in zip(NOISE, keep) if k) / sum(NOISE) * 100
    return keep, sum(keep), round(sk), round(nk)


def mask_chart():
    base = []
    for b, (s, n) in enumerate(zip(SPEECH, NOISE)):
        base.append(art.box(b + 0.12, 0, b + 0.48, s, "rust", "rust"))
        base.append(art.box(b + 0.52, 0, b + 0.88, n, "soft", "ink"))
    frames = []
    for c in CUTS:
        keep, nb, sk, nk = mask_numbers(c)
        sh = [art.path([(b + 0.5, -0.9), (b + 0.5, -0.9)], "ink") for b in range(8)]
        sh = [{"k": "pt", "at": [b + 0.5, -0.8], "r": 7, "color": "rust" if k else "ink", "hollow": not k} for b, k in enumerate(keep)]
        frames.append({"shapes": sh, "reads": [{"label": "Bands kept", "value": f"{nb} of 8"}, {"label": "Speech kept", "value": f"{sk}%"}, {"label": "Noise let through", "value": f"{nk}%"}]})
    return art.plane("A mask over eight tone bands",
                     "Pairs of bars per band, low tones on the left: rust is speech energy, grey is noise. Filled dots under a band mean the mask keeps it; hollow dots mean it is turned down. A stricter rule keeps fewer bands.",
                     {"min": 0, "max": 8, "label": "tone band, low to high"}, {"min": -1.5, "max": 10, "label": "energy"}, base, 0.55, frames=frames,
                     slider={"label": "Keep a band when speech's share is above", "min": 0, "max": 2, "step": 1, "value": 1, "labels": [f"{c:.0%}" for c in CUTS]})


def mask_worked():
    lines = ["In each band, speech's share = speech ÷ (speech + noise)"]
    for c in CUTS:
        keep, nb, sk, nk = mask_numbers(c)
        lines.append(f"Rule “share above {c:.0%}”: keeps {nb} of 8 bands, {sk}% of the speech and {nk}% of the noise")
    lines.append("A stricter rule removes more noise, and also more speech")
    return lines


ANGLES = [0, 30, 60, 90]
D = 0.1


def delay_chart():
    V = 0.5  # drawn spacing; the real spacing is 10 cm
    frames = []
    for a in ANGLES:
        r = math.radians(a)
        dx, dy = math.sin(r), math.cos(r)
        sh = [art.path([(-0.25 + dx * 0.9, dy * 0.9), (-0.25, 0)], "rust", "dashed", arrow=True),
              art.path([(0.25 + dx * 0.9, dy * 0.9), (0.25, 0)], "rust", "dashed", arrow=True)]
        extra = D * math.sin(r)
        if a:
            p = (-0.25 + V * math.sin(r) * dx, V * math.sin(r) * dy)
            sh.append(art.path([(-0.25, 0), p], "ink"))
            sh.append(art.path([(0.25, 0), p], "soft", "dotted", thin=True))
        frames.append({"shapes": sh, "reads": [{"label": "Voice direction", "value": f"{a}°"}, {"label": "Extra path to far mic", "value": f"{extra * 100:.1f} cm"},
                                               {"label": "Delay", "value": f"{extra / 343 * 1000:.3f} ms"}]})
    return art.plane("Two microphones 10 cm apart hear one voice at slightly different times",
                     "Two dots are the microphones. Two dashed rust lines come from the voice's direction. When the voice is off to one side, the left path is longer by the solid black segment; the dotted line is the wave front.",
                     {"min": -0.7, "max": 0.9}, {"min": -0.12, "max": 0.95},
                     [{"k": "pt", "at": [-0.25, 0], "r": 7, "color": "ink"}, {"k": "pt", "at": [0.25, 0], "r": 7, "color": "ink"}, art.text([0, 0], "10 cm", "middle", dy=20)],
                     0.62, axes=False, equal=False, frames=frames,
                     slider={"label": "Direction of the voice", "min": 0, "max": 3, "step": 1, "value": 1, "labels": [f"{a}°" for a in ANGLES]})


def delay_worked():
    out = ["Extra path = spacing × sin(angle) = 10 cm × sin(angle)"]
    for a in ANGLES:
        e = D * math.sin(math.radians(a))
        out.append(f"{a}°: extra path {e * 100:.1f} cm, delay {e / 343 * 1000:.3f} ms")
    out.append("The largest delay, straight from the side, is 0.1 ÷ 343 = 0.29 ms")
    return out


def mix_chart():
    xs = [i / 200 for i in range(201)]
    a = [(x, 0.8 * math.sin(2 * math.pi * 2 * x)) for x in xs]
    b = [(x, 0.4 * math.sin(2 * math.pi * 7 * x + 1)) for x in xs]
    m = [(x, ya + yb) for (x, ya), (_, yb) in zip(a, b)]
    spec = art.plane("Two voices add into one wave", "Choose a view: the single wave the microphone records, or each voice alone. The mixture is the sum of the two.",
                     {"min": 0, "max": 1, "label": "time"}, {"min": -1.4, "max": 1.4, "label": "pressure"}, [], 0.5)
    spec["lens"] = {"label": "View", "options": [{"name": "What the mic records", "shapes": [art.path(m, "ink")]},
                                                 {"name": "Voice A alone", "shapes": [art.path(a, "rust")]},
                                                 {"name": "Voice B alone", "shapes": [art.path(b, "ink", "dashed")]}]}
    return spec


def db_chart():
    pts = [(r, 10 * math.log10(r)) for r in [1 + i * 0.5 for i in range(199)]]
    marks = [(1, "0 dB"), (2, "3 dB"), (10, "10 dB"), (100, "20 dB")]
    sh = [art.path(pts, "ink")] + [{"k": "pt", "at": [r, round(10 * math.log10(r), 3)], "r": 5, "color": "rust", "label": f"{r}× → {t}"} for r, t in marks]
    return art.plane("Decibels compress big ratios into small numbers", "The curve rises fast at first and then slowly: a ratio of 2 is 3 dB, 10 is 10 dB, 100 is only 20 dB.",
                     {"min": 0, "max": 100, "label": "speech power ÷ noise power"}, {"min": 0, "max": 22, "label": "dB"}, sh, 0.5)


THEME = {
    "question": "How can a machine pick one voice out of a noisy room?",
    "answer": "By finding what differs between that voice and everything else.",
    "lede": "Tone, timing, direction, or the shape of speech itself: each part below uses one of these differences.",
    "cards": [{"label": "Papers reviewed", "value": "140", "note": "INTERSPEECH 2025"},
              {"label": "Read in full", "value": "56", "note": "the rest from abstracts"},
              {"label": "Mic spacing", "value": "10 cm", "note": "one hearing aid"},
              {"label": "Largest delay", "value": "0.29 ms", "note": "0.1 m ÷ 343 m/s"}],
    "intro_heading": "A listener hears everything at once and wants one voice",
    "intro": [
        {"type": "p", "text": "In a cafe you hear a friend, a louder stranger, music and a hissing coffee machine, all at once."},
        {"type": "p", "text": "The microphone records them as one wave. The machine's job is to pull the friend back out."},
        {"type": "p", "text": "The easy fix fails. Turning everything up also turns up the noise."},
        {"type": "p", "text": "Subtracting an average noise sound fails too. It erases quiet consonants like “f”, and noise keeps changing."},
        {"type": "p", "text": "So papers look for a difference between the wanted voice and the rest. Then they keep only what fits the voice."},
        {"type": "careful", "text": "A cleaner sound is not always a truer one. Cleaning can add buzzy artifacts, or keep the wrong talker."}],
    "words": [("Noise", "any sound you do not want, including another person talking."),
              ("Mask", "a set of keep-or-turn-down choices, one per tone band and moment."),
              ("Separation", "splitting one recording into one track per talker."),
              ("dB (decibel)", "a scale for loudness ratios: 10 × log₁₀ of the power ratio.")],
    "scene": {"scene": "busy_room", "panel": "The running example: a hearing aid in a cafe", "chip": "worked out",
              "caption": "The friend is the voice wanted. The hearing aid has two microphones 10 cm apart. Sound covers 0.1 m in 0.1 ÷ 343 = 0.29 ms, the largest possible delay between them."},
    "subs": {
        "noise-enhancement": {
            "heading": "Turn down the tones where noise is louder than speech",
            "point": "Split the sound into tone bands, then keep the bands where speech dominates.",
            "blocks": [
                {"type": "p", "text": "Noise and speech rarely fill the same tones at the same moment."},
                {"type": "p", "text": "So the sound is cut into short moments and tone bands. Each cell gets a keep-or-turn-down choice."},
                {"type": "p", "text": "That grid of choices is a *mask*. Most systems today learn the mask from many examples."},
                {"type": "worked", "kind": "illustration", "title": "The drawing's eight bands, at three strictness levels", "lines": mask_worked()},
                {"type": "p", "text": "Other systems learn what clean speech sounds like, then redraw a plausible clean version."},
                {"type": "careful", "text": "A redrawn voice can sound clean yet differ from what was actually said."}],
            "words": [("Tone band", "a slice of pitch range, such as 500 to 1,000 Hz."), ("Learned model", "software tuned on many example recordings rather than written rules.")],
            "drawing": [{"panel": "Keep the bands where speech wins", "chip": "illustration", "chart": mask_chart(),
                         "caption": "Made-up energies. Speech per band: 2, 8, 9, 6, 3, 1, 0.5, 0.5. Noise per band: 6, 2, 1, 1, 2, 4, 5, 6."}]},
        "source-separation": {
            "heading": "Two voices add into one wave; separation splits them back",
            "point": "The microphone records the sum of every voice; separation guesses the parts that added up to it.",
            "blocks": [
                {"type": "p", "text": "Pressure waves add. Two talkers at once make one wave, the sum of both."},
                {"type": "p", "text": "Many sums give the same total, so the split is a guess. Papers guess from statistics, timing or tone patterns."},
                {"type": "p", "text": "*Blind* separation outputs every voice without knowing who is there."},
                {"type": "p", "text": "*Target* separation gets a hint first: a short sample of the wanted voice, or a video of their lips."},
                {"type": "p", "text": "One paper peels one voice off at a time, and a small check decides when to stop peeling."}],
            "words": [("Blind separation", "splitting a mixture with no hint about the talkers."), ("Target speaker extraction", "pulling out one named voice, given a sample of it.")],
            "drawing": [{"panel": "One wave, two voices inside", "chip": "illustration", "chart": mix_chart(),
                         "caption": "Voice A is a slow wave; voice B a faster, quieter one. Switch views to see the sum and its parts."}]},
        "spatial-listening": {
            "heading": "Two microphones tell direction from a fraction of a millisecond",
            "point": "A voice from the side reaches one microphone first; the delay says where it came from.",
            "blocks": [
                {"type": "p", "text": "A hearing aid can carry two microphones a few centimetres apart."},
                {"type": "p", "text": "A voice straight ahead reaches both at once. A voice from the side reaches one first."},
                {"type": "worked", "kind": "filled", "title": "Delay between microphones 10 cm apart (343 m/s)", "lines": delay_worked()},
                {"type": "p", "text": "A *beamformer* adds the two signals with a matching delay. Sound from the chosen direction lines up and grows; other sound partly cancels."},
                {"type": "p", "text": "Meeting systems use the same delays to tell who spoke when."}],
            "words": [("Beamformer", "a filter that combines several microphones to favour one direction."), ("Delay", "the gap in arrival time between two microphones.")],
            "drawing": [{"panel": "Direction becomes a delay", "chip": "worked out", "chart": delay_chart(),
                         "caption": "Extra path = 10 cm × sin(angle); delay = extra path ÷ 343 m/s. Not to scale: the voice is far away."}]},
        "echo-reconstruction": {
            "heading": "Cancel the copy you already know; patch the gaps the network drops",
            "point": "Here the unwanted sound is known: your own loudspeaker's output, or a missing slice of audio.",
            "blocks": [
                {"type": "p", "text": "On a speakerphone, the other caller's voice leaves your loudspeaker and re-enters your microphone."},
                {"type": "p", "text": "Without help, they hear themselves a moment later. That is *echo*."},
                {"type": "p", "text": "But the system knows exactly what it played. It predicts how the room changed that sound, and subtracts the prediction."},
                {"type": "p", "text": "Internet calls send audio in small packets, often 20 ms each, so 1,000 ÷ 20 = 50 packets a second."},
                {"type": "p", "text": "When a packet is lost, *packet-loss concealment* invents a short, likely continuation so the voice does not break."}],
            "words": [("Echo cancellation", "subtracting a predicted copy of the sound your own loudspeaker played."), ("Packet", "a small bundle of audio sent over the network.")],
            "drawing": [{"panel": "The echo path, and the copy that cancels it", "chip": "illustration",
                         "chart": {"type": "flow", "title": "Acoustic echo cancellation", "cols": 3, "rows": 2,
                                   "desc": "The far caller's voice plays from the loudspeaker, bounces in the room and enters the microphone with your voice. A predicted copy of the far voice is subtracted before sending.",
                                   "nodes": [{"id": "far", "label": "Far caller's voice", "col": 0, "row": 0, "dashed": True},
                                             {"id": "spk", "label": "Your loudspeaker", "col": 1, "row": 0},
                                             {"id": "room", "label": "Room bounces", "col": 2, "row": 0},
                                             {"id": "pred", "label": "Predicted copy", "col": 0, "row": 1, "em": True},
                                             {"id": "sub", "label": "Subtract", "col": 1, "row": 1, "dark": True},
                                             {"id": "mic", "label": "Your mic: you + echo", "col": 2, "row": 1}],
                                   "edges": [{"from": "far", "to": "spk", "route": "h"}, {"from": "spk", "to": "room", "route": "h"}, {"from": "room", "to": "mic", "route": "v"},
                                             {"from": "mic", "to": "sub", "route": "h"}, {"from": "far", "to": "pred", "route": "v", "label": "known"}, {"from": "pred", "to": "sub", "route": "h", "color": "rust"}]},
                         "caption": "The far voice is known exactly, so its returning copy can be predicted and removed."}]},
        "perceptual-recovery": {
            "heading": "Aim at what a listener can understand, not at every sample",
            "point": "Some papers score success by what people hear and understand, not by matching the original wave.",
            "blocks": [
                {"type": "p", "text": "A cleaned signal can match the original wave closely and still be hard to follow."},
                {"type": "p", "text": "So some systems aim straight at *intelligibility*, the share of words a listener gets, or at comfort."},
                {"type": "p", "text": "Noise is often described by the *signal-to-noise ratio*: speech power ÷ noise power, in decibels."},
                {"type": "worked", "kind": "filled", "title": "Turning power ratios into decibels: dB = 10 × log₁₀(ratio)", "lines": [
                    "Equal power, ratio 1: 10 × log₁₀(1) = 0 dB",
                    "Speech twice as strong, ratio 2: about 3 dB",
                    "Ten times as strong: 10 dB",
                    "A hundred times as strong: 20 dB"]},
                {"type": "p", "text": "One paper tests cleaned speech with people who use *cochlear implants*, hearing devices placed in the inner ear."}],
            "words": [("Intelligibility", "how many of the words a listener can make out."), ("Cochlear implant", "a device in the inner ear that turns sound into nerve signals.")],
            "drawing": [{"panel": "The decibel scale", "chip": "worked out", "chart": db_chart(),
                         "caption": "dB = 10 × log₁₀(speech power ÷ noise power). Ratios of 1, 2, 10 and 100 give 0, 3, 10 and 20 dB."}]},
    },
    "check": [
        {"q": "Why does subtracting an average noise sound fail in a cafe?", "a": "The noise changes moment to moment. The average also removes quiet speech sounds such as “f” and “s”."},
        {"q": "Two microphones are 20 cm apart. What is the largest delay between them?", "a": "0.2 ÷ 343 = 0.58 ms, when the voice comes straight from the side."},
        {"q": "Why can echo be cancelled but a stranger's voice cannot be cancelled the same way?", "a": "The system played the echo itself, so it knows the sound exactly. It has no copy of the stranger's voice."}],
    "close": "Every method here keeps what differs from the noise. <i>When nothing differs, no method can tell them apart.</i>",
    "plain": {
        "A Three-Stage Beamforming": "Cleans multi-microphone speech in three passes, using the voice's harmonics as a guide.",
        "Structured Codebook Based": "Swaps one large noise-removal network for a chain of small, cheap predictors.",
        "Test-Time Training for Speech": "Lets a noise-removal model keep tuning itself on each new recording, without labels.",
        "QUADS": "Shrinks a speech model by teaching a smaller copy and storing its numbers with fewer bits.",
        "ReSepNet": "Pulls out one voice at a time from a mixture, and a small check decides when to stop.",
        "Deep-Simplex Multichannel": "Separates talkers using several microphones, even when the number of talkers is not known.",
        "Relative cue weighting": "Measures nine sound cues that mark “b” versus “p” in Malay, English and Mandarin speakers.",
        "NeuroSpex+": "Uses the listener's brain signals to pick which voice to extract, trained on two goals at once.",
        "Location-Aware Target Speaker": "A hearing-aid model told where the wanted talker is, so it keeps that voice.",
        "A Study of Real-world Audio-Visual": "Reports how a video-and-audio recording set was planned, synchronised and labelled for real use.",
        "SoundSculpt": "Extracts a sound from a 3D recording given both its direction and a description of it.",
        "Spatio-Spectral Diarization": "Works out who spoke when in meetings from arrival delays plus voice fingerprints.",
        "Discovering Directions of Uncertainty": "Fills a gap in speech and shows the main ways the filled-in guess could differ.",
        "Extended Loss": "Trains on long stretches of audio while the model still works on short frames when used.",
        "Rollback Speech": "When a call drops words, finds which ones were lost and asks the speaker to repeat them.",
        "TS-URGENet": "Restores damaged speech in three steps: fill gaps, separate noise, then repair the voice.",
        "MiSTR": "Turns brain recordings from inside the skull into speech sound, with a learned quality judge.",
        "Voice-ENHANCE": "Repairs damaged speech, then uses a clean sample of the speaker to restore their voice.",
        "A Deformable Convolution GAN": "Removes room echo from speech and tests the result with cochlear-implant users.",
        "Modality-Agnostic Multimodal Emotion": "Recognises emotion from audio, text or video, and still works when one is missing.",
    },
}
