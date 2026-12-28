#!/usr/bin/env python3
"""Walk every state of a book and show it can be finished.

    python3 tools/solve.py books/dark-light            # report
    python3 tools/solve.py books/dark-light --path report   # a shortest play to one ending

A state is the words held, the flags, each witness's trust and the act.
From each state the solver tries, with every witness, every sentence that a
rule's pattern needs at the least, and every single word, using only words
held. It runs the real chooser from engine.py on each, so a rule counts only
if the engine would really pick it. Effects belong to rules, not to replies
(the book checker makes sure), so which reply comes next does not matter here.

It reports:
  - the states it reached
  - each ending, and the fewest sentences that reach it
  - states from which no ending can be reached (the player would be stuck)
  - rules that never fire
"""

from __future__ import annotations

import itertools
import sys
from collections import deque
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import MAX_WORDS, Book, apply, choose, load_book  # noqa: E402


def candidates(book: Book, wid: str) -> list:
    """Sentences worth trying with this witness, as tuples of words."""
    w = book.witnesses[wid]
    filler = next((x for x in ["THE", "AND", *book.start] if x not in w.keyrank and x in book.words),
                  book.start[0])
    out = {(x,) for x in book.words}
    for r in w.rules:
        if r.all_of is not None:
            parts = [sorted(s) for s in r.all_of]
        else:
            parts = []
            for e in r.pattern:
                if e.kind == "word":
                    parts.append(sorted(e.words))
                elif e.kind == "gap+":
                    parts.append([filler])
        for combo in itertools.islice(itertools.product(*parts), 64):
            if 0 < len(combo) <= MAX_WORDS:
                out.add(tuple(combo))
    return sorted(out)


def with_calm(book: Book, wid: str) -> list:
    """The same, and each with a word that calms this witness as well: SORRY ABOUT THE RUM does two jobs at once."""
    base = candidates(book, wid)
    calm = sorted(book.witnesses[wid].calm)
    both = {x for s in base if len(s) < MAX_WORDS for c in calm if c not in s for x in ((*s, c), (c, *s))}
    return base + sorted(both - set(base))


def solve(book: Book, sentences=candidates, whole=True):
    """Every state, or not whole: only as far as the shortest way to each ending."""
    wids = list(book.witnesses)
    cands = {wid: sentences(book, wid) for wid in wids}
    start = (frozenset(book.start), frozenset(),
             tuple(book.witnesses[w].trust for w in wids), 1)

    parent = {start: None}           # state -> (previous state, witness, sentence)
    edges = {}                       # state -> set of next states (or ending ids)
    endings = {}                     # ending id -> (state it was reached from, witness, sentence)
    fired = set()
    queue = deque([start])
    while queue and (whole or len(endings) < len(book.endings)):
        st = queue.popleft()
        held, flags, trust, act = st
        nexts = set()
        for i, wid in enumerate(wids):
            seen_results = set()
            for sent in cands[wid]:
                if not held.issuperset(sent):
                    continue
                rule, _caps, _key, t = choose(book, wid, list(sent), flags, trust[i], act)
                if rule is not None:
                    fired.add(rule.id)
                h2, f2, t2, a2, ending = apply(rule, held, flags, t, act)
                if ending:
                    nexts.add(("END", ending))
                    if ending not in endings:
                        endings[ending] = (st, wid, sent)
                    continue
                tr = list(trust)
                tr[i] = t2
                nxt = (h2, f2, tuple(tr), a2)
                if nxt == st or nxt in seen_results:
                    continue
                seen_results.add(nxt)
                nexts.add(nxt)
                if nxt not in parent:
                    parent[nxt] = (st, wid, sent)
                    queue.append(nxt)
        edges[st] = nexts

    # states that can reach an ending: walk the edges backwards
    good = {s for s, n in edges.items() if any(isinstance(x, tuple) and x[0] == "END" for x in n)}
    rev = {}
    for s, n in edges.items():
        for x in n:
            if not (isinstance(x, tuple) and x[0] == "END"):
                rev.setdefault(x, set()).add(s)
    work = deque(good)
    while work:
        s = work.popleft()
        for p in rev.get(s, ()):
            if p not in good:
                good.add(p)
                work.append(p)
    stuck = [s for s in edges if s not in good]

    return {
        "wids": wids, "start": start, "parent": parent, "edges": edges,
        "endings": endings, "fired": fired, "stuck": stuck,
    }


def path_to(result, state) -> list:
    steps = []
    while result["parent"][state] is not None:
        prev, wid, sent = result["parent"][state]
        steps.append((wid, sent))
        state = prev
    return list(reversed(steps))


def ending_path(result, ending) -> list:
    st, wid, sent = result["endings"][ending]
    return path_to(result, st) + [(wid, sent)]


def as_script(steps) -> str:
    lines, current = [], None
    for wid, sent in steps:
        if wid != current:
            lines.append(f"@{wid}")
            current = wid
        lines.append(" ".join(sent))
    return "\n".join(lines)


def main(argv):
    args = argv[1:]
    if not args:
        print(__doc__.strip())
        return 2
    book = load_book(args[0])
    result = solve(book)

    if "--path" in args:
        ending = args[args.index("--path") + 1]
        if ending not in result["endings"]:
            print(f"ending {ending} cannot be reached")
            return 1
        print(as_script(ending_path(result, ending)))
        return 0

    print(f"{book.title}: {len(result['edges'])} states reached")
    ok = True
    for eid, e in book.endings.items():
        if eid in result["endings"]:
            steps = ending_path(result, eid)
            print(f"  ending {eid} ({e.title}): reachable, fewest sentences {len(steps)}")
        else:
            print(f"  ending {eid} ({e.title}): NOT REACHABLE")
            ok = False
    if result["stuck"]:
        ok = False
        print(f"  STUCK: {len(result['stuck'])} states can reach no ending. One of them, reached by:")
        print("    " + as_script(path_to(result, result["stuck"][0])).replace("\n", "\n    "))
    else:
        print("  no state leaves the player stuck")
    all_rules = [r for w in book.witnesses.values() for r in w.rules]
    never = [r.id for r in all_rules if r.id not in result["fired"]]
    print(f"  rules that fire: {len(all_rules) - len(never)} of {len(all_rules)}")
    if never:
        print("  never fire: " + ", ".join(never))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
