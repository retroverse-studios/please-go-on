#!/usr/bin/env python3
"""The colour of every row of every screen, for the kit's KIT_ROW_COLOUR.

    python3 tools/mkrows.py OUT.inc BOOK...      the books in the shelf's order

A television line of the picture has one colour, so a screen is painted in
bands of rows. What a colour means is the same on every screen:

  yellow            what the stick and fire do: the words to choose, FIRE:
  white             what you say, and the story as it is told to you
  the book's own    the witnesses, and the book: its spine, its date, its name
  green             the library's voice: news of the case (NEW WORD, the act)

The library's pictures (title, shelf, date) are lists, put in whole. The rows
of text are coloured one at a time as they are painted (ColRow, colour.inc),
from ScrCol here: 13 rows for each screen, a colour or one of the odd numbers
below, which colour.inc works out.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "kit", "tools")]
import art                                          # noqa: E402
from engine import load_book                        # noqa: E402
from rows import bands, write                       # noqa: E402

DOES, SAYS, NEWS = 0x1C, 0x0E, 0xCA                 # yellow, white, green
RULE, GROUPS = 0x16, 0x1A                           # the yellows over the words
SOFT, DIM = 0x0A, 0x06                              # greys: a credit; words that are out of reach
WOOD = 0x26                                         # the shelf's plank, and the date's frame
LIBRARY = 0xCA                                      # the librarian's terminal
KEEP, BOOK, VOICE, PAGE, OPENS = 1, 3, 5, 7, 9      # odd: worked out in colour.inc

# The title runs through time as the shelf does, from the lamp's amber of
# 1871 to the ship's blue-green of 2190: a colour for each row of the font.
TIME = [0x2C, 0x3C, 0x3A, 0x4A, 0x5A, 0x6A, 0x7A, 0x8A, 0x9C, 0xAC]

# The screens, in the order of S_ in game.inc.
SCREENS = [
    [BOOK, BOOK, KEEP] + [SAYS] * 8 + [NEWS, DOES],                 # S_OPEN
    [BOOK, NEWS, KEEP] + [BOOK] * 4 + [DOES] * 6,                   # S_WHO
    [BOOK] + [VOICE] * 5 + [SAYS, RULE, GROUPS] + [DOES] * 4,       # S_TALK
    [BOOK] + [VOICE] * 5 + [SAYS, DOES, DIM] + [DIM] * 4,           # S_ENDWAIT
    [BOOK, BOOK, BOOK] + [PAGE] * 9 + [DOES],                       # S_END
    [KEEP] * 13,                                                    # S_BOOT
    [KEEP] * 13,                                                    # S_TITLE
    [NEWS, DOES] + [KEEP] * 7 + [SAYS, BOOK, BOOK, OPENS],          # S_SHELF
    [KEEP] * 10 + [BOOK, BOOK, KEEP],                               # S_SPIN
    [BOOK] * 2 + [SAYS] * 3 + [KEEP] + [BOOK] * 4 + [KEEP] + [DOES] * 2,    # S_NOTE
]


def title():
    letters = [(14 + 3 * i, c) for i, c in enumerate(TIME[:5])] + [(34 + 3 * i, c) for i, c in enumerate(TIME[5:])]
    return bands((0, SOFT), *letters, (55, SAYS), (71, DOES))


def shelf(colour, opens):
    """The spines in the chosen book's colour, shaded down to a wooden plank."""
    hue, plank = colour & 0xF0, art.SHELF_FOOT + 1
    shade = [(12 + 7 * i, hue | v) for i, v in enumerate((0xE, 0xC, 0xA, 0x8))] + [(40, hue | 6)]
    return bands((0, NEWS), (6, DOES), *shade, (plank, WOOD), (54, SAYS), (60, colour), (72, DOES if opens else DIM))


def spin(drum, colour):
    """The date as a drum in a window: bright in the middle, dark where it
    curves away. Its frame is the shelf's wood."""
    top, hue = art.SPIN_TOP, drum & 0xF0
    light = (4, 6, 8, 0xA, 0xC, 0xE, 0xE, 0xC, 0xA, 8, 6, 4)
    return bands((0, WOOD), *((top + 2 * i, hue | v) for i, v in enumerate(light)), (top + 24, WOOD), (57, colour))


def lists(books):
    cols = [b.colour for b in books]
    out = [title(), bands((0, 0))]
    at = {"ROWS_DARK": 1, "ROWS_SHELF": len(out)}
    out += [shelf(c, True) for c in cols] + [shelf(LIBRARY, False)] * (len(art.ITEM_CELLS) - len(cols))
    at["ROWS_ROLL"] = len(out)                      # rolling: the librarian's green
    out += [spin(LIBRARY, c) for c in cols]
    at["ROWS_LAND"] = len(out)                      # landed: the book's own
    out += [spin(c, c) for c in cols]
    at["ROWS_CODE"] = len(out)                      # the report's QR code, and two rows of words under it
    out.append(bands((0, 0), (66, SAYS), (72, DOES)))
    return out, at


def main():
    books = [load_book(p) for p in sys.argv[2:]]
    out, at = lists(books)
    write(sys.argv[1], out, [0])                    # no help pages
    items = [b.colour for b in books] + [LIBRARY] * (len(art.ITEM_CELLS) - len(books))
    row = lambda v: "        .byte " + ",".join(f"${x:02X}" for x in v)
    with open(sys.argv[1], "a") as f:
        f.write("".join(f"{k} = {v}\n" for k, v in at.items()))
        f.write(f"COL_SAYS = ${SAYS:02X}\nCOL_NEWS = ${NEWS:02X}\nCOL_DOES = ${DOES:02X}\nCOL_DIM = ${DIM:02X}\n")
        f.write("ItemCol\n" + row(items) + "\nScrCol\n" + "\n".join(row(s) for s in SCREENS) + "\n")


if __name__ == "__main__":
    main()
