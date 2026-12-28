# PLEASE GO ON: the manual

This manual describes the cartridge as built in December 2026, with four books.

## What this is

A detective game for the Atari 2600 that you play by talking. The library shelf holds four books, and each book is a case set in its own year. Open one and the date spins from 1966 to that year, back or forward. Everyone you question there answers the way ELIZA answered in 1966. You build your questions from words, and the words you learn are your clues.

The librarian is ELIZA itself: an old terminal at the end of the shelf. On this cartridge it is not wired up yet.

## How to play

**The title and the shelf.** Press fire at the title. The shelf has four books and the librarian's terminal. Push left and right to choose a book; its title, place and year show underneath, and the shelf takes that book's colour. Press fire to open it.

**The date spins.** The year rolls from 1966, the librarian's year, to the book's year, and slows as it lands. Press fire to land it at once. Then the book's opening tells you what happened. Press fire to go on.

**Choose a witness.** Every book has four people to question, one a line. Push up and down to choose one and press fire to talk to them. The last line, BACK TO THE SHELF, closes the book. Once the second act starts, its question shows at the top of the list.

**Build a sentence.** The witness greets you. Under the talk is the sentence you are building, then a rule, then the words you hold, in five groups:

| Group | Holds |
| --- | --- |
| FOLK | Names, and I, YOU, HE, SHE, ME, MY, YOUR |
| ASK | WHO, WHAT, WHERE, WHEN, WHY, HOW, YES, NO and the small joining words |
| THING | Things and places |
| DO | Doing words |
| TALK | SAY IT, TAKE BACK, START AGAIN, GOODBYE |

Left and right change the group. Up and down choose a word. Fire adds it to your sentence. Arrows at the right of the list mean there are more words above or below. A sentence can be up to eight words, in any order.

**Say it.** Hold fire for a second, or choose SAY IT from TALK. The reply prints a letter at a time, like a teletype. Press fire to print the rest at once. Read every reply twice.

**Don't worry about grammar.** Witnesses listen for words they know, not for good sentences. LIGHT THE SAW I works as well as I SAW THE LIGHT, saying a word twice does no harm, and often one word is enough. Some witnesses hand your words back to you, so a tidy sentence gets a tidier reply. What counts is which words you choose: an extra one can change the subject, or put a suspicious witness on guard. The sentence that solves the case needs several words together, and those can go in any order too.

**Learn words.** When a reply teaches you a word, NEW WORD shows in green under the reply, and the word joins its group. A word you do not hold yet cannot be said. Most of a book's words are earned this way, and they are the clues.

**Leave.** GOODBYE in TALK takes you back to the list of witnesses. What they told you stays told.

**Solve it.** When you know what happened, and who did it and why, say it in one sentence to someone. Who you tell decides the ending. Every book has three endings, and none of them is wrong. After the last page, fire shows your report, and fire again takes you back to the shelf. The book has a star under its spine until the console is switched off.

### Your report

A closed case has a report. It shows how many questions you asked, the fewest that ending can take, how many of yours were turning points, and how many you put to each witness. A turning point is a question after which something was different: a new word, more or less trust, something admitted.

Push right, and the cartridge draws a square code. Point a phone's camera at it, and the [case file](https://reports.retroverse.studio/please-go-on/samples.html) opens in the look of the book's own year: how you asked, the questions that mattered and what each witness said to them. You can name it, print it and save it. Saved cases stay in that browser, on that device, and nowhere else. Fire takes you back from the code to the report, and from the report to the shelf.

Look at your report before you go back to the shelf. The cartridge keeps only the case you have just closed.

