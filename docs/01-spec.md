# Spec 1: the library and The Dark Light

Draft 1, 2026-12-01. This covers the first build: the shelf, the librarian, the engine, and one book, *The Dark Light*. Other books, the modes for more players, and every input except the joystick come later. Read `../BRIEF.md` and `decisions.md` first.

Anything marked **(try)** is a first guess that should be played before it is trusted.

## Choices this spec makes

These were open questions. The spec takes a default for each so work can start. Any of them can be changed.

| Question | Default | Why |
| --- | --- | --- |
| The first book | The Dark Light | Smallest cast, plainest words. Michael, 2026-12-01 |
| Endings | Three, set by who you tell. A fourth if a half answer proves worth an ending | Enough to make "who do I tell?" a real choice |
| How a sentence is built | Any words, in any order, up to 8 | ELIZA only looks for keywords, so order rarely matters, and a free list is the easiest to play and to drive by voice |
| Taking a new word | Automatic, with a chime and a line saying which | One less thing to do. Nobody wants to miss a clue for not pressing fire |
| How long a book is | Aim for 20 to 40 minutes | One sitting without saving |
| The look | The kit's scanlines (`KIT_SCANLINES`) for a terminal's look. A colour for each row since 2026-12-28 | Already built for Phosphor Deep. What each colour means is decision 40 |

## The whole loop

```
  power on
     |
  THE SHELF -------- talk to the librarian (tutorial, chat)
     |
  pick a book
     |
  THE DATE SPINS  1966 ... 1871
     |
  THE OPENING  (two or three lines)
     |
  WHO TO TALK TO  <------------------------+
     |                                     |
  CONVERSATION  -- goodbye ----------------+
     |
  the last sentence, said to someone
     |
  THE ENDING  ->  THE WORKINGS (optional)  ->  THE SHELF
```

## Screens

The kit's picture is 96 by 80 dots. Text is 24 characters a line, 3 by 5 dots in a 4-dot cell, all capitals (the font has no lower case, which suits a teletype). At 6 dots a line there are 13 lines. Characters are drawn in pairs, so every string has an even length and starts at an even column (`../atari-lab-kit/KIT.md`, "Text").

The kit's 3-dot M, W and H look alike. Many Worlds made an M and a W two cells wide and taught its text compiler to count them when wrapping (`../many-worlds/docs/how-it-works.md`). Do the same.

### The shelf

A row of book spines drawn in dots across the middle of the picture, each with its year written up the spine. At the right end, a small terminal: the librarian. The cursor sits under one spine.

- Left and right move along the shelf. Fire opens the book or, on the terminal, talks to the librarian.
- In the first build the shelf has The Dark Light, the terminal, and blank spines for books not yet written. A blank spine says COMING when chosen.
- A solved book has a mark on its spine until the console is switched off.

### The date spin

The year on screen rolls like a counter from 1966, the librarian's year, to the book's year, slowing as it lands, with a ticking sound. About two seconds. Large digits, drawn in dots. Fire skips it.

1966 is where every journey starts because the librarian lives there. Later books in the future spin forward from 1966.

### The opening

The book's title and two or three lines of scene, then PRESS FIRE.

```
THE DARK LIGHT
GANNET ROCK, 1871

THE LAMP ON GANNET ROCK
WENT DARK FOR AN HOUR.
BY MORNING THE SUPPLY
BOAT WAS ON THE REEF.

THE KEEPER SAYS THE LAMP
NEVER WENT OUT.

          PRESS FIRE
```

### Who to talk to

The book's witnesses by name, one a line, with a line about each. Up and down choose, fire talks. The last line goes back to the shelf.

```
GANNET ROCK, 1871

  ABEL RUSK, HEAD KEEPER
  TOM PARDOE, ASSISTANT
  NELL RUSK, HIS DAUGHTER
  MR FENWICK, INSPECTOR

  BACK TO THE SHELF
```

The act appears at the top once act two starts: ACT 2: WHO, AND WHY?

### A conversation

```
 1  TOM PARDOE
 2  NO STORM. FOG, THICK AS
 3  WOOL.
 4  >WHO SAW THE LIGHT
 5  NOBODY SAW NOTHING BUT
 6  FOG.
 7  >I SAW THE BOAT_
 8  ------------------------
 9  NEW WORD: FOG
10  FOLK [ASK] THING DO TALK
11   WHO   WHAT  >WHERE<
12   WHEN  WHY    HOW
13   DID   WAS    WERE
```

