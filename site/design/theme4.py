"""Theme 4 · From spoken form to meaning and coordinated action. Words rewritten from the taxonomy and essay 04."""
import art


def pitch_chart():
    st = [(t / 10, 220 - 70 * (t / 10) ** 1.5) for t in range(11)]
    qu = [(t / 10, 180 + 80 * (t / 10) ** 3) for t in range(11)]
    spec = art.plane("The pitch of “You're leaving” said two ways", "Choose a view. As a statement the pitch falls from 220 Hz to 150 Hz. As a question it stays low and then rises to 260 Hz at the end.",
                     {"min": 0, "max": 1, "label": "time through the sentence"}, {"min": 120, "max": 280, "label": "pitch, Hz"}, [], 0.55)
    spec["lens"] = {"label": "Said as", "options": [
        {"name": "A statement", "shapes": [art.path(st, "ink"), {"k": "pt", "at": [1, 150], "r": 6, "color": "ink", "label": "ends at 150 Hz", "anchor": "end"}]},
        {"name": "A question", "shapes": [art.path(qu, "rust"), {"k": "pt", "at": [1, 260], "r": 6, "color": "rust", "label": "ends at 260 Hz", "anchor": "end", "dy": 18}]}]}
    return spec


INTENTS = ["Asks for heat", "Comments on the weather", "Asks to shut the window"]
CASES = {"Said on its own": [0.6, 0.3, 0.1], "Said after “shall I open the window?”": [0.2, 0.1, 0.7]}


def intent_chart():
    opts = []
    for name, ps in CASES.items():
        sh = []
        for k, p in enumerate(ps):
            y = 2 - k
            sh.append(art.box(0, y - 0.32, p, y + 0.32, "rust" if p == max(ps) else "soft", "ink"))
            sh.append(art.text([p, y], f"{p:.1f}", dx=8, dy=5))
        opts.append({"name": name, "shapes": sh})
    spec = art.plane("What “it's cold in here” is asking for", "Three possible meanings with a probability each. On its own, asking for heat leads with 0.6. After someone offers to open the window, asking to shut it leads with 0.7.",
                     {"min": 0, "max": 1, "label": "probability"}, {"min": -0.6, "max": 2.6}, [art.text([0, 2 - k], t, dy=-26) for k, t in enumerate(INTENTS)], 0.5)
    spec["lens"] = {"label": "Context", "options": opts}
    return spec


def ground_chart():
    cups = [(-1.4, "ink", "left"), (0, "rust", "middle"), (1.4, "soft", "right")]
    base = [art.path([(-2.4, 0), (2.4, 0)], "ink")]
    for x, c, _ in cups:
        base.append(art.box(x - 0.35, 0, x + 0.35, 0.8, c if c != "soft" else "sand", "ink"))
    labels = [("the red one", 0), ("the one on the left", -1.4), ("that one", None)]
    opts = []
    for phrase, x in labels:
        sh = [{"k": "pt", "at": [x, 1.25], "r": 8, "color": "rust", "label": f"“{phrase}”", "anchor": "middle", "dy": -16}] if x is not None else \
             [art.text([0, 1.5], "“that one”: needs a pointing hand or a gaze to decide", "middle")]
        if x is not None: sh.append(art.path([(x, 1.15), (x, 0.9)], "rust", arrow=True))
        opts.append({"name": f"“{phrase}”", "shapes": sh})
    spec = art.plane("Which cup does the phrase pick out?", "Three cups on a table: dark on the left, red in the middle, pale on the right. Each phrase picks a cup, except that one, which needs a gesture.",
                     {"min": -2.5, "max": 2.5}, {"min": -0.3, "max": 1.9}, base, 0.42, axes=False)
    spec["lens"] = {"label": "Phrase", "options": opts}
    return spec


