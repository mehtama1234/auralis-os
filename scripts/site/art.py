"""Drawings made for the speech atlas, in the kit's scene hand (kit/DRAWING.md) and as charts.js specs.

Every number a function draws is either passed in by the page (which states it in its words) or computed here from a
formula the page states; the docstring of each function names the formula.
"""
import math
import scenes as SC
from scenes import Sheet, INK, MUTE, ESP, PAPER, PAGE, SAND, LINE, RUST, PEACH, TAN, TAUPE

SOUND = 343.0  # speed of sound in air, m/s (stated on the pages that use it)


def ms(dist_m):
    """Travel time in milliseconds: distance / 343 m/s."""
    return dist_m / SOUND * 1000


def wave(x0, x1, y, amp, cycles, n=160, decay=0.0):
    pts = []
    for k in range(n + 1):
        t = k / n
        a = amp * math.exp(-decay * t)
        pts.append(f"{x0 + (x1 - x0) * t:.1f} {y - a * math.sin(2 * math.pi * cycles * t):.1f}")
    return "M" + "L".join(pts)


# ----------------------------------------------------------------------------- theme 1: the speech chain

def speech_chain(uid="t1-chain", direct=2.0, bounce=5.0, rate=16000, f0=100):
    """Talker, ceiling bounce, microphone, laptop. Times are distance / 343 m/s."""
    s = Sheet(uid, "From a moving body to a list of numbers", no="T1-01", kind="Sound")
    gy = 430
    s.add(f'<rect x="13" y="60" width="1174" height="{gy - 60}" fill="{s.pat("grid")}" opacity=".5"/>')
    s.add(f'<rect x="40" y="186" width="900" height="14" fill="{s.pat("hatch")}"/><path d="M40 200H940" stroke="{INK}" stroke-width="2"/>')
    s.ground(gy)
    s.person(150, gy, 1.6, arm=(26, -40))
    # sound arcs at the mouth
    s.add("".join(f'<path d="M{190 + k * 16} {300 - k * 9}q{10 + k * 3} {22 + k * 9} 0 {44 + k * 18}" fill="none" stroke="{MUTE}" stroke-width="2"/>' for k in range(3)))
    # direct path and ceiling bounce
    s.arrow("M250 322H736", "r", 2.5, "8 6")
    s.arrow("M240 300L470 202L736 306", "m", 2, "4 5")
    # microphone on a stand
    s.add(f'<g stroke="{INK}" stroke-width="2"><path d="M760 {gy}V340" stroke-width="5"/><path d="M730 {gy}h60" stroke-width="5"/>'
          f'<rect x="744" y="292" width="32" height="54" rx="16" fill="{RUST}"/><path d="M750 312h20M750 324h20" stroke="{PAPER}"/></g>')
    s.add(f'<path d="M760 {gy - 4}C820 {gy - 4} 850 {gy - 30} 900 {gy - 30}" fill="none" stroke="{INK}" stroke-width="3"/>')
    # laptop with sampled wave
    s.add(f'<g stroke="{INK}" stroke-width="2" stroke-linejoin="round"><rect x="900" y="270" width="190" height="124" rx="6" fill="{ESP}"/><rect x="912" y="282" width="166" height="100" fill="{PAPER}"/>'
          f'<path d="M880 {gy - 26}h230l-14 20h-202z" fill="{TAUPE}"/></g>')
    s.add(f'<path d="{wave(920, 1070, 332, 30, 2, 60, 1.2)}" fill="none" stroke="{MUTE}" stroke-width="1.5"/>')
    for k in range(16):
        t = k / 15
        y = 332 - 30 * math.exp(-1.2 * t) * math.sin(2 * math.pi * 2 * t)
        s.add(f'<circle cx="{920 + 150 * t:.1f}" cy="{y:.1f}" r="3.5" fill="{RUST}"/>')
    t_d, t_b = ms(direct), ms(bounce)
    s.callout(36, 72, 200, "source", ["vocal folds buzz", f"{f0} times a second"], to=(150, 352), n=1)
    s.callout(254, 72, 200, "filter", ["mouth shape picks", "which tones pass"], to=(160, 336), n=2)
    s.callout(472, 72, 210, "room", ["a ceiling bounce", f"lands {round(t_b, 1) - round(t_d, 1):.1f} ms later"], to=(470, 200), n=3)
    s.callout(700, 72, 200, "sensor", [f"{rate:,} readings", "every second"], to=(760, 292), n=4, rust=True)
    s.callout(918, 72, 220, "numbers", ["the computer gets", "only these dots"], to=(1000, 282), n=5)
    s.card(60, 446, "Direct path", f"{t_d:.1f} ms", f"{direct:g} m at 343 m/s", rot=-2, first=True)
    s.card(275, 446, "Ceiling path", f"{t_b:.1f} ms", f"{bounce:g} m at 343 m/s", rot=1.5)
    return s.done("A talker 2 metres from a microphone; one ceiling reflection; the laptop shows the sampled wave.")