| Lines | What |
| --- | --- |
| 1 | Who you are talking to |
| 2 to 6 | What was said, scrolling up. Your lines start with `>` |
| 7 | The sentence you are building, with a cursor |
| 8 | A rule |
| 9 | Notices: NEW WORD, or the act changing. Blank otherwise |
| 10 | The groups of words. The open group is in brackets |
| 11 to 13 | The open group's words. The chosen word has the cursor beside it |

The witness's reply is printed a letter at a time at teletype speed, with a soft click a letter. Fire skips to the end of the reply. **(try)** the speed: about 15 letters a second.

**Row colours.** Built 2026-12-28 with the kit's `KIT_ROW_COLOUR`, which gives every row of the picture its own colour, with the scanlines or the flicker. Your lines are white, the witness's are in the book's colour, news is green, and what the stick and fire do is yellow. Decision 40 has the whole list.

### The ending

A page of text, the book's end, then a line: SEE THE WORKINGS? YES / NO.

**The report.** Built 2026-12-28. Until the workings are built, fire on the ending's last page shows the case's report, and right on the report draws a QR code that opens a longer one on a phone. Decision 41 has the whole of it.

### The workings

The same conversation screen, but under each reply a line shows what fired:

```
>WHO SAW THE LIGHT
NOBODY SAW NOTHING. I
KEPT MY WATCH.
 KEY LIGHT  RANK 3  T 2-1
```

The keyword, its rank, and the trust before and after. A second push of fire shows the pattern it matched. Every witness in the book can be talked to this way, and nothing you say changes the case.

## Controls

Joystick only, in port 1.

| Where | Stick | Fire |
| --- | --- | --- |
| Shelf | Left and right: choose a book | Open it |
| Who to talk to | Up and down | Talk to them |
| Conversation | Up and down: move through the open group's words, in reading order. Left and right: change group | Add the word to the sentence |
| Conversation, holding fire for a second | | Say the sentence |
| While a reply prints | | Skip to its end |

The groups, in order:

| Group | Holds |
| --- | --- |
| FOLK | Names, and I, YOU, HE, SHE, ME, MY, YOUR |
| ASK | WHO, WHAT, WHERE, WHEN, WHY, HOW, and the small joining words |
| THING | Things and places. New words of that kind go here |
| DO | Doing words. New ones go here |
| TALK | SAY IT, TAKE BACK (the last word), START AGAIN, GOODBYE |

TALK is a group so that a player who never learns the long press can still do everything. YES and NO sit in ASK. **(try)** whether five groups is right, and whether new words should go in their own group for a while.

The console switches: RESET goes back to the shelf after asking. SELECT is TAKE BACK, as a shortcut.

Every screen also has to work later with only YES, NO, START and STOP, for the voice dongle (`input-roadmap.md`). In the first build that means: no screen may need a direction to reach SAY IT, TAKE BACK or GOODBYE except through the TALK group, which a voice player reaches by saying the word.

## The engine

### A sentence

Up to 8 word numbers, `$10` to `$7F`, in the order chosen. Words are a book's own. Word text lives in a table in the book.

### A script

Each witness has a script. A script is:

- **Keywords.** A word, a rank from 0 to 7, and a list of rules to try in order. A word can also have a trust change, applied whenever it is in a sentence, whatever fires. That is how the suspicious one works.
- **Rules.** Each has:
  - a **pattern**: a few words with gaps between them, in order, ELIZA's way. `* I SAW *` matches I SAW THE BOAT, with THE BOAT in the second gap. A word in a pattern may be a set: (LAMP or LIGHT);
  - **conditions**: flags that must be set or clear, and trust at least or below a number;
  - **replies**: two to four, taken in turn. A reply is fixed text with places for a gap's words, which are reflected first (I to YOU, MY to YOUR, ME to YOU, AM to ARE, and back);
  - **effects**: words to teach, flags to set, a trust change, the act to move to, or an ending.
- **Memory.** Some rules save the sentence's gap for later. When nothing fires, the witness may bring it back: EARLIER YOU SAID YOUR ...
- **Nothing fits.** Two to four replies of the witness's own, taken in turn. The librarian's first is PLEASE GO ON.

For each sentence:

1. Apply the trust changes of every word in it.
2. Find the keywords in it and sort them by rank, highest first.
3. For each, try its rules in order. The first whose pattern matches and whose conditions hold fires. This is the **chooser**, written as a routine of its own (brief, "One thing to do now").
4. Print its next reply, with the gaps filled and reflected. Apply its effects.
5. If none fired, bring back a memory, or use a nothing-fits reply.

### Endings