THEME = {
    "question": "What does a sentence mean here, and what should happen next?",
    "answer": "The words are only part of it; tone, timing and the situation supply the rest.",
    "lede": "Four parts: what the tone adds, what the speaker wants, whose turn it is, and what words point at.",
    "cards": [{"label": "Papers reviewed", "value": "144", "note": "INTERSPEECH 2025"},
              {"label": "Read in full", "value": "60", "note": "the rest from abstracts"},
              {"label": "Question rise", "value": "180 → 260 Hz", "note": "illustration"},
              {"label": "Heat request", "value": "0.6 → 0.2", "note": "once context changes"}],
    "intro_heading": "The same words can ask, joke, refuse or warn",
    "intro": [
        {"type": "p", "text": "“It's cold in here” can be a remark, a request to turn up the heat, or a complaint."},
        {"type": "p", "text": "What it means depends on the voice, the earlier talk, the timing and the room."},
        {"type": "p", "text": "A system that reads only the transcript treats the words as the whole message."},
        {"type": "p", "text": "It then misses the request, misses whose turn it is, and may do the wrong thing next."},
        {"type": "p", "text": "So papers here combine the words with tone, history, the scene, and an explicit choice of action."},
        {"type": "careful", "text": "More context can also leak private details, read too much into someone, or act confidently on a wrong guess."}],
    "words": [("Prosody", "the melody and rhythm of speech: pitch, loudness, speed and pauses."),
              ("Intent", "what the speaker is trying to get done."),
              ("Turn", "one person's stretch of talking in a conversation."),
              ("Large language model (LLM)", "a text model trained on huge amounts of writing.")],
    "scene": {"scene": "control_loop", "args": {"plant": "thermostat", "uid": "t4-loop", "no": "T4-01", "title": "A spoken hint becomes an action, and a check",
                                                "measured": "Heard: “it's cold in here”", "target": "Goal: a warm room, 21 °C", "error": "Gap: the room is at 18 °C",
                                                "action": "Heat up by 3 °C", "disturbance": "Or was it small talk?", "cards": [("Room", "18 °C", "measured"), ("Wanted", "21 °C", "assumed")]},
              "panel": "The running example: “it's cold in here” in a smart home", "chip": "illustration",
              "caption": "Made-up numbers. The room is at 18 °C and the person is assumed to want 21 °C. So the system heats by 21 − 18 = 3 °C. It should confirm first, because the remark may be small talk."},
    "subs": {
        "prosody-and-paralinguistics": {
            "heading": "How a sentence sounds can flip what it means",
            "point": "A rising pitch can turn a statement into a question with the same words.",
            "blocks": [
                {"type": "p", "text": "Say “You're leaving.” Then say “You're leaving?” Only the pitch changed."},
                {"type": "p", "text": "Pitch, stress, speed and pauses together are *prosody*. They mark questions, contrast, urgency and the end of a turn."},
                {"type": "worked", "kind": "illustration", "title": "The two pitch lines in the drawing", "lines": [
                    "Statement: starts at 220 Hz and falls to 150 Hz",
                    "Question: starts at 180 Hz, stays low, and rises to 260 Hz",
                    "The words are identical; only the end of the pitch line differs"]},
                {"type": "p", "text": "The voice also carries clues about feeling, tiredness and health. These are *paralinguistic* cues: beyond the words."},
                {"type": "p", "text": "One paper finds that whistled Greek keeps some stress contrasts through pitch alone. Another estimates heart rate from breathing in speech."}],
            "words": [("Pitch line", "how the voice's pitch rises and falls through a sentence."), ("Paralinguistic", "information in the voice beyond the words, such as mood or effort.")],
            "drawing": [{"panel": "Same words, two melodies", "chip": "illustration", "chart": pitch_chart(),
                         "caption": "Made-up pitch lines for one speaker. Switch between statement and question."}]},
        "intent-and-dialogue-state": {
            "heading": "Guess what the speaker wants, and keep the doubt",
            "point": "An intent is a guess with odds attached, and the earlier talk moves the odds.",
            "blocks": [
                {"type": "p", "text": "The system lists the things the speaker might want and gives each a probability."},
                {"type": "p", "text": "It also tracks the conversation so far: open questions, promises, names already mentioned. This record is the *dialogue state*."},
                {"type": "worked", "kind": "illustration", "title": "“It's cold in here”, two contexts", "lines": [
                    "On its own: asks for heat 0.6, comments on the weather 0.3, asks to shut the window 0.1",
                    "After “shall I open the window?”: 0.2, 0.1 and 0.7",
                    "Each set adds to 1.0",
                    "Same words; the earlier question moves the best guess"]},
                {"type": "p", "text": "Several papers ask large language models to reason about spoken talk. One trains a spoken dialogue model to plan before it answers."},
                {"type": "careful", "text": "When two meanings are close, asking is safer than acting. A 0.6 guess is wrong four times in ten."}],
            "words": [("Probability", "a number from 0 to 1 for how likely something is."), ("Dialogue state", "the system's running record of what has been asked, promised and named.")],
            "drawing": [{"panel": "Context moves the odds", "chip": "illustration", "chart": intent_chart(),
                         "caption": "Made-up probabilities. Switch the context to see the best guess change."}]},
        "turn-taking-and-repair": {
            "heading": "Knowing when to speak, wait, or ask again",
            "point": "Conversation runs on short gaps; a system must guess when a turn is ending.",
            "blocks": [
                {"type": "p", "text": "People switch turns with very short gaps, and sometimes overlap a little."},
                {"type": "p", "text": "A listener also says “mm-hm” while the other talks. That is a *backchannel*: I'm listening, go on."},
                {"type": "p", "text": "A system that waits for long silence feels slow. One that jumps in cuts people off."},
                {"type": "p", "text": "So papers predict whether a speaker is about to stop. One predicts the next moments of talk for all three people in a group."},
                {"type": "p", "text": "When unsure what it heard, a system should *repair*: ask a pointed question rather than carry on."}],
            "words": [("Backchannel", "a short “mm-hm” or “yeah” that keeps the other person talking."), ("Repair", "fixing a misunderstanding, often by asking a pointed question.")],
            "drawing": [{"panel": "Two speakers, a gap, an overlap, a backchannel", "chip": "illustration",
                         "chart": {"type": "timeline", "title": "Turn-taking between two people over six seconds", "min": 0, "max": 6,
                                   "desc": "A talks from 0 to 2.5 seconds. B says mm-hm at 1.2. B starts at 2.7 after a short gap. A starts again at 4.6, overlapping B's last 0.2 seconds.",
                                   "rows": [{"label": "Speaker A", "segments": [{"from": 0, "to": 2.5}, {"from": 4.6, "to": 6}]},
                                            {"label": "Speaker B", "note": "“mm-hm” at 1.2 s, then a full turn", "segments": [{"from": 1.2, "to": 1.5, "look": True}, {"from": 2.7, "to": 4.8}]}],
                                   "ticks": [{"at": 0, "label": "0 s"}, {"at": 2.5, "label": "2.5 s"}, {"at": 4.6, "label": "4.6 s"}, {"at": 6, "label": "6 s"}]},
                         "caption": "Made-up timings over 6 s. The gap is 2.7 − 2.5 = 0.2 s. The overlap runs from 4.6 s to 4.8 s."}]},
        "grounding-and-action": {
            "heading": "Words must point at something in the shared world",
            "point": "“The red one” only means something next to the cups it picks from.",
            "blocks": [
                {"type": "p", "text": "“Hand me the red one” needs a scene: which objects, and which is red."},
                {"type": "p", "text": "Linking a phrase to the thing it means is *grounding*."},
                {"type": "p", "text": "Some phrases need more than words. “That one” needs a pointing hand or a gaze."},
                {"type": "p", "text": "The system must also tell an order from a remark. “The door's open” may mean “please close it”."},
                {"type": "p", "text": "One paper plans hand and body movements for a virtual agent as it talks. Another checks medical summaries for made-up facts."}],
            "words": [("Grounding", "linking words to the objects, people or events they refer to."), ("Speech act", "what saying something does: informing, asking, ordering, promising.")],
            "drawing": [{"panel": "One table, three phrases", "chip": "illustration", "chart": ground_chart(),
                         "caption": "Switch phrases. Two pick a cup from the words; “that one” cannot without a gesture."}]},
    },
    "check": [
        {"q": "Why can't a transcript alone tell a statement from a question?", "a": "The words can be identical. The difference is in the pitch line, which a transcript does not keep."},
        {"q": "A system's best intent guess has probability 0.6. Should it act at once?", "a": "Not for anything costly. It would be wrong about four times in ten, so it should confirm first."},
        {"q": "What does “that one” need that “the red one” does not?", "a": "A gesture or gaze. The words alone do not pick out an object."}],
    "close": "Meaning sits in the words, the voice and the room together. <i>A good system asks when the three disagree.</i>",
    "plain": {
        "Robot-assisted Recognition of Vocal Emotions": "Cochlear-implant users judge emotions in nonsense speech, with a robot or a computer running the test.",
        "Coping with segmental": "Tests how listeners recognise words when the sounds and the stress pattern disagree.",
        "Stress in Spoken and Whistled Greek": "Compares spoken and whistled Greek to see which stress contrasts survive in whistling.",
        "Heart Rate as a Proxy Measure": "Estimates heart rate from breathing in speech, then asks whether it tells confident speakers apart.",
        "Investigating the Reasoning Abilities": "Tests whether large language models can reason about spoken conversations given background facts.",
        "Spoken Language Understanding on Unseen Tasks": "Trains a speech-and-text model so it can take on new tasks from a few examples.",
        "Chain-of-Thought Training": "Trains a spoken dialogue system to write out a plan before it answers.",
        "Analysis of ABC Frontend Audio Systems": "Compares speaker-recognition front ends for a 2024 government evaluation, including many languages.",
        "Rapport-Building Dialogue Strategies": "Prompts a chatbot to take initiative, personalise and add “mm-hm”s, then measures how people feel.",
        "Dyadosyncrasy": "Measures the gaps between turns across many pairs of speakers and what explains them.",
        "Multimodal Dynamics of Hand Gestures": "Measures how hand gestures and pauses line up in group conversations.",
        "Triadic Multi-party Voice Activity": "Predicts who will talk in the next moments among three Japanese speakers.",
        "Co-Speech Motion for Virtual Agents": "Uses a language model to choose body movements for a virtual agent as it talks.",
        "Fact-Controlled Diagnosis of Hallucinations": "Builds test sets to catch made-up facts in medical summaries.",
        "From Words to Waves": "Compares the concepts learned by speech-only, text-only and joint models.",
        "AC/DC": "Trains an audio model to continue a conversation about a sound, not only caption it.",
    },
}
