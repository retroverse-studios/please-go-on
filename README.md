# PLEASE GO ON

A detective game for the Atari 2600 that you play by talking. Every witness answers the way ELIZA, the 1966 program, answered. Read [BRIEF.md](BRIEF.md) for the idea and [docs/01-spec.md](docs/01-spec.md) for the first build.

There is no cartridge yet. The engine runs as a Python model, and the first book, *The Dark Light*, can be played in a terminal. You need Python 3.11 or newer and nothing else.

## Play

```
python3 tools/play.py books/dark-light
```

Choose a witness by number, then type sentences from the words you hold. In a conversation, `/words` lists them, `/why` shows what the engine did with each sentence, and `/bye` goes back to the list. `--slow` prints at teletype speed.

## Check

| Command | What it does |
| --- | --- |
| `python3 tools/book.py books/dark-light` | Checks the book: words, font, line lengths, flags, endings |
| `python3 tools/solve.py books/dark-light` | Walks every state: can each ending be reached, can anyone get stuck, does every rule fire |
| `python3 tools/solve.py books/dark-light --path report` | The shortest play to one ending, as a script |
| `python3 tools/play.py books/dark-light --script books/dark-light/walkthrough.txt --expect nell` | Plays a written script |
| `python3 -m unittest discover tests` | All of the above as tests, about 15 seconds |

## Files

| Path | What |
| --- | --- |
| `books/dark-light/book.toml` | The first book: words, witnesses, scripts, endings. Spoilers |
| `tools/engine.py` | The engine. The cartridge will be held to it letter for letter |
| `tools/book.py`, `tools/solve.py`, `tools/play.py` | Checker, solver, desktop player |
| `docs/` | Spec, decisions, the proposed books, the input roadmap, the manual draft |
