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
PASSENGER = cartlab.ROOT / "books" / "one-passenger-short"
NIGHT = cartlab.ROOT / "books" / "night-operator"
SIGNS = cartlab.ROOT / "books" / "signs-of-life"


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
    def play(self, steps, flicker=False, path=DARK_LIGHT):
        book = load_book(path)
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

    def every_ending(self, path):
        book = load_book(path)
        result = solve.solve(book)
        for eid in book.endings:
            steps, current = [], None
            for wid, sent in solve.ending_path(result, eid):
                if wid != current:
                    steps.append((wid, None))
                    current = wid
                steps.append((None, list(sent)))
            with self.subTest(book=book.id, ending=eid):
                self.assertEqual(self.play(steps, path=path), eid)

    # (A book a test, so that tests/run.py can play them side by side.)
    def test_every_ending_of_the_first_book(self):
        self.every_ending(DARK_LIGHT)

    def test_every_ending_of_the_second_book(self):
        self.every_ending(PASSENGER)

    def test_every_ending_of_the_third_book(self):
        self.every_ending(NIGHT)

    def test_every_ending_of_the_fourth_book(self):
        self.every_ending(SIGNS)

    def test_random_sentences_in_the_first_book(self):
        self.random_sentences(DARK_LIGHT, 1871)

    def test_random_sentences_in_the_second_book(self):
        self.random_sentences(PASSENGER, 1909)

    def test_random_sentences_in_the_third_book(self):
        self.random_sentences(NIGHT, 1966)

    def test_random_sentences_in_the_fourth_book(self):
        self.random_sentences(SIGNS, 2190)

    def random_sentences(self, *one):
        # Sentences from the words held, any order, to every witness: the
        # matcher's backtracking and the reflection get a wide workout.
        for path, seed in (one,):
            book = load_book(path)
            rng = random.Random(seed)
            model = Game(book)
            steps = []
            for _ in range(12 if path == DARK_LIGHT else 8):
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
            with self.subTest(book=book.id):
                self.play(steps, path=path)

    def test_the_walkthrough_plays_the_same_with_flicker(self):
        # The left difficulty switch at A: the flicker picture, whose frames
        # must keep time as the scanline picture's do.
        self.assertEqual(self.play(script(DARK_LIGHT / "walkthrough.txt"), flicker=True), "nell")

    def test_the_walkthrough_plays_the_same(self):
        t = time.time()
        self.assertEqual(self.play(script(DARK_LIGHT / "walkthrough.txt")), "nell")
        print(f"\n  walkthrough on the cartridge: {time.time() - t:.0f}s", file=sys.stderr)

    def test_the_second_book_plays_the_same(self):
        self.assertEqual(self.play(script(PASSENGER / "walkthrough.txt"), path=PASSENGER), "teatime")

    def test_the_third_book_plays_the_same(self):
        self.assertEqual(self.play(script(NIGHT / "walkthrough.txt"), path=NIGHT), "tape")

    def test_the_fourth_book_plays_the_same_in_signs(self):
        self.assertEqual(self.play(script(SIGNS / "walkthrough.txt"), path=SIGNS), "star")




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


