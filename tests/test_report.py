#!/usr/bin/env python3
"""The report of a closed case, on the cartridge, against tools/report.py and
tools/send.py.

    python3 tests/test_report.py [PART...]      (after make; no PART: every part, side by side)

PLAYS are cases played on both: the log in the cartridge's RAM must be the
one report.Log keeps, the numbers on the report's screen the same, and every
square of the code the one tools/send.py makes. LOGS are logs made up here
and put into the RAM, long and strange ones too, and only the code is
compared. "ways" is the page itself: in, and out of it at every moment, and
what the beam draws. Every part measures the longest that each piece of the
work took, against the time it is given.
"""
import multiprocessing
import os
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "kit" / "tools"), str(ROOT / "tools"), str(ROOT / "tests")]
import cartlab  # noqa: E402
import report  # noqa: E402
import send  # noqa: E402
import solve  # noqa: E402
import vcs  # noqa: E402
from engine import Game, load_book  # noqa: E402
from font import uncells  # noqa: E402

S_SHELF, S_NOTE, ROOM_CODE = 7, 9, 1
RAM_LOG, RAM_QR, LH = 4, 6, 0x3E0
FIRE_SHELF = "FIRE: BACK TO THE SHELF"
# each piece of work: its slice, and where the ticks it is given are
PIECES = {"LogUnit": ("SL_COMPOSE", "LOG_TICKS"), "CNote": ("SL_COMPOSE", 35), "CdWords": ("SL_CODE", ("CdNeed", 0)), "CdCopy": ("SL_CODE", ("CdNeed", 1)),
          "CdWalk": ("SL_CODE", ("CdNeed", 10)), "CdLeave": ("SL_CODE", ("CdNeed", 12)),
          **{n: ("SL_PACK", ("PkNeed", i)) for i, n in enumerate(("PkInit", "PkCount", "PkMerge", "PkShort", "PkTop", "PkRecs"))},
          "PkText": ("SL_MESS", ("MsNeed", 0)), "PkFix": ("SL_MESS", ("MsNeed", 1))}


def timed(lab):
    """Measure every piece of work from now on. Returns {piece: the most cycles it took}."""
    m, longest, inside = lab.m, {}, []
    entries = {lab.sym[name]: (name, lab.sym[slot]) for name, (slot, _) in PIECES.items()}
    many = {}
    for name, (slot, _) in PIECES.items():
        many.setdefault(lab.sym[name], {})[lab.sym[slot]] = name
    step = m.step

    def profiled():
        at = many.get(m.pc)
        if at and m.e3bank is None and m.e3slice in at:
            inside.append((at[m.e3slice], m.clk, m.sp))
        step()
        while inside and m.sp > inside[-1][2]:
            name, start, _ = inside.pop()
            longest[name] = max(longest.get(name, 0), m.clk - start)

    m.step = profiled
    return longest


def given(lab, name):
    slot, ask = PIECES[name]
    if isinstance(ask, int):
        return ask
    if isinstance(ask, str):
        return lab.sym[ask]
    return lab.rom[lab.sym[slot] * 2048 + (lab.sym[ask[0]] & 0x7FF) + ask[1]]


# ---------------------------------------------------------------- the log
def record(t):
    """A turning point as the cartridge keeps it, 16 bytes, and which of them mean something."""
    words = t.get("nums", [])
    return [t["kind"], t["w"], t["gap"], len(words), t.get("reply"), t.get("rule"), t["trust"], int(t.get("small", False)), *words, *[None] * (8 - len(words))]


def numbered(book, t):
    words = t["words"] if "words" in t else [t["word"]] if "word" in t else []
    return dict(t, nums=[book.words.index(w) for w in words])


