#!/usr/bin/env python3
"""Play a book in a desktop terminal, by typing words.

    python3 tools/play.py books/dark-light
    python3 tools/play.py books/dark-light --slow          # print at teletype speed
    python3 tools/play.py books/dark-light --script walk.txt [--expect report]

Type a sentence from the words you hold and press Enter. A word of three
letters or more can be cut short if what you typed starts only one word you
hold: LOG for LOGBOOK.

    /words   the words you hold, in their groups
    /why     show the workings under each reply (the keyword, its rank, trust)
    /state   flags, trust and act (a cheat, for writing the book)
    /bye     stop talking to this witness
    /quit    close the book

A script is the same thing written down: a line @tom starts talking to Tom,
every other line is a sentence, and # starts a comment.

The text is wrapped at 24 characters, as the cartridge will show it.
"""

from __future__ import annotations

import copy
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import WIDTH, Game, load_book, wrap  # noqa: E402

RULE = "-" * WIDTH


class Screen:
    def __init__(self, slow: bool = False):
        self.slow = slow

    def text(self, text: str, prefix: str = ""):
        for line in wrap(text, WIDTH - len(prefix)):
            self.line(prefix + line)

    def line(self, line: str = ""):
        if not self.slow:
            print(line)
            return
        for ch in line:
            sys.stdout.write(ch)
            sys.stdout.flush()
            time.sleep(1 / 15)
        sys.stdout.write("\n")


def expand(game: Game, toks: list) -> tuple[list, str | None]:
    out = []
    for t in toks:
        if t in game.held or t in game.book.words or len(t) < 3:
            out.append(t)
            continue
        hits = sorted(w for w in game.held if w.startswith(t))
        if len(hits) == 1:
            out.append(hits[0])
        elif hits:
            return [], f"{t} COULD BE {' OR '.join(hits)}."
        else:
            out.append(t)
    return out, None


def show_words(game: Game, scr: Screen, fresh: set):
    for group, words in game.book.groups.items():
        held = [w + ("*" if w in fresh else "") for w in words if w in game.held]
        scr.line(f"{group}:")
        scr.text(" ".join(held), "  ")
    if fresh:
        scr.line("* NEW SINCE /WORDS")


def show_state(game: Game, scr: Screen):
    scr.line(f"ACT {game.act}")
    scr.text("FLAGS: " + (" ".join(sorted(game.flags)) or "NONE"))
    scr.text("TRUST: " + "  ".join(f"{w.upper()} {t}" for w, t in game.trust.items()))


def converse(game: Game, wid: str, scr: Screen, lines, opts) -> str | None:
    """Talk to one witness until goodbye. Returns an ending id, '/quit' or None."""
    w = game.book.witnesses[wid]
    scr.line()
    scr.line(w.name)
    scr.line(RULE)
    scr.text(game.greet(wid))
    while True:
        raw = next(lines, None)
        if raw is None:
            return "/quit"
        raw = raw.strip()
        if not raw:
            continue
        if raw.startswith("/"):
            cmd = raw.lower()
            if cmd in ("/bye", "/back", "/goodbye"):
                return None
            if cmd == "/quit":
                return "/quit"
            if cmd == "/words":
                show_words(game, scr, opts["fresh"])
                opts["fresh"] = set()
            elif cmd == "/why":
                opts["why"] = not opts["why"]
                scr.line("WORKINGS " + ("ON" if opts["why"] else "OFF"))
            elif cmd == "/state":
                show_state(game, scr)
            else:
                scr.line("/WORDS /WHY /STATE /BYE /QUIT")
            continue
        if raw.startswith("@"):
            return raw                       # a script switching witness
        toks, err = expand(game, raw.upper().split())
        err = err or game.check_sentence(toks)
        if opts["echo"]:
            scr.text(" ".join(toks) if not err else raw.upper(), ">")
        if err:
            scr.text(err)
            continue
        res = game.say(wid, toks)
        scr.text(res.reply)
        if res.mood:
            scr.text(f"({res.mood})")
        if opts["why"]:
            wk = res.workings
            a, b = wk["trust"]
            key = f"KEY {wk['key']} RANK {wk['rank']}" if wk["key"] else "NO KEY FIRED"
            scr.text(f"[{key} TRUST {a}>{b}]", " ")
            if wk["pattern"]:
                scr.text(f"[{wk['rule']}: {wk['pattern']}]", " ")
        if res.new_words:
            opts["fresh"] |= set(res.new_words)
            label = "NEW WORD" if len(res.new_words) == 1 else "NEW WORDS"
            scr.text(f"{label}: {' '.join(res.new_words)}")
        if res.act_notice:
            scr.line(RULE)
            scr.text(res.act_notice)
            scr.line(RULE)
        if res.ending and not opts["workings_mode"]:
            return res.ending


