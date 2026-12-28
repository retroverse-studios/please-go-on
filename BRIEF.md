# PLEASE GO ON, a brief

A detective game for the Atari 2600 that you play by talking. The title screen is a bookshelf. Each book is a case set in a different year. Open one and the date spins back to it. There you question three or four witnesses, and each one answers the way ELIZA, the 1966 program, answered: by keywords, patterns and turning your words back on you. You build your questions from a list of words, and the words you learn are your clues.

PLEASE GO ON is what ELIZA says when it has nothing else to say. It is also what you say to someone telling a story, and what turning the page does.

**Status, 2026-12-02:** Four books, The Dark Light, One Passenger Short, The Night Operator and Signs of Life, are written in full and play on a 128K cartridge in Stella (`make run`) and in a desktop terminal on the Python model of the engine; see `README.md`. The cartridge opens on a title page and a shelf, and the date spins to the chosen book's year. The fourth book is spoken in signs, drawn in the cartridge's font. The cartridge's tests play every book against the model line for line. No librarian or workings yet. Also here: `docs/01-spec.md` (the library and The Dark Light), `docs/decisions.md`, `docs/books.md`, `docs/input-roadmap.md` and a first draft of `docs/manual.md`. The earlier brief, set in the Selvage, is kept in `docs/archive/`.

## What kind of game this is

It is an interview game. You do not walk between rooms, pick things up or type GO NORTH, so it is not interactive fiction. All you do is talk, and a case is solved by finding the right words and saying them to the right person.

It has three layers:

| Layer | What it is | Is it ELIZA? |
| --- | --- | --- |
| **You** | A sentence builder. You pick words from the ones you hold | No. A menu of words |
| **Them** | Each witness is an ELIZA script: keywords, ranks, patterns, I swapped for YOU, replies taken in turn | Yes, ELIZA's own rules |
| **The case** | A thin layer on top. A reply can hand you a new word, set a flag, or change how far a witness trusts you | No. This is the game |

So it stays close to ELIZA. ELIZA is how the characters talk, and the case is why you talk to them. The plain ELIZA, with nothing added, is a room in Hands-on AI Lab.

## What is settled

The full list, with dates and reasons, is in `docs/decisions.md`.

| Choice | Reason |
| --- | --- |
| A cartridge of its own, and a full game | Michael wants more than a room. The plain ELIZA stays in Hands-on AI Lab |
| An interview detective game, not interactive fiction | 2026-12-01. Talking is the only verb |
| A bookshelf of cases, each in its own year, with a spinning date when a book opens | 2026-12-01 |
| Its own world. No ties to Collateral or Wake Diver | 2026-12-01. Replaces the Selvage setting |
| ELIZA is the librarian, the one character in every book | 2026-12-01 |
| Two acts in each case: find out what happened, then who and why | 2026-12-01 |
| A terminal look: text only during a conversation | The text is the game, and 13 lines are already tight |
| ELIZA is a machine and "it" | The name is the program's and stays |
| History and provenance go in the manual | `docs/manual.md` |
| As many ways in as possible, all giving word numbers. Voice is in bounds | `docs/input-roadmap.md` |
| No ARM chip, one colour, the lab kit's 96 by 80 picture, a 3E cartridge | The same rules as the other lab-kit games |
| Behind the curtain is the favourite mode for more players | Logged, not promised |

## What ELIZA does

Joseph Weizenbaum wrote it at MIT. It has two parts. The engine is small and knows nothing. The script holds every word of the personality. The famous script is DOCTOR, a therapist who turns what you say back into a question.

For each sentence the engine does this:

1. Looks for keywords, such as MOTHER, DREAM or ALWAYS. Each has a rank and the highest wins.
2. Tries that keyword's patterns against the sentence. A pattern is a few fixed words with gaps.
3. Takes the words that fell in a gap and swaps I for YOU and MY for YOUR.
4. Drops them into a reply. Each pattern has several replies and takes them in turn.
5. With no keyword, says PLEASE GO ON, or brings back something you said earlier.

It is table lookup with a little string matching. Nothing is worked out.

This game adds three things and no more: a reply can teach a word, a reply can set a flag, and a witness has one number for how far it trusts you.

## The library

The cartridge opens on a bookshelf. Each spine has a year on it. Push to a book and press fire: the date on screen spins back to the book's year, and the case begins.

**ELIZA is the librarian.** An old terminal at the end of the shelf runs the 1966 DOCTOR script. It is the first thing you talk to, and that conversation teaches the controls. It is the one character in every book's frame: when you come back from a case it asks how it went, and when you have nothing to say it says PLEASE GO ON. Its "earlier you said" replies can bring back things witnesses said in other books.