An ending is a rule like any other, with an ending as its effect. Its pattern is written to match the last sentence in any sensible order, so it says "these words, in any order" instead of giving a pattern with gaps. Any rule may do that. It is the one way this engine differs from ELIZA's matching, and it is there because a player building a sentence from a word list should not have to guess the word order a rule wants.

ELIZA's patterns also allowed a gap of an exact number of words. This engine has `*` for a gap of any length and `+` for a gap of at least one word, which stops a reply such as YOU {2}? printing YOU ? when the gap is empty.

### Rules the book compiler checks

These keep the case solvable and the solver small.

- **Effects belong to a rule, not to one reply.** Whichever reply prints, the same thing happens. So the solver never has to track which reply is next.
- **A rule that teaches a word names it in every one of its replies.** A player is never taught a word they did not see.
- **Every word in a rule's pattern can be held.** It is a starting word or some rule teaches it.
- **Every reply fits** in five lines as written. If a gap filled with the longest words would run longer, the checker warns; the screen scrolls, so that is allowed.
- **Every character is in the font**: capitals, digits and punctuation, ASCII 32 to 95.
- **A witness whose trust can move has its warmer and cooler lines.**

The solver adds one more: **every rule fires somewhere**. A rule that the chooser never picks, because a higher-ranked keyword always gets there first or its conditions never hold, is reported.

## The librarian

An old terminal at the end of the shelf. It is the 1966 DOCTOR's way of talking, with its own word list of about 60 words: the usual ELIZA ones (I, YOU, MY, ALWAYS, DREAM, REMEMBER, MOTHER, FATHER, FRIEND, COMPUTER, SORRY, YES, NO, BECAUSE) and a few for the library (BOOK, CASE, LIGHTHOUSE, KEEPER).

**The first talk is the tutorial.** Its first replies explain the controls as ELIZA would:

```
HELLO. I AM THE LIBRARIAN.
PUSH THE STICK TO CHOOSE A
WORD. PRESS THE BUTTON TO
ADD IT. HOLD THE BUTTON TO
SAY IT. TELL ME YOUR NAME.
```

Then it is ordinary DOCTOR from there, turning what you say back into questions, and pointing at the shelf when you mention BOOK or CASE.

**After a book.** Coming back to the shelf after an ending, the librarian's first line asks about it: HOW DID THINGS END AT GANNET ROCK? Its memory can hold one gap from a book's conversation, so it may bring back something a witness said: EARLIER SOMEONE SAID THE OIL WAS FILLED.

**Its words.** New writing in the style of Weizenbaum's DOCTOR, unless decision C chooses his 1966 wording, which the licences allow (`decisions.md`, C).

**Left alone** on the shelf for a minute, it talks to Abel Rusk, who thinks it is 1853. Later, not in the first build.

## The Dark Light

The book is written in full in `books/dark-light/book.toml`. That file is the source of truth: when this section and the file disagree, the file is right. This section is the plan in brief.

### The case

Gannet Rock, 1871. One winter night, in thick fog, the lamp went dark for about an hour. The fog bell did not ring. The supply boat, feeling its way in, struck the reef. Nobody drowned. The board has sent an inspector, and you are there too.

**What happened.** Tom Pardoe, the assistant keeper, had the watch from ten. He wrote the ten o'clock filling into the oil ledger but never drew it: he had a bottle of rum off the supply boat, and he fell asleep. Around midnight the lamp ran dry. Nell Rusk, the keeper's daughter, saw no light on the water from her window, ran up the tower, found Tom asleep in his chair, filled the lamp and lit it again. Then she wrote the night into the logbook in Tom's name, as if it had burned till dawn, to save his post. Old Abel slept through it. He lives in the winter of 1853, the night of the great storm, when Nell was a baby and he kept the light alone.

So the truth has two halves: TOM SLEPT, and NELL LIT the lamp and WROTE the log.

### The witnesses

| Witness | Kind | Trust starts | Opens up when |
| --- | --- | --- | --- |
| Abel Rusk, head keeper | The one in the wrong year | 5 of 7 | Always talks. Everything he says is true, about 1853. He knows no Tom, and Nell is in her cradle |
| Tom Pardoe, assistant keeper | The suspicious one | 2 of 7 | Trust 4 for the watch and the oil, 5 for the truth. Calm words raise it: HOME, BOAT, WEATHER, SORRY. Hard ones lower it while trust is under 4: WATCH, NIGHT, LAMP, LIGHT, RUM, SLEPT, OIL |
| Nell Rusk, the keeper's daughter | The liar | 5 of 7 | Always pleasant. Says she was asleep by ten |
| Mr Fenwick, inspector | The clerk | 4 of 7 | Says nothing useful until you name LOGBOOK or OIL |

