"""Screenshots of the cartridge for the landing page.

    python3 tools/shots.py            (after make; writes assets/*.png)
    python3 tools/shots.py case       one session of the three: talk, signs or case

A session is written below as steps: the title, the shelf, the date spin,
then presses, and waits for the cartridge to go quiet. It is played first in the lab kit's 6507 model, which knows
when the printing has finished and so when each press falls. Those frames
are then played in the atari-2600 checker (6502.ts, with no window), which
draws the real picture. The two start a frame or two apart, so every press
is given room on each side.

The picture is the scanline one (the left difficulty switch at B, as it
starts). It is stretched to a television's shape: a dot is about 12/7 as
wide as a scanline is tall.

Needs Node and the checker: $ATARI_CHECK, or the atari-2600 skill's script.
"""
import multiprocessing, os, shutil, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "tests"))
CHECK = os.environ.get("ATARI_CHECK", os.path.expanduser("~/.claude/skills/atari-2600/scripts/check.mjs"))
ROM = os.path.join(ROOT, "build", "please-go-on.bin")
OUT = os.path.join(ROOT, "assets")
SLACK = 30          # frames of quiet after each wait, for the emulator's head start or lag
SCALE = 3           # picture rows to a scanline
DOT = 5             # picture columns to a dot: 5 to 3 is near enough 12 to 7, and even
CROP = (120, 20, 680, 540)  # the 96 by 80 picture and a margin of black, at that scale

# The session. ("press", stick, fire, select): one push, 4 frames down and 8
# up. ("say",): fire held 60 frames. ("wait",): until the cartridge is quiet, and SLACK frames, or as many as it says.
# ("screen", n): until it is quiet on screen n (S_ in src/game.inc).
# ("frames", n): n frames. ("shot", name): a screenshot here.
S_OPEN, S_TITLE, S_SHELF, S_SPIN, S_NOTE = 0, 6, 7, 8, 9
STEPS = [
    ("screen", S_TITLE), ("shot", "title"),
    ("press", "", True, False), ("screen", S_SHELF), ("shot", "shelf"),
    ("press", "", True, False), ("screen", S_SPIN), ("frames", 24), ("shot", "spin"),
    ("screen", S_OPEN), ("shot", "opening"),
    ("press", "", True, False), ("wait",), ("shot", "witnesses"),
    ("press", "", True, False), ("wait",), ("shot", "greeting"),
    # WHAT HAPPENED: ASK, down to WHAT, fire; DO, down to HAPPENED, fire
    ("press", "R", False, False), ("wait",),
    ("press", "D", False, False), ("wait",),
    ("press", "", True, False), ("wait",),
    ("press", "R", False, False), ("wait",),
    ("press", "R", False, False), ("wait",),
] + [("press", "D", False, False), ("wait",)] * 6 + [
    ("press", "", True, False), ("wait",), ("shot", "sentence"),
    ("say",), ("wait",), ("shot", "reply"),
]

# A second session: the fourth book, in signs. Along the shelf to 2190, the
# date rolling forward, then the ship, told of the garden and the cold.
STEPS_SIGNS = [
    ("screen", S_TITLE),
    ("press", "", True, False), ("screen", S_SHELF),
] + [("press", "R", False, False), ("wait",)] * 3 + [
    ("shot", "signs-shelf"),
    ("press", "", True, False), ("screen", S_SPIN), ("frames", 60), ("shot", "signs-spin"),
    ("screen", S_OPEN), ("shot", "signs-opening"),
    ("press", "", True, False), ("wait",),
    ("press", "D", False, False), ("wait",),
    ("press", "D", False, False), ("wait",),
    ("press", "", True, False), ("wait",), ("shot", "signs-greeting"),
    # THE SHIP, then SPROUT; COLD, then FLAKE
    ("press", "R", False, False), ("wait",),
    ("press", "", True, False), ("wait",),
    ("press", "R", False, False), ("wait",),
    ("press", "R", False, False), ("wait",),
    ("press", "", True, False), ("wait",),
    ("press", "R", False, False), ("wait",),
    ("press", "D", False, False), ("wait",),
    ("press", "", True, False), ("wait",), ("shot", "signs-sentence"),
    ("say",), ("wait",), ("shot", "signs-reply"),
]

# A third session: the second book closed in the fewest questions, for the
# report and its code. ("ask", witness, words): the words said to the witness.
STEPS_CASE = [
    ("screen", S_TITLE),
    ("press", "", True, False), ("screen", S_SHELF),
    ("press", "R", False, False), ("wait",),
    ("press", "", True, False), ("screen", S_OPEN),
    ("press", "", True, False), ("wait",),
    ("ask", "Mrs Vance", "NIGHT"),
    ("ask", "Danny Shore", "DOCK"),
    ("ask", "Danny Shore", "DOCK LIST"),
    ("ask", "Mr Gale", "CABIN"),
    ("ask", "Mr Gale", "FARE"),
    ("ask", "Mr Gale", "TRUNK"),
    ("ask", "Mrs Vance", "BLACK"),
    ("ask", "Mr Gale", "GREY ALIVE HID BLACK"),
    ("press", "", True, False), ("wait",),
    ("press", "", True, False), ("wait",), ("shot", "report"),
    ("press", "R", False, False), ("code",), ("shot", "code"),
]
SESSIONS = {"talk": STEPS, "signs": STEPS_SIGNS, "case": STEPS_CASE}


