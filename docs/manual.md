# PLEASE GO ON: the manual

**Draft, 2026-12-01.** The story, the controls and the characters come from the spec when it is written. The history and provenance sections below are ready to edit. Facts marked *(check)* need a source read before the manual is printed.

## What this is

A detective game for the Atari 2600 that you play by talking. The library shelf holds a row of books, and each book is a case set in its own year. Open one and the date spins back. Everyone you question there answers the way ELIZA answered in 1966. You build your questions from words, and the words you learn are your clues.

The librarian is ELIZA itself: an old terminal at the end of the shelf, running the 1966 DOCTOR script.

## How to play

*To come from the spec: starting a game, building a sentence, taking a word, telling someone what happened.*

## Ways to talk

*To come. One short paragraph per controller, from `input-roadmap.md`: joystick, spelling, voice, keypad, paddles, the browser, and which go in which port.*

## The library and the books

*To come: the shelf, the librarian, and a page per book with its year and opening lines. `books.md` has the proposals.*

## After the ending

Once a case is solved you can talk to anyone in that book again with the workings shown: the word that caught their attention, how much it mattered to them, the pattern it matched, and the reply that pattern filled in. Someone who felt understood finds the character read one word. Weizenbaum spent years telling people the same about his program.

## A short history of ELIZA

**1964 to 1966, MIT.** Joseph Weizenbaum wrote ELIZA at MIT. It ran on an IBM 7094 under CTSS, one of the first systems that let several people use one computer at once, each at their own typewriter terminal. There was no screen. You typed a line and the reply was typed back on paper. He wrote it in MAD-SLIP, a language with a list-handling library he had also written.

**The name.** Weizenbaum named the program after Eliza Doolittle in George Bernard Shaw's play *Pygmalion* (1913), the flower seller who is taught to speak "properly". Like her, the program could be taught to talk better, one script at a time. The program itself has no gender. This cartridge calls it "it".

**DOCTOR.** ELIZA is an engine. What it says comes from a separate script, and the famous script is DOCTOR. It plays a therapist of Carl Rogers' school, who hands what you say back to you as a question. Weizenbaum chose that part because a therapist like that can know nothing about the world and still sound right.

**The paper.** Weizenbaum described it in "ELIZA: a computer program for the study of natural language communication between man and machine", *Communications of the ACM*, volume 9, number 1, January 1966, pages 36 to 45. The paper prints a DOCTOR conversation that begins "Men are all alike."

**The ELIZA effect.** People confided in it. Weizenbaum wrote that his secretary, who had watched him build it, asked him to leave the room so she could talk to it in private. It troubled him enough that he spent much of the rest of his career warning that people too readily believe a program understands them. His book *Computer Power and Human Reason* (1976) is that argument. The name for the habit, the ELIZA effect, came later. *(check who named it, and when)*

**Copies everywhere.** Others rewrote ELIZA from the paper's description. A Lisp version by Bernie Cosell spread widely, and later versions in BASIC brought it to home computers. Most ELIZAs people have met descend from those rewrites, not from Weizenbaum's code. *(check the BASIC history before naming names)*

**PARRY meets the DOCTOR, 1972.** Kenneth Colby at Stanford wrote PARRY, a program that played a man with paranoia. On 18 September 1972 PARRY and a copy of DOCTOR were connected to each other over the ARPANET, the early internet. PARRY ran at Stanford and DOCTOR at BBN, both reached from UCLA. Vint Cerf published the transcript as RFC 439, "PARRY Encounters the DOCTOR", in January 1973. When nobody is playing, the librarian talking to a witness on the title screen follows that example.

**Found again, 2021.** Weizenbaum's own code was thought lost. In 2021 Jeff Shrager and Myles Crowley, an MIT archivist, found a printout of it, with a DOCTOR script, among his papers at MIT. Weizenbaum's estate gave permission to release it. In 2023 more of the missing code turned up.

**Running again, 2024.** A team restored that code and ran it on CTSS again, on an emulated IBM 7094, in December 2024. It reproduced the "Men are all alike" conversation from the 1966 paper almost word for word. They described the work in "ELIZA Reanimated" (Lane, Hay, Schwarz, Berry and Shrager, January 2025).

**ELIZA on the Atari 2600.** We found no ELIZA for the 2600 before this one, and none used as a game. That rests on one search in November 2026. *(check again before printing)*

## Where this cartridge came from

| Part | Whose it is |
|---|---|
| The idea of ELIZA: keywords with ranks, patterns with gaps, I swapped for YOU, replies taken in turn, PLEASE GO ON when nothing matches | Joseph Weizenbaum, 1966. Credited by name |
| The engine on this cartridge | New code, written for this game in 6502 assembly. Based on the paper's description, not on Weizenbaum's code |
| The librarian's words | Open. Either Weizenbaum's 1966 DOCTOR script, used under its licence, or new writing in its style. See below |
| Every book, witness and word list | New writing for this game. All invented: no real people, ships or crimes |
| A reply that teaches a word, sets a flag, or changes trust | New to this game |
| The suspicious kind of witness | After PARRY, Kenneth Colby, 1972. Credited by name. No PARRY code or text is used |
| The Night Operator's plot, a person confiding in a program | Inspired by Weizenbaum's account of his secretary and ELIZA in *Computer Power and Human Reason*. Credited by name |
| The picture, the letters and the text screen | The lab kit from Hands-on AI Lab |
| Voice input | Hey Stella |
| Speech | The AtariVox. *(check: designed by Richard Hutchinson and sold by AtariAge, using the SpeakJet chip)* |

### The DOCTOR script's licence

Two sources disagree. The ELIZA history project, run by Jeff Shrager, says Weizenbaum's estate released the code and script under CC0, which gives up all rights. MIT's library record for the files is reported to say an MIT licence. Both allow use with credit, but read the licence file in MIT's copy before copying any of the script's wording into the librarian. Until then, treat the librarian as new writing in the 1966 style.

## Sources

- Weizenbaum, J. (1966). ELIZA: a computer program for the study of natural language communication between man and machine. *Communications of the ACM* 9(1), 36 to 45.
- Weizenbaum, J. (1976). *Computer Power and Human Reason: From Judgment to Calculation.* W. H. Freeman.
- Cerf, V. (1973). RFC 439, PARRY Encounters the DOCTOR. https://www.rfc-editor.org/rfc/rfc439
- Lane, R., Hay, A., Schwarz, A., Berry, D. M. and Shrager, J. (2025). ELIZA Reanimated: the world's first chatbot restored on the world's first time sharing system. arXiv 2501.06707. https://arxiv.org/abs/2501.06707
- The ELIZA history project (ELIZAGEN), Joseph Weizenbaum's original ELIZA. https://sites.google.com/view/elizagen-org/original-eliza
- The restored code and how to run it on an emulated 7094. https://github.com/rupertl/eliza-ctss
- IEEE Spectrum, The first chatbot's multiple personalities. https://spectrum.ieee.org/eliza-chatbot-source-code

Read on 2026-12-01 through search summaries, not the full texts. Read the paper and the RFC themselves before printing.
