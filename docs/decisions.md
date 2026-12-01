# Decisions

Settled choices and open questions. Add to this file as things are decided. Start a session by reading it, `../BRIEF.md` and, once it exists, `01-spec.md`.

## Settled

**1. A cartridge of its own, and a full game.** Michael, 2026-11-29. The plain ELIZA stays a room in Hands-on AI Lab.

**2. An interview detective game.** Michael, 2026-11-29, made clearer on 2026-12-01. You question witnesses, and each one is an ELIZA script. The only verb is talking: no rooms to walk, no objects, no parser. So it is not interactive fiction. The engine follows ELIZA's own rules and adds three things only: a reply can teach a word, a reply can set a flag, and a witness has a trust number. Brief, "What kind of game this is".

**3. No ARM chip, one colour, the lab kit's 96 by 80 picture.** Michael, 2026-11-29. A 3E cartridge.

**4. It looks like a terminal.** Michael, 2026-12-01. Text only during a conversation, in the kit's 13 lines of 24 characters. No large portrait.

**5. ELIZA is a machine, and "it".** 2026-12-01. The name stays because it is the program's name. The manual says where the name comes from.

**6. History and provenance go in the manual.** Michael, 2026-12-01. `manual.md`.

**7. As many ways to talk as possible, through one door.** Michael, 2026-12-01. Every input hands the engine a word number, never letters. Voice through Hey Stella is in bounds. `input-roadmap.md`.

**8. The CompuMate is not for the main game.** 2026-12-01. It occupies the cartridge slot and both ports and has its own small memory layout. A Stella-only edition stays possible, last. `input-roadmap.md`.

**9. Its own world.** Michael, 2026-12-01. No ties to Collateral, Wake Diver or the Selvage. Replaces the setting in the brief of 2026-11-29. See "Superseded" below.

**10. A bookshelf of cases.** Michael, 2026-12-01. The title screen is a shelf, and each book is a case set in its own year. Opening a book spins the date back to that year. Each book has its own witnesses, its own word list and its own endings, and nothing carries between books except the librarian's memory.

**11. ELIZA is the librarian.** Proposed and accepted 2026-12-01. An old terminal in the library runs the DOCTOR script. It teaches the controls, frames every book, and is the one character in all of them.

**12. Two acts in a case.** Michael's idea, 2026-12-01. Act one finds out what happened. Act two goes back to the same witnesses with new words to find out who and why. A book ends with a sentence said to the right person, and who you tell decides the ending.

**13. Kinds of talker.** Proposed and accepted 2026-12-01. Witnesses are written to a few kinds: the mirror, the clerk, the suspicious one, the liar, the one in the wrong year, and the echo. Each book dresses three or four of them for its year. Brief, "Kinds of talker".

**14. A word list per book.** 2026-12-01. Up to 112 words per book, numbered `$10` to `$7F` as Hey Stella's game words are, and a Hey Stella profile per book. The librarian has a list of its own.

**15. Build one book completely before a second.** 2026-12-01. The library, the librarian and one book, finished and proved solvable, before any other book is written.

**16. The first book is The Dark Light, 1871.** Michael, 2026-12-01. All three proposed stories are kept in `books.md`, with One Passenger Short (1909) next and The Night Operator (1966) last on the shelf.

**17. Defaults taken by spec 1.** 2026-12-01, to start work, and open to change: three endings set by who you tell; sentences of any words in any order, up to 8; new words taken automatically; a book aims at 20 to 40 minutes; the kit's scanlines in one colour. `01-spec.md`, "Choices this spec makes".

**18. Play the story before building the cartridge.** 2026-12-01. The engine is written first as a Python model with a desktop player, and The Dark Light is played and fixed there before any 6502 work. `01-spec.md`, "Build order".

**19. The model is built.** 2026-12-01. `tools/engine.py`, `tools/book.py`, `tools/solve.py` and `tools/play.py`, with tests in `tests/`. The Dark Light is written in full in `books/dark-light/book.toml` and plays end to end in a terminal. The solver finds all three endings, no way to get stuck, and every rule firing.

**20. Witnesses show their trust.** 2026-12-01, from the first playtest. A witness whose trust can move has a warmer and a cooler line, shown under a reply when it rises or falls. Without them a player cannot tell why Tom went quiet.