**A solved book** is marked on its spine. Without a SaveKey that lasts until the console is switched off.

**Left alone,** the title screen could show the librarian talking to a witness from one of the books, with nobody holding the stick. That is what happened in 1972, when DOCTOR was connected over the early internet to PARRY, a program that played a paranoid patient.

## A case

Every book has the same shape.

1. **The opening.** The date spins. Two or three lines set the scene: "1871. The lamp on Gannet Rock went dark for an hour. By morning the supply boat was on the reef."
2. **Act one: what happened?** You arrive with about twenty words and know almost nothing. Each witness's replies hold new words, shown brighter than the rest. Take one and it joins your list. The words you gather tell you what the mystery really is.
3. **Act two: who, and why?** Go back to the same people with your new words. Say a word to a witness who has not heard it from you, and a keyword fires that could not fire before. People tell you things they would not say earlier. A locked door in this game is a sentence you cannot yet build.
4. **Say it.** The last move is a sentence of five words or so, built from words you earned, said to the right person. Who you tell decides the ending.
5. **The workings.** After the ending, talk to anyone in the book again with the machinery shown: the keyword that fired, its rank, the pattern and the reply it filled in. A player who thought a witness understood them finds it read one word. Weizenbaum spent years telling people the same about his program.

Each book has its own word list, its own witnesses and its own endings. Nothing carries from one book to the next except the librarian's memory.

## Kinds of talker

The engine is the same for every witness. What differs is how its script is written. A few kinds of talker come up again and again, and each book dresses three or four of them for its year:

| Kind | How they talk | What that does to play |
| --- | --- | --- |
| **The mirror** | Turns everything back into a question. The librarian's way | Safe to talk to, says little, and shows you which words matter |
| **The clerk** | Says nothing useful until you name the right thing: a form, a ledger, a cabin number | A word is the key to the whole witness |
| **The suspicious one** | Trust falls with a wrong word and rises with a calm one. PARRY's part | Order matters. Ask too soon and they close up |
| **The liar** | Charming, and lies | Two of their answers cannot both be true. Catching that is a clue |
| **The one in the wrong year** | Speaks of long ago as if it were now | True answers about the wrong time |
| **The echo** | Gives your own words back in another order | Says nothing new, yet shows which of your words it knows |

The old brief's Moss, who answers in pictures, fits a book where a witness cannot speak. Keep it in reserve.

## The first books

Three cases are proposed in `docs/books.md`. In short:

| Book | Year | The opening | Why it is on the shelf |
| --- | --- | --- | --- |
| **The Dark Light** | 1871 | A lighthouse went dark for an hour and a boat struck the reef. The keeper says the lamp never went out | One place, four witnesses, plain words. The first book to build |
| **One Passenger Short** | 1909 | A liner docks with one fewer passenger than it sailed with, and nobody remembers the missing one | A bigger cast and a liar. The middle book |
| **The Night Operator** | 1966 | Someone's private session with a new therapist program was printed and pinned to a noticeboard | The book where ELIZA began, and one witness is a program pretending to be a person. The last book on the shelf |

All three are invented: no real people, no real ships, no real crimes.

## Modes for more players

Hands-on AI Lab has Conway's Life as a room, and Life grew into red against blue and a four-player mode. These are the same step for this game. All three come after the first book plays.

### Round table, for none to four players

Up to four witnesses sit in a ring and each answers the one before. ELIZA hands your own words back to you, so a script scores each time the next one repeats one of its words. Before the talk starts, each player picks a witness and moves three of its keywords to the top rank. Then nobody touches the stick for twenty lines. It needs no way of getting words in and no new display. The model can play every pairing at build time, which shows whether one witness always wins.

### Eavesdrop, for two players

A book as a race. Two detectives question the same witnesses, turn about. Each has a word list, one shown in red rows and one in blue. A word said aloud is heard: when you use a word your rival does not have, your rival gets it. So every question spends what you know. The first to say what happened wins. Nothing has to be hidden, which matters with both players at one screen.

### Behind the curtain, for two players

The Turing test, and the favourite. One player is the judge and builds sentences. The replies come from the script, or from the second player, and a coin at the start decides which. After ten exchanges the judge says "machine" or "person".

The second player has four moves on the other stick and no cursor on the screen:

| Push | Reply |
| --- | --- |
| Up | Turn the judge's sentence back as a question |
| Down | PLEASE GO ON |
| Left | Bring back something the judge said earlier |
| Right | Answer a different keyword in the sentence |

