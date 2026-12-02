#!/usr/bin/env python3
"""The PLEASE GO ON engine, as a Python model.

This is the rule the cartridge must follow, written first in Python so a book
can be played and checked before any 6502 code exists. docs/01-spec.md,
"The engine", says what it does. In short, for each sentence said to a witness:

  1. apply the trust change of the sentence's calm and hard words
  2. find the witness's keywords in the sentence, highest rank first
  3. for each keyword, try its rules in order; the first whose conditions
     hold and whose pattern matches fires (this step is the chooser)
  4. print the rule's next reply with its gaps filled and reflected,
     and apply its effects
  5. if nothing fired, bring back a memory or say a nothing-fits reply

Everything is in whole numbers and plain strings, so the cartridge can be
held to it letter for letter.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

WIDTH = 24          # characters a line on the kit's text screen
REPLY_LINES = 5     # lines kept for what was said
MAX_WORDS = 8       # words in a sentence
MAX_VOCAB = 112     # Hey Stella's game words, $10 to $7F
TRUST_MAX = 7
MEMORY_SLOTS = 4
FONT = {chr(c) for c in range(32, 96)}   # the kit's font: ASCII 32 to 95
WIDE = {"M", "W"}                        # drawn two cells wide (Many Worlds)
# A glyph is a word written as its name between colons, :FLAKE:, as emoji
# codes are. A book's [glyphs] table says what each looks like: an emoji in a
# terminal, and later a picture on the cartridge. On screen it takes 2 cells.
GLYPH = re.compile(r":[A-Z]+:")

DEFAULT_REFLECT = {
    "I": "YOU", "ME": "YOU", "MY": "YOUR", "MYSELF": "YOURSELF", "AM": "ARE",
    "YOU": "I", "YOUR": "MY", "YOURSELF": "MYSELF",
}


class BookError(Exception):
    pass


# ---------------------------------------------------------------- book data

@dataclass(frozen=True)
class Element:
    kind: str                     # "gap" (0 or more words), "gap+" (1 or more), "word"
    words: frozenset = frozenset()


@dataclass(frozen=True)
class Cond:
    kind: str                     # "flag" or "num"
    name: str
    op: str = ""
    value: int = 0
    want: bool = True


@dataclass
class Rule:
    id: str
    witness: str
    index: int
    keys: tuple
    rank: int
    source: str                   # the pattern as written, for the workings
    pattern: list | None          # list of Element, or None for an all-of rule
    all_of: list | None           # list of frozensets, any order
    need: list
    say: list
    teach: tuple = ()
    sets: tuple = ()
    clears: tuple = ()
    trust: int = 0
    trust_to: int | None = None
    act: int | None = None
    ending: str | None = None
    remember: str | None = None

    @property
    def gaps(self) -> int:
        if self.pattern is None:
            return 0
        return sum(1 for e in self.pattern if e.kind != "word")


@dataclass
class Witness:
    id: str
    name: str
    line: str
    kind: str
    trust: int
    guard: int
    calm: frozenset
    hard: frozenset
    greet: list
    nothing: list
    rules: list
    warmer: str = ""             # shown when trust rises, so the player can see it
    cooler: str = ""             # shown when trust falls
    keyrank: dict = field(default_factory=dict)
    keyrules: dict = field(default_factory=dict)


@dataclass
class Ending:
    id: str
    title: str
    text: str


@dataclass
class Book:
    id: str
    title: str
    place: str
    year: int
    opening: list
    acts: list
    start: list
    groups: dict
    words: list
    reflect: dict
    witnesses: dict
    endings: dict
    path: Path
    flags_used: set = field(default_factory=set)
    flags_set: set = field(default_factory=set)
    heard: dict = field(default_factory=dict)    # a typed or spoken word -> the book's word for it
    colour: int = 0x2A                           # the text's colour on the cartridge (NTSC)
    glyphs: dict = field(default_factory=dict)   # a glyph word, :FLAKE:, -> how a terminal shows it

    def word_index(self, word: str) -> int:
        return self.words.index(word)


def _split(text) -> list:
    if isinstance(text, list):
        return [w.upper() for w in text]
    return text.upper().split()


def parse_cond(text: str) -> Cond:
    text = text.strip()
    m = re.fullmatch(r"(trust|act)\s*(>=|<=|<|>|=)\s*(\d+)", text)
    if m:
        return Cond("num", m.group(1), m.group(2), int(m.group(3)))
    if text.startswith("!"):
        return Cond("flag", text[1:].strip(), want=False)
    return Cond("flag", text)


def parse_pattern(text: str) -> list:
    out = []
    for tok in text.upper().split():
        if tok == "*":
            out.append(Element("gap"))
        elif tok == "+":
            out.append(Element("gap+"))
        else:
            out.append(Element("word", frozenset(tok.strip("()").split("|"))))
    return out


def load_book(path: str | Path) -> Book:
    path = Path(path)
    if path.is_dir():
        path = path / "book.toml"
    with open(path, "rb") as f:
        raw = tomllib.load(f)

    b = raw["book"]
    groups = {name: _split(ws) for name, ws in raw["groups"].items()}
    words = [w for ws in groups.values() for w in ws]
    reflect = dict(DEFAULT_REFLECT)
    reflect.update({k.upper(): v.upper() for k, v in raw.get("reflect", {}).items()})

    witnesses = {}
    for wid, w in raw["witness"].items():
        rules = []
        for i, r in enumerate(w.get("rule", [])):
            keys = tuple(_split(r["key"]))
            if "all" in r:
                all_of = [frozenset(x.upper().split("|")) for x in r["all"]]
                pattern, source = None, "ALL OF " + " ".join(r["all"]).upper()
            else:
                source = r.get("match", "* (" + "|".join(keys) + ") *").upper()
                pattern, all_of = parse_pattern(source), None
            say = r["say"] if isinstance(r["say"], list) else [r["say"]]
            rules.append(Rule(
                id=f"{wid}.{i + 1}", witness=wid, index=i, keys=keys,
                rank=int(r.get("rank", 1)), source=source, pattern=pattern,
                all_of=all_of, need=[parse_cond(c) for c in r.get("need", [])],
                say=say, teach=tuple(_split(r.get("teach", []))),
                sets=tuple(r.get("set", [])) if isinstance(r.get("set", []), list) else (r["set"],),
                clears=tuple(r.get("clear", [])) if isinstance(r.get("clear", []), list) else (r["clear"],),
                trust=int(r.get("trust", 0)), trust_to=r.get("trust_to"),
                act=r.get("act"), ending=r.get("ending"), remember=r.get("remember"),
            ))
        wit = Witness(
            id=wid, name=w["name"], line=w.get("line", w["name"]), kind=w.get("kind", ""),
            trust=int(w.get("trust", 4)), guard=int(w.get("guard", 0)),
            calm=frozenset(_split(w.get("calm", ""))), hard=frozenset(_split(w.get("hard", ""))),
            greet=w["greet"], nothing=w["nothing"], rules=rules,
            warmer=w.get("warmer", ""), cooler=w.get("cooler", ""),
        )
        for r in rules:
            for k in r.keys:
                wit.keyrank.setdefault(k, r.rank)
                wit.keyrules.setdefault(k, []).append(r)
        witnesses[wid] = wit

    endings = {eid: Ending(eid, e["title"], e["text"]) for eid, e in raw.get("ending", {}).items()}

    book = Book(
        id=b["id"], title=b["title"], place=b["place"], year=int(b["year"]),
        opening=b["opening"], acts=b["acts"], start=_split(b["start"]), groups=groups,
        words=words, reflect=reflect, witnesses=witnesses, endings=endings, path=path,
        heard={k.upper(): v.upper() for k, v in raw.get("heard", {}).items()},
        colour=int(b.get("colour", 0x2A)),
        glyphs={f":{k.upper()}:": v for k, v in raw.get("glyphs", {}).items()},
    )
    for w in witnesses.values():
        for r in w.rules:
            book.flags_used |= {c.name for c in r.need if c.kind == "flag"}
            book.flags_set |= set(r.sets) | set(r.clears)
    return book


# ---------------------------------------------------------------- text

def cells(text: str) -> int:
    """Width on screen: M and W take two cells, and so does a glyph."""
    text = GLYPH.sub("##", text)
    return sum(2 if c in WIDE else 1 for c in text)


def wrap(text: str, width: int = WIDTH) -> list:
    lines, line = [], ""
    for word in text.split():
        trial = word if not line else line + " " + word
        if cells(trial) <= width:
            line = trial
            continue
        if line:
            lines.append(line)
        while cells(word) > width:          # a word longer than a line
            cut = 0
            while cells(word[:cut + 1]) <= width:
                cut += 1
            lines.append(word[:cut])
            word = word[cut:]
        line = word
    if line:
        lines.append(line)
    return lines


def reflect_words(book: Book, words) -> str:
    return " ".join(book.reflect.get(w, w) for w in words)


def fill(book: Book, template: str, caps: list) -> str:
    def sub(m):
        n = int(m.group(1))
        return reflect_words(book, caps[n - 1]) if n <= len(caps) else ""
    if not re.search(r"\{\d\}", template):
        return template
    text = re.sub(r"\{(\d)\}", sub, template)
    text = re.sub(r" +", " ", text).strip()
    return re.sub(r"(\w) ([?.,!])", r"\1\2", text)    # close up after an empty gap


# ---------------------------------------------------------------- matching

def match(pattern: list, toks: list):
    """ELIZA's decomposition. Returns the words in each gap, or None.
    Gaps take as few words as they can, from the left."""
    def rec(i, j, caps):
        if i == len(pattern):
            return caps if j == len(toks) else None
        e = pattern[i]
        if e.kind == "word":
            if j < len(toks) and toks[j] in e.words:
                return rec(i + 1, j + 1, caps)
            return None
        first = j + (1 if e.kind == "gap+" else 0)
        for k in range(first, len(toks) + 1):
            r = rec(i + 1, k, caps + [toks[j:k]])
            if r is not None:
                return r
        return None
    return rec(0, 0, [])


def rule_matches(rule: Rule, toks: list):
    if rule.all_of is not None:
        return [] if all(s & set(toks) for s in rule.all_of) else None
    return match(rule.pattern, toks)


def cond_ok(c: Cond, flags, trust: int, act: int) -> bool:
    if c.kind == "flag":
        return (c.name in flags) == c.want
    v = trust if c.name == "trust" else act
    return {">=": v >= c.value, "<=": v <= c.value, "<": v < c.value,
            ">": v > c.value, "=": v == c.value}[c.op]


def clamp(t: int) -> int:
    return max(0, min(TRUST_MAX, t))


def word_trust(w: Witness, toks, trust: int) -> int:
    """Trust after the sentence's own words, before any rule fires."""
    delta = 0
    if any(t in w.calm for t in toks):
        delta += 1
    if trust < w.guard and any(t in w.hard for t in toks):
        delta -= 1
    return clamp(trust + delta)


