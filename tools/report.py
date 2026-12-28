"""The report of a closed case: what its link holds after the #.

    python3 tools/report.py CODE         read one back
    python3 tools/report.py check        have the books changed since the edition they are known by?

The report page (site/please-go-on in the reports repo) reads the same letters.

Nothing in the engine is left to chance, so the page has the books and works
out every reply again. A whole conversation is too long for a code, but most
of it changes nothing: only the sentences after which something was different
are sent, the TURNING POINTS. The state at each is the same without the
others, and so the reply is too. The one thing the others do change is which
of a rule's replies comes next, and that is sent.

The first letter is the game: D is Please Go On. Then a string of bits, high
bit first, 0s to the end of its last byte, six bits a letter in SAFE:

  8      the edition of the books (EDITION)
  2      the book, in the order of BOOKS
  1      are the gaps below sent?
  6      how many turning points
  8 x 4  the sentences said to each witness, 255 at most, in the book's order
  then   for each turning point:
         gap   the sentences since the last one that changed nothing, in
               threes of bits: 7 is seven and go on. Left out if the bit above is 0
         2     its kind: 0 a sentence, 1 trust only, 2 trust put together, 3 a sentence without its words
         2     the witness
         kind 0: how many words (3 bits, less one), the words, and the reply (2 bits)
         kind 1: the one word that raised or lowered trust
         kind 2: the trust it came to (3 bits)
         kind 3: the rule, by its place in the witness's list (6 bits), and the reply (2 bits)
  last   on a byte of its own, a check: CHECK and every byte before it, added up, the low 8 bits

A word is a 0 and four bits if it is one of the book's SHORT words, or a 1
and its place in the book's list (6 or 7 bits). A sign of Signs of Life is
its place alone, 4 bits.

The code has room for MOST bytes. A case that needs more first loses its
gaps. Then trust moves of one witness with no sentence of theirs between them are
put together, the oldest first, and then the longest sentences lose their
words. Last, sentences that changed trust and nothing else are put together as
trust moves are. The page still tells it all from there, with less to say
about it.

That always fits. A book has 21 rules at most that change anything but trust,
and each does that once. Between two of them at most one trust move of each
witness is left.

The cartridge notes the turning points as they come (src/log.inc, which Log is
in Python) and packs them the same way (src/pack.inc). It has room for twice
HALF of them. When half full it puts a trust move with the one before as it
comes, and then the gaps do not add up and are not sent.

**The edition.** A report made today has to read the same in a year, so the
page keeps every edition of the books it was ever given. When a release has
different ones: give EDITION the next number, add its fingerprint to EDITIONS,
and run `make books` in the reports repo.
"""
import hashlib
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine  # noqa: E402
import solve  # noqa: E402
from font import GLYPHS  # noqa: E402

SAFE = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
GAME, CHECK, MOST = "D", 0xA5, 95
BOOKS = ["dark-light", "one-passenger-short", "night-operator", "signs-of-life"]
SHORT = "WHAT ABOUT THE TELL ME YOU I WHO WHERE WAS IS AND THAT KNOW SAID WHY".split()
EDITION = 1
EDITIONS = {1: "e12b89536a1bb779"}
FEWEST = [[9, 9, 9], [8, 8, 8], [8, 8, 8], [8, 8, 8]]       # the cartridge's: the fewest sentences to each ending. `check` looks at these too
SENTENCE, TRUST, TOGETHER, RULE = range(4)
HALF = 62


def load():
    return [engine.load_book(HERE.parent / "books" / b) for b in BOOKS]


def fewest(path):
    """The shortest way to each ending: [(witness, sentence)]."""
    b = engine.load_book(path)
    walk = solve.solve(b, solve.with_calm, whole=False)
    return {e: solve.ending_path(walk, e) for e in b.endings}


def cond(c):
    return ("" if c.want else "!") + c.name + (f"{c.op}{c.value}" if c.kind == "num" else "")