def kept(lab):
    """The cartridge's log: (asked, turns, lost, sentences since)."""
    ram = lab.m.e3ram
    at = lambda i: ram[RAM_LOG + i // 62][16 * (i % 62):16 * (i % 62) + 16]
    h = ram[RAM_LOG][LH:LH + 16]
    return list(h[4:8]), [at(i) for i in range(h[0])], bool(h[2]), h[1]


def same_log(lab, book, log):
    asked, turns, lost, gap = kept(lab)
    if (asked, len(turns), lost, gap) != (log.asked, len(log.turns), log.lost, log.gap):
        return f"{asked} {len(turns)} {lost} {gap}, not {log.asked} {len(log.turns)} {log.lost} {log.gap}"
    for i, (got, t) in enumerate(zip(turns, log.turns)):
        want = record(numbered(book, t))
        if t["kind"] == report.TOGETHER:            # its words no longer matter
            want[3:6] = [None] * 3
            want[7:] = [None] * 9
        if t["kind"] == report.TRUST:
            want[4] = want[5] = None
        if any(w is not None and w != g for g, w in zip(got, want)):
            return f"turning point {i}: {list(got)}, not {want}"
    return ""


def put(lab, book, asked, turns, lost):
    """A log put into the RAM."""
    ram = lab.m.e3ram
    for i, t in enumerate(turns):
        ram[RAM_LOG + i // 62][16 * (i % 62):16 * (i % 62) + 16] = bytes(v or 0 for v in record(numbered(book, t)))
    ram[RAM_LOG][LH:LH + 12] = bytes([len(turns), 0, int(lost), 0, *asked, *[0xFF] * 4])


def made_up(book, rng, many):
    """A log no one played: any kinds in any order, with as many sentences that are more than trust as a book can have."""
    out, big = [], rng.randint(1, 21)
    for i in range(many):
        w = rng.randrange(4)
        wit = list(book.witnesses.values())[w]
        words = [rng.choice(book.words) for _ in range(rng.choice([1, 2, 4, 6, 8]))]
        kind = rng.choice([0, 0, 1, 1, 1, 2] if many > 30 else [0, 0, 0, 1])
        small = big == 0 or rng.random() < .5
        t = dict(kind=kind, w=w, gap=rng.choice([0, 1, 2, 6, 7, 8, 14, 40, 255][:rng.choice([3, 5, 9])]), trust=rng.randrange(8))
        if kind == 0:
            big -= not small
            t.update(words=words, reply=rng.randrange(4), rule=rng.randrange(len(wit.rules)), small=small)
        elif kind == 1:
            t["word"] = words[0]
        out.append(t)
    return [rng.randrange(256) for _ in range(4)], out, rng.random() < .2


# ---------------------------------------------------------------- the code
def code(lab):
    """The squares in the picture's RAM, True for dark."""
    pic = lab.picture()
    return [[(send.DOT + x, 19 + y) in pic for x in range(send.N)] for y in range(send.N)]


def opened(cart):
    """From the report's screen to its whole code. How many frames that took."""
    lab, n = cart.lab, 0
    lab.press("R")
    while cart.z("QST") != lab.sym["QS_DONE"] or cart.z("room") != ROOM_CODE:
        lab.frame()
        n += 1
        if n > 1500:
            raise AssertionError(f"the code never came: QST {cart.z('QST')}, QI {cart.z('QI')}")
    return n + 6


def back(cart):
    cart.lab.press("L")
    n = 0
    while cart.z("room") or not cart.idle():
        cart.lab.frame()
        n += 1
        if n > 400:
            raise AssertionError("never back from the code")


def compare(cart, book, n, asked, turns, lost):
    frames = opened(cart)
    link, left, size = report.pack(book, n, asked, turns, lost)
    want = send.squares(link)
    got = code(cart.lab)
    if got != want:
        ram = cart.lab.m.e3ram[RAM_QR]
        return f"the code is not {link}: the report's bytes are {bytes(ram[:size]).hex()}", frames, left, size
    return "", frames, left, size


# ---------------------------------------------------------------- the parts
def to_note(cart):
    """From FIRE: READ ON to the report's screen."""
    cart.press(fire=True)
    cart.wait()
    end = cart.screen()[12].strip()
    cart.press(fire=True)
    cart.wait()
    while cart.z("todo"):
        cart.lab.frame()
    cart.wait()
    return end


def script(book, eid, seed, most):
    """What to say in a case, worked out on the model: the shortest way to an ending, with other sentences between
    its steps, and the steps again if those got in its way. `most` 0: only the way."""
    way = solve.ending_path(solve.solve(book), eid)
    if not most:
        return [(wid, list(sent)) for wid, sent in way]
    best = []
    for seed in range(seed, seed + 400):
        rng, game, said, step, wid = random.Random(seed), Game(book), [], 0, way[0][0]
        while not game.ending and len(said) < most:
            if rng.random() < .5:
                wid, toks = way[step % len(way)]
                step += 1
            else:
                wit, held = book.witnesses[wid], sorted(game.held)
                some = [w for w in held if w in wit.calm or w in wit.hard] or held
                toks = [rng.choice(held) for _ in range(rng.randint(1, 5))] if rng.random() < .6 else [rng.choice(some)]
            if not game.check_sentence(list(toks)):
                game.say(wid, list(toks))
                said.append((wid, list(toks)))
        if game.ending and len(said) > len(best):
            best = said
    assert best, (book.id, eid)
    return best


def played(n, eid, seed, most):
    """A case played on both."""
    book = load_book(cartlab.ROOT / "books" / cartlab.SHELF[n])
    game, log = Game(book), report.Log(book)
    cart = cartlab.Cart(book)
    lab, out, name = cart.lab, [], f"{book.id}, to {eid}"
    longest = timed(lab)
    current = None
    for wid, toks in script(book, eid, seed, most):
        if wid != current:
            if current:
                cart.goodbye()
            game.greet(wid)
            cart.talk(wid)
            current = wid
        log.say(game, wid, toks)
        cart.say(toks)
    wrong = same_log(lab, book, log)
    out.append((not wrong, f"{name}: {sum(log.asked)} questions, {len(log.turns)} turning points noted as in Python {wrong}"))
    end = to_note(cart)
    fewest = book_fewest(n, list(book.endings).index(game.ending))
    names = [w.name for w in book.witnesses.values()]
    line = lambda text, v: text.ljust(21) + f"{v:3d}"
    want = [book.title, "-" * 24, line("QUESTIONS ASKED", sum(log.asked)), line("FEWEST POSSIBLE", fewest), line("TURNING POINTS", len(log.turns)), "",
            *[line(w, a) for w, a in zip(names, log.asked)], "", "RIGHT: A CODE TO SCAN", FIRE_SHELF]
    got = [r.rstrip() for r in cart.screen()]
    # (M and W are two cells wide on the screen, so only the ends of those rows are compared)
    same = all((g.split() == w.split()) for g, w in zip(got, want)) and cart.z("scr") == S_NOTE
    out.append((same and end == "FIRE: YOUR REPORT", f"{name}: the report's screen" + ("" if same else f" {got}")))
    bad, frames, left, size = compare(cart, book, n, log.asked, log.turns, log.lost)
    out.append((not bad, f"{name}: the code, {size} bytes, in {frames} frames, left out {left} {bad}"))
    lab.finish(out)
    return out, {k: (v, given(lab, k)) for k, v in longest.items()}


def book_fewest(n, e):
    return report.FEWEST[n][e]


def at_note(n):
    """A cartridge at the report's screen of book n, the quickest way."""
    book = load_book(cartlab.ROOT / "books" / cartlab.SHELF[n])
    cart = cartlab.Cart(book)
    current = None
    for wid, sent in solve.ending_path(solve.solve(book), next(iter(book.endings))):
        if wid != current:
            if current:
                cart.goodbye()
            cart.talk(wid)
            current = wid
        cart.say(list(sent))
    to_note(cart)
    return cart, book


def logs(n, seed):
    cart, book = at_note(n)
    lab, out, rng, left_all, most = cart.lab, [], random.Random(seed), set(), 0
    longest = timed(lab)
    lens = [1, 63, 64, 124, 90, 30, 20, 40, 12, 124, 45, 25]
    for i, many in enumerate(lens):
        asked, turns, lost = made_up(book, rng, many)
        put(lab, book, asked, turns, lost)
        bad, frames, left, size = compare(cart, book, n, asked, turns, lost)
        left_all |= set(left)
        most = max(most, frames)
        if bad:
            out.append((False, f"{book.id}: made-up log {i}, {many} turning points, left out {sorted(set(left))}: {bad}"))
        back(cart)
    out.append((True, f"{book.id}: {len(lens)} made-up logs, {most} frames at most, left out {sorted(left_all)}"))
    lab.finish(out)
    return out, {k: (v, given(lab, k)) for k, v in longest.items()}


def full():
    """A log that is nearly half full, and then talk that warms and cools a witness: trust goes with the trust before it."""
    book = load_book(cartlab.ROOT / "books" / cartlab.SHELF[0])
    cart, rng, game, log, out = cartlab.Cart(book), random.Random(5), Game(book), report.Log(book), []
    wid = next(w.id for w in book.witnesses.values() if w.calm & set(book.start) and w.hard & set(book.start))
    wit = book.witnesses[wid]
    calm, hard = sorted(wit.calm & set(book.start)), sorted(wit.hard & set(book.start))
    game.greet(wid)
    cart.talk(wid)
    log.asked, log.turns, _ = made_up(book, rng, 60)
    log.asked = [250, 251, 252, 253]
    put(cart.lab, book, log.asked, log.turns, False)
    last = [max((i for i, t in enumerate(log.turns) if t["w"] == w), default=0xFF) for w in range(4)]
    cart.lab.m.e3ram[RAM_LOG][LH + 8:LH + 12] = bytes(last)
    log.gap = 254
    cart.lab.m.e3ram[RAM_LOG][LH + 1] = 254
    longest, bad = timed(cart.lab), []
    for i in range(16):                             # (every fourth pair is two of a kind)
        toks = [rng.choice([calm, hard][i % 2 if i % 8 < 6 else 0])]
        log.say(game, wid, toks)
        cart.say(toks)
        wrong = same_log(cart.lab, book, log)
        if wrong:
            bad.append(f"after {toks[0]}: {wrong}")
    merged = sum(t["kind"] == report.TOGETHER for t in log.turns[60:])
    out.append((not bad and merged > 0 and log.lost, f"a log over half full: {len(log.turns)} turning points, {merged} put together as they came {bad[:2]}"))
    cart.lab.finish(out)
    return out, {k: (v, given(cart.lab, k)) for k, v in longest.items()}


def shown(lab):
    """The squares as the beam draws them: a frame's writes to the players' shapes, put where they land."""
    m = lab.m
    m.logging, m.writes = True, []
    top = m.line()
    lab.frame()
    m.logging = False
    rows = {}
    old, new = [0, 0], [0, 0]                            # both players wait for the other's write (VDELP)
    writes = [(ln - top, cyc, reg, v) for ln, cyc, reg, v, _ in m.writes if reg in (0x1B, 0x1C)]
    for ln in sorted({w[0] for w in writes}):
        eight, ws = [None] * 6, [w for w in writes if w[0] == ln]
        if len(ws) != 7:
            continue
        for _, cyc, reg, v in ws:
            k = reg - 0x1B
            new[k] = v
            old[1 - k] = new[1 - k]
            for i in range(6):                           # copy i starts at dot 56 + 8i: what stands there when the beam comes
                if 68 + 56 + 8 * i >= cyc * 3:
                    eight[i] = old[i % 2]
        rows[ln] = eight
    if len(rows) != 2 * send.N:
        return f"{len(rows)} lines"
    out = []
    for i, ln in enumerate(sorted(rows)):
        dots = "".join(f"{b:08b}" for b in rows[ln])
        row = [c == "1" for c in dots[send.DOT:send.DOT + send.N]]
        if i % 2 == 0:
            out.append(row)
        elif out[-1] != row:
            return f"line {ln} is not as the one above"
    return out


def ways():
    """The code's page: in, and out of it at every moment; SELECT and RESET; both displays; the colours; what the beam draws."""
    import mkrows
    from rows import colours
    cart, book = at_note(0)
    lab, out = cart.lab, []
    longest = timed(lab)
    table = lambda: [lab.m.e3ram[3][0x300 + 79 - r] for r in range(80)]
    note, tint = lab.picture(), table()
    inked = {y for _, y in note}
    tinted = lambda: all(a == b for y, (a, b) in enumerate(zip(table(), tint)) if y in inked)
    cols = [tint[6 * r] for r in range(13)]
    want = [book.colour] * 2 + [mkrows.SAYS] * 3 + [None] + [book.colour] * 4 + [None] + [mkrows.DOES] * 2
    out.append((all(w in (None, c) for c, w in zip(cols, want)), "the report's screen has its colours"))
    frame = lab.run.frame
    for display in (0, 1):
        lab.run.frame = lambda d=bool(display), **k: frame(**{**k, "left_a": d})
        for wait in list(range(0, 14)) + [20, 45, 70, 200]:
            lab.frame("R")
            lab.frames(wait)
            lab.frame("L" if wait % 2 else "", fire=wait % 2 == 0)
            lab.frames(60)
            if cart.z("scr") != S_NOTE or cart.z("room") or lab.picture() != note or not tinted():
                out.append((False, f"out again after {wait} frames: not the report as it was"))
        opened(cart)
        lab.press(select=True)
        lab.frames(20)
        out.append((cart.z("room") == ROOM_CODE, f"display {display}: in, and out again after 0 to 200 frames, and SELECT does nothing"))
        out.append((table()[64:] == colours(mkrows.lists([load_book(p) for p in (cartlab.ROOT / "books" / b for b in cartlab.SHELF)])[0][-1])[64:], "the words under the code are white and yellow"))
        squares, seen = code(lab), shown(lab)
        out.append((seen == squares, "the television has the code, each square two lines high and a dot wide" + ("" if seen == squares else f": NOT: {seen if isinstance(seen, str) else ''}")))
        if not display:
            back(cart)
    lab.press(reset=True)
    cart.until(lambda: cart.z("scr") == S_SHELF and cart.drawn())
    out.append((cart.z("room") == 0 and cart.solved() == 1, "RESET goes to the shelf, and the book is marked"))
    cart.open(1)
    cart.book = load_book(cartlab.ROOT / "books" / cartlab.SHELF[1])
    asked, turns, lost, gap = kept(lab)
    out.append(((asked, turns, lost, gap) == ([0] * 4, [], False, 0), "a book opened: the log is empty"))
    cart.talk(list(cart.book.witnesses)[0])
    said = cart.say([cart.book.start[0]])
    out.append((bool(said) and sum(kept(lab)[0]) == 1, "and the next case is played as any"))
    lab.finish(out)
    return out, {k: (v, given(lab, k)) for k, v in longest.items()}


PARTS = {**{f"play{n}{e}": (played, n, eid, 1000 * n + 500 * e, (0, 20, 32)[e]) for n, b in enumerate(cartlab.SHELF)
            for e, eid in enumerate(load_book(cartlab.ROOT / "books" / b).endings)},
         **{f"logs{n}": (logs, n, 7 + n) for n in range(4)}, "ways": (ways,), "full": (full,)}


def one(name):
    f, *args = PARTS[name]
    try:
        return f(*args)
    except (AssertionError, vcs.Stop) as e:
        return [(False, f"{name}: {e}")], {}


def late(most):
    """The pieces of work that take longer than the time they are given, with 2 ticks to spare."""
    return [(name, v) for name, v in most.items() if v[0] / 64 + 2 > v[1]]


def run(names):
    with multiprocessing.get_context("fork").Pool(max(1, min(len(names), (os.cpu_count() or 2) - 2))) as pool:
        ran = pool.map(one, names, 1)
    results, most = [r for rs, _ in ran for r in rs], {}
    for _, longest in ran:
        for name, (n, ask) in longest.items():
            most[name] = max(most.get(name, (0, 0)), (n, ask))
    for name, (n, ask) in most.items():
        results.append((not late({name: (n, ask)}), f"{name}: {n / 64:.1f} ticks at most, asks for {ask}"))
    return results


@unittest.skipUnless(cartlab.ROM.exists(), "build the ROM first: make")
class Report(unittest.TestCase):
    def test_the_report_and_its_code(self):
        for ok, text in run(list(PARTS)):
            with self.subTest(text):
                self.assertTrue(ok, text)


if __name__ == "__main__":
    results = run(sys.argv[1:] or list(PARTS))
    for ok, text in results:
        print(("  ok    " if ok else "  FAIL  ") + text)
    print("ALL PASS" if all(ok for ok, _ in results) else "SOMETHING FAILED")
    sys.exit(0 if all(ok for ok, _ in results) else 1)
