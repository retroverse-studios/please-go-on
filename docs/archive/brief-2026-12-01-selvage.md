# ELIZA as a game, a brief

A mystery for the Atari 2600 that you solve by talking. Every character is a script for ELIZA, the 1966 program that answers like a therapist. You question them with sentences built from a list of words, and the words you learn are what you carry. The folder name is a working title. A title I like is PLEASE GO ON, which is what ELIZA says when it has nothing else.

**Status, 2026-12-01:** this brief, `docs/decisions.md`, `docs/input-roadmap.md` and a first draft of `docs/manual.md`. No spec, no code.

## What is settled

Michael settled these on 2026-11-29.

| Choice | Reason |
| --- | --- |
| A cartridge of its own, and a full game | He wants something better than a room |
| The plain ELIZA stays in Hands-on AI Lab | `../ai-on-the-2600/docs/03-lab-plan.md` has it as the last room. That room shows the idea. This cartridge plays with it |
| No ARM chip, one colour, the lab kit's 96 by 80 picture | The same rules as the other two games |
| A mystery solved by talking, where each character is a script and learned words are what you carry | He agreed to the proposal below |

| The mystery is the main game | Any mode for more players comes after it |
| Behind the curtain, the Turing test, is the preferred mode for more players | He thinks it may be hard to build, so it is logged as the favourite and not promised |

Michael added these on 2026-12-01. The decision log, `docs/decisions.md`, has them in full.

| Choice | Reason |
| --- | --- |
| The mystery, confirmed over a plain ELIZA cartridge | He read the brief again and chose it |
| A terminal look: text only during a conversation | The text is the game, and 13 lines are already tight |
| ELIZA is a machine and "it" | The name is the program's and stays. The Doctor is drawn as a terminal, not a person |
| History and provenance go in the manual | `docs/manual.md` |
| As many ways in as possible, all giving word numbers | `docs/input-roadmap.md` sets the order. Voice is in bounds |
| His CompuMate keyboard is not for the main game | It takes the cartridge slot and both ports. A Stella-only edition stays possible, last |

The other two modes further down, Round table and Eavesdrop, are ideas only.

Nothing in `../ai-on-the-2600` has been changed. Its plan says no 2600 add-on listens, and Hey Stella has changed that since. Fix that line from a thread in that project.

## What ELIZA does

Joseph Weizenbaum wrote it at MIT. It has two parts. The engine is small and knows nothing. The script holds every word of the personality. The famous script is DOCTOR, a therapist who turns what you say back into a question.

For each sentence the engine does this:

1. Looks for keywords, such as MOTHER, DREAM or ALWAYS. Each has a rank and the highest wins.
2. Tries that keyword's patterns against the sentence. A pattern is a few fixed words with gaps.
3. Takes the words that fell in a gap and swaps I for YOU and MY for YOUR.
4. Drops them into a reply. Each pattern has several replies and takes them in turn.
5. With no keyword, says PLEASE GO ON, or brings back something you said earlier.

It is table lookup with a little string matching. Nothing is worked out.

## The game

**Words are what you carry.** You start with about twenty words. A character's reply may hold a new word, shown brighter than the rest. Take it and it joins your list. Say it to someone else and a keyword fires that could not fire before, and that reply may hold another word. A locked door in this game is a sentence you cannot yet build.

**Every character is a script.** The engine is the same for all of them. Only the keywords, patterns and replies differ, so each one talks in its own way.

**You win by saying what happened.** The last act is a sentence of five words or so, built from words you earned and said to the right person. Who you tell decides the ending.

This is ELIZA's own machinery with three small additions: a reply can teach a word, a reply can set a flag, and a character can have one number for how far it trusts you.

### The setting

The Selvage, the world of `../collateral` and `../wake-diver`. The three share places and names, and nothing passes between the cartridges. Read `../collateral/docs/setting-ideas.md` for the place.

You are an inquiry of one, sent to Halfway station to find out what happened to a ship. Pell, the struck-off auditor, would suit the part. The ship and the answer are open. One choice is the liner *Evensong* from the maze game, told from the other side.