def choose(book: Book, wid: str, toks: list, flags, trust: int, act: int):
    """The chooser. Returns (rule or None, gap words, key, trust after words).
    The machine picks by rank; other modes may swap this step out."""
    w = book.witnesses[wid]
    t = word_trust(w, toks, trust)
    keys = []
    for tok in toks:
        if tok in w.keyrank and tok not in keys:
            keys.append(tok)
    keys.sort(key=lambda k: -w.keyrank[k])          # stable: ties go left to right
    for k in keys:
        for r in w.keyrules[k]:
            if all(cond_ok(c, flags, t, act) for c in r.need):
                caps = rule_matches(r, toks)
                if caps is not None:
                    return r, caps, k, t
    return None, None, None, t


def apply(rule: Rule | None, held: frozenset, flags: frozenset, trust: int, act: int):
    """A rule's effects on the state the solver tracks. Pure."""
    if rule is None:
        return held, flags, trust, act, None
    t = clamp(trust + rule.trust)
    if rule.trust_to is not None:
        t = clamp(rule.trust_to)
    held = held | set(rule.teach)
    flags = (flags | set(rule.sets)) - set(rule.clears)
    if rule.act is not None:
        act = rule.act
    return frozenset(held), frozenset(flags), t, act, rule.ending


# ---------------------------------------------------------------- a game