**Showing trust.** A witness whose trust can move has two lines of its own, shown under a reply when trust rises or falls. Tom's are TOM LOOKS A LITTLE EASIER and TOM'S FACE CLOSES LIKE A DOOR. The first playtest showed why: Tom went cold after one question about the light and nothing on screen said so. On the cartridge this is one more line under the reply.

### The words

70 words, 49 to start. The starting words are the plain ones every book shares, the opening's own (LAMP, LIGHT, BOAT, REEF, KEEPER) and the witnesses' names. The first playtest added IS, ARE, IT, THAT, THERE, A, TO, IN, AT, KEPT, HAPPENED and OUT, because the questions a player reaches for first need them: WHO ARE YOU, WHAT HAPPENED, WAS THE LIGHT OUT.

The 21 earned words, by who teaches them:

| Word | Taught by | When |
| --- | --- | --- |
| STORM, DAWN | Abel | Ask about the LIGHT, LAMP or NIGHT |
| BELL | Abel | Ask about the STORM |
| FOG | Tom | STORM or WEATHER, any trust |
| HOME | Tom | Ask about him: YOU, YOUR or TOM |
| WATCH, OIL | Tom | Trust 4 or more, and LIGHT or LAMP |
| LOGBOOK | Nell | Ask about the LIGHT or the LAMP |
| ASLEEP | Nell | Anything about the NIGHT. She says she was asleep by ten |
| SORRY | Nell | Ask about ABEL. She is sorry if he wandered |
| WEATHER | Nell | Ask about the BOAT |
| HAND | Fenwick | LOGBOOK. The log is in a good hand |
| LEDGER, MISSING | Fenwick | OIL. One filling is missing. This starts act two |
| RUM | Fenwick | BOAT, in act two |
| NEAT | Fenwick | HAND and TOM, in act two. Tom writes a poor hand; the log's is neat |
| SLEPT, MIDNIGHT | Tom | RUM or MISSING, trust 5, act two |
| LIT | Nell | TOM and SLEPT. Her slip |
| WROTE, FILLED | Nell | Caught out |

### The chain of clues

```
ACT 1: DID IT GO OUT?

  Abel:  LIGHT  -> STORM, DAWN        (it will burn till dawn: he means 1853)
  Abel:  STORM  -> BELL
  Tom:   STORM  -> FOG                (no storm that night: Abel is in the wrong year)
  Tom:   YOU    -> HOME
  Tom:   calm words until trust 4
  Tom:   LAMP   -> WATCH, OIL         (he took the watch and filled the oil at ten: a lie)
  Nell:  LAMP   -> LOGBOOK            (it burned all night, it is in the logbook)
  Nell:  NIGHT  -> ASLEEP             (asleep by ten: a lie)          flag nell_asleep
  Fenwick: LOGBOOK -> HAND            (all in order, in a good hand)  flag fenwick_open
  Fenwick: OIL  -> LEDGER, MISSING    (one filling missing, the lamp ran dry)
                                        -> ACT 2

ACT 2: WHO, AND WHY?

  Fenwick: BOAT -> RUM
  Tom:   RUM, trust 5 -> SLEPT, MIDNIGHT                              flag tom_confessed
  Nell:  TOM SLEPT -> LIT             (her slip: when I came up the lamp was lit)
                                                                      flag nell_slipped
  Nell:  ASLEEP or MIDNIGHT, after the lie and the slip -> WROTE, FILLED
                                                                      flag nell_confessed
  or:
  Fenwick: TOM HAND -> NEAT           (Tom writes a poor hand)        flag neat_hand
  Nell:  HAND or NEAT, after the lie -> WROTE, FILLED, LIT, SLEPT     flag nell_confessed

THE LAST SENTENCE: TOM SLEPT AND NELL LIT THE LAMP
  any order; it needs TOM, SLEPT, NELL, and one of LIT, WROTE, FILLED
```

Both roads go through Nell's lie about being asleep. The handwriting road skips Tom's confession. The first solver run found a nine-sentence road that skipped her lie as well, so her handwriting confession now needs the lie first.

### The endings