**21. More plain words to start.** 2026-12-01, from the first playtest. IS, ARE, IT, THAT, THERE, A, TO, IN, AT, KEPT, HAPPENED and OUT, so WHO ARE YOU and WHAT HAPPENED can be said. The book has 70 words.

**22. Any rule may match its words in any order.** 2026-12-01. Spec 1 allowed it only for endings. Players build sentences from a list and should not have to guess a rule's word order. ELIZA's ordered patterns with gaps stay the usual way, and `+` is added for a gap of at least one word.

**23. Abel lives in 1853.** 2026-12-01. Moved from 1848 so that Nell, 19 in 1871, is a baby in his year, which gives the player a way to see he is in the wrong one.

**24. Every road to an ending goes through Nell's lie.** 2026-12-01. The first solver run found a nine-sentence road that skipped it. Her handwriting confession now needs her to have said she was asleep.

**25. The cartridge before the playtest.** Michael, 2026-12-01: the terminal did not give the feel. Build steps 2 and 3 are done together, so The Dark Light can be played on a cartridge in Stella, ahead of decision 18's playtest. The model stays the authority: the cartridge's tests play it against the model, line for line. What a playtest changes in the book reaches the cartridge by rebuilding, since the book is data (`tools/cart.py`).

**26. Words not held are passed over.** 2026-12-01, from the first playtest. A typed or spoken word the player does not hold is dropped and shown as NOT HEARD, the way ELIZA passed over a word with no keyword. One stray word no longer stops a conversation. `Game.hear` in the model; the input roadmap has the rule for every way in that types or speaks.

**27. Two pictures, on the left difficulty switch.** Michael, 2026-12-01. B, the switch's usual place, gives the kit's scanlines: no flicker, and a terminal's look. A gives the kit's flicker picture: solid letters two scanlines tall, which some prefer on a television or with an emulator's phosphor blending. It can change at any time, with no settings page. Built on the kit's `KIT_DISPLAY_SWITCH`, which cost the fixed slice 160 bytes; the screen code's small helpers moved out to pay for it. A settings page could offer the same choice later, beside the librarian.

**28. 128K, and still no ARM chip.** Michael, 2026-12-01. The cartridge grows from 32K to 128K, the size of Many Worlds, still plain 3E bank switching (decision 3). A book takes about 20K, so there is room for the librarian, four or five books and the shelf. Flash cartridges run 3E on a real console.

**29. Every witness answers the obvious first questions.** 2026-12-01, from the first playtest: WHAT HAPPENED got EH? SPEAK UP. Each witness now answers HAPPENED, and Fenwick answers YOU, with a reply that names something the player already holds to ask about next. Abel's answer to YOU now says who he is.

**30. Other words are heard as the book's.** 2026-12-01. A book's `[heard]` list maps words a player might type or say to its own: LIGHTHOUSE is heard as LIGHT, FATHER as ABEL. Only typing and speaking use it. It goes into each book's Hey Stella profile later.

**31. The word list keeps every group's name, and says when there is more.** Michael, 2026-12-01, of three designs. The row of group names stays whole; the rule above it is broken by arrows over the open group (a mark beside or under the name crowded its letters). An arrow at the right of the word rows says there are more words above or below. ASK keeps its 24 words over three pages.

## Open

**C. The librarian's words: Weizenbaum's 1966 DOCTOR script or new writing in its style?** Needs MIT's licence file read. Until then, new writing. `manual.md`, "The DOCTOR script's licence".

**E. How long is a book?** Twenty to forty minutes would suit a sitting without saving. The solver's shortest road is 10 sentences; the walkthrough, with mistakes, is 31. Only people playing it will say.

**F. Saving.** A SaveKey or AtariVox could mark solved books and keep a book half done.

**G. Choosing an input at power-on.** Ask on the title screen, detect it, or both. `input-roadmap.md`, "Choosing at power-on".

**H. Modes for more players.** Behind the curtain is the favourite. Try it on paper first. Brief, "Modes for more players".

## Superseded

**The Selvage setting and its cast** (brief of 2026-11-29). You were an inquiry of one at Halfway station, looking into a lost ship, and the witnesses were the Doctor, a Tallyman, the lamp keeper, a sentry from Fort Patience, Moss, a passenger off the *Evensong* and Captain Sable. Replaced by decisions 9 to 13 on 2026-12-01. The ways those characters talked live on as the kinds of talker. The full text is in `archive/brief-2026-12-01-selvage.md`.