The cartridge writes the reply from the script. The person only chooses which rule fires, where the machine would choose by rank. The second player pushes the stick every turn, even when the machine is answering, so the judge learns nothing from watching hands. With four moves it is hard to prove you are a person. The second player can try to be found out, or try to pass as the machine, and that is two games. Play it on paper before trusting it: if the judge can never tell, it is a coin toss.

The Night Operator puts the same test inside a story, with one witness a program pretending to be a person.

### One thing to do now

The engine has a step that chooses which keyword and pattern fire. Write that step as a routine of its own that hands back a choice. The machine's version picks by rank. Behind the curtain swaps in the second joystick, and Round table swaps in a player's top three. Build nothing else for these modes until the first book plays.

## Getting words in

Every way in, from the joystick to voice, hands the engine a word number and never letters. Each book has its own list of up to 112 words, numbered `$10` to `$7F` as Hey Stella's game words are (`../hey-stella/docs/token-spec.md`). The librarian has a list of its own. One list per book serves the stick, the voice, the browser and the speech chip, and each book gets its own Hey Stella profile.

The inputs, the ports they use and the order to build them in are in `docs/input-roadmap.md`. The joystick word picker comes first.

## Whose work it is

The engine is new code. The ideas are Weizenbaum's and get credit by name, and the suspicious talker is credited to Kenneth Colby's PARRY. Every book and witness is new writing.

The librarian could use Weizenbaum's 1966 DOCTOR script. Its code and script were found in his papers in 2021 and released with his estate's permission. The licences allow it: the ELIZA history project's copy is CC0, and MIT Libraries' copy is under the MIT License, which asks us to keep its notice. `docs/decisions.md`, C, says how to use the wording. Until that choice is made, the librarian is new writing in the 1966 style.

The history and a table of whose work each part is go in `docs/manual.md`.

## Machine

- A 3E cartridge. ROM in 2K slices, RAM in 1K banks, no processor in the cartridge. No ARM chip.
- The lab kit, copied in unchanged. Read `../atari-lab-kit/KIT.md`.
- Text is 24 characters a line, 13 lines in the kit's 96 by 80 picture. Split them between what was said, the sentence being built and the words on offer.
- The shelf and the spinning date are the only new pictures. Both fit the kit's dot picture: spines as columns of dots, the date as large digits rolling past.
- `../many-worlds/docs/how-it-works.md` shows text wrapped by a compiler on the desktop, M and W drawn two cells wide, a colour for each row, and several decks on one cartridge. A book here is close to a deck there.
- RAM is small. Which words you hold is 112 bits, 14 bytes. Add flags, a trust number for each witness, a counter for each pattern's turn, the sentence and the reply. A few hundred bytes, all of it for the open book.
- ROM is words. A book of four witnesses might be 8 to 12K, so 128K could hold six to ten books after the engine, the kit and the librarian. That is a guess until the first book is built and measured.

## How to prove it works

Write the engine as a Python model. Compile one set of book files for both the model and the cartridge. Build sentences on the cartridge with the joystick and compare every reply with the model's, letter for letter.

Two checks at build time, for every book:

- **The book can be finished.** A solver walks every state of words held, flags and trust. It shows the last sentence can always be reached, and that no reply can leave the player stuck. SwipeVerse holds its decks to the same rule: `../swipeverse/docs/deck-state-roadmap.md`. Add no feature the solver cannot check.
- **Every reply fits.** Work out the longest reply any sentence can produce and show it fits the lines set aside for it.

## Open questions

1. ~~Which book first?~~ The Dark Light, settled 2026-12-01.
2. ~~How many endings?~~ Three for the first book, as a default in `docs/01-spec.md`.
3. The librarian: Weizenbaum's 1966 wording, which the licences allow, or new writing in its style?
4. ~~How is a sentence built?~~ Any words in any order, up to 8, as a default in `docs/01-spec.md`.
5. How long is a book? Twenty to forty minutes would suit a sitting without a SaveKey.
6. Saving. A SaveKey or AtariVox could mark solved books and keep a book half done. Without one, nothing is kept.
7. Can Behind the curtain be built and is it fun? Try it on paper first. Do Round table or Eavesdrop go in as well?
8. Hands-on AI Lab's plan, `../hands-on-ai-lab/docs/03-lab-plan.md`, says no 2600 add-on listens. Hey Stella has changed that. Fix that line from a thread in that project.

## Next step

Step 1 of the spec's build order is done: the engine as a Python model, the book checker, the solver, a desktop player, and The Dark Light written in full. Next: people play it and the book is rewritten from what they find. Then the librarian's script, then step 2, the conversation screen on a cartridge.

Writing here follows the plain-writing rules: no em dashes, plain words, sentence-case headings.