def plan(steps):
    """Play the steps in the model. Returns the taps [(button, from, to)], the
    shots {name: frame} and the number of frames."""
    import cartlab
    from engine import load_book
    lab = cartlab.Lab(str(cartlab.ROM), str(cartlab.SYM))
    z = lab.z

    def quiet():
        return (z("phase") == 0 and z("qhead") == z("qtail") and z("pcol") == 24
                and z("rqh") == z("rqt") and z("todo") == 0 and z("drow") == 0xFF
                and z("dirty") == 0 and z("dirty", 1) == 0
                and (z("scr") < S_TITLE or z("scr") == S_NOTE or (z("lart") == z("lend") and z("ltodo") == 0)))

    taps, shots = [], {}
    names = {"U": "up", "D": "down", "L": "left", "R": "right"}
    book = load_book(cartlab.ROOT / "books" / cartlab.SHELF[1])         # the one an "ask" is in
    groups, talking = list(book.groups), [None]

    def asked(who, words):
        """The presses that say the words to the witness, a few at a time: where the stick has to go is read on the way."""
        press = lambda stick="": (("press", stick, not stick, False), ("wait", 8))
        cart = cartlab.Cart.__new__(cartlab.Cart)
        cart.book, cart.lab = book, lab

        def move(group, row):
            while z("grp") != group:
                yield from press("R")
            while z("gcur") != row:
                yield from press("D" if z("gcur") < row else "U")

        if who != talking[0]:
            if talking[0]:
                yield from move(4, 3)               # TALK, GOODBYE
                yield from press()
            row = [w.name.upper() for w in book.witnesses.values()].index(who.upper())
            while z("wid") != row:
                yield from press("D" if z("wid") < row else "U")
            yield from press()
            talking[0] = who
        for word in words.split():
            word = next(w for g in groups for w in book.groups[g] if w.upper() == word)
            group = next(i for i, g in enumerate(groups) if word in book.groups[g])
            held = [w for w in book.groups[groups[group]] if w in cart.held()]
            yield from move(group, held.index(word))
            yield from press()
        yield from (("say",), ("wait", 8))

    def each(steps):
        for step in steps:
            yield from asked(*step[1:]) if step[0] == "ask" else (step,)

    for step in each(steps):
        kind = step[0]
        if kind == "wait":
            n = 0
            while not quiet():
                lab.frame()
                n += 1
                if n > 4000:
                    sys.exit("the cartridge never went quiet")
            lab.frames(step[1] if len(step) > 1 else SLACK)
        elif kind == "screen":
            n = 0
            while not (z("scr") == step[1] and quiet()):
                lab.frame()
                n += 1
                if n > 4000:
                    sys.exit(f"the cartridge never came to screen {step[1]}")
            lab.frames(SLACK)
        elif kind == "code":                        # until the report's code is worked out and drawn
            while z("QST") != lab.sym["QS_DONE"]:
                lab.frame()
            lab.frames(SLACK)
        elif kind == "frames":
            lab.frames(step[1])
        elif kind == "shot":
            shots[step[1]] = lab.n
        elif kind == "press":
            _, stick, fire, select = step
            if select:
                sys.exit("the checker has no SELECT switch")
            button = names[stick] if stick else "fire"
            taps.append((button, lab.n, lab.n + 4))
            for _ in range(4):
                lab.frame(stick=stick, fire=fire)
            lab.frames(8)
        elif kind == "say":
            taps.append(("fire", lab.n, lab.n + 60))
            for _ in range(60):
                lab.frame(fire=True)
            lab.frames(4)
    if lab.bad_frames:
        sys.exit(f"frames that were not 262 lines: {lab.bad_frames[:5]}")
    return taps, shots, lab.n + 2, lab


def run_rom(taps, shots, frames):
    """The real picture at each shot: {name: image}."""
    with tempfile.TemporaryDirectory() as tmp:
        rom = os.path.join(tmp, "pg.bin")
        shutil.copy(ROM, rom)
        cmd = ["node", CHECK, rom, "--cart", "3E", "--frames", str(frames),
               "--shots", ",".join(str(f) for f in sorted(shots.values()))]
        for b, f, g in taps:
            cmd += ["--tap", f"{b}@{f}-{g}"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if "TIMING OK" not in res.stdout:
            sys.exit("the checker did not report steady timing:\n" + res.stdout + res.stderr)
        out = {}
        for name, f in shots.items():
            im = Image.open(os.path.join(tmp, f"pg-f{f}.png")).convert("RGB")
            lines = im.size[1] // 2                 # the checker saves 4 pixels a dot and 2 a line
            im = im.resize((160, lines), Image.NEAREST)
            out[name] = im.resize((160 * DOT, lines * SCALE), Image.NEAREST).crop(CROP)
        return out


def take(session):
    taps, shots, frames, _ = plan(SESSIONS[session])
    for name, im in run_rom(taps, shots, frames).items():
        im.save(os.path.join(OUT, name + ".png"), optimize=True)
    return list(shots)


def main():
    if not os.path.exists(CHECK):
        sys.exit(f"the checker is not at {CHECK}: set ATARI_CHECK")
    os.makedirs(OUT, exist_ok=True)
    with multiprocessing.get_context("fork").Pool(3) as pool:
        for shots in pool.imap(take, sys.argv[1:] or SESSIONS):
            print(f"{len(shots)} pictures in assets/: {', '.join(shots)}")


if __name__ == "__main__":
    main()