The book [*Eight Cases*](https://please-go-on.retroverse.studio/eight-cases.html) follows eight simulated cases, question by question, and shows which habits help. It gives all four books away.

### Controls

| Control | What it does |
| --- | --- |
| Fire | Go past the title; open the chosen book; go past the opening; talk to the chosen witness; add the chosen word |
| Hold fire | Say the sentence |
| Fire while a reply prints | Print the rest at once |
| Left, right | Choose a book; change group |
| Up, down | Choose a witness; choose a word |
| SELECT | Take back the last word |
| Right, on the report | The code for your phone. Fire goes back to the report |
| RESET | Back to the shelf. A book opened again starts from the beginning |
| Left difficulty switch | B: scanlines, steady, like a terminal. A: solid letters that flicker, which some prefer on a television |

### What the colours mean

| Colour | Means |
| --- | --- |
| Yellow | What the stick and fire can do: the words you can choose, and any line that starts FIRE |
| White | What you say, and the story being told to you |
| The book's own colour | The witness, speaking to you. Amber in 1871, blue in 1909, violet in 1966, blue-green in 2190 |
| Green | News from the library: a new word, a witness warming or closing up, the next act, the date as it rolls |
| Grey | Words you cannot use now, once a case is over |

### People are not all alike

The engine is the same for everyone, but people talk in different ways. Learning which way a witness talks is half of questioning them.

- **The mirror** turns what you say back into a question, as ELIZA did. Safe to talk to. It says little, but shows you which words matter.
- **The clerk** says nothing useful until you name the right thing: a ledger, a cabin number, a job number. Then a lot.
- **The suspicious one** closes up if you push too soon. A wrong word lowers their trust and a calm one raises it. A line under the reply tells you which way it went. Talk about something easy first. This one comes from Kenneth Colby's PARRY.
- **The liar** is friendly and helpful, and two of their answers cannot both be true. Catch that, and bring it back to them.
- **The one in the wrong year** answers truly about the wrong night.
- **The echo** gives your words back in another order. Nothing new, but it shows which of your words it has heard before.

### When nobody understands

If no word in your sentence means anything to a witness, they say something like PLEASE GO ON, as ELIZA did. Try a word they used in their last reply. If you are stuck, talk to someone else: the word you need is usually held by another witness. If you are still stuck, the [hint book](https://please-go-on.retroverse.studio/hint-book.html) has hints for every book, a small nudge first.

## Ways to talk

**A joystick in port 1.** The whole game, on a real console or in an emulator.

**In a browser.** The game's page runs the cartridge in an emulator. The arrow keys are the stick. Tap Space to add a word, hold Space to say the sentence, and Shift with Space takes a word back. A gamepad works too.

**Typing, in a terminal.** The engine is also a Python program, and in a desktop terminal you can type whole sentences. It needs Python 3.11 or newer.

```
python3 tools/play.py books/dark-light
```

A word you do not hold is passed over and shown as NOT HEARD, so one stray word never stops the talk. Everyday words count as the book's: LIGHTHOUSE is LIGHT, FATHER is ABEL. `/words` lists what you hold, `/why` shows what the engine did with your last sentence, and `/bye` leaves.

**Later.** Speaking the words through the Hey Stella dongle, hearing the replies through an AtariVox, spelling words on the stick, paddles and the keypad are all planned. None is built yet. Every one of them hands the engine a word, never letters, so a book plays the same whichever you use.

## The library and the books

The shelf runs in time from left to right. Every book starts you with about forty plain words, the same in each so the controls feel the same, plus a few for its own story. Signs of Life is the exception. All the books, places and people are invented.

### The Dark Light, 1871

*Gannet Rock.* In amber.

> The lamp on Gannet Rock went dark for an hour. By morning the supply boat was on the reef. The keeper says the lamp never went out.

Act one: did it go out? Act two: who, and why?

| Witness | |
| --- | --- |
| Abel Rusk | The head keeper, old |
| Tom Pardoe | The assistant keeper, on watch that night |
| Nell Rusk | Abel's daughter |
| Mr Fenwick | The inspector from the lighthouse board |

The first book, and the gentlest. Start here.

### One Passenger Short, 1909

*Port Ashby.* In blue.

> The liner Merrow has docked at Port Ashby. 212 came aboard at Kell. 211 walked off. Nobody remembers the last name on the list.

Act one: who is missing? Act two: where did he go?

| Witness | |
| --- | --- |
| Mr Gale | The purser |
| Mrs Vance | A widow in cabin 12 |
| Danny Shore | A steward |
| Pip | Aged nine |

### The Night Operator, 1966

*The computing annexe.* In violet. The librarian's own year, so the date does not spin.

> The computing annexe never sleeps. On Monday a printout was pinned to the noticeboard: a private talk with the therapist program.

Act one: what printed it? Act two: who, and why?

| Witness | |
| --- | --- |
| The therapist program | It turns every question back on you |
| Mr Lyle | The night operator |
| Ruth Adair | A student |
| Hal Brennan | A graduate student |

The book closest to ELIZA, and to what worried Weizenbaum about it: people telling a machine what they would not tell a person.

### Signs of Life, 2190

*The ship.* In blue-green. The date spins forward.

> You wake from a long sleep. Nobody aboard speaks as you do now. Everyone knows the signs. Last night the garden froze.

Act one: what froze it? Act two: who, and why?

You were the ship's judge, asleep since it left Earth. In that time the language aboard drifted, and nobody speaks as you do any more. What everyone still shares is the ship's sixteen signs, painted on every door. So in this book every witness speaks only in signs, and you can only answer in signs. The story around them, the opening, the list of people and the endings, is told to you in English.

The signs are named for how they look, not what they mean: hand, ring, eye, cross, flake, sprout, flame, arrow, moon, door, key, bolt, mouth, heart, person and star. You start with nine. Working out what the others mean is the game.

| Witness | |
| --- | --- |
| A child | Wide awake, and up in the night |
| The gardener | Blamed for the garden |
| The ship itself | It answers only about the ship |
| The keeper | Holds the ship's one key |

### The librarian

The terminal at the end of the shelf will run the 1966 DOCTOR's way of talking. Its first talk will teach the controls, as ELIZA would, and after a book it will ask how things ended. On this cartridge it says NOT WIRED UP YET.

## After the ending

Planned, not on the cartridge yet. Once a case is solved you will be able to talk to anyone in that book again with the workings shown: the word that caught their attention, how much it mattered to them, the pattern it matched, and the reply that pattern filled in. Someone who felt understood finds the character read one word. Weizenbaum spent years telling people the same about his program.

For now, the terminal version shows the workings at any time: type `/why` after a reply.

## A short history of ELIZA

**1964 to 1966, MIT.** Joseph Weizenbaum wrote ELIZA at MIT. It ran on an IBM 7094 under CTSS, one of the first systems that let several people use one computer at once, each at their own typewriter terminal. There was no screen. You typed a line and the reply was typed back on paper. He wrote it in MAD-SLIP, a language with a list-handling library he had also written.

**The name.** Weizenbaum named the program after Eliza Doolittle in George Bernard Shaw's play *Pygmalion* (1913), the flower seller who is taught to speak "properly". Like her, the program could be taught to talk better, one script at a time. The program itself has no gender. This cartridge calls it "it".

**DOCTOR.** ELIZA is an engine. What it says comes from a separate script, and the famous script is DOCTOR. It plays a therapist of Carl Rogers' school, who hands what you say back to you as a question. Weizenbaum chose that part because a therapist like that can know nothing about the world and still sound right.

**The paper.** Weizenbaum described it in "ELIZA: a computer program for the study of natural language communication between man and machine", *Communications of the ACM*, volume 9, number 1, January 1966, pages 36 to 45. The paper prints a DOCTOR conversation that begins "Men are all alike."

**The ELIZA effect.** People confided in it. Weizenbaum wrote that his secretary, who had watched him build it, asked him to leave the room so she could talk to it in private. It troubled him enough that he spent much of the rest of his career warning that people too readily believe a program understands them. His book *Computer Power and Human Reason* (1976) is that argument. The habit is now called the ELIZA effect. We could not find who named it. The earliest use we found is in the Jargon File, the hackers' dictionary, in the version of 16 August 1991. Douglas Hofstadter and Sherry Turkle both wrote about it under that name in the 1990s.

**Copies everywhere.** Others rewrote ELIZA from the paper's description. Bernie Cosell wrote one in Lisp soon after the paper came out, and it spread through universities over the ARPANET. In 1977 the magazine *Creative Computing* printed one in BASIC by Jeff Shrager, just as home computers arrived, and people typed it in and changed it. Most ELIZAs people have met descend from those two, not from Weizenbaum's code.

**PARRY meets the DOCTOR, 1972.** Kenneth Colby at Stanford wrote PARRY, a program that played a man with paranoia. On 18 September 1972 PARRY and a copy of DOCTOR were connected to each other over the ARPANET, the early internet. PARRY ran at Stanford and DOCTOR at BBN, both reached from UCLA. Vint Cerf published the transcript as RFC 439, "PARRY Encounters the DOCTOR", in January 1973.

**Found again, 2021.** Weizenbaum's own code was thought lost. In 2021 Jeff Shrager, who had written the BASIC version, and Myles Crowley, an MIT archivist, found a printout of it, with a DOCTOR script, among his papers at MIT. Weizenbaum's estate gave permission to release it. Shrager and David Berry later found more of the code it needed.

**Running again, 2024.** A team restored that code and ran it on CTSS again, on an emulated IBM 7094, in December 2024. Using the script printed in the 1966 paper, it repeated the "Men are all alike" conversation in all but two places. They described the work in "ELIZA Reanimated" (Lane, Hay, Schwarz, Berry and Shrager, January 2025).

**ELIZA on the Atari 2600.** We found no ELIZA for the 2600 before this one, and none used as a game. That rests on searches in November and December 2026, so we may have missed one. If you know of one, please [tell us](https://github.com/retroverse-studios/please-go-on/issues).

## Where this cartridge came from

| Part | Whose it is |
|---|---|
| The idea of ELIZA: keywords with ranks, patterns with gaps, I swapped for YOU, replies taken in turn, PLEASE GO ON when nothing matches | Joseph Weizenbaum, 1966. Credited by name |
| The engine on this cartridge | New code, written for this game in 6502 assembly. Based on the paper's description, not on Weizenbaum's code |
| The librarian's words | Not written yet, since the librarian is not wired up on this cartridge |
| Every book, witness and word list | New writing for this game. All invented: no real people, ships or crimes |
| A reply that teaches a word, sets a flag, or changes trust | New to this game |
| The suspicious kind of witness | After PARRY, Kenneth Colby, 1972. Credited by name. No PARRY code or text is used |
| The sixteen signs of Signs of Life | Drawn for this game, 7 dots across, in the cartridge's font |
| The Night Operator's plot, a person confiding in a program | Inspired by Weizenbaum's account of his secretary and ELIZA in *Computer Power and Human Reason*. Credited by name |
| The picture, the letters and the text screen | The lab kit from Hands-on AI Lab |
| The report's code | The QR code, an open standard by Denso Wave. The part of the cartridge that makes it is new, written for the studio's games |
| Voice input | Hey Stella |
| Speech | Planned: the AtariVox, designed by Richard Hutchinson around the SpeakJet chip and sold by AtariAge |

## How this was made

Michael Borck had the idea and set the direction. The engine, the books, the cartridge, the tests and this manual were written with generative AI under his direction.

## Sources

- Weizenbaum, J. (1966). ELIZA: a computer program for the study of natural language communication between man and machine. *Communications of the ACM* 9(1), 36 to 45.
- Weizenbaum, J. (1976). *Computer Power and Human Reason: From Judgment to Calculation.* W. H. Freeman.
- Cerf, V. (1973). RFC 439, PARRY Encounters the DOCTOR. https://www.rfc-editor.org/rfc/rfc439
- Lane, R., Hay, A., Schwarz, A., Berry, D. M. and Shrager, J. (2025). ELIZA Reanimated: the world's first chatbot restored on the world's first time sharing system. arXiv 2501.06707. https://arxiv.org/abs/2501.06707
- The ELIZA history project (ELIZAGEN), Joseph Weizenbaum's original ELIZA. https://sites.google.com/view/elizagen-org/original-eliza
- The restored code and how to run it on an emulated 7094. https://github.com/rupertl/eliza-ctss
- Schwartz, O. (2019). Why people demanded privacy to confide in the world's first chatbot. *IEEE Spectrum*. https://spectrum.ieee.org/why-people-demanded-privacy-to-confide-in-the-worlds-first-chatbot
- IEEE Spectrum, The first chatbot's multiple personalities. https://spectrum.ieee.org/eliza-chatbot-source-code
- The Jargon File, version 2.9.6, 16 August 1991, "ELIZA effect". http://www.catb.org/jargon/oldversions/jarg296.txt
- Hofstadter, D. R. (1995). *Fluid Concepts and Creative Analogies*. Basic Books. Its Preface 4 is "The Ineradicable Eliza Effect and Its Dangers".
- Turkle, S. (1995). *Life on the Screen: Identity in the Age of the Internet*. Simon & Schuster.
- AtariAge, About the AtariVox. https://forums.atariage.com/topic/304233-about-the-atarivox/

The history was checked on 28 December 2026 against the 1966 paper, RFC 439, "ELIZA Reanimated", the Jargon File and the two *IEEE Spectrum* articles. We have not read the books by Weizenbaum, Hofstadter and Turkle. The story of the secretary comes from the 2019 article, and what we say of the other two from Wikipedia's page on the ELIZA effect. The AtariVox facts come from search extracts of AtariAge's pages.