| Said to | With | The ending |
| --- | --- | --- |
| Fenwick | nell_confessed | **The report.** Tom is dismissed. Nell is named for the false log. Abel keeps the light, and the board sends a new assistant |
| Abel | nell_confessed | **The keeper's choice.** The truth brings Abel back to 1871. He tells Fenwick the watch was his and he slept, and leaves the rock. Tom and Nell keep the light |
| Nell | nell_confessed | **Nell's own account.** She goes to Fenwick herself. Tom is fined a month's pay, not dismissed. The kindest ending |
| Tom | nell_confessed | Not an ending. Tom begs you not to tell. Trust drops to 0 |
| Anyone | without it | Not an ending. The words fall through to the witness's other rules |

A fourth ending is possible: TOM SLEPT alone, said to Fenwick, before Nell's part is found. Today Fenwick answers that it is half a report and asks who lit the lamp. **(try)** whether a half-answer ending would be better.

### What the solver says

`python3 tools/solve.py books/dark-light`, on 2026-12-01: about 24,000 states, all three endings reachable, no state that leaves the player stuck, and all 100 rules fire somewhere. The fewest sentences to any ending is 10. The walkthrough in `books/dark-light/walkthrough.txt` takes the long road in 31 sentences, mistakes included. A real player will take longer, which suits the 20 to 40 minutes aimed for.

## Files and tools

| What | Where |
| --- | --- |
| A book's source: words, groups, witnesses, scripts, endings, opening | `books/dark-light/book.toml`, in the shape Many Worlds' decks use |
| The librarian's script | `books/librarian/book.toml` |
| The engine as a Python model | `tools/engine.py` |
| Play a book in a desktop terminal, by typing words | `tools/play.py` |
| The book compiler: checks the rules above, packs the book into ROM slices | `tools/book.py` |
| The solver | `tools/solve.py` |
| The cartridge | `src/`, built on the lab kit (`kit/`, copied in by its `vendor.py`) |
| Tests | `tests/` |

## How it is proved

- **The model plays the book.** `tools/play.py` runs the case in a desktop terminal from the same book file the cartridge uses. The story can be played and rewritten before a line of 6502 is written.
- **The solver.** Its state is the words held (a bitset), the flags, each witness's trust and the act. A rule can fire if every word its pattern needs is held and its conditions hold; the player can always build that sentence. The solver walks every state and shows each ending can be reached, and that no state leaves the player with nothing new to learn and no ending in reach. It also reports the shortest path to each ending, which says how long the book is at best.
- **The cartridge matches the model.** A test drives the ROM with the joystick in the kit's 6507, builds sentences, and compares every reply on screen with the model's, letter for letter, and the words held, the flags and trust, byte for byte.
- **Time.** Every frame is 262 lines, through every screen, reply printing and date spin (the kit's "Work in units").

## Build order

1. **The model and a book file.** `engine.py`, `book.py`'s checks, `solve.py`, `play.py`, and The Dark Light written in full. Play it in a terminal. This is where the case is fixed or thrown out, before any cartridge work. **Done 2026-12-01, apart from the librarian's script.** Needs playing by people.
2. **The conversation screen.** One witness on a cartridge: the screen above, the word groups, the engine, replies printed a letter at a time. Test against the model.
3. **The whole book.** All four witnesses, who to talk to, the acts, the endings. **Steps 2 and 3 done 2026-12-01** (decision 25), with these differences from the screens above: the sentence row is under the talk; under it a rule, broken by arrows over the open group's name; the open group's words show two to a row, four rows, a dot marks the chosen one, and a small arrow at the right says there are more words above or below (decision 31); NEW WORD and act notices print in the talk, as the terminal player does; the talk area scrolls. The left difficulty switch picks scanlines (B) or flicker (A), decision 27. Sound: a click a pair of letters, and short tunes for a new word, warmer, cooler, a new act, the end, saying and "no".
4. **The library.** The shelf, the date spin, the opening, the librarian and its tutorial. **The title, the shelf and the date spin done 2026-12-01, with a second, a third and a fourth book** (decisions 32 to 38). The shelf's rows: the heading, an arrow over the chosen spine, the spines and the terminal in dots, a star under each book solved, then the chosen item's title, place and what fire does. The librarian is still to come; its terminal is on the shelf and says NOT WIRED UP YET.
5. **The workings.**
6. **The browser player**, with typed and spoken words through Hey Stella's data mode (`input-roadmap.md`, rows 2 and 4).

## Open

1. **(try)** The word groups and how a new word is found among them.
2. **(try)** Teletype speed.
3. The fourth ending.
4. How much the librarian remembers between books, given the RAM it is allowed to keep.
5. Whether the workings show the pattern, or only the keyword.
6. Row colours with scanlines: done, 2026-12-28 (decision 40).
