#!/usr/bin/env python3
"""Every test, side by side, for `make test`: the longest first, on all but two
of the computer's processors.
"""
import multiprocessing
import os
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import test_report  # noqa: E402

SLOW = ["ways", "random_sentences", "logs", "every_ending", "02", "test_engine"]


def names(suite):
    for t in suite:
        if isinstance(t, unittest.TestSuite):
            yield from names(t)
        elif t.id().startswith("test_engine."):             # quick, once its book is solved: a class at a time
            yield t.id().rsplit(".", 1)[0]
        elif not t.id().startswith("test_report."):         # its own parts are below
            yield t.id()


def one(name):
    t = time.time()
    if name in test_report.PARTS:
        results, longest = test_report.one(name)
        return name, [text for ok, text in results if not ok], longest, time.time() - t
    r = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromName(name).run(r)
    return name, [text for _, text in r.failures + r.errors], {}, time.time() - t


def main():
    todo = [*dict.fromkeys(names(unittest.defaultTestLoader.discover(str(HERE)))), *test_report.PARTS]
    todo.sort(key=lambda n: next((i for i, s in enumerate(SLOW) if s in n), len(SLOW)))
    start, wrong, most = time.time(), 0, {}
    with multiprocessing.get_context("fork").Pool(max(1, (os.cpu_count() or 3) - 2)) as pool:
        for name, bad, longest, took in pool.imap_unordered(one, todo, 1):
            wrong += bool(bad)
            for piece, (n, ask) in longest.items():
                most[piece] = max(most.get(piece, (0, 0)), (n, ask))
            if bad or took > 5:
                print(f"{'FAIL' if bad else 'ok  '} {name}  {took:.0f} s", *bad, sep="\n     " if bad else "", flush=True)
    for piece, (n, ask) in test_report.late(most):
        wrong += 1
        print(f"FAIL {piece} takes {n / 64:.1f} ticks and asks for {ask}")
    print(f"{len(todo)} tests, {wrong} failed, {time.time() - start:.0f} s")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()