# ----------------------------------------------------------------------------- theme 2: one voice in a busy room

def busy_room(uid="t2-room", spacing=0.1):
    """Target talker, second talker, coffee machine, listener with a two-microphone hearing aid. Delay = spacing / 343 m/s."""
    s = Sheet(uid, "One voice wanted, three sounds arriving", no="T2-01", kind="Listening")
    gy = 430
    s.add(f'<rect x="13" y="60" width="1174" height="{gy - 60}" fill="{s.pat("dots")}" opacity=".45"/>')
    s.ground(gy)
    # table and coffee machine
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="640" y="330" width="170" height="14" fill="{TAN}"/><path d="M660 344V{gy}M790 344V{gy}" stroke-width="5"/>'
          f'<rect x="680" y="262" width="90" height="68" rx="4" fill="{ESP}"/><rect x="700" y="300" width="22" height="22" fill="{PAPER}"/></g>'
          f'<path d="M708 252c-8-12 8-16 0-30M730 252c-8-12 8-16 0-30" fill="none" stroke="{MUTE}" stroke-width="2"/>')
    s.person(230, gy, 1.5, arm=(30, -40))
    s.person(470, gy, 1.3, face=1, body=TAUPE)
    s.person(1040, gy, 1.5, face=-1)
    # hearing aid: two small rust dots behind the listener's ear
    s.add(f'<circle cx="1052" cy="{gy - 100}" r="5" fill="{RUST}"/><circle cx="1060" cy="{gy - 92}" r="5" fill="{RUST}"/>')
    s.arrow(f"M270 {gy - 104}C520 {gy - 190} 820 {gy - 190} 1020 {gy - 104}", "r", 2.5, "8 6")
    s.arrow(f"M505 {gy - 92}C700 {gy - 128} 880 {gy - 120} 1020 {gy - 96}", "m", 2, "4 5")
    s.arrow(f"M775 {gy - 140}C860 {gy - 150} 960 {gy - 120} 1020 {gy - 100}", "m", 2, "2 5")
    s.callout(60, 72, 220, "the voice wanted", ["the friend across", "the table"], to=(230, gy - 120), n=1, rust=True)
    s.callout(330, 72, 220, "a second talker", ["louder, and also", "speech"], to=(470, gy - 106), n=2)
    s.callout(600, 72, 210, "machine noise", ["hiss that changes", "every few seconds"], to=(725, 262), n=3)
    s.callout(880, 72, 250, "two microphones", [f"{spacing * 100:g} cm apart in", "one hearing aid"], to=(1056, gy - 96), n=4)
    s.card(60, 446, "Mic spacing", f"{spacing * 100:g} cm", "inside one aid", rot=-2, first=True)
    s.card(275, 446, "Largest delay", f"{ms(spacing):.2f} ms", "10 cm at 343 m/s", rot=1.5)
    return s.done("A listener with a hearing aid in a cafe: a friend talks, another person talks louder, a coffee machine hisses.")


# ----------------------------------------------------------------------------- theme 6: three voices, three tube lengths

def three_voices(uid="t6-voices", lengths=(12, 17, 16)):
    """A child, an adult and an older adult. Lowest resonance of a tube closed at one end: f = 343 / (4 L)."""
    s = Sheet(uid, "Three people, one microphone", no="T6-01", kind="People")
    gy = 430
    s.add(f'<rect x="13" y="60" width="1174" height="{gy - 60}" fill="{s.pat("grid")}" opacity=".5"/>')
    s.ground(gy)
    s.person(220, gy, 0.9, arm=(30, -30))
    s.person(470, gy, 1.5, arm=(30, -40))
    s.person(1000, gy, 1.4, face=-1, body=TAUPE, arm=(30, -30))
    s.add(f'<path d="M1030 {gy}l10 -70" stroke="{ESP}" stroke-width="5"/>')  # walking stick
    s.add(f'<g stroke="{INK}" stroke-width="2"><path d="M720 {gy}V330" stroke-width="5"/><path d="M690 {gy}h60" stroke-width="5"/>'
          f'<rect x="704" y="282" width="32" height="54" rx="16" fill="{RUST}"/></g>')
    s.arrow(f"M250 {gy - 70}L700 {gy - 120}", "m", 2, "4 5")
    s.arrow(f"M510 {gy - 108}L700 {gy - 128}", "r", 2.5, "8 6")
    s.arrow(f"M965 {gy - 100}L742 {gy - 124}", "m", 2, "4 5")
    f = [SOUND / (4 * L / 100) for L in lengths]
    s.callout(60, 72, 240, "a child", [f"vocal tract about {lengths[0]} cm", f"lowest tone {f[0]:.0f} Hz"], to=(220, gy - 64), n=1)
    s.callout(360, 72, 250, "an adult", [f"vocal tract about {lengths[1]} cm", f"lowest tone {f[1]:.0f} Hz"], to=(470, gy - 108), n=2)
    s.callout(880, 72, 260, "an older adult", ["same person, voice now", "shakier and breathier"], to=(1000, gy - 100), n=3)
    s.callout(640, 160, 200, "one system", ["must serve all", "three of them"], to=(720, 282), n=4, rust=True)
    s.card(60, 446, "Child", f"{f[0]:.0f} Hz", f"{lengths[0]} cm tube", rot=-2, first=True)
    s.card(275, 446, "Adult", f"{f[1]:.0f} Hz", f"{lengths[1]} cm tube", rot=1.5)
    return s.done("A child, an adult and an older adult speak to the same microphone.")


