#!/usr/bin/env python3
"""The cartridge against the Python model: the same book, the same
sentences, the same lines printed, letter for letter, and the same state.

Needs the ROM: `make` first. Slow (the 6507 is modelled cycle by cycle),
so `make test` runs it; `python3 -m unittest tests.test_engine` skips it.
"""

import random
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cartlab  # noqa: E402
from cartlab import Cart, expected_lines  # noqa: E402
from engine import MAX_WORDS, WIDTH, Game, load_book, wrap  # noqa: E402
import solve  # noqa: E402
from font import cells  # noqa: E402

DARK_LIGHT = cartlab.ROOT / "books" / "dark-light"


def script(path):
    """A walkthrough as (witness, sentence) pairs; witness None for a sentence."""
    out = []
    for line in Path(path).read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            out.append((line[1:], None))
        else:
            out.append((None, line.split()))
    return out


@unittest.skipUnless(cartlab.ROM.exists(), "build the ROM first: make")
class Walkthrough(unittest.TestCase):
    def play(self, steps, flicker=False):
        book = load_book(DARK_LIGHT)
        flags = sorted(book.flags_set | book.flags_used)
        bits = {f: 1 << i for i, f in enumerate(flags)}
        game = Game(book)
        cart = Cart(book, flicker)
        self.assertEqual(bool(cart.z("flicker")), flicker)
        talking = False
        ending = None
        for wid, toks in steps:
            if wid:
                if talking:
                    cart.goodbye()
                got = cart.talk(wid)
                want = [cells(x).ljust(WIDTH) for x in wrap(game.greet(wid))]
                self.assertEqual(got, want, f"greeting from {wid}")
                talking = True
                current = wid
                continue
            if game.check_sentence(toks) is not None:
                continue
            res = game.say(current, toks)
            got = cart.say(toks)
            self.assertEqual(got, expected_lines(res, toks), " ".join(toks))
            self.assertEqual(cart.held(), set(game.held), " ".join(toks))
            self.assertEqual(cart.flags(bits), set(game.flags), " ".join(toks))
            self.assertEqual(cart.trust(), game.trust, " ".join(toks))
            self.assertEqual(cart.z("act"), game.act, " ".join(toks))
            if res.ending:
                ending = res.ending
                self.assertEqual(cart.ending(), list(book.endings).index(ending) + 1)
                break
        results = []
        cart.lab.finish(results)
        for ok, text in results:
            self.assertTrue(ok, text)
        return ending

    def test_every_ending_plays_the_same(self):
        book = load_book(DARK_LIGHT)
        result = solve.solve(book)
        for eid in book.endings:
            steps, current = [], None
            for wid, sent in solve.ending_path(result, eid):
                if wid != current:
                    steps.append((wid, None))
                    current = wid
                steps.append((None, list(sent)))
            with self.subTest(ending=eid):
                self.assertEqual(self.play(steps), eid)

    def test_random_sentences_play_the_same(self):
        # Sentences from the words held, any order, to every witness: the
        # matcher's backtracking and the reflection get a wide workout.
        book = load_book(DARK_LIGHT)
        rng = random.Random(1871)
        model = Game(book)
        steps = []
        for _ in range(12):
            wid = rng.choice(list(book.witnesses))
            steps.append((wid, None))
            for _ in range(10):
                held = sorted(model.held)
                toks = [rng.choice(held) for _ in range(rng.randint(1, MAX_WORDS))]
                steps.append((None, toks))
                if model.say(wid, toks).ending:
                    break
            if model.ending:
                break
        self.play(steps)

    def test_the_walkthrough_plays_the_same_with_flicker(self):
        # The left difficulty switch at A: the flicker picture, whose frames
        # must keep time as the scanline picture's do.
        self.assertEqual(self.play(script(DARK_LIGHT / "walkthrough.txt"), flicker=True), "nell")

    def test_the_walkthrough_plays_the_same(self):
        t = time.time()
        self.assertEqual(self.play(script(DARK_LIGHT / "walkthrough.txt")), "nell")
        print(f"\n  walkthrough on the cartridge: {time.time() - t:.0f}s", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(cartlab.ROM.exists(), "build the ROM first: make")
class Stick(unittest.TestCase):
    def test_words_are_picked_and_taken_back_with_the_stick(self):
        book = load_book(DARK_LIGHT)
        cart = Cart(book)
        cart.talk("abel")
        cart.press("R")                     # FOLK to ASK
        cart.wait()
        self.assertEqual(cart.screen()[8], " FOLK ASK THING DO TALK ")
        self.assertEqual(cart.cells(7), "----- ### --------------")   # arrows over ASK
        self.assertEqual(cart.cells(12)[23], "#")    # more words below
        self.assertEqual(cart.cells(9)[23], " ")     # none above
        cart.press("D")                     # WHO to WHAT
        cart.press(fire=True)
        cart.wait()
        self.assertEqual(cart.z("slen"), 1)
        self.assertEqual(book.words[cart.z("sent")], "WHAT")
        cart.press("L")                     # back to FOLK: I
        cart.press(fire=True)
        cart.wait()
        self.assertEqual(cart.screen()[6].rstrip(), ">WHAT I_")
        cart.press(select=True)             # SELECT takes back the last word
        cart.wait()
        self.assertEqual(cart.screen()[6].rstrip(), ">WHAT_")
        for _ in range(8):                  # FOLK's second page: its last four words
            cart.press("D")
        cart.wait()
        self.assertEqual(cart.cells(9)[23], "@")     # more words above
        self.assertEqual(cart.cells(12)[23], " ")    # none below
