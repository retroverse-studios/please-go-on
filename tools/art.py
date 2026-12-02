#!/usr/bin/env python3
"""The library's pictures: the title, the shelf and the date spin.

    python3 tools/art.py build/gen FIRST_SLICE [--png DIR]

Each picture is the kit's whole 96 by 80 dots, drawn here from the
cartridge's own font. Writes, into build/gen:

  art.inc          for the library's slice: each picture's pieces (which
                   slice, which column of the picture, where in it, how
                   many bytes) and where the big digits are
  art_slices.inc   the pictures' bytes, in slices from FIRST_SLICE

The picture's RAM is twelve columns of 8 dots, each a run of 80 bytes
counted from the bottom (byte y is row 79 - y), so a piece is a run of one
column copied straight in (`Blit` in src/cart_fixed.inc). Pieces that are
the same bytes are stored once.

The date spin's digits are four times the font's size, 12 by 20 dots in a
cell of 16 by 24, and rolled like a counter: a strip of 0 to 9 and 0 again,
264 rows, of which 24 show. The strips are stored bottom up, as the
picture is.

--png writes each picture, and the shelf as it looks, for checking by eye.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from font import G, cells  # noqa: E402

W, H = 96, 80
SLICE = 2048
PIECE = 40                      # bytes a piece: half a column, about 20 timer ticks to copy

# The shelf. Each item has a cell (0-23) its spine is centred on, so the
# arrow above it and the mark under it, drawn as text, line up.
ITEM_CELLS = [3, 6, 9, 12, 19]  # 1871, 1909, 1966, 2190, the librarian's terminal
SHELF_YEARS = [1871, 1909, 1966, 2190]
SPINE_TOPS = [16, 13, 19, 15]   # books stand at different heights
SPINE_WRITTEN = [True, True, True, True]
SHELF_FOOT = 49                 # the spines' last row; the plank is under it
SPIN_TOP = 24                   # the big digits' first row
SPIN_COL = 2                    # and their first column of 8 dots: four digits, 2 columns each


class Canvas:
    def __init__(self):
        self.d = [[0] * W for _ in range(H)]

    def dot(self, x, y, v=1):
        if 0 <= x < W and 0 <= y < H:
            self.d[y][x] = v

    def rect(self, x0, y0, x1, y1, v=1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, v)

    def frame(self, x0, y0, x1, y1, v=1):
        self.rect(x0, y0, x1, y0, v)
        self.rect(x0, y1, x1, y1, v)
        self.rect(x0, y0, x0, y1, v)
        self.rect(x1, y0, x1, y1, v)

    def glyph(self, ch, x, y, scale=1, v=1):
        for r, row in enumerate(G[ch]):
            for c, bit in enumerate(row):
                if bit == "#":
                    self.rect(x + c * scale, y + r * scale, x + c * scale + scale - 1,
                              y + r * scale + scale - 1, v)

    def text(self, s, x, y, scale=1, v=1):
        """Text in the font's 4-dot cells, M and W two cells wide."""
        for ch in cells(s):
            self.glyph(ch, x, y, scale, v)
            x += 4 * scale

    def centred(self, s, y, scale=1):
        width = len(cells(s)) * 4 * scale - scale      # the last cell's gap does not count
        self.text(s, (W - width + 1) // 2, y, scale)

    def columns(self) -> list:
        """The picture as the kit keeps it: 12 runs of 80 bytes, bottom up."""
        out = []
        for c in range(12):
            col = bytearray()
            for y in range(80):
                row = 79 - y
                b = 0
                for i in range(8):
                    if self.d[row][c * 8 + i]:
                        b |= 0x80 >> i
                col.append(b)
            out.append(bytes(col))
        return out

    def png(self, path, rows=None):
        from PIL import Image
        im = Image.new("RGB", (W, H))
        for y in range(H):
            for x in range(W):
                if self.d[y][x]:
                    im.putpixel((x, y), (240, 200, 120))
        im.resize((W * 5, H * 3), Image.NEAREST).save(path)


def title() -> Canvas:
    c = Canvas()
    c.centred("RETROVERSE STUDIOS", 3)
    c.centred("PLEASE", 14, 3)
    c.centred("GO ON", 34, 3)
    c.rect(79, 46, 87, 48)                  # a terminal's cursor after ON
    c.centred("A DETECTIVE GAME", 57)
    c.centred("YOU PLAY BY TALKING", 64)
    c.centred("PRESS FIRE", 73)
    return c


def shelf() -> Canvas:
    c = Canvas()
    for i, year in enumerate(SHELF_YEARS):
        cx = ITEM_CELLS[i] * 4 + 1
        x0, x1, top = cx - 4, cx + 4, SPINE_TOPS[i]
        if SPINE_WRITTEN[i]:                # a written book: solid, its year cut out
            c.rect(x0, top, x1, SHELF_FOOT)
            c.rect(x0 + 1, top + 2, x1 - 1, top + 2, 0)
            c.rect(x0 + 1, SHELF_FOOT - 2, x1 - 1, SHELF_FOOT - 2, 0)
            v = 0
        else:                               # not written yet: an outline
            c.frame(x0, top, x1, SHELF_FOOT)
            v = 1
        y = top + (SHELF_FOOT - top + 1 - 23) // 2
        for d in str(year):
            c.glyph(d, cx - 1, y, 1, v)
            y += 6
    c.rect(56, 30, 57, SHELF_FOOT)          # a bookend
    c.rect(56, SHELF_FOOT - 1, 61, SHELF_FOOT)
    # the librarian: a terminal of 1966, its prompt waiting
    tx = ITEM_CELLS[-1] * 4 + 1
    c.frame(tx - 12, 24, tx + 12, 41)
    c.frame(tx - 10, 26, tx + 10, 39)
    c.glyph(">", tx - 7, 30)
    c.glyph("_", tx - 3, 30)
    c.rect(tx - 2, 42, tx + 2, 45)
    c.rect(tx - 8, 46, tx + 8, SHELF_FOOT)
    c.rect(2, SHELF_FOOT + 1, 93, SHELF_FOOT + 2)     # the plank
    c.rect(8, SHELF_FOOT + 3, 9, SHELF_FOOT + 4)
    c.rect(86, SHELF_FOOT + 3, 87, SHELF_FOOT + 4)
    return c


def spin() -> Canvas:
    c = Canvas()
    c.rect(12, SPIN_TOP - 5, 83, SPIN_TOP - 5)
    c.rect(12, SPIN_TOP + 27, 83, SPIN_TOP + 27)
    return c


def strips() -> tuple:
    """The counter's two columns of 8 dots, 0 to 9 and 0, 24 rows a digit,
    each stored bottom up."""
    rows = []
    for d in "01234567890":
        cell = Canvas()
        cell.glyph(d, 2, 2, 4)
        for r in range(24):
            rows.append(cell.d[r][:16])
    left = bytes(sum(0x80 >> i for i in range(8) if row[i]) for row in rows)
    right = bytes(sum(0x80 >> i for i in range(8) if row[8 + i]) for row in rows)
    return left[::-1], right[::-1]


PICTURES = {"title": title, "shelf": shelf, "spin": spin}


def build(first_slice: int):
    pieces, store = [], {}          # store: bytes -> label
    blobs = []                      # (label, bytes)
    first = {}
    for name, make in PICTURES.items():
        first[name] = len(pieces)
        for col, data in enumerate(make().columns()):
            for y0 in range(0, 80, PIECE):
                part = data[y0:y0 + PIECE]
                if part not in store:
                    store[part] = f"ArtP{len(blobs)}"
                    blobs.append((store[part], part))
                pieces.append((col, y0, len(part), store[part]))
    first["end"] = len(pieces)
    left, right = strips()
    blobs += [("StripL", left), ("StripR", right)]

    slices, cur, used, n, where = [], [], 0, first_slice, {}
    for label, data in blobs:
        if used + len(data) > SLICE:
            slices.append(cur)
            cur, used, n = [], 0, n + 1
        cur.append(label)
        for i in range(0, len(data), 16):
            cur.append("        .byte " + ",".join(f"${b:02X}" for b in data[i:i + 16]))
        where[label] = n
        used += len(data)
    slices.append(cur)

    out = ["; Made by tools/art.py. Do not edit."]
    for i, (name, start) in enumerate(first.items()):
        out.append(f"ART_{name.upper():6s}= {start}")
    out.append(f"ART_N   = {len(pieces)}")
    for key, i in (("ArtSl", None), ("ArtCol", 0), ("ArtY", 1), ("ArtN", 2)):
        vals = [where[p[3]] if i is None else p[i] for p in pieces]
        out.append(key)
        for j in range(0, len(vals), 16):
            out.append("        .byte " + ",".join(str(v) for v in vals[j:j + 16]))
    for key, op in (("ArtLo", "<"), ("ArtHi", ">")):
        vals = [f"{op}{p[3]}" for p in pieces]
        out.append(key)
        for j in range(0, len(vals), 16):
            out.append("        .byte " + ",".join(vals[j:j + 16]))
    out.append(f"STRIP_SL = {where['StripL']}")
    if where["StripR"] != where["StripL"]:
        raise SystemExit("art.py: the two strips must share a slice")
    out.append(f"SPIN_TOP = {SPIN_TOP}")
    out.append(f"SPIN_COL = {SPIN_COL}")
    out.append("ItemCell .byte " + ",".join(str(c) for c in ITEM_CELLS))
    out.append(f"NITEMS  = {len(ITEM_CELLS)}")

    asm = []
    for i, lines in enumerate(slices):
        asm.append(f"        org {first_slice + i} * $800")
        asm.append("        rorg $F000")
        asm += lines
    asm.append(f"SL_ARTEND = {first_slice + len(slices)}")
    return out, asm, len(slices)


def main(argv):
    args = argv[1:]
    if len(args) < 2:
        print(__doc__.strip())
        return 2
    out_dir, first = Path(args[0]), int(args[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    inc, asm, n = build(first)
    (out_dir / "art.inc").write_text("\n".join(inc) + "\n")
    (out_dir / "art_slices.inc").write_text("\n".join(asm) + "\n")
    if "--png" in args:
        png = Path(args[args.index("--png") + 1])
        png.mkdir(parents=True, exist_ok=True)
        for name, make in PICTURES.items():
            make().png(png / f"{name}.png")
    print(f"art.py: {len(PICTURES)} pictures in {n} slices")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