# ----------------------------------------------------------------------------- theme 8: a voice lock and a replayed recording

def voice_lock(uid="t8-lock", threshold=0.7, real=0.82, replay=0.74):
    """Caller, attacker with a loudspeaker, the verifier's score against a threshold, the log."""
    s = Sheet(uid, "A bank line that opens to a voice", no="T8-01", kind="Evidence")
    gy = 430
    s.add(f'<rect x="13" y="60" width="1174" height="{gy - 60}" fill="{s.pat("dots")}" opacity=".45"/>')
    s.ground(gy)
    s.person(150, gy, 1.5, arm=(26, -46))
    s.add(f'<rect x="178" y="{gy - 104}" width="14" height="24" rx="3" fill="{ESP}"/>')
    s.person(150 + 230, gy, 1.3, body=TAUPE, arm=(36, -20))
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="420" y="{gy - 80}" width="44" height="60" rx="4" fill="{ESP}"/><circle cx="442" cy="{gy - 50}" r="14" fill="{PAPER}"/><circle cx="442" cy="{gy - 50}" r="5" fill="{INK}"/></g>')
    # server and gauge
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="640" y="230" width="150" height="{gy - 230}" rx="4" fill="{ESP}"/>'
          + "".join(f'<rect x="656" y="{250 + k * 42}" width="118" height="28" rx="2" fill="{PAPER}"/>' for k in range(4)) + "</g>")
    s.add(f'<g stroke="{INK}" stroke-width="2"><circle cx="900" cy="290" r="52" fill="{PAPER}"/><path d="M862 304A40 40 0 0 1 938 304" fill="none" stroke="{MUTE}" stroke-width="8"/>'
          f'<path d="M906 262A40 40 0 0 1 938 304" fill="none" stroke="{RUST}" stroke-width="8"/><path d="M900 300L922 270" stroke-width="4"/><circle cx="900" cy="300" r="6" fill="{INK}"/><path d="M900 342V{gy}" stroke-width="5"/></g>')
    # door
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="1040" y="250" width="110" height="{gy - 250}" fill="{TAN}"/><circle cx="1060" cy="345" r="7" fill="{RUST}"/></g>')
    s.arrow(f"M196 {gy - 96}C380 {gy - 220} 520 {gy - 220} 636 {gy - 170}", "r", 2.5, "8 6")
    s.arrow(f"M466 {gy - 54}C540 {gy - 80} 590 {gy - 110} 636 {gy - 120}", "m", 2, "4 5")
    s.arrow("M794 290H842", "i", 2)
    s.arrow("M954 300H1034", "i", 2)
    s.callout(40, 72, 220, "the account owner", ["calls and says", "the pass phrase"], to=(150, gy - 110), n=1)
    s.callout(300, 120, 230, "a replay", ["someone plays a", "recording of the owner"], to=(442, gy - 80), n=2, side="bottom")
    s.callout(600, 72, 230, "the checker", ["scores how alike", "the two voices are"], to=(715, 230), n=3)
    s.callout(860, 72, 290, "the threshold", [f"open when the score is", f"above {threshold}"], to=(912, 262), n=4, rust=True)
    s.card(60, 446, "Owner's score", f"{real}", f"above {threshold}: opens", rot=-2, first=True)
    s.card(275, 446, "Replay's score", f"{replay}", f"also above {threshold}", rot=1.5)
    return s.done("An owner and a replayed recording both reach a voice checker; both scores pass the threshold.")


# ----------------------------------------------------------------------------- chart helpers

def plane(title, desc, x, y, shapes, ratio=0.6, axes=True, frames=None, slider=None, legend=None, equal=False):
    c = {"type": "plane", "title": title, "desc": desc, "x": x, "y": y, "shapes": shapes, "ratio": ratio, "equal": equal}
    if not axes: c["axes"] = False
    if frames: c["frames"] = frames
    if slider: c["slider"] = slider
    if legend: c["legend"] = legend
    return c