@unittest.skipUnless(cartlab.ROM.exists(), "build the ROM first: make")
class Library(unittest.TestCase):
    """The title, the shelf, the date spin, and the ways back to the shelf."""

    def finish(self, cart):
        results = []
        cart.lab.finish(results)
        for ok, text in results:
            self.assertTrue(ok, text)

    def test_the_shelf(self):
        book = load_book(DARK_LIGHT)
        cart = Cart(book, open_book=False)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        rows = cart.screen()
        self.assertEqual(rows[0].strip(), "CHOOSE A BOOK")
        self.assertEqual(rows[1].index("#"), 3)          # over the first spine
        self.assertEqual([r.strip() for r in rows[10:13]],
                         ["THE DARK LIGHT", "GANNET ROCK, 1871", "FIRE: OPEN THE BOOK"])
        self.assertEqual(rows[9].strip(), "")            # nothing solved yet
        for _ in range(4):                                 # along to the librarian's terminal
            cart.press("R")
        cart.until(cart.drawn)
        rows = cart.screen()
        self.assertEqual(rows[1].index("#"), 19)
        self.assertEqual(rows[12].strip(), "NOT WIRED UP YET")
        cart.press(fire=True)                              # not wired up: nothing opens
        cart.lab.frames(10)
        self.assertEqual(cart.z("scr"), cartlab.S_SHELF)
        cart.press("L")                                    # back along to 2190, and round
        cart.until(cart.drawn)
        self.assertEqual(cart.screen()[10].strip(), "SIGNS OF LIFE")
        for _ in range(2):
            cart.press("R")
        cart.until(cart.drawn)
        self.assertEqual(cart.z("lsel"), 0)
        self.finish(cart)

    def test_the_date_spins_back_and_the_book_opens(self):
        book = load_book(PASSENGER)
        cart = Cart(book, open_book=False)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        cart.press("R")
        cart.press(fire=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SPIN)
        self.assertEqual((cart.z("lyr", 1), cart.z("lyr")), (0x19, 0x66))   # the librarian's year
        years = set()
        cart.until(lambda: years.add((cart.z("lyr", 1), cart.z("lyr"))) or cart.z("scr") == cartlab.S_OPEN)
        self.assertIn((0x19, 0x09), years)
        self.assertGreater(len(years), 40)                 # it rolled through the years between
        self.assertNotIn((0x19, 0x08), years)              # and did not overshoot
        self.assertEqual(cart.z("bsl"), cart.lab.sym["FIRST_BOOK_SL"] + 11)
        cart.wait()
        self.assertEqual(cart.screen()[0].strip(), "ONE PASSENGER SHORT")
        self.finish(cart)

    def test_the_date_spins_forward_to_a_later_book(self):
        cart = Cart(load_book(SIGNS), open_book=False)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        for _ in range(3):
            cart.press("R")
        cart.press(fire=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SPIN)
        self.assertEqual((cart.z("lyr", 1), cart.z("lyr")), (0x19, 0x66))   # the librarian's year
        years = []
        cart.until(lambda: years.append((cart.z("lyr", 1), cart.z("lyr"))) or cart.z("scr") == cartlab.S_OPEN)
        self.assertEqual(years, sorted(years))             # only ever forward
        self.assertIn((0x20, 0x00), years)                 # through 2000
        self.assertEqual(years[-1], (0x21, 0x90))          # and lands on 2190
        self.assertNotIn((0x21, 0x91), years)
        cart.wait()
        self.assertEqual(cart.screen()[0].strip(), "SIGNS OF LIFE")
        self.finish(cart)

    def test_the_librarians_own_year_does_not_spin(self):
        cart = Cart(load_book(NIGHT), open_book=False)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        for _ in range(3):
            cart.press("L")
        cart.press(fire=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SPIN)
        years = set()
        cart.until(lambda: years.add((cart.z("lyr", 1), cart.z("lyr"))) or cart.z("scr") == cartlab.S_OPEN)
        self.assertEqual(years, {(0x19, 0x66)})
        cart.wait()
        self.assertEqual(cart.screen()[0].strip(), "THE NIGHT OPERATOR")
        self.finish(cart)

    def test_back_to_the_shelf_and_a_solved_book_is_marked(self):
        book = load_book(PASSENGER)
        cart = Cart(book)
        for _ in range(len(book.witnesses)):              # the list's last line
            cart.press("D")
        cart.wait()
        self.assertEqual(cart.screen()[8].strip(), "BACK TO THE SHELF")
        cart.press(fire=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        self.assertEqual(cart.z("lsel"), 1)                 # the arrow on the book just left
        self.assertEqual(cart.solved(), 0)
        # the shortest play to an ending, then fire three times: the end, the report, and the shelf
        cart.open(1)
        result = solve.solve(book)
        current = None
        for wid, sent in solve.ending_path(result, "list"):
            if wid != current:
                if current:
                    cart.goodbye()
                cart.talk(wid)
                current = wid
            cart.say(list(sent))
        self.assertEqual(cart.ending(), list(book.endings).index("list") + 1)
        cart.press(fire=True)
        cart.wait()
        self.assertEqual(cart.screen()[12].strip(), "FIRE: YOUR REPORT")
        cart.press(fire=True)                             # tests/test_report.py has the report
        cart.wait()
        self.assertEqual(cart.screen()[12].strip(), "FIRE: BACK TO THE SHELF")
        cart.press(fire=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        self.assertEqual(cart.solved(), 2)
        self.assertEqual(cart.screen()[9].index("*"), 6)   # under the 1909 spine
        # RESET in the middle of a book: the shelf again, the mark kept
        cart.open(0)
        cart.book = load_book(DARK_LIGHT)
        cart.talk("tom")
        cart.lab.press("", reset=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        self.assertEqual(cart.solved(), 2)
        self.assertEqual(cart.z("lsel"), 0)
        self.finish(cart)


if __name__ == "__main__":
    unittest.main()
