# Ways to talk: the input roadmap

Michael wants as many ways in as possible, or at least a path to adding them (2026-12-01). This page is that path. It covers every way a player can give the game a sentence or hear a reply, what each one needs, and the order to build them in.

**Status, 2026-12-01:** plan only. Nothing is built.

## The one rule that makes this possible

**Every way in hands the engine a word number, never letters.**

Each book has its own vocabulary of up to 112 words, numbered `$10` to `$7F`, the same numbers Hey Stella uses for game words, and the librarian has a list of its own (`../hey-stella/docs/token-spec.md`). A few commands sit beside them: add the word, take the last word back, say the sentence, and Hey Stella's core words YES, NO, START and STOP.

So the game has two halves that never meet:

```
  joystick picker  -+
  paddle           -+
  keypad (T9)      -+-->  word number  -->  sentence  -->  engine  -->  reply
  Hey Stella voice -+      ($10-$7F)        (in RAM)       (rank,        |
  CompuMate        -+                                       pattern,     |
  browser keys     -+                                       reply)       v
                                                                    text screen
                                                                    AtariVox
                                                                    browser voice
```

An input is a small driver that runs once a frame while the picture is off and may hand back one word number or one command. Adding a way in means writing one driver. The engine, the scripts, the solver and the Python model do not change, and the model's tests already cover the new input, because the tests feed it word numbers directly.

**Stray words are passed over.** An input where the player types or speaks freely (a keyboard, the dongle, the browser) can bring words the player does not hold. The driver drops them, says NOT HEARD with the words it dropped, and hands over the rest. ELIZA did the same with any word that was not a keyword, so one stray word never stops a conversation. Before dropping a word the driver tries it without punctuation, without a possessive or plural S, and as the start of one held word. A word in the book that the player has not learned yet is dropped the same way, so typing gives nothing away. The Python model of this is `Game.hear` in `tools/engine.py`.

Replies go the other way. Every word in a reply comes from the same list or from fixed script text, all known when the cartridge is built. That is what lets the AtariVox speak without spelling rules: each word is stored ready as the chip's sound codes.

Free typing of any word is ruled out by this. A word not on the list could not be matched, spoken or checked by the solver. On a 2600 nobody will miss it, and in a case the list is the game.

## Every input, in build order

| # | Input | Works on | Port | How it feels | What it needs |
|---|---|---|---|---|---|
| 1 | **Joystick word picker** | Every console, every emulator | 1 | Left and right pick a group of words (people, feelings, doing, things, small words). Up and down pick a word. Fire adds it | The base. Build it with the first character |
| 2 | **Browser player** | Any browser | (emulated) | Type the words, click them, or say them. The page matches each to the list and sends its number | Hey Stella's data mode in the ROM (#4). The Spell Caster play page already does the sending, the voice and the clicks. Comes almost free after #4 |
| 3 | **Spell it** | Every console | 1 | A letter grid on the joystick. Each letter narrows the list, and with 112 words two or three letters nearly always settle it. Feels like typing | Only a second driver for the stick. A menu choice between picker and spelling |
| 4 | **Hey Stella voice** | Real console with the dongle, and the browser | 1 | Say each word. YES sends the sentence, NO takes the last word back | `ReadToken`, 81 bytes, from `../hey-stella/rom/token-test/`. A Hey Stella profile for each book, listing its words, and a way to switch profile when a book opens |
| 5 | **A computer keyboard on a real console** | Real console with the dongle | 1 | Type whole words on a laptop. They arrive on the 2600 | Nothing more than #4. Hey Stella's host has `--input text`, which sends typed words as the same tokens |
| 6 | **AtariVox speech** | Real console. Not Stella, as far as I know (check) | 2 | The character says the reply aloud | A table of sound codes for every word and every fixed phrase, made on the desktop. One voice setting per character, so the librarian sounds like a machine and no two witnesses in a book sound alike |
| 7 | **Browser speech** | Any browser | (none) | The page speaks the reply | The page reads the reply from the game's RAM at known addresses and speaks it. Spell Caster's page already speaks |
| 8 | **Paddles** | Real console, Stella | 1 | Turn the knob to run through the words, press to pick | The lab kit wants every screen to work with paddles. The kit's lab plan warns that reading a paddle needs time on many lines and the 96 by 80 picture leaves few spare cycles. Measure before promising |
| 9 | **Keypad controller**, Atari's 12 keys | Real console, Stella | 1 or 2 | Phone-style predictive text: one press per letter, and the list resolves it | A keypad driver and a table of each word's key sequence, made on the desktop. Check that no two words share a sequence, or show both |
| 10 | **Second joystick** for Behind the curtain | Real console, emulators | 2 | The hidden player picks which rule fires | Only if that mode is built. The brief's "one thing to do now" keeps the chooser separate so this is a small change |
| 11 | **CompuMate keyboard** | Stella first. Real console only with a modified unit | Cartridge slot and both ports | A real keyboard with real keys | See below. A separate edition, last, and maybe never |

Build #1 with the first character and nothing else. After that the order is a suggestion, except that #2 and #5 come with #4.

## The two ports

The 2600 has two controller ports, and each input above takes one. These are the setups that work together:

| Port 1 | Port 2 | You get |
|---|---|---|
| Joystick | nothing | The plain game |
| Joystick | AtariVox | Pick words, hear replies |
| Hey Stella dongle | AtariVox | Speak and hear, no hands. The full voice setup |
| Paddles | AtariVox | The setup the lab kit plans for |
| Keypad | AtariVox | Type and hear |
| Joystick | Joystick | Behind the curtain |

With the dongle in port 1 there is no joystick. So every screen, from the title to the ending, must be usable with YES, NO, START and STOP alone. That is a rule for the spec, not a detail for later.

The AtariVox includes a SaveKey, so the setups with it in port 2 can also keep a saved game. Without it there is no saving. Brief, open question 6.

## Choosing at power-on

The simplest way: the title screen asks how you want to talk, and each input answers in its own way. Fire on a stick, a press on a paddle, a key on a keypad, START by voice. Whichever answers first is the one used.

Some can be told apart automatically and could skip the question:

- A dongle can greet the console at power-on with left and right pressed together, which no joystick can do. This is an open idea in Hey Stella's token spec, not yet decided there.
- An AtariVox or SaveKey answers on its memory chip's wires when asked.
- A keypad can be found by driving its rows and reading its columns.

## The CompuMate

Michael has one. It is Spectravideo's keyboard from 1983, which plugs into the cartridge slot and into both joystick ports and has its own ROM and 2K of RAM inside. Stella and z26 emulate it.

Why it does not fit the main game:

- It is the cartridge. The game's code has to be in its ROM, so on a real console a new game needs a new chip inside the keyboard. A flash cartridge cannot help, because the keyboard is already in the slot.
- Its memory layout is its own scheme, much smaller than the 128K, 3E layout this game is planned for.
- It takes both ports, so no AtariVox and no dongle.

What could work later: a **CompuMate edition**, a smaller game built for its layout and played in Stella. Because every input gives a word number, its driver would turn typed words into numbers like the browser does. The engine and the scripts would be the same files. Whether the whole mystery fits its memory is unknown until the main game is measured. Leave it last.

Not checked: the CompuMate's memory layout and how its keys are read. Read Stella's source for its cartridge type before planning this edition.

## Checks for every input

- The input hands over only word numbers and commands. A test drives it in the emulator and checks the numbers that arrive.
- The game can be finished with that input alone. For the dongle that means no joystick anywhere.
- The driver fits its time each frame and never makes the picture roll (lab kit, "Work in units").
