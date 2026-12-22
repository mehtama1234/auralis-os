"""Theme 1 · Sound, bodies, rooms and recording. Words rewritten from the taxonomy and essay 01; drawings made here."""
import math
import art

F0S = [100, 150, 200, 250]


def env(f):
    """Illustrative vowel shape: peaks (formants) at 500 Hz and 1,500 Hz."""
    return math.exp(-((f - 500) / 180) ** 2) + 0.7 * math.exp(-((f - 1500) / 250) ** 2) + 0.05


def harmonics_chart():
    curve = [(f, env(f)) for f in range(0, 3001, 25)]
    frames = []
    for f0 in F0S:
        sh = []
        for k in range(1, 3000 // f0 + 1):
            sh.append(art.path([(k * f0, 0), (k * f0, env(k * f0))], "rust" if k == 1 else "ink", thin=k != 1))
        frames.append({"shapes": sh, "reads": [{"label": "Pitch F0", "value": f"{f0} Hz"}, {"label": "Harmonics below 3,000 Hz", "value": str(3000 // f0)},
                                               {"label": "Gap between harmonics", "value": f"{f0} Hz"}]})
    return art.plane("Harmonics of the vocal-fold buzz under the mouth's two peaks",
                     "A dashed curve with peaks at 500 Hz and 1,500 Hz is the mouth's shape. Vertical lines are harmonics at whole multiples of the pitch. Raising the pitch spreads the lines apart; the peaks do not move.",
                     {"min": 0, "max": 3000, "label": "tone, Hz", "ticks": [0, 500, 1000, 1500, 2000, 2500, 3000]}, {"min": 0, "max": 1.15, "label": "strength"},
                     [art.path(curve, "soft", "dashed"), art.text([500, 1.07], "formant 500 Hz", "middle"), art.text([1500, 0.8], "formant 1,500 Hz", "middle")],
                     0.62, frames=frames, slider={"label": "Pitch F0", "min": 0, "max": 3, "step": 1, "value": 0, "labels": [f"{f} Hz" for f in F0S]})


RATES = [16000, 8000, 6000, 4000]


def sampling_chart():
    tone = 3000
    cont = [(t / 1000, math.cos(2 * math.pi * tone * t / 1e6)) for t in range(0, 2001, 10)]
    frames = []
    for r in RATES:
        n = int(r * 0.002)
        pts = [(k / r * 1000, math.cos(2 * math.pi * tone * k / r)) for k in range(n + 1)]
        sh = [{"k": "path", "pts": [[round(a, 4), round(b, 4)] for a, b in pts], "color": "rust", "dots": True, "thin": True, "style": "dotted"}]
        if r < 2 * tone:
            al = abs(r - tone)
            sh.append(art.path([(t / 1000, math.cos(2 * math.pi * al * t / 1e6)) for t in range(0, 2001, 10)], "rust"))
        state = "kept" if r > 2 * tone else "on the edge" if r == 2 * tone else f"faked as {abs(r - tone):,} Hz"
        frames.append({"shapes": sh, "reads": [{"label": "Readings per second", "value": f"{r:,}"}, {"label": "Highest tone kept", "value": f"{r // 2:,} Hz"},
                                               {"label": "The 3,000 Hz tone", "value": state}]})
    return art.plane("A 3,000 Hz tone read at four different rates",
                     "The thin grey wave is the true 3,000 Hz tone over 2 milliseconds. Rust dots are the readings. At 4,000 readings a second the dots trace a slower 1,000 Hz wave instead.",
                     {"min": 0, "max": 2, "label": "time, ms"}, {"min": -1.3, "max": 1.3, "label": "pressure"},
                     [art.path(cont, "soft", thin=True)], 0.5, frames=frames,
                     slider={"label": "Rate", "min": 0, "max": 3, "step": 1, "value": 0, "labels": [f"{r:,} per second" for r in RATES]})


def echoes_chart():
    paths = [("direct", 2), ("ceiling", 5), ("back wall", 8)]
    sh = []
    for name, d in paths:
        t, a = art.ms(d), 1 / d
        sh.append(art.path([(t, 0), (t, a)], "rust" if name == "direct" else "ink"))
        sh.append({"k": "pt", "at": [round(t, 2), round(a, 3)], "r": 5, "color": "rust" if name == "direct" else "ink", "label": f"{name} {t:.1f} ms"})
    return art.plane("When each copy of one click reaches the microphone",
                     "Three spikes: the direct sound at 5.8 ms with height 0.5, the ceiling bounce at 14.6 ms with height 0.2, the back-wall bounce at 23.3 ms with height 0.125.",
                     {"min": 0, "max": 30, "label": "time after the click, ms"}, {"min": 0, "max": 0.6, "label": "strength, 1 ÷ distance"}, sh, 0.5)


THEME = {
    "question": "How does a talking body become a list of numbers?",
    "answer": "A buzz is shaped by the mouth, bent by the room, then measured thousands of times a second.",
    "lede": "Four parts: the buzz and the mouth, moving parts, the recording itself, and the room and device in between.",
    "cards": [{"label": "Papers reviewed", "value": "103", "note": "INTERSPEECH 2025"},
              {"label": "Readings a second", "value": "16,000", "note": "a common rate"},
              {"label": "Direct sound", "value": "5.8 ms", "note": "2 m at 343 m/s"},
              {"label": "Ceiling echo", "value": "14.6 ms", "note": "5 m at 343 m/s"}],
    "intro_heading": "By the time speech reaches a microphone, four causes are mixed together",
    "intro": [
        {"type": "p", "text": "Speech reaches a microphone as tiny, fast changes in air pressure."},
        {"type": "p", "text": "By then four things have mixed: the throat's buzz, the mouth's shape, the room's echoes and the device's electronics."},
        {"type": "p", "text": "The tempting shortcut treats the recording as one long list of numbers and stops there."},
        {"type": "p", "text": "That hides which wiggle came from the talker, which from the room and which from the device."},
        {"type": "p", "text": "So papers in this theme split the sound into parts, each with its own physical cause."},
        {"type": "p", "text": "This rests on Gunnar Fant's account (pp. 2-3): the buzz and the mouth's shaping can be described apart."},
        {"type": "careful", "text": "The split assumes things about bodies, rooms and microphones. When a body, room or device breaks those assumptions, the split misleads."}],
    "words": [("Vocal folds", "two flaps of tissue in the throat that open and close to make a buzz."),
              ("Hz (hertz)", "cycles per second. A 100 Hz buzz repeats 100 times each second."),
              ("Sample", "one pressure reading taken by the microphone. Speech is often read 16,000 times a second."),
              ("Echo", "a delayed copy of the sound that bounced off a wall, floor or ceiling.")],
    "scene": {"scene": None, "panel": "The running example: one talker, one room, one microphone", "chip": "worked out",
              "caption": "The talker stands 2 m from the microphone. The ceiling bounce travels 5 m. Sound travels 343 m/s in air. So the direct sound takes 2 ÷ 343 = 5.8 ms. The bounce takes 5 ÷ 343 = 14.6 ms, landing 8.8 ms later. The buzz repeats 100 times a second. The microphone takes 16,000 readings every second."},
    "subs": {
        "source-generation": {
            "heading": "A buzz from the throat, shaped by the mouth: the source and the filter",
            "point": "Pitch comes from how fast the vocal folds open and close; the vowel comes from the shape of the mouth.",
            "blocks": [
                {"type": "p", "text": "Air from the lungs pushes the vocal folds open; they snap shut, and the cycle repeats."},
                {"type": "p", "text": "Each opening lets out a puff. 100 puffs a second sounds low; 200 a second sounds higher."},
                {"type": "p", "text": "That rate is the *pitch*, written F0. The puffs also hold tones at 2, 3, 4 times F0. These are *harmonics*."},
                {"type": "p", "text": "The throat and mouth form a tube. The tube lets some tones through strongly and weakens others."},
                {"type": "p", "text": "The strong regions are *formants*. Where they sit mostly decides which vowel you hear."},
                {"type": "worked", "kind": "filled", "title": "Moving the slider in the drawing", "lines": [
                    "F0 = 100 Hz: harmonics at 100, 200, 300 Hz and on, one every 100 Hz",
                    "Below 3,000 Hz that gives 3,000 ÷ 100 = 30 harmonics",
                    "For F0 = 150, 200 or 250 Hz: 20, 15 or 12 harmonics below 3,000 Hz",
                    "The mouth's peaks stay at 500 Hz and 1,500 Hz (made-up vowel shape)",
                    "Raising the pitch spreads the harmonics apart; the vowel's peaks stay put"]},
                {"type": "careful", "text": "Not every speech sound is a buzz. A whisper, an “s” or a breath has no steady pitch."}],
            "words": [("Source", "the buzz the vocal folds make; it sets the pitch."), ("Filter", "the throat and mouth shaping that buzz; it sets the vowel.")],
            "drawing": [{"panel": "Pitch moves the lines; the mouth sets the peaks", "chip": "illustration", "chart": None,
                         "caption": "The vowel shape is made up for the drawing. Harmonics sit at whole multiples of F0; their height follows the dashed shape."}]},
        "articulatory-dynamics": {
            "heading": "Lips, tongue and throat move at once, so sounds overlap",
            "point": "A word is a set of overlapping movements, not a row of separate sounds.",
            "blocks": [
                {"type": "p", "text": "To speak, the lips, the tongue tip, the tongue body and the soft palate all move."},
                {"type": "p", "text": "Each movement is a *gesture*. Gestures overlap in time, so each sound colours its neighbours."},
                {"type": "p", "text": "Say “soon”, then “seen”. In “soon” your lips are already rounded during the “s”."},
                {"type": "p", "text": "This overlap is *coarticulation*. It is why one letter never has one fixed sound."},
                {"type": "worked", "kind": "illustration", "title": "The word “soon” in the drawing", "lines": [
                    "“s” from 0 to 150 ms, “oo” from 150 to 350 ms, “n” from 350 to 450 ms",
                    "Lip rounding for the “oo” starts at 60 ms, inside the “s”",
                    "The soft palate lowers for the “n” at 300 ms, inside the “oo”",
                    "So 2 of the 3 sounds already carry part of the next one"]},
                {"type": "p", "text": "Papers here watch the moving parts with MRI scans, ultrasound, or small sensors on the tongue."}],
            "words": [("Gesture", "one movement of one speech part, such as rounding the lips."), ("MRI", "a body scanner that images the mouth while it moves, without surgery.")],
            "drawing": [{"panel": "The word “soon”, part by part", "chip": "illustration",
                         "chart": {"type": "timeline", "title": "Movements of the speech parts while saying soon", "min": 0, "max": 450,
                                   "desc": "Four rows over 450 milliseconds. The tongue tip closes for s and again for n. The lips round from 60 ms to 380 ms, starting during the s. The soft palate lowers from 300 ms for the n. The voice runs from 150 ms.",
                                   "rows": [{"label": "Tongue tip", "note": "near the teeth for “s”, touching for “n”", "segments": [{"from": 0, "to": 150}, {"from": 330, "to": 450}]},
                                            {"label": "Lips", "note": "rounded for “oo”, already during “s”", "segments": [{"from": 60, "to": 380, "look": True}]},
                                            {"label": "Soft palate", "note": "lowered so air leaves the nose for “n”", "segments": [{"from": 300, "to": 450}]},
                                            {"label": "Voice buzz", "segments": [{"from": 150, "to": 450}]}],
                                   "ticks": [{"at": 0, "label": "0 ms"}, {"at": 150, "label": "150 ms"}, {"at": 350, "label": "350 ms"}, {"at": 450, "label": "450 ms"}]},
                         "caption": "Timings made up for the drawing; the overlap pattern is the point."}]},
        "time-frequency-measurement": {
            "heading": "A recording keeps only so much: the reading rate sets the highest tone",
            "point": "A tone survives only if the microphone reads it at least twice per cycle.",
            "blocks": [
                {"type": "p", "text": "A digital microphone reads the pressure many times a second. Each reading is a *sample*."},
                {"type": "p", "text": "To keep a tone, you need at least two readings per up-and-down of that tone."},
                {"type": "p", "text": "So the highest tone kept is half the reading rate. At 16,000 readings a second, that is 8,000 Hz."},
                {"type": "p", "text": "Too few readings do worse than lose a tone: they fake a lower one. This is *aliasing*."},
                {"type": "worked", "kind": "filled", "title": "Reading a 3,000 Hz tone, as in the slider", "lines": [
                    "16,000 or 8,000 readings a second: highest tone 8,000 or 4,000 Hz; the tone is kept",
                    "6,000 readings a second: highest tone 3,000 Hz, exactly on the edge",
                    "4,000 readings a second: highest tone 2,000 Hz; the tone is lost",
                    "The dots instead trace a fake tone of 4,000 − 3,000 = 1,000 Hz"]},
                {"type": "p", "text": "To see which tones are present, software cuts the readings into short *windows*."},
                {"type": "p", "text": "A 25 ms window at 16,000 readings a second holds 0.025 × 16,000 = 400 readings."},
                {"type": "p", "text": "Short windows catch fast events like a “t”. Long windows catch slow pitch changes. Papers choose or mix both."}],
            "words": [("Sample rate", "readings per second."), ("Window", "a short slice of readings examined together, often 20 to 30 ms.")],
            "drawing": [{"panel": "Too few readings fake a lower tone", "chip": "worked out", "chart": None,
                         "caption": "The tone is cos(2π · 3,000 · t). The readings are taken at the rate chosen with the slider."}]},
        "room-channel-and-sensing": {
            "heading": "Rooms and devices change the sound before any software hears it",
            "point": "The microphone hears the voice plus late copies from the walls, through electronics that favour some tones.",
            "blocks": [
                {"type": "p", "text": "In a room, sound reaches the microphone by many paths: straight, and off each wall."},
                {"type": "p", "text": "Longer paths arrive later and weaker. Strength falls roughly as 1 ÷ distance."},
                {"type": "worked", "kind": "filled", "title": "One hand clap, three paths (speed of sound 343 m/s)", "lines": [
                    "Direct, 2 m: 2 ÷ 343 = 5.8 ms, strength 1 ÷ 2 = 0.5",
                    "Ceiling, 5 m: 5 ÷ 343 = 14.6 ms, strength 1 ÷ 5 = 0.2",
                    "Back wall, 8 m: 8 ÷ 343 = 23.3 ms, strength 1 ÷ 8 = 0.125",
                    "The last copy lands 17.5 ms after the first, on top of the next sound"]},
                {"type": "p", "text": "This smearing is *reverberation*. It blurs where one word ends and the next begins."},
                {"type": "p", "text": "Devices add their own marks. A cheap microphone favours some tones, and loud peaks get cut off (*clipping*)."},
                {"type": "p", "text": "Some papers skip the air entirely. They sense speech as neck vibration, ultrasound, radar or muscle signals."},
                {"type": "careful", "text": "A sensor on the neck sees a different side of speech than a microphone. Its results do not carry over directly."}],
            "words": [("Reverberation", "the overlapping tail of late echoes in a room."), ("Clipping", "a peak too loud for the device, cut flat at its limit.")],
            "drawing": [{"panel": "Three copies of one clap", "chip": "worked out", "chart": None,
                         "caption": "Times are distance ÷ 343 m/s. Heights are 1 ÷ distance, a simple rule that ignores wall absorption."}]},
    },
    "check": [
        {"q": "A singer raises her pitch from 100 Hz to 200 Hz on the same vowel. What happens to the harmonics and to the formants?",
         "a": "The harmonics spread from every 100 Hz to every 200 Hz. The formants stay, because the mouth shape did not change."},
        {"q": "Why can a recording at 8,000 readings a second not keep a 5,000 Hz tone?",
         "a": "The highest tone kept is half the rate, 4,000 Hz. Worse, the 5,000 Hz tone appears as a fake 3,000 Hz tone."},
        {"q": "A wall is 10 m away by the bounce path. How late is its echo?",
         "a": "10 ÷ 343 = 29.2 ms after the click, with strength 1 ÷ 10 = 0.1 by the simple rule."}],
    "close": "Speech is a buzz, shaped, echoed and sampled. <i>Every later theme starts from that list of numbers.</i>",
}

THEME["scene"] = {**THEME["scene"], "scene": "speech_chain"}
THEME["subs"]["source-generation"]["drawing"][0]["chart"] = harmonics_chart()
THEME["subs"]["time-frequency-measurement"]["drawing"][0]["chart"] = sampling_chart()
THEME["subs"]["room-channel-and-sensing"]["drawing"][0]["chart"] = echoes_chart()

# One plain sentence per paper record shown on the page (our summary of the record's "what they did"; keyed by title start).
THEME["plain"] = {
    "Analysis of Avian Biphonic": "A computer model of a songbird's throat with two sound sources, used to explain the bird's two-note calls.",
    "Vocal-tract model with two": "Two physical mouth models: a fixed head that says one vowel, and a machine whose blocks move to talk.",
    "Evaluation of a model for sound radiation": "Models the throat walls as springs to explain the faint sound they give off, checked against six speakers.",
    "Influence of wall coverings": "3D-printed mouth models were wrapped in fabric or set in sand to stop their walls ringing.",
    "Reconstruction of the Complete Vocal Tract": "Learns to guess the whole shape of the mouth and throat from sound, trained on MRI videos.",
    "Enhancing Acoustic-to-Articulatory": "Guesses tongue and lip positions from sound, helped by three extra training targets when data is scarce.",
    "Articulatory modeling of the S-shaped": "Rebuilds a classic 1960s measurement of vowel-consonant-vowel transitions with a model of the moving mouth.",
    "Speech Reduction in French": "Tests whether how far apart vowels are, and how fast people talk, predicts swallowed syllables in French.",
    "On Enhancing the Performance of Children": "Improves speech recognition for children by adding extra data and a measure of the vocal-fold buzz.",
    "Influence of Proficiency and L2": "Asks whether second-language learners hear and make the way a vowel changes over its length.",
    "Frequency-Domain Enhanced Extreme Bandwidth": "Rebuilds the high tones that a narrow phone line removed, working on the spectrum.",
    "Introducing EMOPARKNZ": "A new set of New Zealand English recordings of emotional speech, with listening tests.",
    "On the Language and Gender Biases": "Sends millions of clips through phone lines and audio compressors, then compares quality across languages and genders.",
    "AISHELL-5": "Recordings of several people talking inside moving cars, with microphones in the doors and close to each mouth.",
    "Voxplorer": "A dashboard for exploring a collection of voice recordings by projecting their measurements onto a map.",
    "Improving Low-Resource Dialect Classification": "Converts all voices to one target voice before guessing the dialect, so voice differences distract less.",
}
