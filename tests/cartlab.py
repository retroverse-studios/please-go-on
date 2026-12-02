"""Play the cartridge in the lab kit's cycle-exact 6507 (kit/tools/vcs.py),
beside the Python model, for the tests.

    cart = Cart(book)             # build/please-go-on.bin: title, shelf, the book, its witness list
    cart.talk("tom")              # through the list with the stick
    lines = cart.say("I SAW THE BOAT".split())   # the lines it printed

Words are put into the sentence directly, and fire is held to say it: the
joystick's word picking has its own test. Everything else goes through the
cartridge's own code.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "kit" / "tools"))
sys.path.insert(0, str(ROOT / "tools"))

from labtest import Lab  # noqa: E402
from engine import WIDTH, wrap  # noqa: E402
from font import cells, uncells  # noqa: E402

ROM = ROOT / "build" / "please-go-on.bin"
SYM = ROOT / "build" / "please-go-on.sym"
SAY_HOLD = 40
QUEUE = 0x200          # the queue of lines, in RAM_SCR
CNT = 0x100            # the counter page, in RAM_WRK
C_ENDING = 0x91
C_SOLVED = 0xE0
S_OPEN, S_TITLE, S_SHELF, S_SPIN = 0, 6, 7, 8
# The books in the shelf's order, as the Makefile packs them.
SHELF = ["dark-light", "one-passenger-short", "night-operator", "signs-of-life"]


def expected_lines(game_result, toks) -> list:
    """What the cartridge should print for one sentence, as rows of cells."""
    out = [">" + x for x in wrap(" ".join(toks), WIDTH - 1)]
    out += wrap(game_result.reply)
    if game_result.mood:
        out += wrap(f"({game_result.mood})")
    if game_result.new_words:
        label = "NEW WORD" if len(game_result.new_words) == 1 else "NEW WORDS"
        out += wrap(f"{label}: {' '.join(game_result.new_words)}")
    if game_result.act_notice:
        out += wrap(game_result.act_notice)
    return [cells(x).ljust(WIDTH) for x in out]


class Cart:
    def __init__(self, book, flicker=False, open_book=True):
        self.book = book
        self.lab = Lab(str(ROM), str(SYM))
        if flicker:                         # the left difficulty switch at A
            frame = self.lab.run.frame
            self.lab.run.frame = lambda **k: frame(left_a=True, **k)
        self.lab.frames(10)
        self.until(lambda: self.z("scr") == S_TITLE and self.drawn())
        self.press(fire=True)               # the title, to the shelf
        if open_book:
            self.open(SHELF.index(book.path.parent.name))

    def open(self, item, skip=True):
        """From the shelf, open item `item`: along the shelf, fire, the date
        spins (fire lands it at once, if skip), and past the opening."""
        self.until(lambda: self.z("scr") == S_SHELF and self.drawn())
        while self.z("lsel") != item:
            self.press("R")
        self.press(fire=True)
        self.until(lambda: self.z("scr") == S_SPIN and self.drawn())
        if skip:
            self.press(fire=True)
        self.until(lambda: self.z("scr") == S_OPEN)
        self.wait()
        self.press(fire=True)               # past the opening
        self.wait()

    def drawn(self):
        """The library's picture and its rows are all in."""
        return self.z("lart") == self.z("lend") and self.z("ltodo") == 0 and self.idle()

    def until(self, cond, limit=2000):
        n = 0
        while not cond():
            self.lab.frame()
            n += 1
            if n > limit:
                raise AssertionError("the cartridge never got there")

    # ---------------------------------------------------------- reading it
    def z(self, name, i=0):
        return self.lab.z(name, i)

    def poke(self, name, value, i=0):
        self.lab.m.ram[((self.lab.sym[name] & 0x7F) + i) & 0x7F] = value

    def idle(self):
        z = self.z
        return (z("phase") == 0 and z("qhead") == z("qtail") and z("pcol") == 24
                and z("rqh") == z("rqt") and z("todo") == 0 and z("drow") == 0xFF
                and z("evts") == 0
                and z("dirty") == 0 and z("dirty", 1) == 0)

    def wait(self, limit=3000, fast=False):
        n = 0
        while not self.idle():
            # fire while it prints, to print the rest at once
            z = self.z
            printing = z("phase") or z("qhead") != z("qtail") or z("pcol") != 24
            self.lab.frame(fire=bool(fast and printing and n % 6 < 2))
            n += 1
            if n > limit:
                raise AssertionError("the cartridge never went idle")
        self.lab.frames(2)

    def press(self, stick="", fire=False, select=False):
        self.lab.press(stick, fire=fire, select=select)

    def queue_line(self, i) -> str:
        ram = self.lab.m.e3ram[1]
        a = QUEUE + (i & 15) * 32
        return bytes(ram[a:a + WIDTH]).decode("latin1")

    def screen(self) -> list:
        ram = self.lab.m.e3ram[1]
        return [uncells(bytes(ram[r * 32:r * 32 + WIDTH]).decode("latin1")) for r in range(13)]

    def cells(self, r) -> str:
        """Screen row r as stored: one character a cell, M and W as two."""
        ram = self.lab.m.e3ram[1]
        return bytes(ram[r * 32:r * 32 + WIDTH]).decode("latin1")

    def held(self) -> set:
        out = set()
        for i, w in enumerate(self.book.words):
            if self.z("held", i >> 3) & (1 << (i & 7)):
                out.add(w)
        return out

    def flags(self, bits: dict) -> set:
        f = self.z("flags")
        return {name for name, b in bits.items() if f & b}

    def trust(self) -> dict:
        return {wid: self.z("trust", i) for i, wid in enumerate(self.book.witnesses)}

    def ending(self) -> int:
        return self.lab.m.e3ram[2][CNT + C_ENDING]

    def solved(self) -> int:
        return self.lab.m.e3ram[2][CNT + C_SOLVED]

    # ---------------------------------------------------------- playing it
    def talk(self, wid) -> list:
        """From the list of witnesses, talk to wid. Returns the greeting's lines."""
        target = list(self.book.witnesses).index(wid)
        while self.z("wid") != target:
            self.press("D")
        self.wait()
        before = self.z("qtail")
        self.press(fire=True)
        self.wait(fast=True)
        return self.lines_since(before)

    def goodbye(self):
        """TALK, then GOODBYE, with the stick."""
        while self.z("grp") != len(self.book.groups):
            self.press("L")
        self.wait()
        while self.z("gcur") != 3:
            self.press("D")
        self.press(fire=True)
        self.wait()

    def lines_since(self, start) -> list:
        n = (self.z("qtail") - start) & 15
        return [self.queue_line(start + i) for i in range(n)]

    def say(self, toks) -> list:
        for i, t in enumerate(toks):
            self.poke("sent", self.book.words.index(t), i)
        self.poke("slen", len(toks))
        before = self.z("qtail")
        self.poke("hold", SAY_HOLD - 2)     # as if fire had been held this long
        for _ in range(3):
            self.lab.frame(fire=True)
        self.lab.frame()
        self.wait(fast=True)
        return self.lines_since(before)
