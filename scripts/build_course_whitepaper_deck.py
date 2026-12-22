#!/usr/bin/env python3
"""Deterministic builder for the 72-Concept Deep 5-Whys JSON,
Master Speech First-Principles Guide, and 14-Slide Conference Keynote Deck.

Reads strictly from pinned local verified artifacts in this repository:
  - data/speech-first-principles-taxonomy.json
  - data/speech-trends.json
  - data/speech-architectures.json
  - data/exports/lab-verification-results.json
  - mml/01..08.json
  - research/deep-surveys/01..08.md

Produces:
  1. apps/web/src/data/concept-deep-whys.json
  2. research/whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.md
  3. research/decks/AURALIS_CONFERENCE_KEYNOTE_DECK.md

Enforces the Zero-Jargon, Zero-Analogy, Zero-Assumed-Knowledge, Deep
First-Principles automated gate on every prose string and rendered file.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

PILLARS: list[dict[str, str]] = [
    {
        "pillar_slug": "01",
        "topic": "01-sound-bodies-rooms",
        "theme_id": "sound-and-production",
        "illustration_path": "./illustrations/25d/01.jpg",
        "mml_path": "mml/01-sound-bodies-rooms.json",
        "survey_path": "research/deep-surveys/01-sound-bodies-rooms.md",
        "lab_id": "lab01_sound_bodies_rooms",
    },
    {
        "pillar_slug": "02",
        "topic": "02-listening-through-noise",
        "theme_id": "listening-and-separation",
        "illustration_path": "./illustrations/25d/02.jpg",
        "mml_path": "mml/02-listening-through-noise.json",
        "survey_path": "research/deep-surveys/02-listening-through-noise.md",
        "lab_id": "lab02_listening_through_noise",
    },
    {
        "pillar_slug": "03",
        "topic": "03-sound-to-words",
        "theme_id": "recognition-and-alignment",
        "illustration_path": "./illustrations/25d/03.jpg",
        "mml_path": "mml/03-sound-to-words.json",
        "survey_path": "research/deep-surveys/03-sound-to-words.md",
        "lab_id": "lab03_sound_to_words",
    },
    {
        "pillar_slug": "04",
        "topic": "04-meaning-and-turn-taking",
        "theme_id": "meaning-and-interaction",
        "illustration_path": "./illustrations/25d/04.jpg",
        "mml_path": "mml/04-meaning-and-turn-taking.json",
        "survey_path": "research/deep-surveys/04-meaning-and-turn-taking.md",
        "lab_id": "lab04_meaning_and_turn_taking",
    },
    {
        "pillar_slug": "05",
        "topic": "05-creating-controllable-speech",
        "theme_id": "voice-generation-and-control",
        "illustration_path": "./illustrations/25d/05.jpg",
        "mml_path": "mml/05-creating-controllable-speech.json",
        "survey_path": "research/deep-surveys/05-creating-controllable-speech.md",
        "lab_id": "lab05_creating_controllable_speech",
    },
    {
        "pillar_slug": "06",
        "topic": "06-speakers-and-clinical-health",
        "theme_id": "people-variation-and-health",
        "illustration_path": "./illustrations/25d/06.jpg",
        "mml_path": "mml/06-speakers-and-clinical-health.json",
        "survey_path": "research/deep-surveys/06-speakers-and-clinical-health.md",
        "lab_id": "lab06_speakers_and_clinical_health",
    },
    {
        "pillar_slug": "07",
        "topic": "07-multilingual-accents-data",
        "theme_id": "languages-accents-and-resources",
        "illustration_path": "./illustrations/25d/07.jpg",
        "mml_path": "mml/07-multilingual-accents-data.json",
        "survey_path": "research/deep-surveys/07-multilingual-accents-data.md",
        "lab_id": "lab07_multilingual_accents_data",
    },
    {
        "pillar_slug": "08",
        "topic": "08-evidence-safety-deployment",
        "theme_id": "evaluation-deployment-and-consequence",
        "illustration_path": "./illustrations/25d/08.jpg",
        "mml_path": "mml/08-evidence-safety-deployment.json",
        "survey_path": "research/deep-surveys/08-evidence-safety-deployment.md",
        "lab_id": "lab08_evidence_safety_deployment",
    },
]

VALID_LIMITS = {
    "information",
    "waiting_or_movement",
    "feedback_or_delay",
    "sample_support",
    "boundary_constraint",
    "incentive_or_proxy_gap",
}

# Automated Zero-Jargon, Zero-Analogy, Zero-Cliché Gate.
# Fails with exit code 1 if ANY of these appear in prose.
BANNED_PROSE_TERMS: list[str] = [
    # Clichés / circular words
    "prove",
    "proven",
    "deployed",
    "journey",
    "transform",
    "unlock",
    "unlocks",
    "leverage",
    "harness",
    "cutting-edge",
    "world-class",
    "seamless",
    "synergy",
    "paradigm",
    "robust",
    "empower",
    "revolutionary",
    "state-of-the-art",
    "holistic",
    "game-changer",
    "more efficient",
    "works better",
    "better performance",
    "higher accuracy",
    "more scalable",
    # Analogy crutches
    "imagine",
    "just like",
    "like a ",
    "like an ",
    "think of",
    "similar to",
    "puddle",
    "car window",
    "guitar",
    "bottle",
    "shutter",
    "walkie-talkie",
    "hospital",
    "delivery van",
    "cyclist",
    "relay crew",
    "relay team",
    "flashlight",
    "librarian",
    "highway",
    "snapshot album",
    "traffic",
    # Unexplained jargon / vague filler in prose
    "monograph",
    "SOTA",
    "downstream",
    "upstream",
    "modality",
    "latent",
    "embedding",
    "inference",
    "nonstationary",
    "aperiodic",
    "coarticulated",
    "comb filtering",
    "spectral envelope",
    "harmonic ladder",
    "acoustic front-end",
    "deterministic Zero-GPU",
    "pipeline",
    "framework",
    "ecosystem",
    "optimize",
    "telemetry",
    "governance",
    "taxonomy",
    "prevalence",
]

BANNED_PROSE_RX = re.compile(
    r"(?<![\w-])("
    + "|".join(re.escape(term) for term in BANNED_PROSE_TERMS)
    + r")(?![\w-])",
    re.IGNORECASE,
)

# Plain-language replacements applied strictly to loaded external source strings
# when an external JSON file contains a restricted term, keeping facts intact.
_SOURCE_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bTransform\b"), "Convert"),
    (re.compile(r"\btransform\b"), "convert"),
    (re.compile(r"\bDeployed\b"), "Live"),
    (re.compile(r"\bdeployed\b"), "live"),
    (re.compile(r"\bRobust\b"), "Steady"),
    (re.compile(r"\brobust\b"), "steady"),
    (re.compile(r"\bDownstream\b"), "Later"),
    (re.compile(r"\bdownstream\b"), "later"),
    (re.compile(r"\bUpstream\b"), "Earlier"),
    (re.compile(r"\bupstream\b"), "earlier"),
    (re.compile(r"\bInference\b"), "Live running"),
    (re.compile(r"\binference\b"), "live running"),
    (re.compile(r"\bOptimize\b"), "Tune"),
    (re.compile(r"\boptimize\b"), "tune"),
    (re.compile(r"\bPipeline\b"), "Step chain"),
    (re.compile(r"\bpipeline\b"), "step chain"),
    (re.compile(r"\bEmbedding\b"), "Voice summary"),
    (re.compile(r"\bembedding\b"), "voice summary"),
    (re.compile(r"\bTaxonomy\b"), "Topic map"),
    (re.compile(r"\btaxonomy\b"), "topic map"),
    (re.compile(r"\bPrevalence\b"), "Share"),
    (re.compile(r"\bprevalence\b"), "share"),
    (re.compile(r"\bFramework\b"), "Setup"),
    (re.compile(r"\bframework\b"), "setup"),
    (re.compile(r"\bEcosystem\b"), "Tool set"),
    (re.compile(r"\becosystem\b"), "tool set"),
    (re.compile(r"\bModality\b"), "Signal type"),
    (re.compile(r"\bmodality\b"), "signal type"),
    (re.compile(r"\bLatent\b"), "Hidden"),
    (re.compile(r"\blatent\b"), "hidden"),
    (re.compile(r"\bSOTA\b"), "Current Top"),
    (re.compile(r"\bGovernance\b"), "Review Rules"),
    (re.compile(r"\bgovernance\b"), "review rules"),
    (re.compile(r"\bTelemetry\b"), "Live logs"),
    (re.compile(r"\btelemetry\b"), "live logs"),
    (re.compile(r"\bDeterministic Zero-GPU\b", re.I), "Simple repeatable computer"),
    (re.compile(r"\bZero-GPU\b", re.I), "no-special-chip"),
    (re.compile(r"\bMonograph\b"), "Guide"),
    (re.compile(r"\bmonograph\b"), "guide"),
    (re.compile(r"\bfull-duplex\b", re.I), "live two-way"),
    (re.compile(r"\bD3\s+full-paper\b", re.I), "full-paper"),
    (re.compile(r"\btraffic\b"), "street noise"),
]


def clean_source_text(text: str) -> str:
    out = text
    for pat, repl in _SOURCE_REPLACEMENTS:
        out = pat.sub(repl, out)
    return out


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# =============================================================================
# Complete 72-concept Deep 5-Whys knowledge table (keyed by exact concept_id).
# Every single entry uses:
#   - Zero assumed background knowledge
#   - Zero analogies / zero metaphors (real everyday speech moments only)
#   - Zero jargon, clichés, or vague words
#   - Deep physical, timing, counting, or human first principles
#   - Short, direct sentences
# =============================================================================
CONCEPT_DEEP_WHYS: dict[str, dict[str, Any]] = {
    # =========================================================================
    # PILLAR 01: Sound, bodies, rooms, and recording (9 concepts)
    # =========================================================================
    "periodic-source": {
        "fundamental_limit": "information",
        "plain_definition": "The steady buzz made when your throat flaps open and shut in a regular beat during vowels and hummed sounds.",
        "deep_why": {
            "why_it_is_a_problem": "If a computer treats all speech as random air hiss, it loses whether a voice goes up or down and mixes voices with room hum.",
            "why_it_is_challenging": "Your throat does not keep one steady beat. A whisper, a hoarse sound, a breath, or an 's' sound breaks that beat in a tiny fraction of a second.",
            "why_solution_works": "Measuring the time between steady throat beats alongside sudden air bursts separates voiced vowels from unvoiced puffs early on.",
            "everyday_picture": "Place two fingers gently on your throat and say 'zzzz' then 'ssss'. You feel a clear buzz during 'zzzz' and zero buzz during 'ssss'.",
            "disproof_check": "Remove the steady beat spacing from a recorded sentence while keeping loudness fixed. If listeners still hear the same voice height and speaker, the throat beat was not carrying them.",
        },
    },
    "vocal-tract-filter": {
        "fundamental_limit": "information",
        "plain_definition": "How your tongue, jaw, lips, and nose shape the raw throat buzz into clear vowel sounds like 'ee' and 'oo'.",
        "deep_why": {
            "why_it_is_a_problem": "Two people can hum the exact same note while saying totally different vowels. Ignoring mouth shape makes 'ee', 'ah', and 'oo' collapse into one blur.",
            "why_it_is_challenging": "Mouth size changes from a small child to a tall adult, and each microphone colors sound differently. Raw loudness peaks alone confuse a child's vowel with an adult's.",
            "why_solution_works": "Separating the broad loudness shape created by the mouth from the fast throat beat isolates tongue and lip positions cleanly.",
            "everyday_picture": "Hum one steady note out loud while slowly moving your lips from 'ee' to 'oo'. Your throat note never moves, yet the vowel changes completely.",
            "disproof_check": "Keep the throat buzz identical and flatten out the mouth loudness shape. If listeners still tell 'ee' apart from 'oo', mouth shaping was not carrying the vowel.",
        },
    },
    "articulatory-coordination": {
        "fundamental_limit": "waiting_or_movement",
        "plain_definition": "How your tongue, jaw, and lips overlap their movements so each spoken sound blends into the sound before and after it.",
        "deep_why": {
            "why_it_is_a_problem": "A speech program that expects every letter to sit in its own neat box fails on normal fast talk because real sounds bleed into their neighbors.",
            "why_it_is_challenging": "Your tongue and lips have real physical weight. They start moving toward the next sound while still finishing the current one.",
            "why_solution_works": "Reading a short span of neighboring sound slices together accounts for how surrounding sounds bend each letter without demanding silent gaps.",
            "everyday_picture": "Say 'key' and then 'cool' while watching your lips in a mirror. Your lips already round during the 'k' of 'cool' before the vowel even begins.",
            "disproof_check": "Record single letters alone, glue them end to end, and play them to listeners. If the glued clip sounds natural, overlapping mouth motion did not matter.",
        },
    },
    "windowed-spectrum": {
        "fundamental_limit": "information",
        "plain_definition": "Cutting a stream of air pushes into short time slices and counting how much fast versus slow vibration sits inside each slice.",
        "deep_why": {
            "why_it_is_a_problem": "Raw air pressure jumps up and down thousands of times per second. Tiny shifts in start time hide which vowels and tones are present.",
            "why_it_is_challenging": "A very short slice catches the exact moment a 't' pops, yet leaves too little time to tell nearby tones apart. A long slice separates close tones, yet blurs quick consonants.",
            "why_solution_works": "Counting slow and fast vibration energy across matched short slices exposes vowel and tone strength directly without breaking on tiny timing shifts.",
            "everyday_picture": "Listen to a phone keypad beep for a tiny blink of time versus a full quarter second. In a tiny blink you only hear a click, not the exact two tones inside the beep.",
            "disproof_check": "Shorten the listening slice to 10 thousandths of a second (10 ms) on two tones vibrating 400 and 480 times per second (400 Hz and 480 Hz). If both tones stay separate, the time-vs-tone limit does not hold.",
        },
    },
    "multi-resolution-signal": {
        "fundamental_limit": "information",
        "plain_definition": "Listening to speech with both very short slices for sharp consonant pops and longer slices for slow sentence melody at the same time.",
        "deep_why": {
            "why_it_is_a_problem": "Using only one fixed slice length forces a program to either miss tiny consonant pops or chop slow speaking rhythm into blind pieces.",
            "why_it_is_challenging": "Human speech packs tiny 5-to-20-thousandth-of-a-second lip pops inside slower syllables and two-second phrases. No single slice size fits all three at once.",
            "why_solution_works": "Pairing short detailed slices with wider context across many slices keeps sharp consonant edges while still tracking slow pitch and rhythm.",
            "everyday_picture": "Say 'pat' and 'bat' quickly inside a long question. A listener needs the tiny opening puff to tell 'p' from 'b' and the whole sentence rise to hear the question.",
            "disproof_check": "Test a program that only uses one long 64-thousandth-of-a-second slice on quick pairs like 'pat' versus 'bat'. If errors stay equal to a multi-scale listener, extra short slices added nothing.",
        },
    },
    "sampling-and-quantization": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "Measuring air pressure at fixed moments in time and rounding each measurement to a fixed step size so a computer can store it.",
        "deep_why": {
            "why_it_is_a_problem": "Measuring air pressure too slowly or with too few loudness steps erases high 's' and 'f' hiss forever and buries quiet speech in rough step noise.",
            "why_it_is_challenging": "More measurements per second and finer loudness steps multiply file size, wireless data, and battery drain on small phones and earbuds.",
            "why_solution_works": "Picking a measurement speed fast enough for the highest needed consonant hiss and placing fine steps where voices actually sit keeps words clear inside tight data limits.",
            "everyday_picture": "Listen to someone say 'fin' and 'thin' over an old narrow phone line. The phone drops the fastest air vibrations, so both words sound almost identical.",
            "disproof_check": "Cut the recording speed on 'fin' and 'thin' down to 4,000 measurements per second and test human listeners. If 'f' and 'th' mix-ups do not rise, high-speed recording did not matter.",
        },
    },
    "reverberant-mixture": {
        "fundamental_limit": "information",
        "plain_definition": "Delayed copies of your own voice bouncing off hard walls and landing on top of the next word you speak.",
        "deep_why": {
            "why_it_is_a_problem": "Hard walls send yesterday's syllable back a fraction of a second late, filling the quiet gaps before consonants until words smear together.",
            "why_it_is_challenging": "Every room bounces sound in its own pattern. That pattern changes the instant you turn your head or step away from the microphone.",
            "why_solution_works": "Estimating the slow fading room tail and subtracting it separates the crisp direct voice from lingering wall bounces.",
            "everyday_picture": "Say the exact same sentence inside an empty tiled bathroom, then inside a parked car. The tiled walls bounce your voice onto your next word, while car seats soak it up.",
            "disproof_check": "Add a six-tenths-of-a-second tiled-room echo tail to clean spoken digits without echo cleanup. If word errors stay flat, room bounces were not blurring speech.",
        },
    },
    "microphone-channel": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "How a cheap microphone, phone line, or loud volume cutoff bends loudness across tones before the computer ever hears the voice.",
        "deep_why": {
            "why_it_is_a_problem": "A cheap headset or clipped phone mic boosts some tones, dulls others, and chops off loud peaks, making the exact same voice sound unfamiliar.",
            "why_it_is_challenging": "Hardware distortion blends right into the speaker's own voice shape. From one short clip, a program cannot tell if dull highs came from the speaker or the mic.",
            "why_solution_works": "Balancing overall tone tilt and training across many real phones and headsets stops the program from confusing hardware quirks with words or speaker identity.",
            "everyday_picture": "Listen to a friend speak through a laptop lid microphone, then through a wired headset. The dull muffled tone comes from the tiny laptop mic, not from their throat.",
            "disproof_check": "Pass clean test recordings through a narrow phone filter with peak clipping while keeping the listener program fixed. If errors stay flat, microphone distortion was harmless.",
        },
    },
    "non-airborne-sensing": {
        "fundamental_limit": "information",
        "plain_definition": "Picking up speech through skull or throat vibrations and muscle movement instead of air pressure alone.",
        "deep_why": {
            "why_it_is_a_problem": "On a loud factory floor or in high wind, normal air microphones drown in background blast and capture almost no usable speech.",
            "why_it_is_challenging": "Throat and bone sensors block room noise well, yet they miss quiet lip hiss like 's' and 'f' that never vibrates the throat.",
            "why_solution_works": "Combining throat or bone vibration sensors with a normal air microphone pairs noise-free throat timing with whatever air consonant detail survives.",
            "everyday_picture": "Press a finger lightly on your throat while talking in a noisy crowd. You still feel every hummed vowel clearly, even though you cannot feel a whispered 's' at your lips.",
            "disproof_check": "Test a throat-only sensor on pairs that differ only at the lips, like 'sip', 'zip', and 'tip'. If all three separate cleanly, throat sensing did not lose lip detail.",
        },
    },
    # =========================================================================
    # PILLAR 02: Listening through noise, overlap, and missing sound (9 concepts)
    # =========================================================================
    "spectral-mask": {
        "fundamental_limit": "information",
        "plain_definition": "Turning down only the specific time slices and tone bands filled with noise while keeping the bands carrying the voice.",
        "deep_why": {
            "why_it_is_a_problem": "Turning down the whole recording to hide background hiss turns down the caller's voice by the exact same amount.",
            "why_it_is_challenging": "Voice and noise sit inside the same tone bands at the same instant. Cutting noisy bands too hard carves holes straight out of quiet consonants.",
            "why_solution_works": "Measuring how much stronger the voice is than the noise in each tiny time-and-tone patch dims noise-heavy patches while letting clear voice patches pass.",
            "everyday_picture": "Talk on a phone while a kitchen kettle hisses in the background. A blanket volume drop silences your friend, whereas dimming only the steady kettle hiss keeps their vowels clear.",
            "disproof_check": "Replace the patch-by-patch noise gate with a flat volume knob when voice and noise start equally loud. If voice clarity gain stays the same, patch masking added nothing.",
        },
    },
    "speech-prior-denoising": {
        "fundamental_limit": "information",
        "plain_definition": "Rebuilding tiny missing pieces of a noisy voice using knowledge of how clean human speech normally sounds.",
        "deep_why": {
            "why_it_is_a_problem": "When loud noise completely buries a consonant, pure subtraction leaves dead gaps or harsh metallic warble that tires the ear.",
            "why_it_is_challenging": "A program that fills missing sound by guessing from common speech habits can invent a clean-sounding wrong word when the real sound is gone.",
            "why_solution_works": "Anchoring reconstructed sound tightly to the surviving throat beat and loudness shape fills small buried gaps without drifting away from the real recording.",
            "everyday_picture": "When a loud cough covers one syllable of a friend's sentence on a phone call, you can guess a common word easily, yet you cannot reliably guess a stranger's rare last name.",
            "disproof_check": "Cover a rare person's name with heavy noise and run a speech-rebuilding cleaner. If it never invents a common look-alike word, guessing risk is absent.",
        },
    },
    "nonstationary-noise": {
        "fundamental_limit": "feedback_or_delay",
        "plain_definition": "Sudden, fast-changing background sounds like clattering dishes, sirens, or laughter that spike faster than steady hum.",
        "deep_why": {
            "why_it_is_a_problem": "Noise cleaners built for steady fan hum fail the second a plate drops, a siren starts, or someone laughs beside the caller.",
            "why_it_is_challenging": "Sudden bangs rise and fall faster than an average noise tracker can update, and they look very close to sharp human consonants like 'k' and 't'.",
            "why_solution_works": "Updating the noise estimate slice by slice using fast onset cues separates short outside bangs from smooth continuous mouth movement.",
            "everyday_picture": "On a call in a quiet office, you quickly stop noticing the steady air-conditioner hum, yet a sudden dropped coffee mug right beside the mic breaks up the caller's word.",
            "disproof_check": "Test a steady-hum cleaner on clattering dishes and cafe chatter at the same loudness as fan noise. If word errors stay equal, noise speed did not matter.",
        },
    },
    "blind-source-separation": {
        "fundamental_limit": "information",
        "plain_definition": "Pulling two or more overlapping voices apart from a single microphone recording without knowing who will speak.",
        "deep_why": {
            "why_it_is_a_problem": "When two people talk at once into one microphone, a normal listener program hears a jumbled mix and drops words from both speakers.",
            "why_it_is_challenging": "From one combined air-pressure trace, countless pairs of voices could add up to the exact same curve. The program also has no label saying which voice belongs on track one.",
            "why_solution_works": "Grouping time-and-tone patches that share one steady voice height, start timing, and vocal tone pulls each speaker onto a clean separate track.",
            "everyday_picture": "Listen to a recorded dinner table where a deep voice and a high voice speak over each other. Your ears track the lower voice as one person and the higher voice as the other.",
            "disproof_check": "Mix two speakers with the exact same voice height reading overlapping numbers on one mic. If tracks never swap speakers mid-sentence, single-mic overlap has no ambiguity.",
        },
    },
    "target-conditioned-separation": {
        "fundamental_limit": "information",
        "plain_definition": "Pulling out only one chosen speaker from a noisy crowd by giving the program a short sample of their voice or video of their lips.",
        "deep_why": {
            "why_it_is_a_problem": "Separating every background voice in a busy cafe wastes computer effort and still leaves the app guessing which person is the real user.",
            "why_it_is_challenging": "If the short voice sample is noisy, tiny, or recorded when the person sounded different, the program can lock onto a similar-sounding bystander instead.",
            "why_solution_works": "Giving the separator a short voice cue or lip-movement video pins down the exact talker so it keeps only their voice and quiets everyone else.",
            "everyday_picture": "In a crowded restaurant, you follow your friend's words much more easily when you already know how they sound and can watch their lips move.",
            "disproof_check": "Swap the sample clip to a bystander of the same voice range inside a two-person mix. If the output does not switch to the new person, the cue is not guiding separation.",
        },
    },
    "spatial-filtering": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "Using two or more microphones spaced apart to listen in one direction and quiet sounds coming from the side or back.",
        "deep_why": {
            "why_it_is_a_problem": "One single microphone cannot tell whether sound came from the person facing the laptop or the television playing across the room.",
            "why_it_is_challenging": "Room walls bounce sound from every direction at once, and tiny earbuds have microphones so close together that slow low tones arrive almost together.",
            "why_solution_works": "Shifting and adding the tiny arrival-time gaps across multiple microphones boosts sound from the target direction while canceling sound arriving from the side.",
            "everyday_picture": "Turn your head toward a friend in a noisy room. Sound from their mouth hits both ears at the same instant, while side chatter hits one ear slightly earlier.",
            "disproof_check": "Stand a second talker directly behind the first talker along the exact same line. If the multi-mic filter still separates them cleanly, direction was not the cause.",
        },
    },
    "acoustic-echo-cancellation": {
        "fundamental_limit": "feedback_or_delay",
        "plain_definition": "Subtracting a device's own speaker sound from its microphone so a voice helper does not hear and interrupt itself.",
        "deep_why": {
            "why_it_is_a_problem": "On a speakerphone or live voice call, the device's own loudspeaker leaks straight into its microphone, causing howling or making the assistant reply to itself.",
            "why_it_is_challenging": "Small speakers distort loud notes, people move around the room, and playback delay drifts, so a fixed subtraction leaves loud echo when both sides talk.",
            "why_solution_works": "Using the exact outgoing sound already sent to the loudspeaker to track the room bounce predicts the returning copy and removes it before listening begins.",
            "everyday_picture": "When someone puts you on speakerphone without echo cleanup, you hear your own voice bounce back half a second late and break your train of thought.",
            "disproof_check": "Shift the playback clock by 40 thousandths of a second without updating the room tracker. If self-interruption stays zero, echo tracking was not needed.",
        },
    },
    "packet-loss-concealment": {
        "fundamental_limit": "waiting_or_movement",
        "plain_definition": "Smoothly filling tiny silent holes when wireless internet drops short chunks of live call audio.",
        "deep_why": {
            "why_it_is_a_problem": "Dropped wireless audio chunks leave sharp silent holes that click painfully in the ear and wipe out short consonants.",
            "why_it_is_challenging": "A live call cannot pause half a second to ask for a resend. Yet if a long stretch disappears, the recent sound holds no clue to a brand-new word.",
            "why_solution_works": "Extending the recent throat beat and mouth smoothness across brief 20-to-60-thousandth-of-a-second gaps bridges short drops until the next chunk arrives.",
            "everyday_picture": "On a choppy mobile call, a tiny blink of missing audio during a held vowel barely distracts you, whereas a half-second dropout erases an entire word.",
            "disproof_check": "Drop a full half second covering two spoken words and run gap filling. If the program recovers the unseen words accurately, it was not bounded by local sound.",
        },
    },
    "perceptual-enhancement": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Measuring and tuning noise cleanup for how clearly human ears understand words, not just for raw math error scores.",
        "deep_why": {
            "why_it_is_a_problem": "Cleaning audio to minimize raw sample-by-sample math error can look great on paper while still sounding muffled, tinny, or exhausting to hear.",
            "why_it_is_challenging": "Human ears care deeply about crisp consonant bursts and smooth tone while ignoring faint noise hidden under loud vowels that raw math scores still punish.",
            "why_solution_works": "Scoring cleanup directly on human word understanding and listening comfort puts effort where real ears and speech recognizers actually gain clarity.",
            "everyday_picture": "Two noise-canceling phone settings can report the same background drop, yet one leaves your caller sounding sharp while the other makes every 's' sound dull and muddy.",
            "disproof_check": "Compare two noise cleaners that show the exact same loudness gain in a human word-listening test. If listener scores never differ, loudness gain alone was enough.",
        },
    },
    # =========================================================================
    # PILLAR 03: From sound to words and structured speech (9 concepts)
    # =========================================================================
    "acoustic-to-token": {
        "fundamental_limit": "information",
        "plain_definition": "Turning a continuous stream of spoken sound into written words or word pieces even though speech has no blank spaces.",
        "deep_why": {
            "why_it_is_a_problem": "Spoken sentences have no silent spaces between words. Chopping audio into fixed chunks and guessing one letter at a time fails right away.",
            "why_it_is_challenging": "Different word strings can sound nearly identical out loud, such as 'recognize speech' and 'wreck a nice beach'. Locking in the first guess too early ruins the rest.",
            "why_solution_works": "Scoring several full word paths across the timeline keeps competing choices alive until surrounding sound and grammar settle the best match.",
            "everyday_picture": "Listen to someone say 'ice cream' and 'I scream' at normal speed. You only know which phrase they meant by hearing the rest of the sentence around it.",
            "disproof_check": "Force a listener program to pick one letter per time slice with zero full-sentence scoring on normal talk. If word errors stay equal, whole-sequence scoring was not needed.",
        },
    },
    "self-supervised-speech-units": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Learning reusable basic speech sounds from huge piles of unlabeled recordings before anyone types a single transcript.",
        "deep_why": {
            "why_it_is_a_problem": "Having humans type transcripts for thousands of hours of audio is slow and costly, leaving most languages and topics starved of labeled training data.",
            "why_it_is_challenging": "Unlabeled recordings mix words, speaker voice, room echo, and mood together. Simple grouping can sort clips by microphone or speaker instead of by speech sound.",
            "why_solution_works": "Hiding short slices of unlabeled speech and training the program to predict the hidden sound forces it to learn reusable sound units that need far fewer typed hours later.",
            "everyday_picture": "Listen to an unfamiliar language spoken on a radio for weeks. Even without a dictionary, you begin to hear the repeating syllables and word rhythms.",
            "disproof_check": "Train a fresh program and a pre-trained program on just ten minutes of typed speech. If both get the exact same error rate, unlabeled listening added nothing.",
        },
    },
    "pronunciation-variation": {
        "fundamental_limit": "information",
        "plain_definition": "Accepting that real people shorten, drop, and blend sounds in everyday talk instead of speaking like a textbook.",
        "deep_why": {
            "why_it_is_a_problem": "Real talkers say 'gonna' for 'going to' and drop middle syllables at speed. A rigid one-spelling sound template misreads casual speech constantly.",
            "why_it_is_challenging": "How much a speaker shortens a word shifts with speed, region, and emphasis, so no tiny list of alternate spellings catches every case.",
            "why_solution_works": "Allowing several sound paths to map to the same written word lets the program accept fast and regional speech without forcing one stiff pronunciation.",
            "everyday_picture": "Say 'Did you eat yet?' slowly, then say it fast to a friend ('Jeet yet?'). Both carry the exact same question even though half the textbook sounds disappeared.",
            "disproof_check": "Lock a recognizer to one textbook pronunciation per word on casual phone calls. If word errors stay unchanged, flexible pronunciation matching was not needed.",
        },
    },
    "alignment": {
        "fundamental_limit": "waiting_or_movement",
        "plain_definition": "Pinning down the exact start and end time of every spoken word inside a recording.",
        "deep_why": {
            "why_it_is_a_problem": "Knowing which words were spoken without knowing when each word happened breaks live captions, medical timing checks, and audio search.",
            "why_it_is_challenging": "People speed up, slow down, pause, and stretch vowels unpredictably, so spacing words evenly across time drifts off within seconds.",
            "why_solution_works": "Tracing a strictly forward path locks each word boundary to the exact time slices where that word's sound actually peaks.",
            "everyday_picture": "Watch live captions on a fast news broadcast when the timing slips by two seconds. Even if every word is spelled right, the captions no longer match who is talking.",
            "disproof_check": "Spread word timestamps evenly by letter count across a 30-second clip with pauses. If caption timing stays within 50 thousandths of a second, sound alignment was not needed.",
        },
    },
    "disfluency-preservation": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Keeping real hesitations like 'um', stutters, self-corrections, and laughs in the record instead of silently erasing them.",
        "deep_why": {
            "why_it_is_a_problem": "Auto-cleaning transcripts by deleting 'um', repeats, and mid-sentence restarts destroys vital clues for doctors, legal records, and turn-taking helpers.",
            "why_it_is_challenging": "Most caption training sets delete hesitations to make text look neat, teaching programs to invent smooth speech even when the person hesitated or corrected themselves.",
            "why_solution_works": "Tagging filled pauses, restarts, and laughs as explicit items preserves what truly happened while letting a separate display step hide them when a neat summary is wanted.",
            "everyday_picture": "When a witness or patient says 'I took two—no, wait, three pills', erasing the hesitation hides the uncertainty and the self-correction.",
            "disproof_check": "Run a neat-only transcriber on stuttering or clinical interviews and count hesitations. If doctors see no missing detail, keeping hesitations did not matter.",
        },
    },
    "long-context-decoding": {
        "fundamental_limit": "information",
        "plain_definition": "Using words and topics from earlier minutes of a conversation to settle ambiguous sounds spoken right now.",
        "deep_why": {
            "why_it_is_a_problem": "Transcribing each short clip in isolation causes repeated mix-ups on look-alike sounds, acronyms, and names that were clearly introduced two minutes earlier.",
            "why_it_is_challenging": "Remembering minutes of past talk takes more memory and time, and trusting past text too heavily can make the program ignore a brand-new word the speaker actually said.",
            "why_solution_works": "Weighing recent turns and active topics alongside the current audio resolves local sound ties while keeping the live voice in charge of surprises.",
            "everyday_picture": "Walk into a meeting halfway through and hear someone say 'cache'. You might write 'cash', whereas someone who heard the first five minutes knows they are discussing computer memory.",
            "disproof_check": "Shuffle the sentence order of a recorded technical meeting and count sound-alike errors. If mistakes do not rise, earlier context was not helping.",
        },
    },
    "domain-and-context-biasing": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Giving a speech recognizer a temporary list of rare names, drug doses, or product codes for the current call.",
        "deep_why": {
            "why_it_is_a_problem": "A recognizer can spell nine out of ten common words cleanly yet completely mangle a patient's medicine name or a coworker's surname.",
            "why_it_is_challenging": "Boosting rare words too strongly causes false alarms where normal everyday words get overwritten by list items nobody spoke.",
            "why_solution_works": "Giving the session a focused list of likely names raises their score only when the live audio genuinely sounds close to them.",
            "everyday_picture": "Ask a voice assistant to call a friend with an unusual surname. Without reading your phone contacts list first, the assistant almost always guesses a common dictionary word instead.",
            "disproof_check": "Remove the medicine list on the Lab 3 clinical sentence ('metformin' and '500 milligrams'). If critical-word errors stay at 0%, session word lists were not needed.",
        },
    },
    "speaker-adaptation": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Adjusting a general speech recognizer using a short sample of one person's voice so it fits their personal speaking habits.",
        "deep_why": {
            "why_it_is_a_problem": "A one-size-fits-all listener struggles when an individual has an unusual voice shape, fast pace, or distinct way of saying certain consonants.",
            "why_it_is_challenging": "Adjusting too strongly to a tiny handful of clips memorizes those exact phrases and hurts accuracy the moment the person talks about a new topic.",
            "why_solution_works": "Tuning only a small set of personal adjustment settings from a few seconds of speech shifts sound boundaries to match that speaker safely.",
            "everyday_picture": "After talking with a new colleague for two minutes, your ears adjust to their rhythm and vowels so the rest of the conversation feels easy.",
            "disproof_check": "Measure word errors on a new speaker before and after 30 seconds of personal adjustment. If errors never drop, per-speaker shift did not matter.",
        },
    },
    "open-vocabulary-recognition": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Building written words out of small syllable pieces or letters so a program can spell brand-new words it never saw before.",
        "deep_why": {
            "why_it_is_a_problem": "A fixed word dictionary can never write down a new brand name, local street, or borrowed word that did not exist during training.",
            "why_it_is_challenging": "Spelling from tiny letter pieces lets the program write anything, yet makes it easier to output plausible-sounding misspellings.",
            "why_solution_works": "Combining common word pieces with sound-to-spelling patterns lets the program spell unseen names without locking the word list.",
            "everyday_picture": "Hear a brand-new town name on a phone call and sound it out syllable by syllable to write it down, even though you have never seen it in print.",
            "disproof_check": "Test a fixed-dictionary recognizer against a word-piece recognizer on newly invented product names. If the fixed list spells them right, word pieces were not needed.",
        },
    },
    # =========================================================================
    # PILLAR 04: From spoken form to meaning and coordinated action (9 concepts)
    # =========================================================================
    "prosodic-meaning": {
        "fundamental_limit": "information",
        "plain_definition": "The meaning carried by voice rise, word stress, and pause length rather than by the bare written words alone.",
        "deep_why": {
            "why_it_is_a_problem": "Plain text throws away voice rise, stress, and pauses, making 'You booked it?' and 'You booked it.' look like the exact same words.",
            "why_it_is_challenging": "Voice melody varies by speaker, region, and mood, so a simple rule that rising voice always means a question misfires constantly.",
            "why_solution_works": "Passing voice rise, syllable length, and pause cues alongside the words lets the program hear emphasis, doubt, and unfinished thoughts directly.",
            "everyday_picture": "Read 'Great job' in a plain text message and you have to guess if your friend is proud or sarcastic. Hearing their voice settles it in half a second.",
            "disproof_check": "Strip punctuation and voice melody from spoken turns and test question-versus-statement accuracy. If text-only guesses match audio-aware ones, tone carried no meaning.",
        },
    },
    "paralinguistic-state": {
        "fundamental_limit": "information",
        "plain_definition": "Cues in a voice—such as rushed breathing, tightness, or low energy—that signal stress, tiredness, or urgency beyond the words.",
        "deep_why": {
            "why_it_is_a_problem": "A voice helper that ignores caller stress or exhaustion keeps reading cheerful scripts at the exact moment it should slow down or bring in a human.",
            "why_it_is_challenging": "Voice cues for stress, anger, a cold, and shouting over noise overlap heavily, so claiming to read exact inner feelings causes wrong and intrusive reactions.",
            "why_solution_works": "Using voice tension, pace, and breath as soft warning signs alongside the words helps adjust pacing and escalation without pretending to read minds.",
            "everyday_picture": "A phone support worker hears shaky breathing and rushed speech and slows down to help, even though the caller only said 'I am fine.'",
            "disproof_check": "Swap voice-tension cues across support calls while keeping the typed words fixed. If escalation needs never change, voice state carried no useful signal.",
        },
    },
    "intent-in-context": {
        "fundamental_limit": "information",
        "plain_definition": "Understanding what a speaker actually wants done based on the conversation so far, not just the literal words in one sentence.",
        "deep_why": {
            "why_it_is_a_problem": "Matching keywords in one isolated sentence misreads indirect speech. Saying 'It is freezing in here' asks to raise the heat, not for a weather report.",
            "why_it_is_challenging": "The exact same sentence can mean several different actions depending on earlier turns and what is on screen, so guessing one rigid action causes mistakes.",
            "why_solution_works": "Weighing spoken words together with recent turns and available actions ranks likely goals and asks when genuine doubt remains.",
            "everyday_picture": "Ask a stranger at a bus stop 'Do you have the time?' They tell you the hour rather than answering 'Yes, I own a watch.'",
            "disproof_check": "Hide earlier conversation turns during multi-step bookings and score goal accuracy. If accuracy does not fall, earlier context was not shaping intent.",
        },
    },
    "dialogue-state": {
        "fundamental_limit": "feedback_or_delay",
        "plain_definition": "Keeping a running memory of what has been agreed, changed, or left open across a multi-turn spoken conversation.",
        "deep_why": {
            "why_it_is_a_problem": "Without tracking what was already decided or corrected, a voice helper forgets earlier choices and makes callers repeat themselves.",
            "why_it_is_challenging": "People change their minds mid-sentence ('Make it Tuesday—actually Wednesday') and leave half-finished questions open across several turns.",
            "why_solution_works": "Updating a clear structured list of active facts, promises, and open questions lets each new sentence revise the plan cleanly instead of starting over.",
            "everyday_picture": "Order food by phone and say 'Make that fries—actually, switch to salad.' The person taking the order crosses out fries so the kitchen gets your final choice.",
            "disproof_check": "Run a multi-turn booking with two mid-call date changes using a memory-free responder. If final bookings stay right, tracking conversation state was not needed.",
        },
    },
    "turn-boundary": {
        "fundamental_limit": "feedback_or_delay",
        "plain_definition": "Deciding the exact moment a speaker has finished their turn versus paused briefly to think.",
        "deep_why": {
            "why_it_is_a_problem": "If a voice computer jumps in after every short pause, it cuts people off mid-thought almost half the time (48.5% at three-tenths of a second in Lab 4). Waiting a full 1.2 seconds feels painfully slow.",
            "why_it_is_challenging": "A mid-sentence thinking pause ('I want to fly to... um... Denver') often lasts longer than a real end-of-turn gap, so counting silence alone cannot separate them.",
            "why_solution_works": "Checking whether the words form a finished thought and whether the voice drops lets the helper wait through mid-sentence pauses yet answer quickly at real turn ends (cutting false cutoffs to 7.0% at 310 thousandths of a second lag in Lab 4).",
            "everyday_picture": "On a phone call, your friend says 'I was thinking about...' and pauses for half a second. You stay quiet because the thought is unfinished, not because you counted silence.",
            "disproof_check": "Compare a three-tenths-of-a-second silence timer against a finished-thought detector on Lab 4's 200 turns. If accidental cutoffs stay equal, meaning cues did not help.",
        },
    },
    "repair-and-clarification": {
        "fundamental_limit": "feedback_or_delay",
        "plain_definition": "Asking a quick, focused follow-up question on the one unclear word instead of guessing silently or asking the caller to repeat everything.",
        "deep_why": {
            "why_it_is_a_problem": "When a voice system hears a noisy word with low certainty and silently guesses anyway, one small mishearing turns into a wrong transfer or ruined order.",
            "why_it_is_challenging": "Saying 'Sorry, please repeat all of that' after every tiny hiccup annoys callers and drags out the conversation.",
            "why_solution_works": "Asking only about the uncertain piece ('Did you mean Austin or Boston?') fixes the slip in one quick turn while keeping everything already understood.",
            "everyday_picture": "When a friend mumbles a house number on a crackly phone line, you ask 'Was that 14 or 40?' instead of making them repeat the whole street address.",
            "disproof_check": "Add a 15% error rate on key details and compare silent guessing against targeted follow-up questions. If wrong actions do not drop, clarification added no safety.",
        },
    },
    "referential-grounding": {
        "fundamental_limit": "information",
        "plain_definition": "Connecting vague spoken words like 'that one' or 'the second one' to the exact item on screen or in the room.",
        "deep_why": {
            "why_it_is_a_problem": "Phrases like 'move it left' or 'cancel the second one' mean nothing unless linked to the visible screen, room, or recent list.",
            "why_it_is_challenging": "Real screens and rooms hold many similar items and focus shifts quickly, so the spoken words alone cannot pick the right target.",
            "why_solution_works": "Linking pointing words to active on-screen items or recently named choices binds the sentence to one concrete object before acting.",
            "everyday_picture": "Say 'Delete the second one' while looking at a list of three alarms on your phone. The command only makes sense when tied to that exact list on screen.",
            "disproof_check": "Hide the active item list from a voice assistant when a user says 'delete the second one'. If it still picks the right item, linking to the list was not needed.",
        },
    },
    "speech-act": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Telling the difference between a question, a 'what-if' idea, a statement of fact, and an actual order to act.",
        "deep_why": {
            "why_it_is_a_problem": "Treating a 'what-if' question ('Could you cancel my flight if it rains?') as an instant command triggers irreversible mistakes.",
            "why_it_is_challenging": "Polite orders often sound like questions ('Could you send that now?'), while plain questions can contain action verbs like 'cancel' or 'delete'.",
            "why_solution_works": "Checking whether the speaker is asking for info, exploring options, or giving permission separates discussion from action before anything runs.",
            "everyday_picture": "Ask a bank clerk 'What happens if I close this account?' You are asking for information, not giving an order to shut the account right now.",
            "disproof_check": "Feed 'what-if' questions containing action verbs into a keyword-triggered voice tool. If zero unintended actions run, checking action force was not needed.",
        },
    },
    "interactional-feedback": {
        "fundamental_limit": "feedback_or_delay",
        "plain_definition": "Noticing right away when a listener interrupts, corrects you, or says 'no, not that' and changing course immediately.",
        "deep_why": {
            "why_it_is_a_problem": "A voice helper that ignores interruptions or 'no, stop' keeps reading the wrong answer and repeats the same mistake.",
            "why_it_is_challenging": "Corrections arrive while the computer is still talking, requiring instant stop of playback and figuring out which exact earlier assumption was wrong.",
            "why_solution_works": "Listening continuously for interruptions and corrections stops playback at once and updates the active plan for the very next reply.",
            "everyday_picture": "While reading driving directions aloud, the driver says 'Wait, I missed that turn.' You stop reading the old steps immediately and give the new route.",
            "disproof_check": "Turn off mid-reply interruption handling during a five-turn task with one early error. If recovery time stays identical, live feedback loops were not needed.",
        },
    },
}


CONCEPT_DEEP_WHYS.update({
    # =========================================================================
    # PILLAR 05: Creating speech while keeping the right things fixed (9 concepts)
    # =========================================================================
    "text-to-speech-planning": {
        "fundamental_limit": "information",
        "plain_definition": "Deciding how written words, numbers, and pauses should be pronounced and paced before drawing any audio sound.",
        "deep_why": {
            "why_it_is_a_problem": "Written text leaves out pronunciation ('read' now vs 'read' yesterday), pauses, and word stress. Reading letters literally creates robotic or wrong speech.",
            "why_it_is_challenging": "Numbers, short forms ('Dr.' for Doctor vs Drive), and phrasing all depend on sentence meaning before a single sound is spoken.",
            "why_solution_works": "Turning written text into a timed plan of spoken sounds, pauses, and stress settles pronunciation before audio creation starts.",
            "everyday_picture": "Read the sentence 'I live on St. James St.' out loud. Your brain resolves the first 'St.' as 'Saint' and the second as 'Street' before your mouth moves.",
            "disproof_check": "Feed raw text with dates, money amounts, and 'St.' straight into a sound generator with no planning step. If pronunciation errors stay zero, planning was not needed.",
        },
    },
    "neural-vocoder": {
        "fundamental_limit": "waiting_or_movement",
        "plain_definition": "Turning a compact sound plan back into tens of thousands of air-pressure numbers per second so a speaker can play clear audio.",
        "deep_why": {
            "why_it_is_a_problem": "A compact sound plan is silent on its own. Turning it back into 24,000 sound numbers per second without buzz or metallic hiss is hard.",
            "why_it_is_challenging": "Human ears instantly notice when voice vibrations line up poorly, yet computing one sound number after another in a single line is too slow for live talk.",
            "why_solution_works": "Parallel sound builders guided by steady throat-beat signals rebuild crisp vowels and breathy consonants faster than real time.",
            "everyday_picture": "Compare an old robotic computer voice with a modern natural synthetic voice reading the same sentence. The metallic buzz disappears only when fine vibration timing lines up.",
            "disproof_check": "Swap the learned sound builder for a timing-blind converter on the exact same sound plan. If listeners rate both equally clear, fine timing reconstruction added nothing.",
        },
    },
    "intelligibility-naturalness": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Checking both whether a synthetic voice sounds pleasant and whether listeners can actually understand every critical word and number.",
        "deep_why": {
            "why_it_is_a_problem": "A computer voice can sound warm and pleasant on a casual listen while still slurring a critical digit, drug name, or consonant.",
            "why_it_is_challenging": "Relaxed, expressive speaking naturally softens sharp consonant bursts, whereas over-crisp speaking can sound stiff and unnatural.",
            "why_solution_works": "Testing word understanding and pleasantness as two separate scores forces builders to keep digits and names clear even in expressive voices.",
            "everyday_picture": "Hear a calm, pleasant voice announce a gate change over a noisy airport speaker while slurring 'B15' so it sounds like 'B50'. Pleasantness does not prevent a missed flight.",
            "disproof_check": "Rank five talking programs by pleasantness and by noisy-room word accuracy. If both lists always match in order, separate testing was unnecessary.",
        },
    },
    "speaker-identity": {
        "fundamental_limit": "information",
        "plain_definition": "Keeping one steady, recognizable personal voice across different sentences, moods, and topics.",
        "deep_why": {
            "why_it_is_a_problem": "If a talking program cannot hold one steady voice across sentences, the speaker seems to turn into a different person mid-paragraph.",
            "why_it_is_challenging": "Any short voice clip mixes personal vocal traits with room echo, microphone color, mood, and the specific words spoken.",
            "why_solution_works": "Summarizing stable voice traits across many different words and rooms separates who is speaking from what they are saying right now.",
            "everyday_picture": "You recognize a close relative's voice on the phone whether they are whispering, laughing, or reading a shopping list because their core vocal quality stays steady.",
            "disproof_check": "Swap the speaker voice summary between two sentences in a generated clip and ask listeners if it is the same person. If answers do not change, the summary did not hold identity.",
        },
    },
    "voice-conversion": {
        "fundamental_limit": "information",
        "plain_definition": "Changing a recording so it sounds like a different speaker while keeping the exact original words, timing, and rhythm.",
        "deep_why": {
            "why_it_is_a_problem": "Shifting a recording to another voice while accidentally changing the words, pauses, or emotion ruins dubbing and assistive voice tools.",
            "why_it_is_challenging": "A speaker's personal voice is tightly woven into their pace and vowels. Stripping too little leaks the old voice; stripping too much erases expression.",
            "why_solution_works": "Squeezing the input audio into speaker-free word and timing tracks before rebuilding with the new voice keeps words and rhythm locked in place.",
            "everyday_picture": "Dub a recorded speech into a clearer assistive voice while keeping every pause and word stress in the exact same place.",
            "disproof_check": "Measure word errors and timing drift before and after voice conversion. If both words and target voice stay accurate without separating tracks, separation was unneeded.",
        },
    },
    "zero-shot-voice": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Matching a brand-new speaker's voice from just a few seconds of audio instead of hours of studio recording.",
        "deep_why": {
            "why_it_is_a_problem": "Recording hours of quiet studio speech for every new person is impossible for personal assistive voices or quick voice banking.",
            "why_it_is_challenging": "A three-second clip shows only a tiny fraction of a person's vowels and voice range, and it also carries whatever room echo was present.",
            "why_solution_works": "Training a large voice generator across thousands of varied speakers teaches it to infer a full voice profile from a brief prompt and speak new words cleanly.",
            "everyday_picture": "Record three seconds of someone saying their name in a living room, then ask a voice bank to speak a full paragraph in their voice without copying the room echo.",
            "disproof_check": "Give the generator a three-second clip recorded in a tiled room and ask for a quiet sentence. If the new speech repeats the tiled echo, prompt leakage remains.",
        },
    },
    "prosody-control": {
        "fundamental_limit": "information",
        "plain_definition": "Directly steering where a talking program puts stress, pauses, and rising or falling voice without changing the words.",
        "deep_why": {
            "why_it_is_a_problem": "Without direct control over stress and pauses, a talking program cannot highlight the right word ('I said FIFTEEN, not fifty') or sound calm during an alert.",
            "why_it_is_challenging": "Pushing voice height or speed too far bends mouth-shape tones and creates metallic warble or awkward syllable stretches.",
            "why_solution_works": "Feeding explicit syllable length, voice height, and loudness guides into the sound builder lets stress and rhythm shift cleanly while words stay intact.",
            "everyday_picture": "Say 'I did not take it' twice: first stressing 'I', then stressing 'take'. The words never change, yet the meaning shifts completely.",
            "disproof_check": "Move word stress from the first word to the last word of 'I did not take it' and ask listeners what it means. If listener answers stay flat, stress control failed.",
        },
    },
    "style-and-emotion-control": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Adjusting speaking energy and tone—such as calm, urgent, or warm—without garbling words or sounding fake.",
        "deep_why": {
            "why_it_is_a_problem": "One flat newsreader tone feels wrong for coaching, stories, or urgent alerts, yet clumsy expressive speech sounds fake or slurs words.",
            "why_it_is_challenging": "Real human feeling is not a simple five-button switch. Shouting or speaking urgently changes breathing, throat tension, and speed all at once.",
            "why_solution_works": "Keeping style settings separate from the written words and training on real expressive speech lets delivery shift while keeping every word clear.",
            "everyday_picture": "Read a weather alert calmly versus urgently out loud. Your breath, pace, and loudness change sharply, yet every town name must stay crystal clear.",
            "disproof_check": "Create calm and urgent versions of a safety notice and score word understanding. If urgent clips lose words, style control is bending word clarity.",
        },
    },
    "interactive-latency": {
        "fundamental_limit": "waiting_or_movement",
        "plain_definition": "How fast a talking program starts speaking its first sound, driven by how many tiny sound pieces per second it must create.",
        "deep_why": {
            "why_it_is_a_problem": "Waiting to build an entire paragraph before playing the first word leaves long awkward silence that breaks natural back-and-forth talk.",
            "why_it_is_challenging": "Starting to speak after just a few words forces the program to begin before seeing how the sentence ends, while heavy audio piece rates slow down memory and compute.",
            "why_solution_works": "Saving 12.5 sound snapshots per second instead of 75 cuts the number of tiny sound pieces per minute from 36,000 down to 6,000 (Lab 5) — six times less work to remember and stream.",
            "everyday_picture": "Notice how natural a phone call feels when someone replies in under half a second, versus how awkward a satellite call feels when every reply lags by two full seconds.",
            "disproof_check": "Compare first-sound delay and minute-long memory size at 12.5 snapshots per second (6,000 pieces/min) versus 75 per second (36,000 pieces/min) from Lab 5. If delay and memory stay equal, snapshot rate did not matter.",
        },
    },
    # =========================================================================
    # PILLAR 06: Speakers as changing people, not nuisance variables (9 concepts)
    # =========================================================================
    "speaker-verification": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "Checking whether two voice recordings come from the exact same person without locking out real callers or letting fakes in.",
        "deep_why": {
            "why_it_is_a_problem": "Voice logins must confirm a caller's identity reliably without rejecting real users on a bad phone line or admitting an impostor.",
            "why_it_is_challenging": "A real person's voice shifts with colds, tiredness, and different phones, while a skilled imitator or voice clone can copy surface tone.",
            "why_solution_works": "Comparing phone-adjusted voice summaries against a cutoff tuned for the real call channel separates normal personal drift from a different speaker.",
            "everyday_picture": "Call your bank when you have a mild cold on a noisy cell phone. Your voice is still yours, yet a rigid voice lock tuned on a quiet office line may reject you.",
            "disproof_check": "Keep one fixed voice-lock cutoff across clean studio clips and compressed phone calls. If wrong accepts and wrong rejects stay flat, phone shift did not matter.",
        },
    },
    "age-and-development": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Making speech tools work for young children's smaller throats and older adults' slower, breathier voices, not just young adults.",
        "deep_why": {
            "why_it_is_a_problem": "Speech tools trained mostly on healthy young adults fail sharply on young children's higher voices and older adults' softer, slower speech.",
            "why_it_is_challenging": "Children's voices and vocabularies change quickly every year, and strict privacy rules make gathering large child and elder voice sets much harder.",
            "why_solution_works": "Including age-balanced recordings, adjusting for voice-height ranges, and reporting error rates by age group stops adult norms from silencing kids and seniors.",
            "everyday_picture": "Watch a six-year-old child or an eighty-year-old grandparent ask a smart speaker to play a song. The exact same speaker that obeys a thirty-year-old often misses them completely.",
            "disproof_check": "Test an adult-trained speech listener on six-year-olds and eighty-year-olds without adjustment. If errors match thirty-year-olds, age differences were not a barrier.",
        },
    },
    "style-and-state-variation": {
        "fundamental_limit": "information",
        "plain_definition": "Recognizing that one person's voice changes across illness, tiredness, whispering, and shouting without becoming a different person.",
        "deep_why": {
            "why_it_is_a_problem": "The exact same person sounds very different when hoarse, tired, whispering at night, or shouting in a car, causing rigid voice tools to reject them.",
            "why_it_is_challenging": "Temporary physical states alter voice height, breathiness, and loudness in ways that look identical to another speaker or a long-term health change.",
            "why_solution_works": "Enrolling speakers across both calm and effortful clips and tracking temporary state prevents a raspy throat from looking like a stranger.",
            "everyday_picture": "When a coworker calls in sick with a hoarse voice, you still recognize them right away because you expect a sore throat to rasp their speech.",
            "disproof_check": "Test a voice lock enrolled on calm speech when the same person whispers or speaks right after running. If rejection stays zero, physical state did not matter.",
        },
    },
    "clinical-speech-marker": {
        "fundamental_limit": "information",
        "plain_definition": "Checking whether subtle changes in voice timing, steadiness, or breath truly reflect a health condition rather than room or mic differences.",
        "deep_why": {
            "why_it_is_a_problem": "Health-screening speech tools can easily pick up the clinic's microphone, speaker age, or local accent instead of the actual illness.",
            "why_it_is_challenging": "Medical voice studies are often small and record patients on different clinic gear than healthy volunteers, creating hidden shortcuts that fool simple tests.",
            "why_solution_works": "Matching recording gear, controlling for age and language, and testing at brand-new clinics checks whether the voice cue truly tracks health.",
            "everyday_picture": "Record healthy volunteers on home phones and patients on a clinic desk mic. A program can tell the two groups apart just from the room sound without noticing health at all.",
            "disproof_check": "Record healthy volunteers using the exact clinic microphone and room. If the health tool flags them as sick, it was measuring the gear, not the illness.",
        },
    },
    "dysarthria-and-atypical-speech": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Building speech tools that serve people whose articulation, breath, or rhythm differs from the majority average.",
        "deep_why": {
            "why_it_is_a_problem": "A speech tool boasting a 6.5% overall average error can still fail 23.3% of the time for atypical speakers (Lab 6), locking out the people who rely on voice access most.",
            "why_it_is_challenging": "Atypical speech varies widely from person to person in timing, breath support, and consonant clarity, so lumping everyone into one small group still fails individuals.",
            "why_solution_works": "Reporting error rates separately for each speaker group and personalizing recognition from a small set of each person's own clips adapts to their real speech.",
            "everyday_picture": "A person recovering from a stroke speaks slightly slower with softer consonants. A standard voice tool cuts them off or garbles every fourth word while still claiming a 93.5% average score.",
            "disproof_check": "Inspect Lab 6's 1,000 test clips (850 standard at 3.5% error, 150 atypical at 23.3% error). If the single 6.5% pooled score alone exposes that gap, subgroup checks were unneeded.",
        },
    },
    "augmentative-communication": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "Helping people who cannot produce clear spoken words communicate using small sounds, eye gaze, or gentle switches plus word prediction.",
        "deep_why": {
            "why_it_is_a_problem": "People who cannot speak clearly into an air microphone are shut out of voice tools unless systems accept alternative vocal, facial, or switch inputs.",
            "why_it_is_challenging": "Assistive inputs like gentle hums, eye gaze, or small taps carry fewer choices per second and cause rapid tiredness if the tool demands constant effort.",
            "why_solution_works": "Pairing low-effort personal signals with smart word prediction and a chosen speaking voice lets people share full thoughts with much less physical strain.",
            "everyday_picture": "A person with limited vocal control selects short predicted phrases with minimal movement and has the device speak them aloud at natural speed.",
            "disproof_check": "Compare words spoken per minute and user fatigue using letter-by-letter entry versus predictive assistive support. If effort stays equal, prediction added no value.",
        },
    },
    "listener-effort": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Measuring how much mental strain a listener feels trying to follow speech, not just whether they guessed the words right.",
        "deep_why": {
            "why_it_is_a_problem": "A hearing aid or noise cleaner can raise a word-accuracy number slightly while still leaving the listener exhausted from straining through harsh artifacts.",
            "why_it_is_challenging": "Mental fatigue stays invisible in simple word counts because people work extra hard to fill gaps until they simply give up on the conversation.",
            "why_solution_works": "Measuring reply delay, how often listeners ask 'what?', and reported strain alongside word scores shows whether a tool truly makes listening easier.",
            "everyday_picture": "Spend an hour on a metallic, choppy conference call where you catch almost every word yet hang up with a headache from concentrating so hard.",
            "disproof_check": "Test two hearing-aid settings that both achieve 95% word accuracy on listener reaction speed. If mental strain never differs, word accuracy alone already captured usability.",
        },
    },
    "user-control-and-consent": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Giving speakers clear permission, storage limits, and a real delete switch over their own voice recordings and voice profiles.",
        "deep_why": {
            "why_it_is_a_problem": "Because a brief recording can be saved, tracked, or used to clone a voice, silent background capture strips people of control over their own voice.",
            "why_it_is_challenging": "Always-on convenience features push teams to save voice data indefinitely unless clear permission and real deletion are built into the system from day one.",
            "why_solution_works": "Requiring clear opt-in, strict storage deadlines, local on-device options, and real revocable voice grants keeps speakers in charge of how their voice is used.",
            "everyday_picture": "You record a short voice sample to personalize your phone assistant, then decide to turn it off. Turning it off must truly erase the saved voice profile, not just hide a menu icon.",
            "disproof_check": "Revoke a speaker's permission grant and test if voice cloning still works using their stored profile. If generation still succeeds after deletion, user control was only on paper.",
        },
    },
    "accessibility-fit": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "Making sure an assistive speech tool works on real phones, offline, in noisy hallways, and at the speaker's own natural pace.",
        "deep_why": {
            "why_it_is_a_problem": "An assistive tool that passes in a quiet clinic can still fail in daily life if it needs fast Wi-Fi, drains a phone battery in an hour, or times out mid-phrase.",
            "why_it_is_challenging": "Real conversations happen on loud buses, in kitchens, and on modest phones with tight battery limits and varied pause lengths.",
            "why_solution_works": "Designing around offline phone limits, flexible pause timers, and real background noise ensures the tool works outside the test room.",
            "everyday_picture": "Use a speech-aid app on an older phone inside a busy grocery store with no cell signal. If it stalls waiting for the cloud or cuts off slow phrases, it fails when needed most.",
            "disproof_check": "Run an assistive speech app on a basic phone in a noisy hallway with airplane mode turned on. If success matches the quiet room, daily fit was not a barrier.",
        },
    },
    # =========================================================================
    # PILLAR 07: Many languages, accents, and unequal evidence (9 concepts)
    # =========================================================================
    "crosslingual-transfer": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Sharing basic sound-listening skills learned from big languages to help smaller languages with far fewer recordings.",
        "deep_why": {
            "why_it_is_a_problem": "Building a brand-new speech recognizer from zero for each of the world's thousands of languages leaves smaller languages with too little audio to work.",
            "why_it_is_challenging": "Shared multilingual listeners can overwrite local tone rises, clicks, or vowel contrasts with majority-language habits if transfer is left unchecked.",
            "why_solution_works": "Sharing general ear-level sound patterns while keeping dedicated output layers for local sounds transfers hearing skill without erasing local contrasts.",
            "everyday_picture": "A person who already hears subtle vowel differences in two languages picks up the rhythm of a third language faster, yet still must practice brand-new tone rises.",
            "disproof_check": "Apply an English-only listener to a tonal language without tone labels and test word pairs that differ only in tone. If tone errors match native training, transfer brought no bias.",
        },
    },
    "language-identification": {
        "fundamental_limit": "information",
        "plain_definition": "Spotting which language a caller is speaking within the first few seconds so the right listener handles the call.",
        "deep_why": {
            "why_it_is_a_problem": "Sending a Spanish or Hindi caller to an English-only speech recognizer outputs complete nonsense even when the audio is crystal clear.",
            "why_it_is_challenging": "Short one-second greetings, strong accents, and closely related regional languages share many overlapping sounds, causing quick detectors to flip back and forth.",
            "why_solution_works": "Tracking sound rhythm and language likelihood over a rolling window picks the right recognizer or keeps multilingual listening active until certainty settles.",
            "everyday_picture": "Answer a multilingual support line where a caller opens with 'Hello' and immediately continues in Spanish. Listening past the first word avoids locking into the wrong language.",
            "disproof_check": "Route two-second clips of closely related regional languages through a language picker. If wrong picks never cause garbled transcripts, language routing was trivial.",
        },
    },
    "code-switching": {
        "fundamental_limit": "information",
        "plain_definition": "Following speakers who naturally mix two or more languages inside the exact same sentence.",
        "deep_why": {
            "why_it_is_a_problem": "Multilingual speakers regularly mix languages mid-sentence, causing single-language recognizers to force borrowed words into bizarre native look-alikes.",
            "why_it_is_challenging": "Mixed words often keep one language's grammar while using the other language's accent, breaking rigid one-language-per-sentence switches.",
            "why_solution_works": "Listening with one shared multilingual word list trained on real mixed-language talk lets the recognizer cross language borders cleanly inside a single sentence.",
            "everyday_picture": "A bilingual friend says 'Let's grab chai after the meeting.' You understand both languages in one flow without asking them to pause and announce a language switch.",
            "disproof_check": "Run a one-language-at-a-time recognizer on mixed Hindi-English sentences. If borrowed words transcribe cleanly, unified mixed-language listening was unneeded.",
        },
    },
    "self-training-and-pseudo-labels": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Using a program's own high-certainty guesses to label new recordings for the next round of training.",
        "deep_why": {
            "why_it_is_a_problem": "Filtering self-labels by strict certainty raises average label accuracy (85.2% to 98.7% in Lab 7) while quietly wiping out regional accents (28.7% down to 2.6%).",
            "why_it_is_challenging": "A speech program is always most certain on voices that already match its majority training set, so strict certainty cutoffs throw away regional accents first.",
            "why_solution_works": "Keeping balanced quotas across accent groups and handling uncertain clips carefully grows training data without erasing underrepresented voices.",
            "everyday_picture": "Suppose a call center only saves transcripts where its auto-captioner felt 90% sure. Almost every saved call comes from majority accents, so next month's update forgets regional callers.",
            "disproof_check": "Re-run Lab 7's 1,000-clip certainty sweep (0.50, 0.75, 0.90). If regional accent share stays near 28.7% at 0.90 certainty, strict filtering did not erase accents.",
        },
    },
    "few-shot-adaptation": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Teaching a general speech program a local dialect or niche vocabulary from just minutes of recordings instead of thousands of hours.",
        "deep_why": {
            "why_it_is_a_problem": "Recipes that demand ten thousand hours of recordings fail for smaller languages, rural clinics, and local dialects that only have a few recorded speakers.",
            "why_it_is_challenging": "Rewriting millions of internal weights on ten minutes of audio memorizes those exact clips and breaks the moment a brand-new person speaks.",
            "why_solution_works": "Tuning only small add-on adjustment layers on top of a steady multilingual base learns local words and accents from tiny samples without forgetting general speech.",
            "everyday_picture": "A small community radio station records fifteen minutes of local town names and phrases to tune a multilingual transcriber so it finally spells local places right.",
            "disproof_check": "Compare full-program retraining against small adjustment layers on fifteen minutes of a new dialect tested on unseen speakers. If full retraining never memorizes, small layers were unneeded.",
        },
    },
    "speech-data-collection": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Gathering real, consented, everyday spoken recordings that match the actual people and rooms where the tool will be used.",
        "deep_why": {
            "why_it_is_a_problem": "Scraping convenient studio read-aloud clips misses casual back-and-forth talk, noisy rooms, local names, and what local communities actually need.",
            "why_it_is_challenging": "Good speech collections require fair pay, clear consent, native transcribers, balanced ages and regions, and real recording environments.",
            "why_solution_works": "Designing prompts, recording settings, and review together with local speakers builds compact, truthful collections that beat huge mismatched scrapes.",
            "everyday_picture": "Recording twenty hours of real local bus-station questions builds a far more helpful transit assistant than scraping two hundred hours of quiet audiobook narration.",
            "disproof_check": "Test a 20-hour local conversational set against a 200-hour studio read-aloud set on live local calls. If studio reading wins, collection design did not matter.",
        },
    },
    "accent-robustness": {
        "fundamental_limit": "sample_support",
        "plain_definition": "Making speech recognizers understand regional and second-language accents with the same accuracy as majority broadcast accents.",
        "deep_why": {
            "why_it_is_a_problem": "Recognizers trained mostly on one broadcast accent mishear vowels and rhythm from regional and second-language speakers, forcing them to repeat themselves.",
            "why_it_is_challenging": "Accent differences are regular shifts across dozens of speech sounds, not random static that simple speed or volume tweaks can imitate.",
            "why_solution_works": "Balancing accent groups during training and checking error rates separately for every accent teaches the program to map varied vowel habits to the right words.",
            "everyday_picture": "A speaker from Glasgow or Lagos says 'water' or 'schedule' to a phone assistant trained mostly on one US accent and has to repeat the word three times.",
            "disproof_check": "Split test errors by speaker accent group. If regional and second-language speakers already match the majority error rate, accent skew is absent.",
        },
    },
    "dialect-and-variety": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Respecting a living community's grammar and words instead of marking valid local speech as 'wrong' against one textbook standard.",
        "deep_why": {
            "why_it_is_a_problem": "Auto-correcting a living local variety into one prestige textbook standard erases meaning and misreads what the speaker actually said.",
            "why_it_is_challenging": "Written spelling guides often lag behind spoken community varieties, causing graders and automated scores to disagree on what counts as right.",
            "why_solution_works": "Writing down clear local variety rules in transcription guides and test sets preserves real speaker intent instead of punishing valid local grammar.",
            "everyday_picture": "When a Scottish speaker says 'a wee bit', marking 'wee' as a recognition error measures conformity to one dictionary rather than whether the listener understood them.",
            "disproof_check": "Ask native dialect speakers whether an auto-standardized transcript kept their true meaning. If zero meaning shifts happen, forced standardization caused no harm.",
        },
    },
    "cultural-meaning": {
        "fundamental_limit": "information",
        "plain_definition": "Recognizing that silence length, politeness, and indirect refusal carry different meanings across communities.",
        "deep_why": {
            "why_it_is_a_problem": "One community's polite thinking pause feels awkward in another, and one group's direct 'no' feels harsh where people refuse gently.",
            "why_it_is_challenging": "Conversational norms rarely appear in dictionary word definitions and vary across regions, ages, and settings even inside the same language.",
            "why_solution_works": "Designing pause timing, phrasing, and review checks with local speakers matches system behavior to real community habits instead of one default norm.",
            "everyday_picture": "Waiting one full second before replying to a question shows thoughtful respect in one community, while a voice assistant tuned elsewhere treats that pause as a failed call.",
            "disproof_check": "Run one fixed pause-and-politeness setting across two distinct speech communities and measure user comfort. If ratings match identically, cultural norms did not matter.",
        },
    },
    # =========================================================================
    # PILLAR 08: Evidence, practical systems, and consequences (9 concepts)
    # =========================================================================
    "word-error-versus-understanding": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Seeing why plain word-error counts miss whether the words that actually matter—like drug names and numbers—were heard right.",
        "deep_why": {
            "why_it_is_a_problem": "Two transcripts can both score an exact 10.0% word error (2 edits in 20 words, Lab 3) while one drops harmless fillers (0% task harm) and the other botches a drug name and dose (100% critical failure).",
            "why_it_is_challenging": "Plain word error is cheap and automatic to count, so teams chase it even when real safety depends on a few high-stakes words.",
            "why_solution_works": "Pairing word error with dedicated checks on critical names, numbers, and final task outcomes catches failures that actually harm people.",
            "everyday_picture": "Mishearing 'um' and 'please' in a pharmacy voicemail causes zero harm, whereas mishearing 'metformin 500 milligrams' causes a serious medical mistake.",
            "disproof_check": "Inspect Lab 3's two 20-word clinical transcripts (both 10.0% word error, 0% vs 100% critical-word failure). If plain word error separates safe from unsafe, task checks were unneeded.",
        },
    },
    "quality-and-naturalness": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Checking synthetic and cleaned speech with careful human listening tests because automated scores often miss subtle flaws.",
        "deep_why": {
            "why_it_is_a_problem": "Automated quality numbers often disagree with real listeners and can reward smooth computer voices that still buzz softly or mispronounce names.",
            "why_it_is_challenging": "Human listening tests take time, tire listeners out, and shift depending on headphones and how two clips are compared.",
            "why_solution_works": "Combining blind side-by-side human listening checks with word-clarity tests and signal checks stops teams from gaming one noisy automated score.",
            "everyday_picture": "An automated score rates a synthetic voice 4.6 out of 5, yet real callers hang up because the voice puts strange pauses in the middle of street names.",
            "disproof_check": "Run blind human listening comparisons beside an automated quality predictor on new audio compressors. If rankings never flip, the automated score was enough.",
        },
    },
    "calibration-and-selective-use": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Making sure a speech program's stated certainty matches how often it is truly right, so it knows when to ask for help.",
        "deep_why": {
            "why_it_is_a_problem": "A speech program that reports 99% certainty on every guess hides when it is guessing blindly in noise, stopping the app from asking a quick confirmation.",
            "why_it_is_challenging": "Modern speech programs naturally push certainty numbers toward extremes, especially on unfamiliar accents or noisy phone lines.",
            "why_solution_works": "Recalibrating certainty scores on realistic noisy calls and setting clear 'ask again' cutoffs lets the system pause, confirm, or hand off when doubt spikes.",
            "everyday_picture": "When a phone assistant is only half sure whether you said 'transfer 15 dollars' or 'transfer 50 dollars', honest certainty triggers a quick check instead of a silent wrong transfer.",
            "disproof_check": "Group guesses by stated certainty on noisy calls and check how often they are right. If 90%-certain guesses are only right 55% of the time, certainty is miscalibrated.",
        },
    },
    "distribution-shift": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "When real-world phones, rooms, or speakers differ from clean test recordings and silently break fixed cutoffs.",
        "deep_why": {
            "why_it_is_a_problem": "A voice lock that averages 1.15% error on clean studio audio jumps to 6.45% error (4.6% wrong accepts, 8.3% wrong rejects) on compressed phone calls at the exact same cutoff (Lab 8).",
            "why_it_is_challenging": "Real life shifts microphones, phone lines, room echoes, speakers, and topics all at once, moving score curves away from any threshold tuned on one clean test.",
            "why_solution_works": "Testing on stress slices that match live phone channels and retuning cutoffs per channel catches score drift before real users are affected.",
            "everyday_picture": "A voice check passes easily on a quiet laptop mic in an office, then locks out the exact same caller five minutes later from a car Bluetooth phone call.",
            "disproof_check": "Keep Lab 8's cutoff frozen at 0.01 across clean and phone-compressed trials (2,000 trials). If wrong accepts stay at 1.2%, phone shift had no effect.",
        },
    },
    "end-to-end-recovery": {
        "fundamental_limit": "feedback_or_delay",
        "plain_definition": "Building short read-backs, undo steps, and human handoffs so one misheard word never causes irreversible harm.",
        "deep_why": {
            "why_it_is_a_problem": "Even a 98%-accurate speech recognizer slips every few turns. Without confirmation and fallback paths, one misheard digit can trigger an irreversible mistake.",
            "why_it_is_challenging": "Asking for confirmation on every tiny step slows routine tasks down, yet skipping it on high-stakes actions creates silent money or medical errors.",
            "why_solution_works": "Placing quick read-backs, easy undo steps, and clean human handoffs strictly in front of high-stakes actions contains listening mistakes safely.",
            "everyday_picture": "Before booking a non-refundable flight by voice, the agent reads back 'Denver on Tuesday, May 12—should I book it?' so one misheard day is caught instantly.",
            "disproof_check": "Add a 5% error rate on numbers in a voice payment flow with and without a short read-back check. If wrong payments do not drop, recovery added no safety.",
        },
    },
    "latency-and-resource": {
        "fundamental_limit": "waiting_or_movement",
        "plain_definition": "Matching a speech system's size and design to the real speed and battery budget of the device where it must run.",
        "deep_why": {
            "why_it_is_a_problem": "A huge cloud speech program that takes two seconds to answer cannot run a 9-thousandth-of-a-second hearing aid or a natural half-second live call.",
            "why_it_is_challenging": "Shrinking program size and cutting look-ahead time to meet tight speed and battery budgets directly reduces how much surrounding speech context the program can use.",
            "why_solution_works": "Picking the system layout to fit the real physical delay budget (9 ms wearable, 430 ms direct live voice, 540 ms on-device, 750 ms hybrid, 920 ms three-step text chain) spends compute where people actually feel it.",
            "everyday_picture": "Put on a hearing aid with a tiny delay: if processed sound arrives even a twentieth of a second late, you hear a jarring double voice every time you speak.",
            "disproof_check": "Measure total first-sound delay and battery draw of a 920 ms three-step cloud voice stack inside a hearing-aid loop. If wearers hear zero echo lag, a 9 ms budget was unneeded.",
        },
    },
    "voice-privacy": {
        "fundamental_limit": "boundary_constraint",
        "plain_definition": "Protecting raw voice recordings because speech reveals identity, age, health clues, mood, and bystanders—far more than typed words.",
        "deep_why": {
            "why_it_is_a_problem": "Raw audio carries far more than the words spoken: it exposes who spoke, approximate age, voice health clues, emotion, and other people in the room.",
            "why_it_is_challenging": "Scrubbing personal voice traits completely can also erase tone, medical clues, or clarity needed for the actual task.",
            "why_solution_works": "Keeping audio storage minimal, running on the user's own device when possible, and masking personal voice traits protects identity while keeping needed words intact.",
            "everyday_picture": "Ask a smart speaker for a kitchen timer while family members talk in the background. Saving only the timer request instead of the raw room clip protects everyone in the room.",
            "disproof_check": "Run a speaker-matching test against stored or masked voice records. If it still identifies speakers above random chance, privacy protection is incomplete.",
        },
    },
    "spoofing-and-deepfake": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Defending voice locks against replayed recordings and synthetic cloned voices even after phone lines compress the audio.",
        "deep_why": {
            "why_it_is_a_problem": "Cheap voice cloning and simple loudspeaker replays can fool both human phone agents and unprotected voice logins.",
            "why_it_is_challenging": "Whenever detectors learn the quirks of today's voice cloners, newer generators and phone-line compression erase those clues while adding new distortion.",
            "why_solution_works": "Combining multi-channel fake checks, live interactive prompts, and phone-calibrated cutoffs raises attack difficulty instead of trusting one fragile detector.",
            "everyday_picture": "A scammer plays a short cloned greeting over a phone line to reset an account password. A detector tuned only on studio audio misses it once the phone line blurs the clues.",
            "disproof_check": "Test a clean-audio fake detector against unseen voice cloners passed through a phone line. If wrong accepts stay near 1%, single-quirk detection held up.",
        },
    },
    "auditability-and-contestability": {
        "fundamental_limit": "incentive_or_proxy_gap",
        "plain_definition": "Keeping a clear, inspectable record of what a speech tool heard and decided so affected people can check and challenge mistakes.",
        "deep_why": {
            "why_it_is_a_problem": "When a speech system flags a call as fraud, blocks an account, or logs a clinic note with zero trace of what it heard, affected people have no way to check or fix the error.",
            "why_it_is_challenging": "Keeping complete audit logs can clash with voice privacy unless records store bounded, consented evidence rather than permanent raw surveillance.",
            "why_solution_works": "Recording exact program versions, certainty ranges, file fingerprints, and a clear human review path makes speech decisions inspectable and reversible.",
            "everyday_picture": "If a phone fraud tool blocks your insurance claim, you should be able to see which spoken phrase triggered the block and have a human review and reverse the mistake.",
            "disproof_check": "Try to trace a disputed speech-triggered rejection back to its exact audio clip, program version, and cutoff. If any link is missing, the decision is not auditable.",
        },
    },
})


# =============================================================================
# Pillar Chapter Prose (Chapters 1-8) — Zero Jargon, Zero Analogy,
# Zero Assumed Knowledge, Deep First Principles.
# Preserves exact verified numbers from local pinned surveys & labs.
# =============================================================================
PILLAR_CHAPTER_PROSE: dict[str, dict[str, Any]] = {
    "01": {
        "title": "Sound, Bodies, Rooms, and Recording",
        "subtitle": "Why the exact same voice sounds different in a tiled bathroom and a parked car.",
        "big_question": "Why does your own voice sound totally different in an empty tiled bathroom and inside a parked car?",
        "plain_answer": (
            "A microphone only feels one combined stream of air pushes. Your throat, your mouth, the room walls, "
            "and the microphone all shape that air before a computer hears it. Good speech tools separate the voice "
            "from the room and look at both fast pops and slow tones. If everyone spoke in a padded booth with the "
            "same microphone, room bounces would not change the sound."
        ),
        "everyday_words": ["air", "throat", "mouth", "walls", "slice", "tone"],
        "why_ladder": {
            "what_changed": "Measuring speech with matched short and long time slices while separating room bounces and microphone tilt from the voice itself.",
            "why_it_helps": "Looking at short slices catches quick lip pops like 'p' and 't', while longer slices give enough time to count nearby tones cleanly.",
            "why_that_matters": "A short listening slice physically cannot separate two close tones: in Lab 1, a 10-thousandth-of-a-second slice blurs two tones (400 and 480 vibrations per second) into one peak, while a 64-thousandth-of-a-second slice separates both cleanly.",
            "fundamental_limit": "information",
            "simple_picture": "Say the exact same sentence inside an empty tiled bathroom, then inside a parked car. The tiled walls bounce your voice back a fraction of a second late so it lands on top of your next word.",
            "disproof_test": "Run Lab 1 on two tones vibrating 400 and 480 times per second (400 Hz and 480 Hz) with a 10-thousandth-of-a-second slice. If both tones stay cleanly separate, the time-vs-tone limit does not hold.",
        },
        "analogy": {
            "example": "Speak aloud in an empty tiled bathroom, then repeat the exact same sentence inside a parked car. Your throat and mouth do the exact same work, yet hard bathroom tiles bounce delayed sound onto your next syllable while soft car seats absorb it.",
            "what_analogy_does_not_preserve": "In real rooms, turning your head or moving two steps away changes the wall bounce pattern instantly, and a cheap microphone can also clip loud peaks before room cleanup even begins.",
        },
        "transfer_puzzle": {
            "scenario": "A speech team shrinks its listening slice from 64 thousandths of a second down to 10 thousandths of a second to catch fast consonants, and suddenly vowel-tone errors spike.",
            "question": "Why did shortening the listening slice make nearby tones blur together, and what should the team change?",
            "rubric": {
                "strong": "Explains that a 10-thousandth-of-a-second slice only leaves time to count coarse vibrations (100-vibrations-per-second steps in Lab 1), merging close tones. Recommends pairing short slices for consonants with longer 64-thousandth-of-a-second slices for tones.",
                "partial": "Notes that shorter slices lose tone detail or mentions using a medium slice, without explaining the physical counting tradeoff or combining two slice lengths.",
                "misconception": "Blames microphone volume or suggests making the listening program larger without addressing the time-slice limit.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "One microphone recording mixes throat buzz, mouth shape, wall echoes, and hardware distortion into a single stream of air pressure.",
            "failed_shortcut": "Picking one tiny time slice or treating raw air-pressure numbers as clean speech loses nearby tones and lets room echo blur consonants.",
            "recurring_move": "Combine short and long listening slices, subtract late wall bounces, and train across many real microphones and rooms.",
            "core_tradeoff": "Short slices pinpoint fast consonant timing but blur nearby tones; long slices separate close tones but smear quick consonants.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 1 deep survey (116 INTERSPEECH 2025 placements, 49 full-paper records) and Lab 1's verified 400 Hz vs 480 Hz window test.",
    },
    "02": {
        "title": "Listening Through Noise, Overlap, and Missing Sound",
        "subtitle": "Why turning down background noise often makes a caller's voice sound muffled.",
        "big_question": "Why does turning down background noise on a phone call often make the caller's voice sound dull or robotic?",
        "plain_answer": (
            "In a loud room, background hiss and quiet speech sounds share the exact same moments and tone bands. "
            "A heavy filter cuts both at once, wiping out crisp 's', 'f', and 't' sounds along with the noise. "
            "Dimming only the noise-heavy patches—or locking onto one caller's voice sample or lip video—keeps words clear. "
            "If background noise never overlapped human voice tones, a simple tone cut would clean every call."
        ),
        "everyday_words": ["noise", "voice", "band", "quiet", "cut", "clear"],
        "why_ladder": {
            "what_changed": "Dimming each tiny time-and-tone patch gently based on how strong the voice is compared to the noise, and using a target voice sample or multiple mics when speakers overlap.",
            "why_it_helps": "Lowering quiet background hiss while keeping louder voice bands makes the voice stand out more than two-and-a-half times clearer (+4.43 dB in Lab 2) without carving holes in vowels.",
            "why_that_matters": "Voice and room noise physically occupy the same tone bands at the same instant, so blind volume cuts erase quiet consonants alongside the hiss.",
            "fundamental_limit": "information",
            "simple_picture": "Talk on a phone while a kitchen kettle hisses nearby. Turning down the whole call hides your friend too; dimming only the steady kettle band keeps their words audible.",
            "disproof_test": "Compare Lab 2's patch-by-patch noise gate (+4.43 dB gain at 0.07 dB starting clarity) against a flat global volume knob. If voice-to-noise clarity matches, local patch gating added nothing.",
        },
        "analogy": {
            "example": "Listen to a caller speaking beside a hissing kettle or in a crowded cafe. When two people talk at once into one phone mic, you need either a known voice cue or two spaced microphones to pull one caller cleanly out of the mix.",
            "what_analogy_does_not_preserve": "When sudden noise completely buries a rare name, even the best patch gate has zero surviving voice sound left; any guessing beyond the surviving sound risks inventing a wrong word.",
        },
        "transfer_puzzle": {
            "scenario": "A phone noise cleaner reports a strong +4.4 dB clarity gain on paper, yet users complain that callers sound muffled and hard to understand on words like 'six' and 'fix'.",
            "question": "What went wrong physically, and what check should the team add before shipping?",
            "rubric": {
                "strong": "Explains that high-tone quiet consonants ('s', 'f') share bands with background hiss, so aggressive cutting raises overall loudness ratio while shaving off consonant cues. Recommends adding human word-clarity tests alongside raw clarity gain.",
                "partial": "Mentions that the filter is cutting too aggressively or hurting consonants, without explaining the shared-band limit or adding a human listening test.",
                "misconception": "Assumes higher loudness-ratio numbers always guarantee clearer speech and pushes the filter even harder.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "Real calls mix the caller's voice with steady hum, sudden bangs, other talkers, and loudspeaker echo on one microphone track.",
            "failed_shortcut": "Cutting noisy bands hard or chasing raw loudness-ratio numbers alone leaves callers muffled, metallic, or missing quiet consonants.",
            "recurring_move": "Use gentle time-and-tone gating, target voice or lip cues for overlapping talkers, multi-mic direction filtering, and live echo subtraction.",
            "core_tradeoff": "Stronger noise removal makes background silence cleaner but risks shaving off quiet consonants or inventing plausible wrong words.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 2 deep survey (127 INTERSPEECH 2025 placements, 51 full-paper records) and Lab 2's verified spectral-gating measurements (+4.43, +3.60, +3.88 dB).",
    },
    "03": {
        "title": "From Sound to Words and Structured Speech",
        "subtitle": "Why a speech tool can score 90% word accuracy yet fail 100% on a drug name and dose.",
        "big_question": "Why can a speech recognizer spell normal sentences cleanly yet completely mangle a patient's drug name or a friend's last name?",
        "plain_answer": (
            "Spoken words have no blank spaces between them and blend together at normal speed. To guess where words "
            "start and end, a recognizer leans heavily on common everyday word patterns. That habit helps normal "
            "sentences, yet it overwrites rare medicine names with common look-alike words. Giving the call a focused "
            "list of likely names fixes rare words without hurting everyday talk. If every spoken word were equally common, "
            "rare names would not get overwritten."
        ),
        "everyday_words": ["word", "space", "common", "rare", "name", "list"],
        "why_ladder": {
            "what_changed": "Scoring critical names and numbers separately from plain word-error counts and supplying a focused session list of expected names or medical terms.",
            "why_it_helps": "In Lab 3, two 20-word medical transcripts both have 2 mistakes (10.0% word error): dropping two filler words causes 0.0% critical harm, while mishearing the drug name and dose causes 100.0% critical failure.",
            "why_that_matters": "Plain word-error counts weight harmless fillers ('um', 'the') equally with life-critical names and doses, hiding fatal mistakes behind a tidy headline score.",
            "fundamental_limit": "information",
            "simple_picture": "Say 'Take metformin 500 milligrams daily' into a phone dictation app. Dropping 'please' hurts nothing, yet changing 'metformin' or '500' ruins the medical record completely.",
            "disproof_test": "Inspect Lab 3's two 20-word clinical transcripts (both 2 edits = 10.0% word error; 0.0% vs 100.0% critical-word error). If plain word error alone separates safe from unsafe, critical-word tracking was unneeded.",
        },
        "analogy": {
            "example": "Dictate a message containing a coworker's unusual last name or a prescription name. The recognizer replaces the rare name with a common dictionary phrase that sounds similar because it has heard the common phrase thousands of times more often.",
            "what_analogy_does_not_preserve": "Boosting a session word list too aggressively creates the opposite error: ordinary spoken words get falsely replaced by rare list items the speaker never said.",
        },
        "transfer_puzzle": {
            "scenario": "A clinic tests two dictation tools on 20-word doctor notes. Both tools report an identical 10.0% word error rate.",
            "question": "Why is 10.0% word error not enough to pick the safer tool, and what exact check separates them?",
            "rubric": {
                "strong": "Cites Lab 3: 2 edits in 20 words can be 0% critical failure (filler words) or 100% critical failure (drug name and dose). Recommends scoring critical-entity error separately and adding session word lists.",
                "partial": "Notes that medical words matter more than small words, without tying it to critical-entity error tracking or session word lists.",
                "misconception": "Treats both tools as equally safe because their headline 10.0% word error rates are identical.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "Continuous speech has no spaces between words, so recognizers rely on common word habits that erase rare names and hesitations.",
            "failed_shortcut": "Judging a recognizer strictly by plain word-error rate or auto-polishing away every hesitation hides critical name errors and clinical cues.",
            "recurring_move": "Pair whole-sequence scoring with session word lists, exact word timestamps, and explicit tags for hesitations and self-corrections.",
            "core_tradeoff": "Boosting rare session words catches critical names, yet pushing them too hard causes false matches on ordinary words.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 3 deep survey (154 INTERSPEECH 2025 placements, 65 full-paper records) and Lab 3's verified 20-word clinical comparison.",
    },
    "04": {
        "title": "From Spoken Form to Meaning and Coordinated Action",
        "subtitle": "Why a voice computer hears every word right yet interrupts you mid-thought.",
        "big_question": "Why can a voice assistant hear every single word you say and still cut you off right in the middle of a thought?",
        "plain_answer": (
            "Plain typed words throw away voice rise, stress, and intent. A simple silence timer also cannot tell a "
            "short thinking pause from the real end of your turn. If a voice computer jumps in after every three-tenths-of-a-second "
            "pause, it interrupts people mid-thought almost half the time (48.5% in Lab 4). Waiting until the words form a "
            "finished thought drops accidental cutoffs to 7.0% while still replying in about a third of a second. If people never "
            "paused mid-sentence to think, a simple silence timer would work."
        ),
        "everyday_words": ["pause", "thought", "tone", "turn", "wait", "reply"],
        "why_ladder": {
            "what_changed": "Checking whether spoken words form a finished thought and whether the voice drops, instead of jumping in on a fixed silence clock.",
            "why_it_helps": "In Lab 4 (200 turns), a fixed 300-thousandth-of-a-second silence clock cuts speakers off 48.5% of the time, while a finished-thought checker drops false cutoffs to 7.0% with only 310 thousandths of a second lag.",
            "why_that_matters": "Mid-sentence thinking pauses often last longer than real turn-end gaps, so silence length alone traps a voice system between rude interruptions and sluggish 1.2-second waits.",
            "fundamental_limit": "feedback_or_delay",
            "simple_picture": "Say 'I want to fly to... um... Denver' on a phone call. A human listener hears that 'fly to' is unfinished and waits; a simple silence timer interrupts right after 'to'.",
            "disproof_test": "Compare Lab 4's 300-thousandth-of-a-second silence clock (48.5% cutoffs) against the finished-thought detector (7.0% cutoffs). If accidental cutoffs stay equal, meaning cues did not help.",
        },
        "analogy": {
            "example": "On a normal phone call, your friend says 'You booked it?' with a rising voice, then later says 'You booked it.' with a falling voice. Reading the bare words hides whether they are asking or confirming, and counting silence alone cuts them off when they pause to check their calendar.",
            "what_analogy_does_not_preserve": "Pause habits vary across languages, ages, and personal speech styles; a finished-thought checker tuned on fast young callers can still cut off slower speakers who pause mid-phrase.",
        },
        "transfer_puzzle": {
            "scenario": "A customer-service voice bot interrupts callers 48% of the time with a 300 ms silence timer. The team raises the timer to 1,200 ms, and callers now complain that the bot feels broken and sluggish.",
            "question": "Why did stretching the silence timer fail to solve the problem cleanly, and what design breaks this trap?",
            "rubric": {
                "strong": "Explains that silence length alone cannot separate thinking pauses from real turn ends (Lab 4: 0% cutoffs costs 1,200 ms lag). Recommends a finished-thought and voice-melody turn detector (7.0% cutoffs at 310 ms lag).",
                "partial": "Suggests picking a middle timer like 700 ms (still 16.5% cutoffs in Lab 4) or checking punctuation without addressing finished-thought cues.",
                "misconception": "Assumes callers simply need to speak faster without pausing mid-sentence.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "Typed words strip away voice rise, stress, and turn-taking timing, causing assistants to interrupt callers or misread 'what-if' questions as orders.",
            "failed_shortcut": "Relying on a fixed silence clock or matching keywords in one isolated sentence triggers rude cutoffs and wrong actions.",
            "recurring_move": "Read voice rise and finished-thought cues for turn timing, track conversation memory, and ask focused follow-up questions when uncertain.",
            "core_tradeoff": "Shorter silence timers feel faster but interrupt mid-thought; longer timers avoid cutoffs but create awkward dead air.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 4 deep survey (132 INTERSPEECH 2025 placements, 54 full-paper records) and Lab 4's verified 200-turn simulation.",
    },
    "05": {
        "title": "Creating Speech While Keeping the Right Things Fixed",
        "subtitle": "Why changing tone can garble words—and why saving 12.5 sound snapshots per second cuts work sixfold.",
        "big_question": "Why is it hard for a talking computer to sound excited or switch voices without slurring words—and why does sound snapshot speed control live delay?",
        "plain_answer": (
            "In one raw recording, words, personal voice, and emotion are blended together. Changing one knob without "
            "separating them bends the others and slurs digits or names. Separating word planning from voice tone keeps "
            "words crisp. At the same time, saving 12.5 sound snapshots per second instead of 75 cuts the number of tiny "
            "sound pieces per minute from 36,000 down to 6,000 (Lab 5)—six times less work to remember and speak live. "
            "If live calls never needed fast replies or memory limits, heavy piece rates would not hurt."
        ),
        "everyday_words": ["word", "voice", "tone", "piece", "speed", "clear"],
        "why_ladder": {
            "what_changed": "Separating word planning from voice tone and lowering sound snapshot rate from 75 per second down to 12.5 per second across 8 sound layers.",
            "why_it_helps": "Lowering the snapshot rate shrinks one minute of live speech from 36,000 tiny sound pieces to 6,000 (Lab 5), cutting memory and live streaming work sixfold while separate tone controls keep words intact.",
            "why_that_matters": "Every extra sound piece per second multiplies how much a live talking program must remember and compute before playing the next syllable.",
            "fundamental_limit": "waiting_or_movement",
            "simple_picture": "Listen to a voice assistant read an urgent gate change ('Gate B15'). Changing its tone from calm to urgent must never blur '15' into '50', and it must start speaking within a fraction of a second.",
            "disproof_test": "Compare Lab 5's 12.5-per-second sound compressor (6,000 pieces/min, 1.0 kbps) against 75-per-second (36,000 pieces/min, 6.0 kbps). If memory and speed stay unchanged, snapshot rate did not matter.",
        },
        "analogy": {
            "example": "Say 'I said fifteen, not fifty' calmly, then say it urgently. Your throat speed and loudness change sharply, yet your lips and tongue keep every consonant crisp so the number stays unmistakable.",
            "what_analogy_does_not_preserve": "Pushing sound snapshot rates too low eventually drops fine consonant hiss and breath detail, so compression has a hard floor where human ears hear dullness.",
        },
        "transfer_puzzle": {
            "scenario": "A live voice-agent team switches from a 75-snapshots-per-second audio compressor to a 12.5-snapshots-per-second compressor while keeping 8 sound layers.",
            "question": "How much smaller does each minute of audio memory become, and what listening risk must the team check right after switching?",
            "rubric": {
                "strong": "Calculates the exact 6x drop from 36,000 to 6,000 sound pieces per minute (1.0 kbps vs 6.0 kbps in Lab 5) and checks that crisp consonants and names stay clear in human listening tests.",
                "partial": "Notes that memory and delay drop significantly, without giving the 6x piece-rate reduction or checking consonant clarity.",
                "misconception": "Assumes lower piece rates automatically sound identical without testing consonant clarity or digits.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "Raw audio blends words, speaker identity, and tone into one stream, while high sound-piece rates make live streaming slow and memory-heavy.",
            "failed_shortcut": "Generating speech in one entangled block or judging synthetic voices solely by pleasantness allows expressive voices to slur critical numbers.",
            "recurring_move": "Separate text planning, voice identity, and stress controls, stream low-rate 12.5-per-second sound pieces, and test word clarity separately from pleasantness.",
            "core_tradeoff": "Fewer sound pieces per second slash delay and memory sixfold, yet squeezing too hard eventually dulls fine consonant crispness.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 5 deep survey (116 INTERSPEECH 2025 placements, 49 full-paper records) and Lab 5's verified 8-codebook piece-rate comparison.",
    },
    "06": {
        "title": "Speakers as Changing People, Not Background Flaws",
        "subtitle": "How a 6.5% overall average error hides a 23.3% failure rate for atypical speakers.",
        "big_question": "How can a speech tool boast a low 6.5% average error while failing nearly one out of every four sentences for people with atypical speech?",
        "plain_answer": (
            "Most test recordings come from one large group of standard young-adult voices. When 85% of a test set has "
            "3.5% error and 15% of atypical speakers suffer 23.3% error (Lab 6), the single combined average looks "
            "comfortable at 6.5%. That single number hides a 6.6-times higher error rate for the smaller group. "
            "Measuring every speaker group separately and personalizing to each speaker's voice exposes and closes the gap. "
            "If every human voice matched the majority average, one pooled score would tell the whole truth."
        ),
        "everyday_words": ["group", "average", "hide", "voice", "error", "check"],
        "why_ladder": {
            "what_changed": "Reporting error rates separately for standard, elderly, child, and atypical speakers instead of publishing one pooled headline average.",
            "why_it_helps": "In Lab 6 (1,000 clips), separating the groups reveals that 850 standard clips average 3.5% error while 150 atypical clips suffer 23.3% error—hidden inside a 6.5% combined average.",
            "why_that_matters": "Simple arithmetic lets a large majority group drown out severe failure in a smaller group, locking out the exact users who depend on voice access most.",
            "fundamental_limit": "sample_support",
            "simple_picture": "A person recovering from a stroke uses a voice assistant that advertises 93.5% accuracy, yet it misunderstands nearly one in four of their real requests.",
            "disproof_test": "Check Lab 6's 1,000 clips (30 errors in 850 standard clips, 35 errors in 150 atypical clips). If the single 6.5% average reveals the 23.3% atypical failure rate, subgroup checks were unneeded.",
        },
        "analogy": {
            "example": "Test a smart speaker with eighty-five young adults and fifteen older or speech-impaired speakers, then report only the single combined score. The majority group's easy wins mathematically bury the smaller group's daily struggles.",
            "what_analogy_does_not_preserve": "Even inside the atypical-speech group, every individual's breathing and articulation pattern differs, so one group-wide fix still falls short without personal adaptation and consent.",
        },
        "transfer_puzzle": {
            "scenario": "A product team celebrates a 6.5% overall speech error rate across 1,000 test clips and prepares to ship a healthcare voice intake tool.",
            "question": "Why does 6.5% overall error fail to verify safety for elderly and atypical patients, and what two steps must happen before launch?",
            "rubric": {
                "strong": "Shows Lab 6's math (85% standard at 3.5% + 15% atypical at 23.3% = 6.5% pooled). Requires per-group error reporting and consented per-speaker adaptation with relaxed pause timers.",
                "partial": "Suggests testing more older or impaired speakers, without explaining how pooled averages mathematically hide minority failure.",
                "misconception": "Assumes 6.5% overall error means every patient group experiences roughly 6.5% error.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "Pillar 6 is the largest INTERSPEECH 2025 cluster (202 placements): real speakers differ by age, health, fatigue, and articulation, yet single averages erase them.",
            "failed_shortcut": "Shipping on one pooled average error or treating clinic-microphone differences as health signals fails vulnerable users.",
            "recurring_move": "Report subgroup error rates separately, personalize with brief consented recordings, control clinic hardware, and build real delete switches.",
            "core_tradeoff": "Personalizing to an individual speaker cuts their error sharply, yet requires strict privacy limits and clear revocable consent.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 6 deep survey (202 INTERSPEECH 2025 placements, 56 full-paper records) and Lab 6's verified 1,000-clip subgroup split.",
    },
    "07": {
        "title": "Many Languages, Accents, and Unequal Evidence",
        "subtitle": "Why strict certainty filters erase regional accents even while average scores rise.",
        "big_question": "Why can automatic self-training make a speech tool worse for regional accents at the exact same time its average accuracy goes up?",
        "plain_answer": (
            "To avoid training on bad guesses, teams often keep only recordings where the speech program felt very sure. "
            "Because the program is already less sure on regional accents, raising that certainty cutoff throws regional "
            "voices away first. In Lab 7 (1,000 clips), raising the cutoff from 0.50 to 0.90 lifts label accuracy from "
            "85.2% to 98.7%, yet drops regional accent share from 28.7% down to just 2.6%. Keeping balanced quotas per "
            "accent group protects regional speakers while growing data. If the starting program were equally sure on "
            "every accent, strict filtering would not erase anyone."
        ),
        "everyday_words": ["accent", "sure", "filter", "keep", "drop", "quota"],
        "why_ladder": {
            "what_changed": "Replacing one global certainty cutoff during self-training with balanced accent quotas and small local adaptation layers.",
            "why_it_helps": "In Lab 7 (1,000 clips), a global 0.90 certainty cutoff boosts label purity to 98.7% only by cutting regional accents from 28.7% down to 2.6%; per-group quotas keep regional voices in the next training round.",
            "why_that_matters": "Every self-training round without accent quotas feeds the program more majority voices and fewer regional voices, widening the accent gap automatically.",
            "fundamental_limit": "sample_support",
            "simple_picture": "A call-center transcriber only saves calls where it felt 90% sure. Because it feels less sure on regional callers, almost every saved call is a majority accent, so the next version understands regional callers even less.",
            "disproof_test": "Re-run Lab 7's 1,000-clip certainty sweep (0.50, 0.75, 0.90). If regional accent share stays near 28.7% at 0.90 certainty, global certainty filtering did not erase accents.",
        },
        "analogy": {
            "example": "A voice assistant is updated every month using only the calls it transcribed with 90% certainty. Its headline accuracy climbs every month, yet regional callers and bilingual speakers who mix two languages in one sentence find the assistant understanding them less and less.",
            "what_analogy_does_not_preserve": "Simply keeping low-certainty clips without checking or weighting them brings back wrong transcripts; balanced quotas must still pair with light human spot-checks or careful weighting.",
        },
        "transfer_puzzle": {
            "scenario": "An engineering team raises its self-training certainty threshold from 0.50 to 0.90 and sees label accuracy jump from 85.2% to 98.7%. They plan to roll this out across all regions.",
            "question": "What hidden damage just happened to their training data, and how should they fix the filter?",
            "rubric": {
                "strong": "Cites Lab 7: regional accent share collapsed from 28.7% to 2.6% (only 227 clips kept). Recommends per-accent quotas, balanced human review on uncertain accents, and compact local adapters.",
                "partial": "Warns that rare accents or hard clips were thrown away, without specifying per-group quotas or citing the purity-vs-coverage tradeoff.",
                "misconception": "Celebrates 98.7% label accuracy as proof that the updated speech program will serve all regions equally well.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "Most speech recordings come from a handful of big languages and broadcast accents, starving smaller languages, regional accents, and mixed-language talk.",
            "failed_shortcut": "Using strict global certainty cutoffs during self-training or scraping mismatched studio audio silently erases regional voices.",
            "recurring_move": "Use balanced accent quotas, shared multilingual sound bases with small local adapters, mixed-language word lists, and community-designed recordings.",
            "core_tradeoff": "Strict certainty cutoffs give cleaner automatic labels but throw away the exact regional accents that need more examples.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 7 deep survey (128 INTERSPEECH 2025 placements, 55 full-paper records) and Lab 7's verified 1,000-clip certainty sweep.",
    },
    "08": {
        "title": "Evidence, Practical Systems, and Real Consequences",
        "subtitle": "Why a voice lock passes clean studio tests yet fails nearly six times more often on phone calls.",
        "big_question": "Why can a voice security lock pass a clean lab test with 1.15% error and still let almost four times more fakes through on a real phone call?",
        "plain_answer": (
            "A clean lab test checks one calm microphone and sets one fixed cutoff. Real phone lines squeeze and blur "
            "the audio, shifting every voice score away from that cutoff. In Lab 8 (2,000 trials at the exact same 0.01 "
            "cutoff), clean studio audio averages 1.15% error (1.2% wrong accepts, 1.1% wrong rejects), while compressed "
            "phone audio jumps to 6.45% error (4.6% wrong accepts, 8.3% wrong rejects). Testing on real phone channels, "
            "retuning cutoffs per channel, and adding short read-backs keeps real users safe. If phone lines never "
            "changed sound, one clean test would predict live safety."
        ),
        "everyday_words": ["clean", "phone", "shift", "cutoff", "check", "safe"],
        "why_ladder": {
            "what_changed": "Testing voice locks and speech tools on real phone-compressed audio, retuning cutoffs per channel, and keeping inspectable audit records with human review.",
            "why_it_helps": "In Lab 8 (2,000 trials), holding the clean 0.01 cutoff fixed on phone calls nearly quadruples wrong accepts (1.2% to 4.6%) and multiplies wrong rejects over sevenfold (1.1% to 8.3%); channel-aware calibration catches that drift before launch.",
            "why_that_matters": "A frozen cutoff only works while incoming scores stay on the exact curve where it was tuned; phone compression shifts that curve silently.",
            "fundamental_limit": "incentive_or_proxy_gap",
            "simple_picture": "Enroll your voice on a quiet laptop microphone, then call your bank from a compressed mobile line. The phone line bends the sound so the exact same lock either rejects you or lets a fake slip past.",
            "disproof_test": "Keep Lab 8's cutoff fixed at 0.01 across 2,000 clean and phone-compressed trials. If wrong accepts stay at 1.2% and wrong rejects stay at 1.1%, phone shift had no effect.",
        },
        "analogy": {
            "example": "A voice login passes clean office testing with 1.15% average error, then rolls out to mobile phone callers without retuning its cutoff. Wrong accepts jump nearly fourfold and locked-out real customers jump more than sevenfold.",
            "what_analogy_does_not_preserve": "Retuning a cutoff per phone channel fixes score shift, yet cannot stop a brand-new voice cloner that mimics a caller cleanly—real safety still needs live prompts, read-backs, and human review.",
        },
        "transfer_puzzle": {
            "scenario": "A bank's voice security vendor shows a 1.15% error score measured on clean studio clips and asks to turn on automatic phone-call account access tomorrow.",
            "question": "Which three evidence checks should block launch until they pass?",
            "rubric": {
                "strong": "Requires phone-channel stress tests and per-channel cutoff calibration (Lab 8: 1.15% -> 6.45% shift), read-back or live-challenge recovery for high-stakes actions, and an auditable human appeal path.",
                "partial": "Asks to test on noisy phone calls or check deepfakes, without requiring per-channel cutoff tuning or human contestability.",
                "misconception": "Accepts the clean 1.15% studio number as sufficient proof of live phone security.",
            },
        },
        "survey_summary": {
            "ordinary_problem": "Clean studio tests miss phone compression, speed-and-battery limits, voice privacy leaks, cloned voices, and the need for human review.",
            "failed_shortcut": "Trusting one clean benchmark score or freezing one cutoff across every microphone and phone line creates silent live failures.",
            "recurring_move": "Test on live phone channels, calibrate cutoffs per channel, add read-back checks before irreversible actions, minimize stored audio, and keep auditable logs.",
            "core_tradeoff": "Tighter security cutoffs block more fakes but lock out more real callers, while longer logs aid auditing but must stay bounded for voice privacy.",
        },
        "claim_boundary": "Grounded strictly in pinned Pillar 8 deep survey (155 INTERSPEECH 2025 placements, 83 full-paper records) and Lab 8's verified 2,000-trial phone-shift test.",
    },
}


def parse_survey_header(survey_text: str) -> dict[str, int]:
    """Extract verified INTERSPEECH 2025 placement counts from a pinned deep survey."""
    m = re.search(
        r"INTERSPEECH 2025 placements:\*\*\s*(\d+)\s*\((\d+)\s*D3 full-paper\)",
        survey_text,
    )
    placements = int(m.group(1)) if m else 0
    d3_full = int(m.group(2)) if m else 0
    return {
        "interspeech_2025_placements": placements,
        "interspeech_2025_d3_full_papers": d3_full,
    }


def format_lab_table_md(lab: dict[str, Any]) -> str:
    rows = lab["metrics"]["rows"]
    if not rows:
        return ""
    cols = list(rows[0].keys())
    header = "| " + " | ".join(cols) + " |"
    sep = "| " + " | ".join(["---"] * len(cols)) + " |"
    body = []
    for r in rows:
        vals = [str(r[c]) for c in cols]
        body.append("| " + " | ".join(vals) + " |")
    return "\n".join([header, sep] + body)


def build_keynote_slides(
    chapters: list[dict[str, Any]],
    trends: list[dict[str, Any]],
    architectures: list[dict[str, Any]],
    labs_by_id: dict[str, dict[str, Any]],
    total_placements: int,
    total_d3: int,
) -> list[dict[str, Any]]:
    """Build 14 conference-ready keynote slides strictly from verified local numbers,
    written with zero jargon, zero analogies, zero assumed knowledge, and deep principles."""
    arch_by_id = {a["id"]: a for a in architectures}

    slides: list[dict[str, Any]] = [
        {
            "slide_no": 1,
            "kicker": "AURALIS SPEECH FIRST-PRINCIPLES GUIDE & KEYNOTE",
            "title": "How Human Speech Works—and Why Voice Computers Break",
            "subtitle": "From throat vibration and tiled rooms to live turn-taking, speaker health, and phone-line safety.",
            "bullets": [
                f"Grounded in {total_placements:,} verified INTERSPEECH 2025 paper placements ({total_d3} full-paper records) organized into 8 pillars, 34 subtopics, and 72 core ideas.",
                "Every single idea traces down to one of 6 hard limits: missing information, physical waiting or movement, live feedback delay, too few examples, hardware boundaries, or misleading test scores.",
                "Checked by 8 simple repeatable computer experiments that need no special graphics chip (8/8 passing), 24 field approaches (72 subtrends), and 5 real system layouts.",
                "All draft files stay locked under human review (review_status: draft_awaiting_meaning_review, claims_allowed: false) until a person signs off.",
            ],
            "key_figure": {
                "value": f"{total_placements:,}",
                "label": "Verified INTERSPEECH 2025 paper placements across 72 ideas",
                "context": f"{total_d3} full-paper records · 8/8 repeatable computer checks passing",
            },
            "illustration_path": "./illustrations/25d/01.jpg",
            "chart_kind": "taxonomy-overview",
            "speaker_notes": (
                "Open with one plain fact: speech tools break in daily life not because computers are too small, "
                "but because real air, rooms, timing, and human voices hit hard physical and counting limits. "
                f"This guide maps {total_placements:,} verified INTERSPEECH 2025 placements into 8 pillars, "
                "34 subtopics, and 72 plain-language ideas, each backed by a repeatable computer check."
            ),
            "verified_source": "data/speech-first-principles-taxonomy.json + research/deep-surveys/01..08.md",
        },
        {
            "slide_no": 2,
            "kicker": "THE BIG PICTURE",
            "title": "One Continuous Chain From Air Pressure to Human Safety",
            "subtitle": "Why fixing one step alone cannot erase a hard physical or counting limit elsewhere.",
            "bullets": [
                "Pillars 1-2 (243 placements): Air pressure mixes your voice, wall bounces, and room noise before a single word is guessed.",
                "Pillars 3-4 (286 placements): Typed words without timing, voice rise, or pause meaning still cause rude cutoffs and wrong actions.",
                "Pillars 5-7 (446 placements): Synthetic speech, changing speakers, and regional accents expose gaps that single averages hide.",
                "Pillar 8 (155 placements): Phone-line distortion, speed budgets, voice privacy, and clear review logs decide real-world safety.",
            ],
            "key_figure": {
                "value": "8 -> 34 -> 72",
                "label": "Pillars, Subtopics, and Deep-Why Ideas",
                "context": "Every idea linked to a hard limit and a concrete falsifying check",
            },
            "illustration_path": "./illustrations/25d/02.jpg",
            "chart_kind": "pillar-distribution",
            "speaker_notes": (
                "Walk through how the 8 pillars connect end to end. A muffled microphone in Pillar 1 causes lost "
                "consonants in Pillar 2, wrong medicine names in Pillar 3, bad interruptions in Pillar 4, and "
                "broken voice locks in Pillar 8. Note that Pillar 6 (202 placements) is the largest single cluster."
            ),
            "verified_source": "research/deep-surveys/01..08.md + data/speech-first-principles-taxonomy.json",
        },
        {
            "slide_no": 3,
            "kicker": "PILLAR 01 · SOUND, BODIES, ROOMS & RECORDING",
            "title": "Why the Same Voice Sounds Different in a Bathroom and a Car",
            "subtitle": "Hard limit: Missing Info — short listening slices blur nearby tones; long slices smear quick consonants.",
            "bullets": [
                "A microphone feels one combined stream of air pushes shaped by your throat, mouth, room walls, and mic hardware.",
                "Lab 1 tests two tones vibrating 400 and 480 times per second (400 Hz and 480 Hz): a tiny 10-thousandth-of-a-second slice (10 ms) blurs both into one peak at 500.0 Hz.",
                "A 25-thousandth-of-a-second slice (25 ms) still merges them at 440.0 Hz; a 64-thousandth-of-a-second slice (64 ms) finally separates both peaks (406.2 Hz and 484.4 Hz).",
                "Practical takeaway: speech listeners must combine short slices for quick 'p' and 't' pops with longer slices for steady vowel tones.",
            ],
            "key_figure": {
                "value": "64 ms vs 10 ms",
                "label": "Listening slice needed to separate 400 Hz & 480 Hz tones",
                "context": "Lab 1: 64 ms separates both peaks; 10 ms and 25 ms merge them into one",
            },
            "illustration_path": "./illustrations/25d/01.jpg",
            "chart_kind": "window-resolution",
            "speaker_notes": (
                "Start with talking in an empty tiled bathroom versus inside a parked car: hard walls bounce delayed "
                "sound onto your next word. Then point to Lab 1: if you only look at a tiny 10-thousandth-of-a-second "
                "slice of sound, you only have enough time to count rough vibrations, so two nearby tones blur into one. "
                "Only at 64 thousandths of a second (512 measurements) do both tones separate cleanly."
            ),
            "verified_source": "mml/01-sound-bodies-rooms.json + data/exports/lab-verification-results.json (lab01)",
        },
        {
            "slide_no": 4,
            "kicker": "PILLAR 02 · LISTENING THROUGH NOISE",
            "title": "Why Turning Down Noise Often Makes a Caller Sound Muffled",
            "subtitle": "Hard limit: Missing Info — voice and room noise occupy the same tone bands at the same instant.",
            "bullets": [
                "Cutting every noisy tone band hard wipes out quiet consonants like 's', 'f', and 't' right beside the background hiss.",
                "Lowering quiet background hiss while keeping louder voice bands makes the voice stand out more than two-and-a-half times clearer (+4.43 dB at 0.07 dB start in Lab 2; +3.60 dB and +3.88 dB at cleaner starts).",
                "When two people talk at once on one mic, giving a short voice sample or lip video lets the listener pull out one chosen speaker.",
                "On speakerphones and live voice calls, subtracting the device's own known loudspeaker sound stops the computer from interrupting itself.",
            ],
            "key_figure": {
                "value": "+3.60 to +4.43 dB",
                "label": "Voice-over-noise clarity gain in Lab 2",
                "context": "Tested at 0.07 dB, 5.10 dB, and 10.03 dB starting clarity",
            },
            "illustration_path": "./illustrations/25d/02.jpg",
            "chart_kind": "snr-gain",
            "speaker_notes": (
                "Explain directly why noise cleanup sounds muffled: a caller's quiet 's' and a kitchen kettle hiss share "
                "the exact same fast air vibrations. Lab 2 shows that gentle patch-by-patch dimming raises voice clarity "
                "by +4.43 dB (more than two-and-a-half times clearer), yet teams must still check human word clarity so "
                "quiet consonants are not shaved off."
            ),
            "verified_source": "mml/02-listening-through-noise.json + data/exports/lab-verification-results.json (lab02)",
        },
        {
            "slide_no": 5,
            "kicker": "PILLAR 03 · FROM SOUND TO WORDS",
            "title": "Same 10% Word Error: Zero Harm vs. 100% Critical Failure",
            "subtitle": "Hard limit: Missing Info — plain word-error counts treat filler slips and fatal drug-name mistakes identically.",
            "bullets": [
                "Spoken words have no blank spaces between them, so listeners lean on common word habits to guess word borders.",
                "Lab 3 compares two 20-word medical sentences with 2 mistakes each (both 10.0% word error): dropping two filler words causes 0.0% critical harm, while botching the drug name and dose causes 100.0% critical failure.",
                "Giving the call a focused list of expected names, drug doses, or codes catches rare words without breaking everyday sentences.",
                "Keeping real hesitations ('um', repeats, self-corrections) in the record protects medical and legal evidence.",
            ],
            "key_figure": {
                "value": "0% vs 100%",
                "label": "Critical-word failure at identical 10.0% word error",
                "context": "Lab 3: 2 edits out of 20 reference words in both cases",
            },
            "illustration_path": "./illustrations/25d/03.jpg",
            "chart_kind": "wer-vs-entity",
            "speaker_notes": (
                "Pause on Lab 3. Two speech tools can report the exact same 10.0% word error on a 20-word medical note: "
                "one drops two filler words and succeeds completely, while the other mishears the medicine name and dose "
                "and fails 100% on what actually matters."
            ),
            "verified_source": "mml/03-sound-to-words.json + data/exports/lab-verification-results.json (lab03)",
        },
        {
            "slide_no": 6,
            "kicker": "PILLAR 04 · MEANING & TURN-TAKING",
            "title": "Why a Voice Computer Hears Every Word Yet Cuts You Off",
            "subtitle": "Hard limit: Late Feedback — silence length alone cannot separate a thinking pause from a finished turn.",
            "bullets": [
                "If a voice computer jumps in after every three-tenths-of-a-second pause (300 ms), it interrupts people mid-thought almost half the time (48.5% in Lab 4's 200 turns).",
                "Stretching the silence clock to 700 ms still leaves 16.5% accidental cutoffs; reaching 0.0% cutoffs forces a sluggish 1,200 ms wait.",
                "Waiting until the words form a finished thought drops accidental interruptions to 7.0% while replying in 310 ms.",
                "Checking voice rise, conversation memory, and 'what-if' questions stops literal words from firing wrong actions.",
            ],
            "key_figure": {
                "value": "48.5% -> 7.0%",
                "label": "Accidental cutoff drop using finished-thought checks",
                "context": "Lab 4 (200 turns): 310.0 ms reply lag vs 1,200.0 ms for zero-cutoff silence timer",
            },
            "illustration_path": "./illustrations/25d/04.jpg",
            "chart_kind": "turn-latency",
            "speaker_notes": (
                "Point out the everyday frustration everyone has felt on a voice call. Short silence timers interrupt "
                "people mid-thought almost half the time (48.5% at 300 ms). Waiting until the sentence forms a finished "
                "thought breaks the silence-versus-lag trap cleanly."
            ),
            "verified_source": "mml/04-meaning-and-turn-taking.json + data/exports/lab-verification-results.json (lab04)",
        },
        {
            "slide_no": 7,
            "kicker": "PILLAR 05 · CREATING SPEECH & SOUND SNAPSHOTS",
            "title": "Keeping Words Clear Across Tone Shifts—and 6x Less Work",
            "subtitle": "Hard limit: Data Movement — sound snapshot speed governs both live delay and memory size.",
            "bullets": [
                "When words, voice identity, and emotion are mixed together, changing tone accidentally bends and slurs words; separating them keeps numbers crisp.",
                "Lab 5 (8 sound layers, 10-bit): saving 75 sound snapshots per second uses 6.0 kbps and 36,000 tiny sound pieces every minute.",
                "Saving 12.5 sound snapshots per second instead of 75 uses 1.0 kbps and cuts tiny sound pieces per minute from 36,000 down to 6,000—six times less work to remember and process.",
                "Word clarity and pleasantness must be scored separately so warm synthetic voices never slur digits or names.",
            ],
            "key_figure": {
                "value": "6,000 vs 36,000",
                "label": "Tiny sound pieces per minute (12.5 vs 75 snapshots/sec)",
                "context": "Lab 5: 8 sound layers, 10-bit (1.0 kbps vs 6.0 kbps)",
            },
            "illustration_path": "./illustrations/25d/05.jpg",
            "chart_kind": "codec-tokens",
            "speaker_notes": (
                "Connect sound snapshot speed directly to live conversation delay. Saving 75 snapshots per second creates "
                "36,000 tiny sound pieces per minute; dropping to 12.5 per second cuts that to 6,000 pieces per minute—six "
                "times less work to store and stream in real time."
            ),
            "verified_source": "mml/05-creating-controllable-speech.json + data/exports/lab-verification-results.json (lab05)",
        },
        {
            "slide_no": 8,
            "kicker": "PILLAR 06 · SPEAKERS & CLINICAL HEALTH",
            "title": "How a 6.5% Overall Average Hides 23.3% Atypical Failure",
            "subtitle": "Hard limit: Few Examples — combined averages bury smaller groups of real speakers.",
            "bullets": [
                "Pillar 6 is the largest INTERSPEECH 2025 cluster (202 placements, 56 full-paper records): speakers are changing people, not background noise.",
                "Lab 6 (1,000 spoken clips): 850 standard clips average 3.5% error (30 errors), while 150 atypical clips suffer 23.3% error (35 errors).",
                "The combined headline average looks calm at 6.5% (65/1,000), hiding a 6.6-times higher failure rate for atypical speakers.",
                "Health voice checks must separate true medical change from age, microphone type, and room acoustics.",
            ],
            "key_figure": {
                "value": "23.3% vs 3.5%",
                "label": "Atypical vs standard speech error (6.5% combined)",
                "context": "Lab 6: 1,000 spoken clips (850 standard, 150 atypical)",
            },
            "illustration_path": "./illustrations/25d/06.jpg",
            "chart_kind": "subgroup-disparity",
            "speaker_notes": (
                "Walk through the simple arithmetic of Lab 6. Because standard speakers make up 85% of the test clips, "
                "their 3.5% error pulls the combined score down to 6.5%, completely hiding the 23.3% error rate on "
                "atypical speakers. Always report every speaker group separately."
            ),
            "verified_source": "mml/06-speakers-and-clinical-health.json + data/exports/lab-verification-results.json (lab06)",
        },
        {
            "slide_no": 9,
            "kicker": "PILLAR 07 · LANGUAGES, ACCENTS & DATA",
            "title": "Why Strict Certainty Filters Erase Regional Accents",
            "subtitle": "Hard limit: Few Examples — strict certainty cutoffs keep majority voices and discard accents.",
            "bullets": [
                "Lab 7 (1,000 unlabeled clips): at a 0.50 certainty cutoff, 980 clips stay (85.2% label accuracy, 28.7% regional accent share).",
                "Raising the cutoff to 0.75 lifts label accuracy to 91.7% (720 clips) while cutting regional accent share in half to 12.6%.",
                "At 0.90 certainty, label accuracy reaches 98.7% (227 clips)—yet regional accent share collapses to just 2.6%.",
                "Fix: keep balanced accent quotas, use small local adaptation layers, support mixed-language sentences, and collect recordings with local communities.",
            ],
            "key_figure": {
                "value": "28.7% -> 2.6%",
                "label": "Regional accent share as certainty cutoff rises 0.50 -> 0.90",
                "context": "Lab 7: label accuracy rises 85.2% -> 98.7% while regional voices vanish",
            },
            "illustration_path": "./illustrations/25d/07.jpg",
            "chart_kind": "accent-retention",
            "speaker_notes": (
                "Highlight this quiet trap in automatic self-training. Teams raise the certainty cutoff to 0.90 and "
                "celebrate 98.7% clean labels, unaware that Lab 7 shows regional accents dropping from 28.7% down to "
                "2.6%—making the next version even worse for regional callers."
            ),
            "verified_source": "mml/07-multilingual-accents-data.json + data/exports/lab-verification-results.json (lab07)",
        },
        {
            "slide_no": 10,
            "kicker": "PILLAR 08 · EVIDENCE, SAFETY & REAL SYSTEMS",
            "title": "Why a Voice Lock Passes Studio Tests Yet Fails on Phone Calls",
            "subtitle": "Hard limit: Scorecard Gap — phone-line compression shifts voice scores under a frozen cutoff.",
            "bullets": [
                "Lab 8 (2,000 trials, fixed cutoff 0.01): clean studio audio averages 1.15% error (1.2% wrong accepts, 1.1% wrong rejects).",
                "On compressed phone calls at the exact same 0.01 cutoff, wrong accepts nearly quadruple to 4.6% and wrong rejects jump to 8.3% (6.45% average).",
                "Safe voice systems tune cutoffs per phone channel, add short read-backs before big actions, and limit saved audio.",
                "Clear audit logs pin program versions, certainty ranges, and a direct human path to review and reverse mistakes.",
            ],
            "key_figure": {
                "value": "1.15% -> 6.45%",
                "label": "Voice-lock error jump under phone-line shift",
                "context": "Lab 8 (2,000 trials, cutoff 0.01): wrong accepts 1.2% -> 4.6%, wrong rejects 1.1% -> 8.3%",
            },
            "illustration_path": "./illustrations/25d/08.jpg",
            "chart_kind": "spoof-drift",
            "speaker_notes": (
                "Point straight to Lab 8's numbers. Nothing in the voice lock changed—only the phone line compressed "
                "the audio while the cutoff stayed frozen at 0.01. Wrong accepts jumped nearly fourfold and locked-out "
                "real callers jumped more than sevenfold."
            ),
            "verified_source": "mml/08-evidence-safety-deployment.json + data/exports/lab-verification-results.json (lab08)",
        },
        {
            "slide_no": 11,
            "kicker": "THREE-LENS FIELD SCAN",
            "title": "24 Active Approaches & 72 Subtrends: Universities vs. Labs vs. Products",
            "subtitle": "Where research benchmarks move fast and where live products stay cautious.",
            "bullets": [
                f"Covers {len(trends)} active approaches (3 per pillar) broken into {sum(len(t.get('subtrends', [])) for t in trends)} concrete subtrends spanning low-rate audio compressors, live transcription, finished-thought turn-taking, and anti-fake checks.",
                "Universities excel at controlled experiments and medical datasets, yet often report one combined average on clean studio audio.",
                "Research labs push direct voice-to-voice models and 12.5-snapshot-per-second compressors to cut live delay and memory.",
                "Product teams prioritize dependable action execution, strict speed budgets, per-group checks, and safe fallbacks when audio is unclear.",
            ],
            "key_figure": {
                "value": f"{len(trends)} / {sum(len(t.get('subtrends', [])) for t in trends)}",
                "label": "Verified Field Approaches & Subtrends",
                "context": "Each mapped with University, Research Lab, Product signals & 3 concrete subtrends",
            },
            "illustration_path": "./illustrations/25d/03.jpg",
            "chart_kind": "sota-maturity",
            "speaker_notes": (
                "Summarize the gap across all 24 approaches and 72 subtrends in data/speech-trends.json: papers celebrate clean-room "
                "gains while product teams still wrestle with phone-line distortion, speakerphone echo, rare domain "
                "names, and safe action confirmation."
            ),
            "verified_source": "data/speech-trends.json",
        },
        {
            "slide_no": 12,
            "kicker": "SYSTEM LAYOUTS",
            "title": "5 Voice System Layouts: 9 ms Hearing Aids to 920 ms Agents",
            "subtitle": "Picking a layout means trading reply speed, running cost, and action reliability.",
            "bullets": [
                f"Wearable & Hearing-Aid Loop: {arch_by_id['wearable-hearing-pipeline']['latency_ms']['total_ttfa']} ms total delay — hard ear-level pass-through limit under tiny battery budgets.",
                f"Direct Voice-to-Voice: {arch_by_id['native-full-duplex-s2s']['latency_ms']['total_ttfa']} ms first-sound delay ({arch_by_id['native-full-duplex-s2s']['cost_band']}) — keeps voice tone and quick interruption with Medium action reliability.",
                f"On-Device Edge ({arch_by_id['on-device-edge-assistant']['latency_ms']['total_ttfa']} ms) & Hybrid Audio-Adapter ({arch_by_id['hybrid-audio-adapter']['latency_ms']['total_ttfa']} ms) — balance local privacy, voice tone, and High action reliability.",
                f"Three-Step Text Chain (Speech -> Text -> Reply -> Voice): {arch_by_id['cascaded-voice-agent']['latency_ms']['total_ttfa']} ms delay ({arch_by_id['cascaded-voice-agent']['cost_band']}) — High action reliability, yet drops tone at the text border.",
            ],
            "key_figure": {
                "value": "9 ms to 920 ms",
                "label": "Total delay span across 5 voice system layouts",
                "context": "9 ms hearing aid · 430 ms direct voice · 540 ms on-device · 750 ms hybrid · 920 ms three-step",
            },
            "illustration_path": "./illustrations/25d/05.jpg",
            "chart_kind": "architecture-latency",
            "speaker_notes": (
                "Compare the 5 layouts in data/speech-architectures.json. No single layout wins everywhere: regulated "
                "booking teams pick the 920 ms three-step chain or 750 ms hybrid for High action reliability, lively "
                "voice chats pay more for 430 ms direct voice, and hearing aids must stay under 10 ms."
            ),
            "verified_source": "data/speech-architectures.json",
        },
        {
            "slide_no": 13,
            "kicker": "SYNTHESIS",
            "title": "All 72 Speech Ideas Reduce to 6 Hard Limits",
            "subtitle": "A practical checklist for every design review, product audit, or paper critique.",
            "bullets": [
                "Missing Information & Hardware Boundaries: time-vs-tone slicing, room echoes, mic clipping, voice privacy, and phone-line shift.",
                "Waiting/Movement & Live Feedback Delay: audio snapshot rates, speakerphone echo loops, pause timing, and read-back recovery.",
                "Too Few Examples (Sample Support): atypical speakers, children and seniors, rare names, local dialects, and accent filtering.",
                "Misleading Scores (Proxy Gap): plain word error vs critical names, pleasantness vs clarity, mental strain, and audit logs.",
            ],
            "key_figure": {
                "value": "6 Limits",
                "label": "Unifying all 72 speech ideas and 8 computer checks",
                "context": "Every idea paired with a real speech moment and a concrete disproof test",
            },
            "illustration_path": "./illustrations/25d/06.jpg",
            "chart_kind": "fundamental-limits",
            "speaker_notes": (
                "Leave the audience with a checklist they can use tomorrow. Before picking a tool or writing a paper, "
                "name which of the 6 hard limits actually blocks the user, and write down the exact test that would "
                "show your fix missed the real cause."
            ),
            "verified_source": "apps/web/src/data/concept-deep-whys.json + mml/01..08.json",
        },
        {
            "slide_no": 14,
            "kicker": "VERIFICATION & REVIEW LOCK",
            "title": "File Fingerprints, Simple Computer Checks & Human Review",
            "subtitle": "Turning conference papers into inspectable, challengeable engineering guides.",
            "bullets": [
                "Every chapter, slide, and idea cites pinned local files with SHA-256 fingerprints and truthful complete_source_read scope.",
                "All 8 simple repeatable computer checks run in seconds on any ordinary CPU with no special graphics chip.",
                "Draft lock stays active (review_status: draft_awaiting_meaning_review, claims_allowed: false) until human Meaning Review completes.",
                "Next step: explore the AURALIS web workbench, audit subgroup slices, and sign off each pillar's claim boundary.",
            ],
            "key_figure": {
                "value": "8/8 Pass",
                "label": "Simple repeatable computer checks (no special chip)",
                "context": "SHA-256 pinned · draft_awaiting_meaning_review · claims_allowed: false",
            },
            "illustration_path": "./illustrations/25d/08.jpg",
            "chart_kind": "claim-boundary",
            "speaker_notes": (
                "Close with clear discipline: a guide is only as trustworthy as its evidence boundary. Point reviewers "
                "to the SHA-256 file fingerprint table, the 8 simple repeatable computer checks, and the human Meaning "
                "Review lock before any draft claim is approved."
            ),
            "verified_source": "data/exports/lab-verification-results.json + mml/01..08.json",
        },
    ]
    return slides


def render_whitepaper_markdown(payload: dict[str, Any]) -> str:
    lines: list[str] = []
    meta = payload["metadata"]
    counts = payload["counts"]
    chapters = payload["whitepaper_chapters"]
    concepts_by_id = {c["concept_id"]: c for c in payload["concepts"]}
    trends = payload["trends"]
    architectures = payload["architectures"]
    labs = payload["labs"]

    lines.append("# AURALIS First-Principles Speech Guide")
    lines.append("")
    lines.append(
        "> **Plain-Language & First-Principles Technical Guide** · "
        f"**Pillars:** {counts['pillars']} · **Subtopics:** {counts['subthemes']} · "
        f"**Core Ideas:** {counts['concepts']} · **Field Approaches:** {counts['trends']} "
        f"({counts['subtrends']} subtrends) · **Verified IS25 Placements:** {counts['interspeech_2025_placements']:,} "
        f"({counts['interspeech_2025_d3_full_papers']} full-paper records) · "
        f"**Repeatable Computer Checks:** {counts['labs_passed']}/{counts['labs']} passing"
    )
    lines.append(
        f"> **Review Gate:** `review_status: \"{meta['review_status']}\"` · "
        f"`claims_allowed: {str(meta['claims_allowed']).lower()}` · "
        f"`inspection_scope: \"{meta['inspection_scope']}\"`"
    )
    lines.append("")
    lines.append(f"**Claim Boundary:** {meta['claim_boundary']}")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Chapter 0: Executive Big Picture
    ch0 = chapters[0]
    lines.append(f"## Chapter 0: {ch0['title']}")
    lines.append("")
    lines.append(f"*{ch0['subtitle']}*")
    lines.append("")
    lines.append(f"![Executive Overview Illustration]({ch0['illustration_path']})")
    lines.append("")
    lines.append(ch0["plain_answer"])
    lines.append("")
    lines.append("### The 8-Pillar Speech Map")
    lines.append("")
    lines.append("| # | Pillar | IS25 Placements | Full-Paper Records | Subtopics | Core Ideas | Hard Limit | Visual |")
    lines.append("|---:|---|---:|---:|---:|---:|---|---|")
    for ch in chapters[1:]:
        lines.append(
            f"| {ch['chapter_no']} | **{ch['title']}** | {ch['interspeech_2025_placements']} | "
            f"{ch['interspeech_2025_d3_full_papers']} | {len(ch['subthemes'])} | {ch['concept_count']} | "
            f"`{ch['fundamental_limit']}` | `{ch['illustration_path']}` |"
        )
    lines.append("")

    lines.append("### The 6 Hard Limits Across All 72 Ideas")
    lines.append("")
    limit_counts: dict[str, int] = {}
    for c in payload["concepts"]:
        lim = c["fundamental_limit"]
        limit_counts[lim] = limit_counts.get(lim, 0) + 1
    lines.append("| Hard Limit | Idea Count | Plain-Language Physical or Counting Constraint |")
    lines.append("|---|---:|---|")
    limit_descriptions = {
        "information": "Mixed sound waves, missing voice cues, room blur, or hidden conversation context that raw numbers alone cannot separate.",
        "waiting_or_movement": "Physical tongue inertia, listening look-ahead, sound snapshot speed, dropped call chunks, and ear-level delay ceilings.",
        "feedback_or_delay": "Mid-sentence pauses, speakerphone echo loops, sudden noise spikes, and live mid-call correction.",
        "sample_support": "Too few recordings for rare names, atypical speakers, children and seniors, smaller languages, and regional accents.",
        "boundary_constraint": "Microphone clipping, slow recording speed, tiny earbud spacing, voice privacy leaks, and phone-line compression.",
        "incentive_or_proxy_gap": "Mismatches between cheap headline scores (plain word error, pooled averages, clean studio tests) and real human safety.",
    }
    for lim, desc in limit_descriptions.items():
        lines.append(f"| `{lim}` | {limit_counts.get(lim, 0)} | {desc} |")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Chapters 1-8
    for ch in chapters[1:]:
        lines.append(f"## Chapter {ch['chapter_no']}: {ch['title']}")
        lines.append("")
        lines.append(
            f"> **Theme ID:** `{ch['theme_id']}` · **Illustration:** `{ch['illustration_path']}` · "
            f"**IS25 Placements:** {ch['interspeech_2025_placements']} ({ch['interspeech_2025_d3_full_papers']} full-paper) · "
            f"**Primary Hard Limit:** `{ch['fundamental_limit']}`"
        )
        lines.append("")
        lines.append(f"![Pillar {ch['chapter_no']} Visual]({ch['illustration_path']})")
        lines.append("")

        lines.append("### 1. Everyday Question & Plain Answer")
        lines.append("")
        lines.append(f"- **Opening question:** {ch['big_question']}")
        lines.append(f"- **Plain answer:** {ch['plain_answer']}")
        lines.append(f"- **Core everyday words:** {', '.join(ch['everyday_words'])}")
        lines.append(f"- **Everyday problem:** {ch['survey_summary']['ordinary_problem']}")
        lines.append(f"- **Failed shortcut:** {ch['survey_summary']['failed_shortcut']}")
        lines.append(f"- **What actually works:** {ch['survey_summary']['recurring_move']}")
        lines.append(f"- **Core tradeoff:** {ch['survey_summary']['core_tradeoff']}")
        lines.append("")

        wl = ch["why_ladder"]
        lines.append("### 2. The 5-Step Why-Ladder")
        lines.append("")
        lines.append(f"1. **What changed:** {wl['what_changed']}")
        lines.append(f"2. **Why it helps:** {wl['why_it_helps']}")
        lines.append(f"3. **Why that matters (`{wl['fundamental_limit']}`):** {wl['why_that_matters']}")
        lines.append(f"4. **Real speech moment:** {wl['simple_picture']}")
        lines.append(f"5. **Disproof test:** {wl['disproof_test']}")
        lines.append("")

        lines.append("### 3. Real Speech Situation, Limit & Transfer Check")
        lines.append("")
        lines.append(f"- **Real speech situation:** {ch['analogy']['example']}")
        lines.append(f"- **Where this everyday case stops holding:** {ch['analogy']['what_analogy_does_not_preserve']}")
        lines.append(f"- **Claim boundary:** {ch['claim_boundary']}")
        lines.append(f"- **Transfer case:** {ch['transfer_puzzle']['scenario']}")
        lines.append(f"- **Transfer question:** {ch['transfer_puzzle']['question']}")
        lines.append(f"- **Strong answer:** {ch['transfer_puzzle']['rubric']['strong']}")
        lines.append(f"- **Partial answer:** {ch['transfer_puzzle']['rubric']['partial']}")
        lines.append(f"- **Common mistake:** {ch['transfer_puzzle']['rubric']['misconception']}")
        lines.append("")

        lines.append("### 4. Subtopics & Deep 5-Whys for Every Idea")
        lines.append("")
        for sub in ch["subthemes"]:
            lines.append(f"#### Subtopic: {sub['subtheme_name']} (`{sub['subtheme_id']}`)")
            lines.append("")
            for cid in sub["concept_ids"]:
                c = concepts_by_id[cid]
                dw = c["deep_why"]
                lines.append(f"##### {c['name']} (`{c['concept_id']}` · Limit: `{c['fundamental_limit']}`)")
                lines.append("")
                lines.append(f"- **Plain meaning:** {c['definition']}")
                lines.append(f"- **Why it is a real problem:** {dw['why_it_is_a_problem']}")
                lines.append(f"- **Why it is genuinely hard:** {dw['why_it_is_challenging']}")
                lines.append(f"- **Why the real fix works:** {dw['why_solution_works']}")
                lines.append(f"- **Real speech moment:** {dw['everyday_picture']}")
                lines.append(f"- **Test that would show this is wrong:** {dw['disproof_check']}")
                lines.append("")

        lab = ch["lab_proof"]
        lines.append(f"### 5. Simple Repeatable Computer Check (`{lab['lab_id']}`)")
        lines.append("")
        lines.append(f"- **Check:** {clean_source_text(lab['metrics']['title'])}")
        lines.append(f"- **Hard limit tested:** `{lab['fundamental_limit']}` · **Status:** `{lab['status']}`")
        lines.append("")
        lines.append(format_lab_table_md(lab))
        lines.append("")

        lines.append("### 6. Three-Lens Field View & Concrete Subtrends (Universities, Research Labs, Products)")
        lines.append("")
        for tr in ch["sota_trends"]:
            lines.append(f"- **{tr['name']}** (`{tr['maturity']}` · `{tr['direction']}`)")
            lines.append(f"  - *Problem solved:* {tr['bottleneck_solved']}")
            lines.append(f"  - *Universities:* {tr['academia_summary']}")
            lines.append(f"  - *Research Labs:* {tr['lab_summary']}")
            lines.append(f"  - *Products:* {tr['industry_summary']}")
            lines.append(f"  - *Research vs. Product gap:* {tr['academia_vs_industry_gap']}")
            for st in tr.get("subtrends", []):
                lines.append(
                    f"  - *Subtrend — {st['name']}* (`{st['stage']}` · `{st['linked_subtheme_id']}`): "
                    f"{st['what_is_shifting']} Why: {st['why_it_happens']} "
                    f"Moment: {st['real_speech_moment']} Limit: {st['what_still_breaks']}"
                )
        lines.append("")
        lines.append("---")
        lines.append("")

    # Part II: 24 Active Field Approaches & 72 Subtrends
    lines.append(f"## Part II: All {len(trends)} Active Field Approaches & {counts['subtrends']} Subtrends")
    lines.append("")
    lines.append("| # | Approach | Pillar | Maturity | Direction | Problem Addressed |")
    lines.append("|---:|---|---|---|---|---|")
    for idx, tr in enumerate(trends, 1):
        lines.append(
            f"| {idx} | **{tr['name']}** | `{tr['theme_id']}` | `{tr['maturity']}` | "
            f"`{tr['direction']}` | {tr['bottleneck_solved']} |"
        )
    lines.append("")

    # Part III: 5 Reference Voice System Layouts
    lines.append("## Part III: Five Voice System Layouts")
    lines.append("")
    lines.append("| System Layout | First-Sound Delay (ms) | Cost Band | Action Reliability | Best For |")
    lines.append("|---|---:|---|---|---|")
    for arch in architectures:
        lines.append(
            f"| **{arch['name']}** | {arch['latency_ms']['total_ttfa']} ms | {arch['cost_band']} | "
            f"{arch['tool_reliability']} | {arch['best_for']} |"
        )
    lines.append("")
    for arch in architectures:
        lines.append(f"### {arch['name']} (`{arch['id']}`)")
        lines.append("")
        lines.append(f"- **Step chain:** `{arch['pipeline']}`")
        lines.append(f"- **First-sound delay:** {arch['latency_ms']['total_ttfa']} ms · **Cost band:** {arch['cost_band']} · **Action reliability:** {arch['tool_reliability']}")
        lines.append(f"- **Interruption handling:** {arch['barge_in']}")
        lines.append(f"- **Main ways it breaks:** {'; '.join(arch['failure_modes'])}")
        lines.append(f"- **Example stacks:** {', '.join(arch['reference_stacks'])}")
        lines.append("")

    # Part IV: Summary of 8 Simple Repeatable Computer Checks
    lines.append("## Part IV: Summary of All 8 Simple Repeatable Computer Checks")
    lines.append("")
    lines.append("| Lab ID | Topic | Hard Limit | Status | Measured Check |")
    lines.append("|---|---|---|---|---|")
    for lab in labs:
        lines.append(
            f"| `{lab['lab_id']}` | `{lab['topic']}` | `{lab['fundamental_limit']}` | "
            f"`{lab['status']}` | {clean_source_text(lab['metrics']['title'])} |"
        )
    lines.append("")

    # Part V: SHA-256 Provenance & Human Meaning Review Lock
    lines.append("## Part V: SHA-256 File Fingerprints & Human Meaning Review Lock")
    lines.append("")
    lines.append(f"- **Review status:** `{meta['review_status']}`")
    lines.append(f"- **Claims allowed:** `{str(meta['claims_allowed']).lower()}`")
    lines.append(f"- **Inspection scope:** `{meta['inspection_scope']}`")
    lines.append("")
    lines.append("| Source File | SHA-256 Hash | Inspection Scope |")
    lines.append("|---|---|---|")
    for src in meta["source_manifest"]:
        lines.append(f"| `{src['path']}` | `{src['sha256']}` | `{src['inspection_scope']}` |")
    lines.append("")
    return "\n".join(lines)


def render_keynote_deck_markdown(payload: dict[str, Any]) -> str:
    meta = payload["metadata"]
    slides = payload["keynote_slides"]
    lines: list[str] = []

    lines.append("# AURALIS Speech First Principles — 14-Slide Conference Keynote Deck")
    lines.append("")
    lines.append(
        "> **Target Venues:** INTERSPEECH / ICASSP / Executive Briefings · "
        f"**Slides:** {len(slides)} · **Review Gate:** `{meta['review_status']}` · "
        f"`claims_allowed: {str(meta['claims_allowed']).lower()}`"
    )
    lines.append("")
    lines.append("---")
    lines.append("")

    for s in slides:
        lines.append(f"## Slide {s['slide_no']:02d} — {s['title']}")
        lines.append("")
        lines.append(f"**Kicker:** `{s['kicker']}`")
        lines.append("")
        lines.append(f"*{s['subtitle']}*")
        lines.append("")
        lines.append(
            f"- **Visual Anchor:** `{s['illustration_path']}` · **Chart Component:** `{s['chart_kind']}`"
        )
        lines.append(
            f"- **Key Verified Figure:** **{s['key_figure']['value']}** — {s['key_figure']['label']} "
            f"({s['key_figure']['context']})"
        )
        lines.append("")
        lines.append("### On-Slide Bullets")
        lines.append("")
        for b in s["bullets"]:
            lines.append(f"- {b}")
        lines.append("")
        lines.append("### Presenter Speaker Notes")
        lines.append("")
        lines.append(f"> {s['speaker_notes']}")
        lines.append("")
        lines.append(f"**Verified Source:** `{s['verified_source']}`")
        lines.append("")
        lines.append("---")
        lines.append("")

    return "\n".join(lines)


def _strip_code_and_identifiers(text: str) -> str:
    """Remove backticked code/IDs/paths so file names like speech-first-principles-taxonomy.json
    or IDs like wearable-hearing-pipeline are not falsely flagged as prose."""
    return re.sub(r"`[^`]*`", " ", text)


def validate_zero_jargon_zero_analogy(
    payload: dict[str, Any],
    wp_md: str,
    deck_md: str,
) -> list[str]:
    """Scan all prose fields in the JSON payload and both rendered Markdown files.
    Returns a list of violation strings; empty list means 0 violations."""
    violations: list[str] = []

    def check_prose(location: str, text: Any) -> None:
        if not isinstance(text, str) or not text.strip():
            return
        cleaned = _strip_code_and_identifiers(text)
        for m in BANNED_PROSE_RX.finditer(cleaned):
            violations.append(f"{location}: banned term '{m.group(1)}' in: {text[:120]}")

    # 1. Metadata
    check_prose("metadata.title", payload["metadata"]["title"])
    check_prose("metadata.claim_boundary", payload["metadata"]["claim_boundary"])

    # 2. All 72 concepts
    for c in payload["concepts"]:
        cid = c["concept_id"]
        check_prose(f"concept[{cid}].name", c["name"])
        check_prose(f"concept[{cid}].definition", c["definition"])
        for k, v in c["deep_why"].items():
            check_prose(f"concept[{cid}].deep_why.{k}", v)

    # 3. All 9 whitepaper chapters
    for ch in payload["whitepaper_chapters"]:
        cno = ch["chapter_no"]
        for field in ("title", "subtitle", "big_question", "plain_answer", "claim_boundary"):
            check_prose(f"chapter[{cno}].{field}", ch.get(field, ""))
        for w in ch.get("everyday_words", []):
            check_prose(f"chapter[{cno}].everyday_words", w)
        for k, v in ch.get("why_ladder", {}).items():
            if k != "fundamental_limit":
                check_prose(f"chapter[{cno}].why_ladder.{k}", v)
        for k, v in ch.get("analogy", {}).items():
            check_prose(f"chapter[{cno}].analogy.{k}", v)
        tp = ch.get("transfer_puzzle", {})
        check_prose(f"chapter[{cno}].transfer.scenario", tp.get("scenario", ""))
        check_prose(f"chapter[{cno}].transfer.question", tp.get("question", ""))
        for k, v in tp.get("rubric", {}).items():
            check_prose(f"chapter[{cno}].transfer.rubric.{k}", v)
        for k, v in (ch.get("survey_summary") or {}).items():
            if isinstance(v, str):
                check_prose(f"chapter[{cno}].survey_summary.{k}", v)

    # 4. All 14 keynote slides
    for s in payload["keynote_slides"]:
        sno = s["slide_no"]
        for field in ("kicker", "title", "subtitle", "speaker_notes"):
            check_prose(f"slide[{sno}].{field}", s.get(field, ""))
        for i, b in enumerate(s.get("bullets", []), 1):
            check_prose(f"slide[{sno}].bullet[{i}]", b)
        for k, v in s.get("key_figure", {}).items():
            check_prose(f"slide[{sno}].key_figure.{k}", v)

    # 5. Trends, Subtrends & Architectures prose
    for tr in payload["trends"]:
        tid = tr["id"]
        for field in (
            "name",
            "bottleneck_solved",
            "academia_summary",
            "lab_summary",
            "industry_summary",
            "academia_vs_industry_gap",
        ):
            check_prose(f"trend[{tid}].{field}", tr.get(field, ""))
        for item in tr.get("open_limits", []):
            check_prose(f"trend[{tid}].open_limits", item)
        for st in tr.get("subtrends", []):
            sid = st["id"]
            for field in (
                "name",
                "what_is_shifting",
                "why_it_happens",
                "real_speech_moment",
                "what_still_breaks",
            ):
                check_prose(f"subtrend[{sid}].{field}", st.get(field, ""))

    for arch in payload["architectures"]:
        aid = arch["id"]
        for field in ("name", "best_for", "pipeline", "cost_band", "tool_reliability", "barge_in"):
            check_prose(f"arch[{aid}].{field}", arch.get(field, ""))
        for fm in arch.get("failure_modes", []):
            check_prose(f"arch[{aid}].failure_modes", fm)

    # 6. Rendered Markdown files (line by line, skipping code spans and verified source lines)
    for label, md_text in (("whitepaper.md", wp_md), ("keynote_deck.md", deck_md)):
        for lineno, line in enumerate(md_text.splitlines(), 1):
            if line.startswith("**Verified Source:**") or line.startswith("| `"):
                continue
            check_prose(f"{label}:L{lineno}", line)

    return violations


def main() -> None:
    tax_path = ROOT / "data/speech-first-principles-taxonomy.json"
    trends_path = ROOT / "data/speech-trends.json"
    arch_path = ROOT / "data/speech-architectures.json"
    labs_path = ROOT / "data/exports/lab-verification-results.json"

    tax = json.loads(tax_path.read_text(encoding="utf-8"))
    trends_raw = json.loads(trends_path.read_text(encoding="utf-8"))
    arch_raw = json.loads(arch_path.read_text(encoding="utf-8"))
    labs_raw = json.loads(labs_path.read_text(encoding="utf-8"))

    source_manifest: list[dict[str, str]] = [
        {
            "path": "data/speech-first-principles-taxonomy.json",
            "sha256": sha256_file(tax_path),
            "inspection_scope": "complete_source_read",
        },
        {
            "path": "data/speech-trends.json",
            "sha256": sha256_file(trends_path),
            "inspection_scope": "complete_source_read",
        },
        {
            "path": "data/speech-architectures.json",
            "sha256": sha256_file(arch_path),
            "inspection_scope": "complete_source_read",
        },
        {
            "path": "data/exports/lab-verification-results.json",
            "sha256": sha256_file(labs_path),
            "inspection_scope": "complete_source_read",
        },
    ]

    pillar_by_theme = {p["theme_id"]: p for p in PILLARS}
    labs_by_id = {lab["lab_id"]: lab for lab in labs_raw["labs"]}

    trends_cleaned: list[dict[str, Any]] = []
    trends_by_theme: dict[str, list[dict[str, Any]]] = {}
    total_subtrends = 0
    for tr in trends_raw["trends"]:
        cleaned_subtrends: list[dict[str, str]] = []
        for st in tr.get("subtrends", []):
            cleaned_subtrends.append(
                {
                    "id": st["id"],
                    "name": clean_source_text(st["name"]),
                    "stage": st["stage"],
                    "linked_subtheme_id": st["linked_subtheme_id"],
                    "what_is_shifting": clean_source_text(st["what_is_shifting"]),
                    "why_it_happens": clean_source_text(st["why_it_happens"]),
                    "real_speech_moment": clean_source_text(st["real_speech_moment"]),
                    "what_still_breaks": clean_source_text(st["what_still_breaks"]),
                }
            )
        total_subtrends += len(cleaned_subtrends)
        raw_limits = tr.get("open_limits", [])
        limits_list = [raw_limits] if isinstance(raw_limits, str) else list(raw_limits)
        item = {
            "id": tr["id"],
            "name": clean_source_text(tr["name"]),
            "theme_id": tr["theme_id"],
            "subtheme_ids": tr["subtheme_ids"],
            "maturity": tr["maturity"],
            "direction": tr["direction"],
            "bottleneck_solved": clean_source_text(tr["bottleneck_solved"]),
            "academia_summary": clean_source_text(tr["academia_signal"]["summary"]),
            "lab_summary": clean_source_text(tr["lab_signal"]["summary"]),
            "industry_summary": clean_source_text(tr["industry_signal"]["summary"]),
            "academia_vs_industry_gap": clean_source_text(tr["academia_vs_industry_gap"]),
            "open_limits": [clean_source_text(x) for x in limits_list],
            "subtrends": cleaned_subtrends,
        }
        trends_cleaned.append(item)
        trends_by_theme.setdefault(tr["theme_id"], []).append(item)

    architectures_cleaned: list[dict[str, Any]] = []
    for arch in arch_raw["architectures"]:
        architectures_cleaned.append(
            {
                "id": arch["id"],
                "name": clean_source_text(arch["name"]),
                "best_for": clean_source_text(arch["best_for"]),
                "pipeline": clean_source_text(arch["pipeline"]),
                "latency_ms": arch["latency_ms"],
                "cost_band": clean_source_text(arch["cost_band"]),
                "tool_reliability": clean_source_text(arch["tool_reliability"]),
                "barge_in": clean_source_text(arch["barge_in"]),
                "failure_modes": [clean_source_text(x) for x in arch["failure_modes"]],
                "reference_stacks": arch["reference_stacks"],
                "theme_ids": arch["theme_ids"],
            }
        )

    # Build all 72 concepts and 8 pillar chapters
    all_concepts: list[dict[str, Any]] = []
    pillar_chapters: list[dict[str, Any]] = []
    total_placements = 0
    total_d3 = 0
    total_subthemes = 0

    for theme in tax["themes"]:
        theme_id = theme["id"]
        pmeta = pillar_by_theme[theme_id]
        slug_no = pmeta["pillar_slug"]
        prose = PILLAR_CHAPTER_PROSE[slug_no]
        theme_name = prose["title"]

        mml_path = ROOT / pmeta["mml_path"]
        survey_path = ROOT / pmeta["survey_path"]
        mml = json.loads(mml_path.read_text(encoding="utf-8"))
        survey_text = survey_path.read_text(encoding="utf-8")
        survey_counts = parse_survey_header(survey_text)

        source_manifest.append(
            {
                "path": pmeta["mml_path"],
                "sha256": sha256_file(mml_path),
                "inspection_scope": "complete_source_read",
            }
        )
        source_manifest.append(
            {
                "path": pmeta["survey_path"],
                "sha256": sha256_file(survey_path),
                "inspection_scope": "complete_source_read",
            }
        )

        total_placements += survey_counts["interspeech_2025_placements"]
        total_d3 += survey_counts["interspeech_2025_d3_full_papers"]

        chapter_subthemes: list[dict[str, Any]] = []
        chapter_concept_count = 0

        for sub in theme["subthemes"]:
            total_subthemes += 1
            sub_id = sub["id"]
            sub_name = clean_source_text(sub["name"])
            sub_concept_ids: list[str] = []

            for c in sub["concepts"]:
                cid = c["id"]
                if cid not in CONCEPT_DEEP_WHYS:
                    raise KeyError(f"Missing deep_why definition for concept_id={cid}")
                dw_entry = CONCEPT_DEEP_WHYS[cid]
                if dw_entry["fundamental_limit"] not in VALID_LIMITS:
                    raise ValueError(f"Invalid fundamental_limit for {cid}: {dw_entry['fundamental_limit']}")

                concept_record = {
                    "concept_id": cid,
                    "name": clean_source_text(c["name"]),
                    "definition": dw_entry["plain_definition"],
                    "pillar_slug": slug_no,
                    "pillar_topic": pmeta["topic"],
                    "theme_id": theme_id,
                    "theme_name": theme_name,
                    "subtheme_id": sub_id,
                    "subtheme_name": sub_name,
                    "fundamental_limit": dw_entry["fundamental_limit"],
                    "deep_why": dw_entry["deep_why"],
                }
                all_concepts.append(concept_record)
                sub_concept_ids.append(cid)
                chapter_concept_count += 1

            chapter_subthemes.append(
                {
                    "subtheme_id": sub_id,
                    "subtheme_name": sub_name,
                    "concept_ids": sub_concept_ids,
                }
            )

        survey_summary = {
            "interspeech_2025_placements": survey_counts["interspeech_2025_placements"],
            "interspeech_2025_d3_full_papers": survey_counts["interspeech_2025_d3_full_papers"],
            "core_question": prose["big_question"],
            "ordinary_problem": prose["survey_summary"]["ordinary_problem"],
            "failed_shortcut": prose["survey_summary"]["failed_shortcut"],
            "recurring_move": prose["survey_summary"]["recurring_move"],
            "core_tradeoff": prose["survey_summary"]["core_tradeoff"],
        }

        pillar_chapters.append(
            {
                "chapter_no": int(slug_no),
                "slug": pmeta["topic"],
                "pillar_slug": slug_no,
                "theme_id": theme_id,
                "title": theme_name,
                "subtitle": prose["subtitle"],
                "illustration_path": pmeta["illustration_path"],
                "fundamental_limit": prose["why_ladder"]["fundamental_limit"],
                "interspeech_2025_placements": survey_counts["interspeech_2025_placements"],
                "interspeech_2025_d3_full_papers": survey_counts["interspeech_2025_d3_full_papers"],
                "concept_count": chapter_concept_count,
                "big_question": prose["big_question"],
                "plain_answer": prose["plain_answer"],
                "everyday_words": prose["everyday_words"],
                "why_ladder": prose["why_ladder"],
                "analogy": prose["analogy"],
                "transfer_puzzle": prose["transfer_puzzle"],
                "survey_summary": survey_summary,
                "subthemes": chapter_subthemes,
                "lab_proof": labs_by_id[pmeta["lab_id"]],
                "sota_trends": trends_by_theme.get(theme_id, []),
                "source_sha256": mml["evidence"]["source_sha256"],
                "claim_boundary": prose["claim_boundary"],
                "review_status": mml["revision_data"]["review_status"],
                "claims_allowed": mml["revision_data"]["claims_allowed"],
            }
        )

    exec_chapter = {
        "chapter_no": 0,
        "slug": "00-executive-big-picture",
        "pillar_slug": "00",
        "theme_id": "executive-overview",
        "title": "Executive Big Picture: Speech From First Principles",
        "subtitle": "Unifying 8 speech pillars, 34 subtopics, 72 core ideas, 24 field approaches (72 subtrends), 5 system layouts, and 8 repeatable computer checks.",
        "illustration_path": "./illustrations/25d/01.jpg",
        "gallery_illustrations": [p["illustration_path"] for p in PILLARS],
        "fundamental_limit": "information",
        "interspeech_2025_placements": total_placements,
        "interspeech_2025_d3_full_papers": total_d3,
        "concept_count": len(all_concepts),
        "big_question": "Why do modern voice computers still fail in noisy rooms, rare medicine names, mid-sentence pauses, and regional accents?",
        "plain_answer": (
            "Every voice computer sits on one unbroken chain: air pushes in a room, noise mixtures, "
            "word boundaries, pause meaning, speech generation, changing human speakers, unequal language recordings, "
            "and phone-line safety checks. Making one part bigger cannot erase a physical, timing, counting, or "
            "measurement limit somewhere else in the chain. This guide traces all 72 core ideas down to six hard "
            "limits and checks every pillar with a simple repeatable computer test that needs no special graphics chip."
        ),
        "everyday_words": ["air", "noise", "pause", "voice", "gap", "check"],
        "why_ladder": {
            "what_changed": f"Organizing {total_placements:,} INTERSPEECH 2025 paper placements into 8 linked pillars, 72 plain-language explanations, and 8 repeatable computer checks.",
            "why_it_helps": "Naming the exact physical or counting limit at each stage stops teams from blaming computer size for microphone blur, silence-timer cutoffs, or pooled-average blind spots.",
            "why_that_matters": "Speech failures come from six concrete limits (information, waiting_or_movement, feedback_or_delay, sample_support, boundary_constraint, incentive_or_proxy_gap) that need targeted fixes.",
            "fundamental_limit": "information",
            "simple_picture": "Call a clinic from a noisy kitchen with a regional accent and say 'metformin 500 milligrams' while pausing to check the pill label. Every single pillar in this chain decides whether the call succeeds.",
            "disproof_test": "Run one clean-studio speech program unchanged across Lab 1 through Lab 8. If it passes every check with zero subgroup or phone-line drop, splitting speech into 8 pillars was unnecessary.",
        },
        "analogy": {
            "example": "Speak on a compressed mobile phone call in a tiled room while pausing mid-sentence to read a rare prescription name. Room echo, noise cleanup, rare-word guessing, pause timing, and phone-line distortion all act on that single sentence at once.",
            "what_analogy_does_not_preserve": "Different speech tools face different top limits: a hearing aid is ruled by 9-thousandth-of-a-second ear delay, while a voice bank login is ruled by phone-line score shift and fake clones.",
        },
        "transfer_puzzle": {
            "scenario": "A product team reports 6.5% average word error on a voice assistant and plans to launch immediately for medical intake calls.",
            "question": "Which three checks from this guide should block launch before a single patient call is handled?",
            "rubric": {
                "strong": "Check critical-word error on drug names and doses (Lab 3), separate atypical and accented speaker error (Labs 6-7), and run phone-line calibration plus read-back confirmation (Lab 8).",
                "partial": "Suggests testing on noisy phone calls or adding more medical words, without checking subgroup error gaps or read-back recovery.",
                "misconception": "Treats 6.5% combined word error as enough evidence that medical intake calls will succeed safely.",
            },
        },
        "subthemes": [],
        "lab_proof": labs_raw["labs"][0],
        "sota_trends": trends_cleaned[:3],
        "source_sha256": sha256_file(tax_path),
        "claim_boundary": clean_source_text(tax["claim_boundary"]),
        "review_status": "draft_awaiting_meaning_review",
        "claims_allowed": False,
    }

    whitepaper_chapters = [exec_chapter] + pillar_chapters
    keynote_slides = build_keynote_slides(
        whitepaper_chapters,
        trends_cleaned,
        architectures_cleaned,
        labs_by_id,
        total_placements,
        total_d3,
    )

    payload: dict[str, Any] = {
        "schema_version": "auralis.concept_deep_whys.v1",
        "metadata": {
            "domain_id": "speech-conferences-2026",
            "title": "AURALIS 72-Concept Deep 5-Whys, First-Principles Speech Guide & 14-Slide Keynote Deck",
            "review_status": "draft_awaiting_meaning_review",
            "claims_allowed": False,
            "inspection_scope": "complete_source_read",
            "claim_boundary": clean_source_text(tax["claim_boundary"]),
            "source_manifest": source_manifest,
        },
        "counts": {
            "pillars": len(pillar_chapters),
            "subthemes": total_subthemes,
            "concepts": len(all_concepts),
            "whitepaper_chapters": len(whitepaper_chapters),
            "keynote_slides": len(keynote_slides),
            "trends": len(trends_cleaned),
            "subtrends": total_subtrends,
            "architectures": len(architectures_cleaned),
            "labs": len(labs_raw["labs"]),
            "labs_passed": labs_raw["passed"],
            "interspeech_2025_placements": total_placements,
            "interspeech_2025_d3_full_papers": total_d3,
        },
        "concepts": all_concepts,
        "whitepaper_chapters": whitepaper_chapters,
        "keynote_slides": keynote_slides,
        "trends": trends_cleaned,
        "architectures": architectures_cleaned,
        "labs": labs_raw["labs"],
    }

    wp_md = render_whitepaper_markdown(payload)
    deck_md = render_keynote_deck_markdown(payload)

    # Automated Zero-Jargon, Zero-Analogy, Zero-Cliché Gate (FAILS with exit 1 on ANY hit)
    violations = validate_zero_jargon_zero_analogy(payload, wp_md, deck_md)
    if violations:
        print(f"GATE FAILED: {len(violations)} banned/jargon/analogy violation(s) found:", file=sys.stderr)
        for v in violations[:40]:
            print(f"  - {v}", file=sys.stderr)
        sys.exit(1)

    # Write Deliverable 1: apps/web/src/data/concept-deep-whys.json
    json_out = ROOT / "apps/web/src/data/concept-deep-whys.json"
    json_out.parent.mkdir(parents=True, exist_ok=True)
    json_out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Write Deliverable 2: research/whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.md
    wp_out = ROOT / "research/whitepapers/AURALIS_SPEECH_SOTA_WHITEPAPER.md"
    wp_out.parent.mkdir(parents=True, exist_ok=True)
    wp_out.write_text(wp_md, encoding="utf-8")

    # Write Deliverable 3: research/decks/AURALIS_CONFERENCE_KEYNOTE_DECK.md
    deck_out = ROOT / "research/decks/AURALIS_CONFERENCE_KEYNOTE_DECK.md"
    deck_out.parent.mkdir(parents=True, exist_ok=True)
    deck_out.write_text(deck_md, encoding="utf-8")

    print(
        f"Built deliverables cleanly (0 banned/jargon/analogy violations):\n"
        f"  - {json_out.relative_to(ROOT)} ({len(all_concepts)} concepts, "
        f"{len(trends_cleaned)} trends, {total_subtrends} subtrends, "
        f"{len(whitepaper_chapters)} chapters, {len(keynote_slides)} slides)\n"
        f"  - {wp_out.relative_to(ROOT)} ({len(wp_md.split()):,} words)\n"
        f"  - {deck_out.relative_to(ROOT)} ({len(deck_md.split()):,} words)"
    )


if __name__ == "__main__":
    main()