### Who you talk to

| Character | How they talk | What that does to play |
| --- | --- | --- |
| The Doctor | Halfway's old counselling terminal, running the 1966 script. Turns everything back into a question | The first conversation, and it teaches the game. Its "earlier you said" replies repeat things other patients told it |
| A Tallyman | A bank drone at the complaints desk. Answers in fees and form numbers | Needs the right form's name before it says anything else |
| The lamp keeper | Knows only old news and speaks of years ago as now | True answers about the wrong year |
| A sentry from Fort Patience | Suspicious. Asks who is winning the war | Trust falls with the wrong word and rises with a calm one. This is PARRY's part |
| Moss | Answers in pictures, never words | The player reads icons |
| A passenger off the *Evensong* | Hums, and gives your own words back in another order | Says nothing new, yet shows which of your words it knows |
| Captain Sable | Charming, and lies | Two of Sable's replies cannot both be true |

In 1972 DOCTOR was connected over the early internet to PARRY, a program that played a paranoid patient. The sentry and the Doctor could do the same on the title screen, with nobody holding the stick.

### Seeing how it works

After the ending, the cartridge lets you talk to anyone again with the workings shown: the keyword that fired, its rank, the pattern and the reply it filled in. A player who thought the Doctor understood them finds it read one word. Weizenbaum spent years telling people the same thing about his program.

## Modes for more players

Hands-on AI Lab has Conway's Life as a room, and Life grew into red against blue and a four-player mode. Michael asked what the same step would be for ELIZA. Three ideas, cheapest first.

### Round table, for none to four players

This is the nearest to what was done with Life: set it up, then watch the rules fight.

Up to four scripts sit in a ring and each answers the one before. ELIZA hands your own words back to you, so a script scores each time the next one repeats one of its words. Before the talk starts, each player picks a character and moves three of its keywords to the top rank. Then nobody touches the stick for twenty lines.

It needs no way of getting words in and no new display. With no players it is the title screen. The model can play every pairing at build time, which shows whether one character always wins.

### Eavesdrop, for two players

The mystery as a race. Two inquirers question the same characters, turn about. Each has a word list, one shown in red rows and one in blue.

The rule that makes it a contest is that a word said aloud is heard. When you use a word your rival does not have, your rival gets it. So every question spends what you know. The first to say what happened wins.

Nothing has to be hidden, which matters with both players at one screen.

### Behind the curtain, for two players

The Turing test. One player is the judge and builds sentences. The replies come from the script, or from the second player, and a coin at the start decides which. After ten exchanges the judge says "machine" or "person".

The second player cannot type a reply without the judge watching it happen. So the second player has four moves on the other stick and no cursor on the screen:

| Push | Reply |
| --- | --- |
| Up | Turn the judge's sentence back as a question |
| Down | PLEASE GO ON |
| Left | Bring back something the judge said earlier |
| Right | Answer a different keyword in the sentence |

The cartridge writes the reply from the script. The person only chooses which rule fires, where the machine would choose by rank. The second player pushes the stick every turn, even when the machine is answering, so the judge learns nothing from watching hands.

The game also teaches what the test measures. With four moves it is hard to prove you are a person. The second player can try to be found out, or try to pass as the machine, and that is two games.

This one needs playing before it is trusted. If the judge can never tell, it is a coin toss.

### One thing to do now

The engine has a step that chooses which keyword and pattern fire. Write that step as a routine of its own that hands back a choice. The machine's version picks by rank. Behind the curtain swaps in the second joystick, and Round table swaps in a player's top three. `../collateral/BRIEF.md` treats its rival captain the same way. Build nothing else for these modes until the mystery plays.

### In the story

The Turing test could also go inside the mystery. One witness at Halfway is a drone passing as a person, and you find it by building the sentence it cannot answer.

## Getting words in

The 2600 has no keyboard. In most ELIZA ports that is the weak point. Here the word list is the game, so it is no loss.

