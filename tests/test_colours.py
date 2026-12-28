#!/usr/bin/env python3
"""The colours on the cartridge (tools/mkrows.py, src/colour.inc): each line of
talk in its speaker's colour, yellow for what the stick and fire do, and the
library's pictures out of sight until they are whole.

Needs the ROM: `make` first.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cartlab  # noqa: E402
from cartlab import Cart  # noqa: E402
from engine import WIDTH, Game, load_book, wrap  # noqa: E402
import mkrows  # noqa: E402
from rows import colours  # noqa: E402
import solve  # noqa: E402
from font import uncells  # noqa: E402

BOOKS = [cartlab.ROOT / "books" / b for b in cartlab.SHELF]
WIT, YOU, NEWS = 0, 1, 2
S_WHO, S_TALK, S_ENDWAIT, S_END = 1, 2, 3, 4


def table(cart):
    """The colour of each of the picture's 80 rows, from the top."""
    ram = cart.lab.m.e3ram[3]
    return [ram[0x300 + 79 - r] for r in range(80)]


def text_rows(cart):
    """The colour of each of the 13 rows of text. All six of its rows of dots agree."""
    t, out = table(cart), []
    for r in range(13):
        band = set(t[6 * r:6 * r + 6])
        assert len(band) == 1, f"row {r} is in {band}"
        out.append(band.pop())
    return out


@unittest.skipUnless(cartlab.ROM.exists(), "build the ROM first: make")
class Colours(unittest.TestCase):
    def finish(self, cart):
        results = []
        cart.lab.finish(results)
        for ok, text in results:
            self.assertTrue(ok, text)

    def check_talk(self, cart, book, low=mkrows.DOES):
        got, ram = text_rows(cart), cart.lab.m.e3ram[1]
        who = {WIT: book.colour, YOU: mkrows.SAYS, NEWS: mkrows.NEWS}
        for r in range(1, 6):
            if cart.screen()[r].strip():
                self.assertEqual(got[r], who[ram[r * 32 + 24]], f"row {r}: {cart.screen()[r]}")
        self.assertEqual((got[0], got[6]), (book.colour, mkrows.SAYS))
        self.assertEqual(got[9:13], [low] * 4)

    def play(self, path):
        """The shortest way to the book's first ending, every line's voice held to the model."""
        book = load_book(path)
        game, cart = Game(book), Cart(book)
        rows = text_rows(cart)
        self.assertEqual(rows[0:2] + rows[3:7] + rows[8:9] + rows[12:],
                         [book.colour, mkrows.NEWS] + [book.colour] * 4 + [mkrows.DOES] * 2)
        ram, current, seen = cart.lab.m.e3ram[1], None, set()
        voices = lambda a, n: [ram[cartlab.QUEUE + ((a + i) & 15) * 32 + 24] for i in range(n)]
        for wid, toks in solve.ending_path(solve.solve(book), next(iter(book.endings))):
            if wid != current:
                if current:
                    cart.goodbye()
                game.greet(wid)
                a = cart.z("qtail")
                n = len(cart.talk(wid))
                self.assertEqual(voices(a, n), [WIT] * n, f"{wid}'s greeting")
                current = wid
            res, a = game.say(wid, list(toks)), cart.z("qtail")
            n = len(cart.say(list(toks)))
            you, wit = len(wrap(" ".join(toks), WIDTH - 1)), len(wrap(res.reply))
            want = [YOU] * you + [WIT] * wit + [NEWS] * (n - you - wit)
            self.assertEqual(voices(a, n), want, " ".join(toks))
            seen |= set(want)
            self.check_talk(cart, book, mkrows.DIM if res.ending else mkrows.DOES)
        self.assertEqual(seen, {WIT, YOU, NEWS})
        self.assertEqual(cart.z("scr"), S_ENDWAIT)
        rows = text_rows(cart)                          # FIRE: READ ON, and the words out of reach
        self.assertEqual(rows[7:9], [mkrows.DOES, mkrows.DIM])
        cart.press(fire=True)
        cart.wait()
        self.assertEqual(cart.z("scr"), S_END)
        for r, (text, col) in enumerate(zip(cart.screen(), text_rows(cart))):
            if text.strip():
                rule = r < 3 or set(text.strip()) == {"-"}
                self.assertEqual(col, mkrows.DOES if r == 12 else book.colour if rule else mkrows.SAYS, text)
        self.finish(cart)

    def test_the_first_book(self):
        self.play(BOOKS[0])

    def test_the_second_book(self):
        self.play(BOOKS[1])

    def test_the_third_book(self):
        self.play(BOOKS[2])

    def test_the_fourth_book(self):
        self.play(BOOKS[3])

    def test_the_library(self):
        books = [load_book(p) for p in BOOKS]
        lists, at = mkrows.lists(books)
        want = lambda name, i=0: colours(lists[at[name] + i])
        cart = Cart(books[0], open_book=False)
        dark = 0
        while cart.z("lart") != cart.z("lend"):         # the picture is not seen until it is whole
            self.assertEqual(set(table(cart)), {0}, f"frame {cart.lab.n}")
            cart.lab.frame()
            dark += 1
        self.assertLess(dark, 20)
        cart.until(cart.drawn)
        cart.lab.frames(2)
        for i in range(len(mkrows.art.ITEM_CELLS)):     # along the shelf: its colour is the item's
            self.assertEqual(table(cart)[:78], want("ROWS_SHELF", i)[:78], f"item {i}")
            cart.press("R")
            cart.until(cart.drawn)
            cart.lab.frames(2)
        cart.press(fire=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SPIN and cart.drawn())
        cart.lab.frames(3)
        self.assertEqual(table(cart)[:78], want("ROWS_ROLL")[:78])      # rolling, in green
        cart.until(lambda: cart.z("lrem") == cart.z("lrem", 1) == 0)
        cart.lab.frames(2)
        self.assertEqual(table(cart)[:78], want("ROWS_LAND")[:78])      # landed, in the book's colour
        cart.lab.press("", reset=True)
        cart.until(lambda: cart.z("scr") == cartlab.S_SHELF and cart.drawn())
        cart.lab.frames(2)
        self.assertEqual(table(cart)[:78], want("ROWS_SHELF")[:78])
        self.finish(cart)


if __name__ == "__main__":
    unittest.main()
