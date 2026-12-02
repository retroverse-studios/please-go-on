"""The cartridge's font: the lab kit's, with Many Worlds' wide M and W.

Copied from ../many-worlds/tools/font.py, which made it.

    python3 tools/font.py OUT.inc

The kit draws characters in cells 4 dots wide, 24 to a line, from five
tables of 64 (ASCII 32 to 95), a nibble a row. Its own font puts 3 dots in
each cell, and at 3 dots an M, a W and an H are hard to tell apart.

This font is the kit's, with a wide M and W. Each is 5 dots across and
takes two cells: its left half is stored where `[` or `]` was, and its
right half where `\\` or `^` was. tools/deck.py swaps the halves in when it
packs a deck, and counts each M or W as two of a line's 24 cells.

And after the kit's 64 characters, 32 more: the halves of sixteen signs, a
book's glyphs (tools/engine.py), each a picture 7 dots across and two
cells wide. A sign is written :NAME:, and is stored as its two halves,
codes 96 and up. So the tables are 96 long, codes 32 to 127; a code of
128 or more is the engine's mark for a gap in a reply.
"""
import os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit", "tools"))
from make_font import G as KIT  # noqa: E402

# A wide letter: 5 rows of 8 dots, the letter in dots 1 to 5.
WIDE = {
    "M": [".#...#..",
          ".##.##..",
          ".#.#.#..",
          ".#...#..",
          ".#...#.."],
    "W": [".#...#..",
          ".#...#..",
          ".#.#.#..",
          ".#.#.#..",
          "..#.#..."],
}
HALVES = {"M": "[\\", "W": "]^"}          # the two characters that stand for each wide letter

# Two small arrows for the word list, "more above" and "more below", in two
# characters no book uses. tools/book.py keeps them, and the halves of M and
# W, out of a book's text.
ARROWS = {
    "@": ["...", ".#.", "###", "###", "..."],
    "#": ["...", "###", "###", ".#.", "..."],
}
RESERVED = "[\\]^@#"

# The signs, in order: sign i is codes 96 + 2i and 97 + 2i. A picture is 5
# rows of 8 dots, the eighth left dark as a letter's fourth is.
GLYPHS = {
    "HAND":   ["#.#.#...",
               "#.#.#...",
               "#####.#.",
               "######..",
               ".####..."],
    "RING":   ["..###...",
               ".#...#..",
               ".#...#..",
               ".#...#..",
               "..###..."],
    "EYE":    [".#####..",
               "#.....#.",
               "#..#..#.",
               "#.....#.",
               ".#####.."],
    "CROSS":  [".#...#..",
               "..#.#...",
               "...#....",
               "..#.#...",
               ".#...#.."],
    "FLAKE":  [".#.#.#..",
               "..###...",
               "#######.",
               "..###...",
               ".#.#.#.."],
    "SPROUT": ["##...##.",
               "###.###.",
               "...#....",
               "...#....",
               ".#####.."],
    "FLAME":  ["...#....",
               "..##.#..",
               ".#####..",
               ".##.##..",
               "..###..."],
    "ARROW":  ["....#...",
               ".....#..",
               "#######.",
               ".....#..",
               "....#..."],
    "MOON":   ["..###...",
               ".##.....",
               ".##.....",
               ".##.....",
               "..###..."],
    "DOOR":   ["..####..",
               "..#..#..",
               "..#.##..",
               "..#..#..",
               "..#..#.."],
    "KEY":    ["........",
               "###.....",
               "#.#####.",
               "###.#.#.",
               "........"],
    "BOLT":   ["...##...",
               "..##....",
               ".#####..",
               "...##...",
               "..##...."],
    "MOUTH":  ["........",
               ".##.##..",
               "#######.",
               ".#####..",
               "........"],
    "HEART":  [".##.##..",
               "#######.",
               ".#####..",
               "..###...",
               "...#...."],
    "PERSON": ["...#....",
               ".#####..",
               "...#....",
               "..#.#...",
               ".#...#.."],
    "STAR":   ["...#....",
               "..###...",
               "#######.",
               "..###...",
               "...#...."],
}
GLYPH_CODES = {f":{name}:": chr(96 + 2 * i) + chr(97 + 2 * i) for i, name in enumerate(GLYPHS)}
if len(GLYPHS) > 16:
    raise SystemExit("font.py: the font has room for 16 signs")

# Every character's rows as 4 dots, '#' lit. The kit's have a blank fourth dot.
G = {ch: [r + "." for r in rows] for ch, rows in KIT.items()}
for ch, rows in ARROWS.items():
    G[ch] = [r + "." for r in rows]
for letter, (a, b) in HALVES.items():
    G[a] = [r[:4] for r in WIDE[letter]]
    G[b] = [r[4:] for r in WIDE[letter]]
for name, (a, b) in zip(GLYPHS, GLYPH_CODES.values()):
    G[a] = [r[:4] for r in GLYPHS[name]]
    G[b] = [r[4:] for r in GLYPHS[name]]

SIGN = re.compile(r":[A-Z]+:")


def cells(text):
    """`text` as the characters the cartridge stores: one a cell. A sign,
    :NAME:, is its two halves."""
    def sign(m):
        if m.group(0) not in GLYPH_CODES:
            raise ValueError(f"{m.group(0)} is not one of the font's signs")
        return GLYPH_CODES[m.group(0)]
    out = []
    for i, part in enumerate(SIGN.split(text)):
        out.append("".join(HALVES.get(ch, ch) for ch in part))
    signs = [sign(m) for m in SIGN.finditer(text)]
    return "".join(p + (signs[i] if i < len(signs) else "") for i, p in enumerate(out))


def uncells(stored):
    """And back: what the stored characters say."""
    for code, pair in GLYPH_CODES.items():
        stored = stored.replace(pair, code)
    for letter, pair in HALVES.items():
        stored = stored.replace(pair, letter)
    return stored


def row_bits(r):
    return sum(1 << (3 - i) for i, ch in enumerate(r) if ch == "#")


def main(path):
    with open(path, "w") as f:
        f.write("; made by tools/font.py. Do not edit.\n")
        f.write("; Five tables of 96, one per row of the characters 32-127, a nibble each:\n")
        f.write("; ASCII 32-95, then the halves of the signs.\n")
        blank = ["...."] * 5
        for r in range(5):
            f.write(f"FontR{r}\n")
            vals = [row_bits(G.get(chr(code), blank)[r]) for code in range(32, 128)]
            for i in range(0, 96, 16):
                f.write("        .byte " + ",".join(f"${v:02X}" for v in vals[i:i + 16]) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