def edition_data(books):
    """All the page needs to play the books again. An ending has the fewest sentences that reach it."""
    out = []
    with ProcessPoolExecutor(len(books)) as pool:
        walks = list(pool.map(fewest, [b.path for b in books]))
    for b, walk in zip(books, walks):
        teach = {w for wit in b.witnesses.values() for r in wit.rules for w in r.teach} - set(b.start)
        out.append(dict(
            id=b.id, title=b.title, place=b.place, year=b.year, opening=b.opening, acts=b.acts, words=b.words, start=b.start,
            learn=len(teach), flags=sorted(b.flags_set), reflect=b.reflect if not b.glyphs else {},
            signs={f":{n}:": ["".join(r[:7]) for r in GLYPHS[n]] for n in (g.strip(":") for g in b.glyphs)},
            endings={k: dict(title=e.title, text=e.text, fewest=len(walk[k])) for k, e in b.endings.items()},
            witnesses=[dict(
                id=w.id, name=w.name, line=w.line, trust=w.trust, guard=w.guard, calm=sorted(w.calm), hard=sorted(w.hard),
                rules=[{k: v for k, v in dict(
                    key=list(r.keys), rank=r.rank, match=None if r.all_of else r.source, all=[sorted(s) for s in r.all_of] if r.all_of else None,
                    need=[cond(c) for c in r.need], say=r.say, teach=list(r.teach), set=list(r.sets), clear=list(r.clears),
                    trust=r.trust, to=r.trust_to, act=r.act, ending=r.ending).items() if v not in (None, [], 0) or k == "to" and v == 0} for r in w.rules],
            ) for w in b.witnesses.values()]))
    return out