def run(book_path: str, lines, scr: Screen, interactive: bool) -> str | None:
    book = load_book(book_path)
    game = Game(book)
    opts = {"why": False, "fresh": set(), "echo": not interactive, "workings_mode": False}

    scr.line(book.title)
    scr.line(f"{book.place}, {book.year}")
    scr.line()
    for para in book.opening:
        scr.text(para)
        scr.line()
    scr.text(book.acts[0])

    pending = None
    ending = None
    while True:
        if pending and pending.startswith("@"):
            choice = pending[1:].strip().lower()
            pending = None
        else:
            scr.line()
            scr.line(f"{book.place}, {book.year}")
            if game.act > 1:
                scr.text(book.acts[game.act - 1])
            for i, w in enumerate(book.witnesses.values(), 1):
                scr.line(f" {i} {w.line}")
            scr.line(" 0 BACK TO THE SHELF")
            raw = next(lines, None)
            if raw is None:
                break
            raw = raw.strip()
            if not raw:
                continue
            choice = raw.lstrip("@").lower()
        ids = list(book.witnesses)
        if choice in ("0", "/quit", "quit"):
            break
        if choice.isdigit() and 1 <= int(choice) <= len(ids):
            wid = ids[int(choice) - 1]
        elif choice in book.witnesses:
            wid = choice
        else:
            scr.line("WHO? TYPE A NUMBER.")
            continue
        out = converse(game, wid, scr, lines, opts)
        if out == "/quit":
            break
        if out and out.startswith("@"):
            pending = out
            continue
        if out:
            ending = out
            e = book.endings[out]
            scr.line()
            scr.line(RULE)
            scr.line(e.title)
            scr.line(RULE)
            scr.text(e.text)
            scr.line(RULE)
            if not interactive:
                break
            scr.line("SEE THE WORKINGS? Y/N")
            yes = (next(lines, "n") or "n").strip().lower().startswith("y")
            if not yes:
                break
            game = copy.deepcopy(game)
            opts.update(why=True, workings_mode=True)
            scr.text("THE WORKINGS. NOTHING YOU SAY NOW CHANGES THE CASE.")
    return ending


def main(argv):
    args = argv[1:]
    if not args or args[0].startswith("-"):
        print(__doc__.strip())
        return 2
    scr = Screen(slow="--slow" in args)
    if "--script" in args:
        path = args[args.index("--script") + 1]
        script = [ln for ln in Path(path).read_text().splitlines()
                  if ln.strip() and not ln.strip().startswith("#")]
        ending = run(args[0], iter(script), scr, interactive=False)
        if "--expect" in args:
            want = args[args.index("--expect") + 1]
            if ending != want:
                print(f"\nEXPECTED ENDING {want}, GOT {ending}")
                return 1
        return 0

    def typed():
        while True:
            try:
                yield input("> ")
            except EOFError:
                return
    print("(type /help in a conversation for commands)\n")
    run(args[0], typed(), scr, interactive=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
