# PLEASE GO ON

A detective game for the Atari 2600 that you play by talking. Every witness answers the way ELIZA, the 1966 program, answered. Read [BRIEF.md](BRIEF.md) for the idea and [docs/01-spec.md](docs/01-spec.md) for the first build.

Four books are on the shelf: *The Dark Light* (1871), *One Passenger Short* (1909), *The Night Operator* (1966) and *Signs of Life* (2190), which is spoken entirely in signs. They play on a cartridge in Stella, and in a terminal on the Python model of the engine. The cartridge opens on a title page, then a shelf: choose a book and its date spins from 1966 to its year, back or forward. The cartridge is held to the model letter for letter by its tests. There is no librarian or workings screen yet.

A closed case has a report on the cartridge. Push right there and the cartridge draws a QR code. Point a phone at it, and [the case file opens](https://reports.retroverse.studio/please-go-on/samples.html), with the questions that mattered and what each witness said to them.

## Play on the cartridge

```
make run
```

You need `dasm`, Stella and Python 3.11 or newer. `make` alone builds `build/please-go-on.bin`, a 128K 3E cartridge with no ARM chip; open it in any emulator that knows 3E.

| Control | What it does |
| --- | --- |
| Fire | Past the title; open the chosen book (fire again lands the date at once); past the opening; talk to the chosen witness; add the chosen word to the sentence |
| Hold fire for a second | Say the sentence |
| Left and right | On the shelf, choose a book. In a book, change group: FOLK, ASK, THING, DO, TALK |
| Up and down | Choose a word, or a witness |
| SELECT | Take back the last word |
| TALK group | SAY IT, TAKE BACK, START AGAIN, GOODBYE (back to the list of witnesses) |
| Fire while a reply prints | Print the rest at once |
| Right, on the report of a closed case | The report's code. Fire goes back |
| RESET | Back to the shelf. So does BACK TO THE SHELF, the last line of the list of witnesses, and fire on the report of a closed case. A solved book gets a star under its spine |
| Left difficulty switch | B (as it starts): scanlines, a terminal's look with no flicker. A: flicker, solid letters twice as tall that flicker at 30 a second. In Stella, F5 for A and F6 for B |

## Play in the browser

The landing page is `index.html`, published at <https://please-go-on.retroverse.studio/> from `main` with GitHub Pages. `play/` is the player, Stellerator 1.1.2, which runs `downloads/please-go-on.bin`. Its Picture button is the left difficulty switch.

| Command | What it does |
| --- | --- |
| `make release` | Copies the built cartridge to `downloads/`, where the page plays it |
| `make shots` | Takes the page's screenshots in `assets/` from the real picture: `tools/shots.py` plays a session in the 6507 model to find the frames, then in the atari-2600 checker to draw them. The third session, `case`, closes a case for the report and its code |
| `make gif` | Records the date spinning, back to 1871 and forward to 2190, as `downloads/date-spin.gif`: `tools/spin_gif.py`, the same way as the screenshots, every third frame |
| `make print` | Lays out the poster, the box and the cartridge label as HTML in `build/print/` and has headless Chrome make each a PDF and a PNG in `downloads/`: `tools/print_art.py`. The screens on them are the real cartridge's; the painting is `art/boxart-screen.jpg`, with the title put on its monitor by `tools/box_screen.py` |
| `node ../landing-kit/pages.mjs` | Makes `hint-book.html` and `manual.html`, each with a PDF, `ai-use.html` and `art.html` from their markdown, as `pages/pages.json` lists them. Run it after changing one of those files or `style.css`. Needs [landing-kit](https://github.com/retroverse-studios/landing-kit) beside this folder, pandoc and Chrome |
| `python3 kit/tools/check_page.py` | Opens the player in headless Chrome and checks the cartridge starts |

The box painting is made. The others are still to come: `art/README.md` has the prompts.

## Play in a terminal

```
python3 tools/play.py books/dark-light
python3 tools/play.py books/one-passenger-short
python3 tools/play.py books/night-operator
python3 tools/play.py books/signs-of-life
```

In *Signs of Life* every witness speaks in signs, which a terminal shows as emoji. Type a sign by its name (`flake` or `:flake:`) or paste the emoji.

Choose a witness by number, then type sentences. Words you do not hold are passed over. In a conversation, `/words` lists the words you hold, `/why` shows what the engine did with each sentence, and `/bye` goes back to the list. `--slow` prints at teletype speed.

## If you get stuck

[`HINT-BOOK.md`](HINT-BOOK.md) has tips for any case, then hints for each book in three steps: a nudge, a clearer hint and the answer. Each is hidden until you click it. The answers give the cases away. It is also [a page of the game's site](https://please-go-on.retroverse.studio/hint-book.html), with a PDF to print.

[*Eight Cases*](https://please-go-on.retroverse.studio/eight-cases.html) is a book to learn from: eight simulated cases, how far each was from closed after every question, and what 5,000 more show about the habits that help. Spoilers.

## Check

| Command | What it does |
| --- | --- |
| `python3 tools/book.py books/dark-light` | Checks a book: words, font, line lengths, flags, endings |
| `python3 tools/solve.py books/dark-light` | Walks every state: can each ending be reached, can anyone get stuck, does every rule fire |
| `python3 tools/solve.py books/dark-light --path report` | The shortest play to one ending, as a script |
| `python3 tools/play.py books/dark-light --script books/dark-light/walkthrough.txt --expect nell` | Plays a written script |
| `python3 -m unittest tests/test_engine.py` | All of the above as tests, about 15 seconds |
| `make test` | Those, and the cartridge played in the lab kit's 6507 against the model: every book's walkthrough (the first in both pictures), every ending of every book, random sentences, the joystick, the title, shelf and date spin, the colour of every line, and the report and its code. They run side by side, on all but two of the computer's processors: about 3 minutes on eight. It ends with a check that the books are still the edition their reports are read by |

## Files

| Path | What |
| --- | --- |
| `books/dark-light/book.toml` | The first book: words, witnesses, scripts, endings. Spoilers |
| `books/one-passenger-short/book.toml` | The second book. Spoilers |
| `books/night-operator/book.toml` | The third book. Spoilers |
| `books/signs-of-life/book.toml` | The fourth book, in signs. Spoilers |
| `tools/engine.py` | The engine as a Python model. The cartridge is held to it letter for letter |
| `tools/book.py`, `tools/solve.py`, `tools/play.py` | Checker, solver, desktop player |
| `tools/cart.py` | Packs the books into the cartridge's data slices, every book to the same layout |
| `tools/art.py` | Draws the title, the shelf and the spin's digits from the font, for the cartridge. `--png DIR` writes them out to look at |
| `tools/mkrows.py` | The colour of every row of every screen, for the cartridge |
| `tools/report.py`, `tools/qr.py`, `tools/send.py` | What the link of a report holds, for its [report page](https://reports.retroverse.studio/please-go-on/), and the edition of the books; the QR code; the tables the cartridge makes it from |
| `tools/box_screen.py` | Puts the real title screen on the monitor in the box painting |
| `src/` | The cartridge: `game.inc` the screens, `colour.inc` the colour of a line, `lib.inc` the title, shelf and date spin, `engine.inc` the engine, `compose.inc` the rows it builds, `cart_fixed.inc` its routines in the fixed slice, `log.inc` the turning points it keeps as a case goes, `pack.inc`, `message.inc` and `code.inc` the report's code |
| `kit/` | The lab kit, copied in. Do not edit it here |
| `tests/` | The model's tests, `test_cart.py`, the cartridge against the model, `test_colours.py`, the colour of every line, and `test_report.py`, the report and its code, square for square. `run.py` runs them side by side |
| `docs/` | Spec, decisions, the proposed books, the input roadmap, the manual |
| `HINT-BOOK.md` | Hints for all four books, hidden until clicked. Spoilers |
| `eight-cases.html`, `eight-cases.css`, `eight-cases.pdf` | The book *Eight Cases*. Made by `tools/asking.py` and `tools/eightcases.py` in the [reports](https://github.com/retroverse-studios/reports) repo; do not edit it here. Spoilers |
| `pages/`, `style.css` | The list and the template for the pages made from markdown, and the styles they share with the landing page |
| `index.html`, `play/`, `assets/`, `downloads/` | The landing page, its player, its screenshots and the cartridge it plays |
| `art/` | The prompts for the paintings |

## How this is made

Michael Borck had the idea and set the direction. The engine, the books, the cartridge, the tests and the documents were written with generative AI under his direction. [`AI-USE.md`](AI-USE.md) has the full account.