def fingerprint(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


# ---------------------------------------------------------------- the log of a game

class Log:
    """What the cartridge keeps while a book is played: the turning points and the counts."""

    def __init__(self, book):
        self.book, self.ids = book, list(book.witnesses)
        self.asked, self.gap, self.turns = [0] * len(self.ids), 0, []
        self.lost = False                       # do the gaps still add up?

    def say(self, g, wid, toks):
        """Say it to the game, and note it if it changed anything."""
        w, i = self.book.witnesses[wid], self.ids.index(wid)
        was = (g.held, g.flags, g.act)
        trust = g.trust[wid]
        res = g.say(wid, toks)
        self.asked[i] = min(255, self.asked[i] + 1)
        rid = res.workings["rule"]
        rule = next((r for r in w.rules if r.id == rid), None)
        big = (g.held, g.flags, g.act) != was or bool(g.ending)
        turn = None
        if big or (rule and (rule.trust or rule.trust_to is not None) and g.trust[wid] != trust):
            turn = dict(kind=SENTENCE, w=i, words=list(toks), rule=rule.index, reply=(g.counters[rid] - 1) % len(rule.say), trust=g.trust[wid], small=not big)
        elif g.trust[wid] != trust:
            which = w.calm if g.trust[wid] > trust else w.hard
            turn = dict(kind=TRUST, w=i, word=next(t for t in toks if t in which), trust=g.trust[wid])
        if turn:
            before = next((t for t in reversed(self.turns) if t["w"] == i), None)
            if len(self.turns) >= HALF and before and loose(turn, True) and loose(before, True):
                before.update(kind=TOGETHER, trust=turn["trust"])
                self.lost = True
            else:
                self.turns.append(dict(turn, gap=self.gap))
            self.gap = 0
        elif self.gap == 255:
            self.lost = True
        else:
            self.gap += 1
        return res, turn


# ---------------------------------------------------------------- the letters

def word_bits(book, word):
    n = book.words.index(word)
    if book.glyphs:
        return f"{n:04b}"
    short = [w for w in SHORT if w in book.words][:16]
    return f"0{short.index(word):04b}" if word in short else f"1{n:0{(len(book.words) - 1).bit_length()}b}"


def write(book, n, asked, turns, gaps):
    out = f"{EDITION:08b}{n:02b}{int(gaps)}{len(turns) & 63:06b}" + "".join(f"{min(255, a):08b}" for a in asked)
    for t in turns:
        if gaps:
            g = t["gap"]
            out += "111" * (g // 7) + f"{g % 7:03b}"
        out += f"{t['kind']:02b}{t['w']:02b}"
        if t["kind"] == SENTENCE:
            out += f"{len(t['words']) - 1:03b}" + "".join(word_bits(book, w) for w in t["words"]) + f"{t['reply']:02b}"
        elif t["kind"] == TRUST:
            out += word_bits(book, t["word"])
        elif t["kind"] == TOGETHER:
            out += f"{t['trust']:03b}"
        else:
            out += f"{t['rule']:06b}{t['reply']:02b}"
    out += "0" * (-len(out) % 8)
    data = bytes(int(out[i:i + 8], 2) for i in range(0, len(out), 8))
    return data + bytes([(CHECK + sum(data)) & 255])


def loose(t, small):
    """Can it be put together with another? A trust move can, and if small, so can a sentence that changed only trust."""
    return t["kind"] in (TRUST, TOGETHER) or bool(small and t.get("small"))


def together(turns, small=False):
    """Put the first two that can be together that are one witness's with nothing else of theirs between. False if there are none."""
    last = {}
    for j, t in enumerate(turns):
        if not loose(t, small):
            last.pop(t["w"], None)
        elif t["w"] in last:
            turns[j] = dict(kind=TOGETHER, w=t["w"], trust=t["trust"], gap=t["gap"])
            del turns[last[t["w"]]]
            return True
        else:
            last[t["w"]] = j
    return False


def pack(book, n, asked, turns, lost=False):
    """The link of a case, and what had to be left out to make it fit."""
    turns, left = [dict(t) for t in turns], []
    long = lambda gaps=False: len(write(book, n, asked, turns, gaps)) > MOST
    many = lambda: len(turns) > 63
    gaps = not (lost or many() or long(True))
    if not gaps:
        left.append("gaps")
        while (long() or many()) and together(turns):
            left.append("trust")
        while long() and any(t["kind"] == SENTENCE for t in turns):
            max((t for t in turns if t["kind"] == SENTENCE), key=lambda t: len(t["words"]))["kind"] = RULE
            left.append("words")
        while (long() or many()) and together(turns, True):
            left.append("small")
    data = write(book, n, asked, turns, gaps)
    bits = "".join(f"{b:08b}" for b in data)
    bits += "0" * (-len(bits) % 6)
    return GAME + "".join(SAFE[int(bits[i:i + 6], 2)] for i in range(0, len(bits), 6)), left, len(data)


def main():
    if sys.argv[1:] == ["check"]:
        data = edition_data(load())
        now = fingerprint(data)
        if [[e["fewest"] for e in b["endings"].values()] for b in data] != FEWEST:
            sys.exit("FEWEST is not what tools/solve.py finds.")
        if now != EDITIONS[EDITION]:
            sys.exit(f"The books are not those of edition {EDITION} ({now}). See the top of this file.")
        print(f"the books are those of edition {EDITION}")
    elif len(sys.argv) == 2 and re.fullmatch(r"D[\w-]+", sys.argv[1]):
        b = "".join(f"{SAFE.index(c):06b}" for c in sys.argv[1][1:])
        data = bytes(int(b[i:i + 8], 2) for i in range(0, len(b) // 8 * 8, 8))
        print(f"edition {data[0]}, {BOOKS[data[1] >> 6]}, {len(data)} bytes, check {'right' if (CHECK + sum(data[:-1])) & 255 == data[-1] else 'wrong'}")
    else:
        sys.exit(__doc__.split("\n\n")[1])


if __name__ == "__main__":
    main()