def path(pts, color="ink", style=None, thin=False, fill=None, arrow=False, dots=False):
    d = {"k": "path", "pts": [[round(a, 4), round(b, 4)] for a, b in pts], "color": color}
    if style: d["style"] = style
    if thin: d["thin"] = True
    if fill: d["fill"] = fill
    if arrow: d["arrow"] = True
    if dots: d["dots"] = True
    return d


def text(at, t, anchor="start", cls="ti", dx=0, dy=0, wrap=28):
    return {"k": "text", "at": at, "text": t, "anchor": anchor, "cls": cls, "dx": dx, "dy": dy, "wrap": wrap}


def box(x0, y0, x1, y1, fill="sand", color="ink", style=None):
    d = {"k": "poly", "pts": [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], "fill": fill, "color": color, "thin": True}
    if style: d["style"] = style
    return d


# ----------------------------------------------------------------------------- theme 7: recording a new speech collection

def recording_session(uid="t7-rec", clips=1000, kept=300, cut=0.7):
    """A reader with a phone, a prompt card, a consent form, a transcriber at a laptop, and a model that labels the rest."""
    s = Sheet(uid, "Making speech data for a new language", no="T7-01", kind="Languages")
    gy = 430
    s.add(f'<rect x="13" y="60" width="1174" height="{gy - 60}" fill="{s.pat("grid")}" opacity=".5"/>')
    s.ground(gy)
    # table with prompt card and phone
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="120" y="330" width="260" height="14" fill="{TAN}"/><path d="M140 344V{gy}M360 344V{gy}" stroke-width="5"/>'
          f'<rect x="150" y="300" width="70" height="30" fill="{PAPER}"/><path d="M158 310h54M158 320h40" stroke="{MUTE}"/>'
          f'<rect x="300" y="296" width="20" height="34" rx="4" fill="{RUST}"/></g>')
    s.person(250, gy, 1.4, arm=(40, -30))
    # consent form on a clipboard
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="430" y="300" width="60" height="80" rx="3" fill="{TAN}"/><rect x="438" y="312" width="44" height="60" fill="{PAPER}"/>'
          f'<path d="M446 326h28M446 338h28M446 350h18" stroke="{MUTE}"/><path d="M448 362l6 6 12-14" stroke="{RUST}" stroke-width="3" fill="none"/><path d="M460 380V{gy}" stroke-width="4"/></g>')
    # transcriber at laptop
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="620" y="330" width="240" height="14" fill="{TAN}"/><path d="M640 344V{gy}M840 344V{gy}" stroke-width="5"/>'
          f'<rect x="700" y="270" width="110" height="60" rx="4" fill="{ESP}"/><rect x="708" y="278" width="94" height="44" fill="{PAPER}"/><path d="M716 290h70M716 302h50M716 314h60" stroke="{MUTE}"/></g>')
    s.person(660, gy, 1.3, face=1, body=TAUPE, arm=(40, -20))
    # the labelling machine and the kept pile
    s.add(f'<g stroke="{INK}" stroke-width="2"><rect x="930" y="250" width="130" height="{gy - 250}" rx="5" fill="{ESP}"/><rect x="946" y="268" width="98" height="56" fill="{PAPER}"/>'
          f'<path d="M956 312l20-26 16 14 18-22 24 10" fill="none" stroke="{RUST}" stroke-width="3"/></g>'
          + "".join(f'<rect x="{1086 + (k % 3) * 22}" y="{gy - 20 - (k // 3) * 18}" width="18" height="16" fill="{RUST if k < 3 else TAN}" stroke="{INK}"/>' for k in range(6)))
    s.arrow(f"M330 300C420 240 560 240 690 268", "r", 2.5, "8 6")
    s.arrow(f"M812 290H924", "r", 2.5, "8 6")
    s.callout(40, 72, 230, "prompt and speaker", ["a local speaker reads", "sentences into a phone"], to=(185, 300), n=1)
    s.callout(300, 120, 200, "consent", ["who may use the", "voice, and for what"], to=(460, 300), n=2, rust=True)
    s.callout(560, 72, 230, "a person transcribes", ["a small part, by hand,", "with local spellings"], to=(755, 270), n=3)
    s.callout(870, 72, 290, "a model labels the rest", [f"{clips:,} clips get machine labels;", f"{kept} above {cut} are kept"], to=(995, 250), n=4)
    s.card(60, 446, "Clips", f"{clips:,}", "machine-labelled", rot=-2, first=True)
    s.card(275, 446, "Kept", f"{kept}", f"confidence above {cut}", rot=1.5)
    return s.done("A speaker records prompts, signs consent, a transcriber writes part of it, and a model labels the rest.")