@dataclass
class Result:
    reply: str
    new_words: list
    act_notice: str | None
    ending: str | None
    workings: dict
    mood: str = ""               # the witness's warmer or cooler line, if trust moved


class Game:
    """One play of a book: the state, and saying sentences to witnesses."""

    def __init__(self, book: Book):
        self.book = book
        self.held = frozenset(book.start)
        self.flags = frozenset()
        self.trust = {wid: w.trust for wid, w in book.witnesses.items()}
        self.act = 1
        self.ending = None
        self.counters = {}          # rule id -> replies given, for taking replies in turn
        self.memory = {wid: [] for wid in book.witnesses}
        self.met = set()
        self.greets = {wid: 0 for wid in book.witnesses}
        self.nothings = {wid: 0 for wid in book.witnesses}

    def greet(self, wid: str) -> str:
        w = self.book.witnesses[wid]
        if wid not in self.met:
            self.met.add(wid)
            return w.greet[0]
        rest = w.greet[1:] or w.greet
        text = rest[self.greets[wid] % len(rest)]
        self.greets[wid] += 1
        return text

    def hear(self, typed: str) -> tuple[list, list]:
        """Turn typed or spoken words into a sentence the engine can take.

        This is the model of what a keyboard or voice driver does before it
        hands over word numbers: it keeps the words the player holds and drops
        the rest, the way ELIZA passed over any word that was not a keyword.
        One stray word never stops a conversation. Returns (kept, dropped).

        Before giving up on a word it tries, in order: the word as it is,
        without its punctuation (LIGHT? and TOM'S), the book's word for it
        (its [heard] list: LIGHTHOUSE is heard as LIGHT), without a plural S
        (BOATS), and the start of one held word (LOG for LOGBOOK, three
        letters at least). A word the player has not learned yet is dropped
        the same as a word not in the book, so typing never gives away which
        words a book has.
        """
        kept, dropped = [], []
        shown = {v: k for k, v in self.book.glyphs.items()}
        for raw in typed.upper().split():
            if raw in shown or raw.strip(":") and f":{raw.strip(':')}:" in self.book.glyphs:
                g = shown.get(raw) or f":{raw.strip(':')}:"     # the emoji, or its name
                if g in self.held and len(kept) < MAX_WORDS:
                    kept.append(g)
                else:
                    dropped.append(raw)
                continue
            w = re.sub(r"'S$", "", raw.strip(".,;:!?\"()"))
            w = re.sub(r"[^A-Z]", "", w)
            if not w:
                continue
            if w not in self.held and w in self.book.heard:
                w = self.book.heard[w]
            if w not in self.held and w.endswith("S") and w[:-1] in self.held:
                w = w[:-1]
            if w not in self.held and len(w) >= 3:
                hits = [h for h in self.held if h.startswith(w)]
                if len(hits) == 1:
                    w = hits[0]
            if w in self.held and len(kept) < MAX_WORDS:
                kept.append(w)
            else:
                dropped.append(raw)
        return kept, dropped

    def check_sentence(self, toks: list) -> str | None:
        if not toks:
            return "SAY AT LEAST ONE WORD."
        if len(toks) > MAX_WORDS:
            return f"NO MORE THAN {MAX_WORDS} WORDS."
        for t in toks:
            if t not in self.book.words:
                return f"{t} IS NOT A WORD IN THIS BOOK."
            if t not in self.held:
                return f"YOU DO NOT KNOW THE WORD {t} YET."
        return None

    def say(self, wid: str, toks: list) -> Result:
        err = self.check_sentence(toks)
        if err:
            raise ValueError(err)
        w = self.book.witnesses[wid]
        before = self.trust[wid]
        rule, caps, key, t = choose(self.book, wid, toks, self.flags, before, self.act)
        if rule is None:
            self.trust[wid] = t
            mem = self.memory[wid]
            if mem:
                reply = mem.pop(0)
            else:
                reply = w.nothing[self.nothings[wid] % len(w.nothing)]
                self.nothings[wid] += 1
            work = {"key": None, "rank": None, "rule": None, "pattern": None,
                    "trust": (before, t)}
            return Result(reply, [], None, None, work, self._mood(w, before, t))

        n = self.counters.get(rule.id, 0)
        self.counters[rule.id] = n + 1
        reply = fill(self.book, rule.say[n % len(rule.say)], caps)
        if rule.remember:
            mem = self.memory[wid]
            mem.append(fill(self.book, rule.remember, caps))
            del mem[:-MEMORY_SLOTS]

        old_held, old_act = self.held, self.act
        self.held, self.flags, self.trust[wid], self.act, ending = apply(
            rule, self.held, self.flags, t, self.act)
        new_words = [x for x in rule.teach if x not in old_held]
        notice = None
        if self.act != old_act and self.act <= len(self.book.acts):
            notice = self.book.acts[self.act - 1]
        if ending:
            self.ending = ending
        work = {"key": key, "rank": rule.rank, "rule": rule.id, "pattern": rule.source,
                "trust": (before, self.trust[wid])}
        return Result(reply, new_words, notice, ending, work,
                      self._mood(w, before, self.trust[wid]))

    @staticmethod
    def _mood(w: Witness, before: int, after: int) -> str:
        if after > before:
            return w.warmer
        if after < before:
            return w.cooler
        return ""