| Way in | How it works | When |
| --- | --- | --- |
| Word lists with the joystick | Pick a kind of word, then a word, and build a sentence | First. Works on any console |
| Voice, through Hey Stella | Say a word and the console receives one byte for it | Second, if Michael counts it as fair |
| AtariVox | The console says the replies aloud | Later. Every word is known ahead of time, so each can be stored as sounds |
| Keypad controller | Atari's 12-key pad | Probably never. The stick is enough for picking words |

The full plan, with every input, the port rules and the build order, is in `docs/input-roadmap.md`.

Keep the whole vocabulary to 112 words. Hey Stella's data mode has 112 word numbers for a game to use, `$10` to `$7F`, with YES and NO as core words on top. See `../hey-stella/docs/token-spec.md`. Then one list serves the stick, the voice and the speech chip.

Is voice cheating, by the rule that rules out an ARM chip? I think not, and it is Michael's call. The outside computer tells the console which word was said, as a keyboard would. Every step of the game's work is done by the 6507. Michael counts it as fair (2026-12-01).

## Whose work it is

The engine here would be new code. The ideas are Weizenbaum's and get credit by name.

The DOCTOR script was printed in his 1966 paper. The original source code was found in his papers in 2021 and released with his family's leave. Two sources disagree on the licence: the ELIZA history project's page says CC0, and MIT's library record says an MIT licence. Read the licence file in MIT's copy before copying any of the script's wording into the Doctor. The other course is to write the Doctor fresh in the same style. Every other character is new writing.

One web search on 2026-11-29 found no ELIZA for the 2600, and none used as a game. It found a plain one for the Commodore 64 in 6502 assembly. One search proves little.

## Machine

- A 3E cartridge. ROM in 2K slices, RAM in 1K banks, no processor in the cartridge. No ARM chip.
- The lab kit, copied in unchanged. Read `../atari-lab-kit/KIT.md`.
- Text is 24 characters a line. At the kit's spacing the screen holds 10 lines. The lab plan counts on 13 with tighter spacing. Split them between what was said, the sentence being built and the words on offer. A small shaded picture of the speaker would use the rest.
- `../many-worlds/docs/how-it-works.md` shows text wrapped by a compiler on the desktop, M and W drawn two cells wide, a colour for each row, and several decks on one cartridge. A script here is close to a deck there.
- RAM needed is small. Which words you hold is 112 bits, 14 bytes. Add flags, a trust number for each character, a counter for each pattern's turn, the sentence and the reply. A few hundred bytes.
- ROM is words again. Seven scripts of a few K each sit well inside 128K. That is an estimate until a build measures it.

## How to prove it works

Write the engine as a Python model. Compile one set of script files for both the model and the cartridge. Build sentences on the cartridge with the joystick and compare every reply with the model's, letter for letter.

Two checks at build time:

- **The game can be finished.** A solver walks every state of words held, flags and trust. It shows the last sentence can always be reached, and that no reply can leave the player stuck. SwipeVerse holds its decks to the same rule. See `../swipeverse/docs/deck-state-roadmap.md`. Add no feature the solver cannot check.
- **Every reply fits.** Work out the longest reply any sentence can produce and show it fits the lines set aside for it.

## Open questions

1. Can Behind the curtain be built and is it fun? Try it on paper with two people before any code. Do Round table or Eavesdrop go in as well?
2. What is the mystery, and how many endings?
3. ~~Is voice in bounds?~~ Yes, settled 2026-12-01.
4. The Doctor's 1966 wording, if the licence allows, or a new script in its style?
5. How is a sentence built? Any words in any order, or a few sentence shapes with gaps to fill?
6. How long is a sitting? There is no saved game without a SaveKey.
7. How many characters fit in the first build? I would start with the Doctor, the Tallyman and the sentry.

## Next step

Write `docs/01-spec.md` for the mystery alone, with the chooser kept separate as described under "One thing to do now". Then and start `docs/decisions.md`, in the shape `../cartographer` uses. Build order among the three is open. This one has the least new display work, so it could go first.

Writing here follows the plain-writing rules: no em dashes, plain words, sentence-case headings.
