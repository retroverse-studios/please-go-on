#!/usr/bin/env python3
"""Check a book against the rules in docs/01-spec.md, "Rules the book compiler checks".

    python3 tools/book.py books/dark-light

Errors stop a build. Warnings are worth reading. Packing a book into ROM
slices comes later, with the cartridge.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from font import RESERVED  # noqa: E402
from engine import (FONT, MAX_VOCAB, MAX_WORDS, REPLY_LINES, WIDTH, Book,  # noqa: E402
                    cells, fill, load_book, wrap)

OPENING_LINES = 8               # the page: title, place, a gap, these, the act, PRESS FIRE
ENDING_LINES = 8                # the page: a rule, the title, a rule, these, a rule, the last line


def texts(book: Book):
    """Every piece of text the player can see, with where it comes from."""
    yield "title", book.title
    yield "place", book.place
    for i, t in enumerate(book.opening):
        yield f"opening {i + 1}", t
    for i, t in enumerate(book.acts):
        yield f"act {i + 1}", t
    for w in book.words:
        yield "word", w
    for w in book.witnesses.values():
        yield f"{w.id} name", w.name
        yield f"{w.id} line", w.line
        for i, t in enumerate(w.greet):
            yield f"{w.id} greet {i + 1}", t
        for i, t in enumerate(w.nothing):
            yield f"{w.id} nothing {i + 1}", t
        if w.warmer:
            yield f"{w.id} warmer", w.warmer
        if w.cooler:
            yield f"{w.id} cooler", w.cooler
        for r in w.rules:
            for i, t in enumerate(r.say):
                yield f"{r.id} reply {i + 1}", t
            if r.remember:
                yield f"{r.id} remember", r.remember
    for e in book.endings.values():
        yield f"ending {e.id} title", e.title
        yield f"ending {e.id} text", e.text


def check(book: Book):
    errors, warnings = [], []
    vocab = set(book.words)

    # words
    if len(book.words) > MAX_VOCAB:
        errors.append(f"{len(book.words)} words; the most is {MAX_VOCAB}")
    seen = set()
    for w in book.words:
        if w in seen:
            errors.append(f"{w} is in more than one group")
        seen.add(w)
    for w in book.start:
        if w not in vocab:
            errors.append(f"starting word {w} is in no group")
    for k, v in book.heard.items():
        if k in vocab:
            errors.append(f"heard: {k} is a word of the book already")
        if v not in vocab:
            errors.append(f"heard: {k} is heard as {v}, which is not a word of the book")

    taught = set()
    for wit in book.witnesses.values():
        for r in wit.rules:
            taught |= set(r.teach)
    holdable = set(book.start) | taught
    for w in sorted(vocab - holdable):
        warnings.append(f"{w} is in a group but can never be held")

    # the screen's font
    for where, t in texts(book):
        bad = sorted({c for c in re.sub(r"\{\d\}", "", t) if c not in FONT})
        if bad:
            errors.append(f"{where}: characters the font has not got: {''.join(bad)!r}")
        kept = sorted({c for c in t if c in RESERVED})
        if kept:
            errors.append(f"{where}: characters the cartridge keeps for itself: {''.join(kept)!r}")
        if where == "word" and cells(t) > WIDTH // 2:
            warnings.append(f"word {t} is wide for the word picker")

    # opening and endings fit their pages
    lines = sum(len(wrap(p)) + 1 for p in book.opening)
    if lines > OPENING_LINES:
        errors.append(f"the opening takes {lines} lines; the page has {OPENING_LINES}")
    for e in book.endings.values():
        n = len(wrap(e.text))
        if n > ENDING_LINES:
            errors.append(f"ending {e.id} takes {n} lines; the page has {ENDING_LINES}")
    for i, a in enumerate(book.acts):
        if cells(a) > WIDTH:
            errors.append(f"act {i + 1} is wider than a line")

    endings_used = set()
    long_worst = 0
    for wit in book.witnesses.values():
        for t in wit.calm | wit.hard:
            if t not in vocab:
                errors.append(f"{wit.id}: calm or hard word {t} is not a book word")
        if (wit.calm or wit.hard) and not (wit.warmer and wit.cooler):
            warnings.append(f"{wit.id}: trust can move but there is no warmer or cooler line to show it")
        if cells(wit.line) > WIDTH - 1:
            errors.append(f"{wit.id}: its line on the list of witnesses is wider than {WIDTH - 1}")
        if not wit.greet or not wit.nothing:
            errors.append(f"{wit.id}: needs at least one greeting and one nothing-fits reply")
        for i, t in enumerate(wit.greet + wit.nothing):
            if len(wrap(t)) > REPLY_LINES:
                errors.append(f"{wit.id}: '{t[:30]}...' takes {len(wrap(t))} lines")

        ranks = {}
        for r in wit.rules:
            for k in r.keys:
                if k not in vocab:
                    errors.append(f"{r.id}: key {k} is not a book word")
                if k in ranks and ranks[k] != r.rank:
                    errors.append(f"{r.id}: key {k} has rank {r.rank} here and {ranks[k]} before")
                ranks.setdefault(k, r.rank)
            if not 0 <= r.rank <= 7:
                errors.append(f"{r.id}: rank {r.rank} is outside 0 to 7")

            # pattern words
            sets = r.all_of if r.all_of is not None else [e.words for e in r.pattern if e.kind == "word"]
            for s in sets:
                for w in s:
                    if w not in vocab:
                        errors.append(f"{r.id}: pattern word {w} is not a book word")
                if not s & holdable:
                    errors.append(f"{r.id}: no word of ({'|'.join(sorted(s))}) can ever be held")
            if not any(set(r.keys) & s for s in sets) and sets:
                warnings.append(f"{r.id}: its pattern does not need its own key")
            if len(sets) > MAX_WORDS:
                errors.append(f"{r.id}: the pattern needs more than {MAX_WORDS} words")

            # replies
            if not r.say:
                errors.append(f"{r.id}: no replies")
            for i, t in enumerate(r.say):
                for n in re.findall(r"\{(\d)\}", t):
                    if int(n) > r.gaps:
                        errors.append(f"{r.id} reply {i + 1}: {{{n}}} but the pattern has {r.gaps} gaps")
                fixed = fill(book, t, [[] for _ in range(r.gaps)])
                n = len(wrap(fixed))
                if n > REPLY_LINES:
                    errors.append(f"{r.id} reply {i + 1}: takes {n} lines; the most is {REPLY_LINES}")
                if r.gaps:
                    room = MAX_WORDS - len(sets)
                    longest = max(book.words, key=lambda w: cells(book.reflect.get(w, w)))
                    worst = fill(book, t, [[longest] * room for _ in range(r.gaps)])
                    if len(wrap(worst)) > REPLY_LINES:
                        long_worst += 1
                for w in r.teach:
                    if not re.search(rf"(?<![A-Z0-9:]){re.escape(w)}(?![A-Z0-9:])", t):
                        errors.append(f"{r.id} reply {i + 1}: teaches {w} but does not say it")

            # effects
            for w in r.teach:
                if w not in vocab:
                    errors.append(f"{r.id}: teaches {w}, which is not a book word")
            if r.ending:
                endings_used.add(r.ending)
                if r.ending not in book.endings:
                    errors.append(f"{r.id}: ending {r.ending} is not written")
            if r.act is not None and not 1 <= r.act <= len(book.acts):
                errors.append(f"{r.id}: act {r.act} has no name in [book] acts")

    for e in sorted(set(book.endings) - endings_used):
        warnings.append(f"ending {e} is written but no rule leads to it")
    for f in sorted(book.flags_used - book.flags_set):
        errors.append(f"flag {f} is needed but never set")
    for f in sorted(book.flags_set - book.flags_used):
        warnings.append(f"flag {f} is set but nothing needs it")
    if long_worst:
        warnings.append(f"{long_worst} replies run past {REPLY_LINES} lines if a gap is filled with "
                        f"the longest words; the screen scrolls")
    return errors, warnings


def summary(book: Book) -> str:
    rules = sum(len(w.rules) for w in book.witnesses.values())
    replies = sum(len(r.say) for w in book.witnesses.values() for r in w.rules)
    return (f"{book.title}, {book.place} {book.year}: {len(book.words)} words "
            f"({len(book.start)} to start), {len(book.witnesses)} witnesses, "
            f"{rules} rules, {replies} replies, {len(book.endings)} endings")


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    book = load_book(argv[1])
    errors, warnings = check(book)
    print(summary(book))
    for w in warnings:
        print("warning:", w)
    for e in errors:
        print("ERROR:", e)
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
