#!/usr/bin/env python3
"""Tests for the engine, the book checker and the solver.

    python3 -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import book as bookcheck  # noqa: E402
import solve  # noqa: E402
from engine import GLYPH, Game, fill, load_book, match, parse_pattern, wrap  # noqa: E402
from font import GLYPH_CODES, cells as to_cells  # noqa: E402

DARK_LIGHT = ROOT / "books" / "dark-light"
PASSENGER = ROOT / "books" / "one-passenger-short"
NIGHT = ROOT / "books" / "night-operator"
SIGNS = ROOT / "books" / "signs-of-life"


class Matching(unittest.TestCase):
    def test_gaps_take_as_few_words_as_they_can(self):
        p = parse_pattern("* I *")
        self.assertEqual(match(p, "I SAW I".split()), [[], ["SAW", "I"]])

    def test_a_plus_gap_needs_a_word(self):
        p = parse_pattern("* I +")
        self.assertIsNone(match(p, ["I"]))
        self.assertEqual(match(p, "WHERE WAS I THEN".split()), [["WHERE", "WAS"], ["THEN"]])

    def test_either_word(self):
        p = parse_pattern("* (LAMP|LIGHT) *")
        self.assertIsNotNone(match(p, "THE LIGHT".split()))
        self.assertIsNone(match(p, "THE BOAT".split()))


class Text(unittest.TestCase):
    def setUp(self):
        self.book = load_book(DARK_LIGHT)

    def test_reflection_swaps_i_and_you(self):
        self.assertEqual(fill(self.book, "YOU {1}?", [["I", "SAW", "MY", "BOAT"]]),
                         "YOU YOU SAW YOUR BOAT?")

    def test_an_empty_gap_closes_up(self):
        self.assertEqual(fill(self.book, "WHY {1}?", [[]]), "WHY?")

    def test_text_without_gaps_is_left_alone(self):
        self.assertEqual(fill(self.book, "WHAT FOR? ... ALL RIGHT.", []), "WHAT FOR? ... ALL RIGHT.")

    def test_m_and_w_take_two_cells(self):
        self.assertEqual(wrap("WWWWWWWWWWWW W"), ["WWWWWWWWWWWW", "W"])
        self.assertEqual(wrap("AAAAAAAAAAAA A"), ["AAAAAAAAAAAA A"])


class DarkLight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = load_book(DARK_LIGHT)
        cls.result = solve.solve(cls.book)

    def test_the_book_checks_clean(self):
        errors, _warnings = bookcheck.check(self.book)
        self.assertEqual(errors, [])

    def test_every_ending_can_be_reached(self):
        self.assertEqual(set(self.result["endings"]), set(self.book.endings))

    def test_nobody_gets_stuck(self):
        self.assertEqual(self.result["stuck"], [])

    def test_every_rule_fires_somewhere(self):
        rules = {r.id for w in self.book.witnesses.values() for r in w.rules}
        self.assertEqual(rules - self.result["fired"], set())

    def test_the_solvers_paths_play_in_the_game(self):
        # The solver and a real game must agree: replay each shortest path.
        for eid in self.book.endings:
            game = Game(self.book)
            ending = None
            for wid, sent in solve.ending_path(self.result, eid):
                ending = game.say(wid, list(sent)).ending
            self.assertEqual(ending, eid)

    def test_the_walkthrough_reaches_nells_ending(self):
        game = Game(self.book)
        wid, ending = None, None
        for line in (DARK_LIGHT / "walkthrough.txt").read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                wid = line[1:]
                game.greet(wid)
                continue
            toks = line.split()
            if game.check_sentence(toks) is None:
                ending = game.say(wid, toks).ending or ending
        self.assertEqual(ending, "nell")

    def test_tom_will_not_talk_about_the_lamp_until_he_trusts_you(self):
        game = Game(self.book)
        res = game.say("tom", ["LAMP"])
        self.assertEqual(res.new_words, [])
        self.assertEqual(game.trust["tom"], 1)
        self.assertTrue(res.mood)
        for _ in range(3):
            game.say("tom", ["BOAT"])
        res = game.say("tom", ["LAMP"])
        self.assertEqual(sorted(res.new_words), ["OIL", "WATCH"])

    def test_fenwick_says_nothing_until_the_logbook(self):
        game = Game(self.book)
        res = game.say("fenwick", ["TOM"])
        self.assertIn(res.reply, self.book.witnesses["fenwick"].nothing)

    def test_stray_words_are_passed_over(self):
        game = Game(self.book)
        kept, dropped = game.hear("What happened to the light, Tom's lamps? LEDGER xyzzy")
        self.assertEqual(kept, ["WHAT", "HAPPENED", "TO", "THE", "LIGHT", "TOM", "LAMP"])
        # LEDGER is in the book but not held yet, and is dropped no differently
        self.assertEqual(dropped, ["LEDGER", "XYZZY"])
        self.assertLessEqual(len(game.hear("I " * 20)[0]), 8)

    def test_other_words_are_heard_as_the_books(self):
        game = Game(self.book)
        self.assertEqual(game.hear("Where is your father's lighthouse?")[0],
                         ["WHERE", "IS", "YOUR", "ABEL", "LIGHT"])

    def test_every_witness_answers_what_happened(self):
        for wid in self.book.witnesses:
            res = Game(self.book).say(wid, ["WHAT", "HAPPENED"])
            self.assertNotIn(res.reply, self.book.witnesses[wid].nothing, wid)

    def test_replies_are_taken_in_turn(self):
        game = Game(self.book)
        a = game.say("abel", ["YOU"]).reply
        b = game.say("abel", ["YOU"]).reply
        c = game.say("abel", ["YOU"]).reply
        self.assertNotEqual(a, b)
        self.assertEqual(a, c)


class PassengerShort(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = load_book(PASSENGER)
        cls.result = solve.solve(cls.book)

    def test_the_book_checks_clean(self):
        errors, _warnings = bookcheck.check(self.book)
        self.assertEqual(errors, [])

    def test_every_ending_can_be_reached_and_nobody_gets_stuck(self):
        self.assertEqual(set(self.result["endings"]), set(self.book.endings))
        self.assertEqual(self.result["stuck"], [])

    def test_every_rule_fires_somewhere(self):
        rules = {r.id for w in self.book.witnesses.values() for r in w.rules}
        self.assertEqual(rules - self.result["fired"], set())

    def test_the_walkthrough_reaches_the_whole_dock_knowing(self):
        game = Game(self.book)
        wid, ending = None, None
        for line in (PASSENGER / "walkthrough.txt").read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                wid = line[1:]
                game.greet(wid)
                continue
            toks = line.split()
            self.assertIsNone(game.check_sentence(toks), line)
            ending = game.say(wid, toks).ending or ending
        self.assertEqual(ending, "teatime")

    def test_the_purser_says_nothing_useful_until_a_cabin(self):
        game = Game(self.book)
        res = game.say("gale", ["GALE"])
        self.assertIn(res.reply, self.book.witnesses["gale"].nothing)

    def test_danny_shuts_up_at_money_talk_and_warms_to_his_work(self):
        game = Game(self.book)
        game.say("danny", ["VANCE"])
        self.assertEqual(game.trust["danny"], 1)
        self.assertEqual(game.say("danny", ["YOU"]).new_words, ["WORK"])
        for _ in range(3):
            game.say("danny", ["WORK"])
        self.assertEqual(game.say("danny", ["PASSENGER"]).new_words, ["CABIN"])

    def test_pip_gives_your_words_back_in_another_order(self):
        res = Game(self.book).say("pip", ["SHE", "AND", "HE"])
        self.assertEqual(res.reply, "HE AND SHE! HE AND SHE!")

    def test_every_witness_answers_what_happened(self):
        for wid in self.book.witnesses:
            res = Game(self.book).say(wid, ["WHAT", "HAPPENED"])
            self.assertNotIn(res.reply, self.book.witnesses[wid].nothing, wid)



class NightOperator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = load_book(NIGHT)
        cls.result = solve.solve(cls.book)

    def test_the_book_checks_clean(self):
        errors, _warnings = bookcheck.check(self.book)
        self.assertEqual(errors, [])

    def test_every_ending_can_be_reached_and_nobody_gets_stuck(self):
        self.assertEqual(set(self.result["endings"]), set(self.book.endings))
        self.assertEqual(self.result["stuck"], [])

    def test_every_rule_fires_somewhere(self):
        rules = {r.id for w in self.book.witnesses.values() for r in w.rules}
        self.assertEqual(rules - self.result["fired"], set())

    def test_the_walkthrough_reaches_the_tape(self):
        game = Game(self.book)
        wid, ending = None, None
        for line in (NIGHT / "walkthrough.txt").read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                wid = line[1:]
                game.greet(wid)
                continue
            toks = line.split()
            self.assertIsNone(game.check_sentence(toks), line)
            ending = game.say(wid, toks).ending or ending
        self.assertEqual(ending, "tape")

    def test_the_program_turns_your_words_back(self):
        res = Game(self.book).say("program", ["I", "SAW", "HER"])
        self.assertEqual(res.reply, "WHY DO YOU SAY YOU SAW HER?")

    def test_the_program_remembers_words_you_never_said(self):
        res = Game(self.book).say("program", ["KEPT"])
        self.assertEqual(res.new_words, ["EXAMS"])
        self.assertIn("EARLIER YOU SAID", res.reply)

    def test_every_witness_answers_what_happened(self):
        for wid in self.book.witnesses:
            res = Game(self.book).say(wid, ["WHAT", "HAPPENED"])
            self.assertNotIn(res.reply, self.book.witnesses[wid].nothing, wid)



class SignsOfLife(unittest.TestCase):
    """The book in signs: every witness speaks only in glyphs."""

    @classmethod
    def setUpClass(cls):
        cls.book = load_book(SIGNS)
        cls.result = solve.solve(cls.book)

    def test_the_book_checks_clean(self):
        errors, _warnings = bookcheck.check(self.book)
        self.assertEqual(errors, [])

    def test_every_ending_can_be_reached_and_nobody_gets_stuck(self):
        self.assertEqual(set(self.result["endings"]), set(self.book.endings))
        self.assertEqual(self.result["stuck"], [])
        rules = {r.id for w in self.book.witnesses.values() for r in w.rules}
        self.assertEqual(rules - self.result["fired"], set())

    def test_the_walkthrough_ends_with_the_child(self):
        game = Game(self.book)
        wid, ending = None, None
        for line in (SIGNS / "walkthrough.txt").read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                wid = line[1:]
                game.greet(wid)
                continue
            toks = line.split()
            self.assertIsNone(game.check_sentence(toks), line)
            ending = game.say(wid, toks).ending or ending
        self.assertEqual(ending, "star")

    def test_every_word_is_a_sign(self):
        self.assertTrue(all(GLYPH.fullmatch(w) for w in self.book.words))
        self.assertEqual(set(self.book.words), set(self.book.glyphs))

    def test_every_sign_has_a_picture_on_the_cartridge(self):
        self.assertEqual(set(self.book.glyphs), set(GLYPH_CODES))

    def test_a_glyph_takes_two_cells(self):
        self.assertEqual(wrap(":FLAKE: " * 9), [":FLAKE: " * 7 + ":FLAKE:", ":FLAKE:"])
        self.assertEqual(len(to_cells(":FLAKE: :MOON:")), 5)

    def test_a_glyph_is_heard_by_its_name_or_its_emoji(self):
        game = Game(self.book)
        self.assertEqual(game.hear("hand eye \u2b55")[0], [":HAND:", ":EYE:", ":RING:"])
        self.assertEqual(game.hear(":key:"), ([], [":KEY:"]))      # not held yet

    def test_the_child_turns_your_signs_round(self):
        res = Game(self.book).say("child", [":RING:", ":EYE:"])
        self.assertEqual(res.reply, ":HAND: :EYE:? :HAND: :EYE:!")


if __name__ == "__main__":
    unittest.main()
