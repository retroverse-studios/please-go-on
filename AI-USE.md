# How AI was used to make PLEASE GO ON

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the game is built.

## What generative AI models did

- Wrote the brief, the spec, the list of decisions and the manual, in [`BRIEF.md`](BRIEF.md) and [`docs/`](docs/).
- Wrote the hint book, [`HINT-BOOK.md`](HINT-BOOK.md), from the four books' files.
- Wrote the study book, [*Eight Cases*](https://please-go-on.retroverse.studio/eight-cases.html), and the programs that played its cases and measured what it says. Its numbers are checked against the cases when the book is made.
- Wrote the engine as a Python model (`tools/engine.py`), and the book checker, the solver and the terminal player beside it.
- Wrote the four books in [`books/`](books/): the witnesses, their scripts, the word lists, the endings and the walkthroughs. All of it is invented.
- Wrote the cartridge in 6502 assembly ([`src/`](src/)): the engine, the screens, the title, the shelf, the date spin and the sound. Chose the colours in detail, from Michael Borck's outline of which things should differ.
- Worked out how to send a closed case to a phone in one QR code, and wrote the part of the cartridge that makes it. The idea of reports from the games is mine. The "Open my report" button in the browser player, which takes the same letters from the cartridge's memory, was written with generative AI models too. Its code is in the [reports](https://github.com/retroverse-studios/reports/tree/main/button) repo.
- Drew the title, the shelf and the date spin's digits from the cartridge's font, with `tools/art.py`, and the sixteen signs of *Signs of Life*.
- Wrote the tests, the README and the landing page ([`index.html`](index.html)), the look of the hint book and manual pages beside it, and the tool that lays out the poster, the box and the cartridge label.
- Made the box painting. It came from a generative image model run on my own machine, and the cartridge's real title screen was then put on the monitor in the painting. [`art/README.md`](art/README.md) has the prompts and says what the model did not paint.

The lab kit in [`kit/`](kit/) is copied unchanged from [atari-lab-kit](https://github.com/retroverse-studios/atari-lab-kit), another of my projects. It was also made with generative AI models.

## What I did

I had the idea and I set the direction. [`docs/decisions.md`](docs/decisions.md) records choices I made, such as building the cartridge before the playtest because the terminal did not give the feel, and putting the game in colour. I check the work by playing it. I read the hint book and approved it. The study book was my idea, and I approved it for the page. I do not review the code line by line; the automated checks below do that job. I am a long-time watcher of the scene, not a 2600 expert.

## The song

*Only One Word*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the manual and the openings of its four books, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## The trailer

The trailer at the top of the game's page was made with [Trailerwright](https://github.com/retroverse-studios/trailerwright). The gameplay in it is recorded from the cartridge, played by a program, which asks two of the witnesses real questions. Generative AI models wrote the narration and made the paintings, the music and the voice. Michael Borck chose the style, watched the first versions of the studio's trailers and asked for changes. [How the trailers are made](https://trailerwright.retroverse.studio/making-trailers.html).

## What AI did not make

- The idea of ELIZA is Joseph Weizenbaum's, from his paper of 1966: keywords with ranks, patterns with gaps, I swapped for YOU, replies taken in turn, and PLEASE GO ON when nothing matches. The engine here is new code based on the paper's description, not on Weizenbaum's code.
- The suspicious kind of witness is after PARRY, by Kenneth Colby, 1972. No PARRY code or text is used.
- *The Night Operator*'s plot was inspired by Weizenbaum's account of his secretary and ELIZA in *Computer Power and Human Reason*.
- The [dasm](https://dasm-assembler.github.io/) assembler, the [Stella](https://stella-emu.github.io/) emulator and Python were written by people.
- The QR code is an open standard, by Denso Wave.
- The browser player in [`play/`](play/) is Stellerator 1.1.2, from the 6502.ts project by Christian Speckner and contributors. See [`play/LICENSE-stellerator.md`](play/LICENSE-stellerator.md).

The manual ([`docs/manual.md`](docs/manual.md)) has the full table of where each part came from.

## How the work is checked

- I have played PLEASE GO ON in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, at each stage as it was built. I also have an UnoCart and a Wi-Fi cartridge, and will test on those next.
- `tools/book.py` checks each book: words, font, line lengths, flags and endings.
- `tools/solve.py` walks every state of a book to see that each ending can be reached, that nobody can get stuck and that every rule fires.
- Each book has a written walkthrough that is played as a script.
- `tests/test_engine.py` runs those checks as 42 tests.
- `tests/test_cart.py` has 19 tests that play the cartridge in the lab kit's 6507 against the Python model, letter for letter: every book's walkthrough, every ending of every book, random sentences, the joystick, and the title, shelf and date spin.
- `tests/test_colours.py` has 5 tests that play every book to an ending and check the colour of every line, and of the title, the shelf and the date.
- `tests/test_report.py` plays twelve cases to their ends on the cartridge and on the model, and compares each report's code with the one `tools/report.py` makes, square for square. The page that opens has [checks of its own](https://github.com/retroverse-studios/reports).
- `kit/tools/check_page.py` checks in headless Chrome that the browser player starts the cartridge.
- The hint book's four full routes, and the sentences its answers give, were played through the Python model when it was written. No test in the repo repeats that yet.
- Generative AI models checked the manual's history of ELIZA against the sources it lists. The manual says which of them were read and which were not.
- Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/please-go-on/issues) or send a pull request.

## The project history

Every commit so far carries a co-author line that names the model which helped. Treat the whole of PLEASE GO ON as made with AI help.
