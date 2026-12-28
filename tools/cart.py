#!/usr/bin/env python3
"""Pack the books into the cartridge's data slices, as dasm source.

    python3 tools/cart.py build/gen FIRST_SLICE books/dark-light books/one-passenger-short

Writes, into build/gen:

  book_equ.inc     equates: sizes, the fixed texts, and where everything is
                   in a book's slice and in a witness's slice
  book_slices.inc  every book's slices, each with its own org and rorg
  lib_books.inc    for the library's slice: each book's first slice, colour
                   and year, and the shelf's lines of text

Every book is laid out the same way, so the cartridge's code reads any of
them at the same addresses, from the slice in `bsl` (the open book's):

  the book's slice   the table of texts, the witnesses' names and lines,
                     the groups, the starting words and the words themselves
  a slice a witness  the same layout for every witness of every book:
                     K_RANK  a byte a word: the word's rank as a keyword, $FF if not
                     K_FIRST a byte a word: where its rules start in K_LIST
                     K_BITS  a byte a word: bit 0 a calm word, bit 1 a hard word
                     R_*     a byte a rule: the rule's needs, pattern, effects, replies
                     K_LIST  each keyword's rules, in order, ended by $FF
                     P_POOL  the patterns (see pack_pattern)
                     T_POOL  the words each rule teaches, ended by $FF
  the texts'         after the witnesses, as many as they need
  slices

The witnesses' slices follow the book's slice, so witness n is in slice
bsl + 1 + n. The first texts of every book are the same kinds in the same
order, so their numbers (TX_RULE, TX_OPEN and so on) are the same in every
book.

Text on the cartridge is stored as cells, one byte a cell: an M is `[\\`
and a W `]^`, the two halves of the wide letters in tools/font.py, and a
sign, :NAME:, is its two halves, codes 96 to 127. So a text's length in
bytes is its width on screen. A text is its bytes and a
0. A reply with gaps starts with $01, which asks the engine to tidy it as
engine.fill does, and has $81 or $82 where the words of gap 1 or 2 go.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import WIDTH, Book, load_book, wrap  # noqa: E402
from font import SIGN, cells as to_cells  # noqa: E402
import art  # noqa: E402

SLICE = 2048
ROWS = 13
RULE_LINE = "-" * WIDTH
NOTE = ["QUESTIONS ASKED", "FEWEST POSSIBLE", "TURNING POINTS"]     # the report: src/log.inc, CNote puts the numbers
NOTE_NAME = 20                  # at column 21
TALK = ["SAY IT", "TAKE BACK", "START AGAIN", "GOODBYE"]
MAX_ENDINGS = 4
MAX_WORD = 12                   # cells: the engine copies a word of a gap in one unit
LIB_YEAR = 1966                 # the librarian's year: every date spin starts here
SPIN_ROWS = 24                  # rows the counter rolls for a year

# The shelf's items after the books: a book not written yet, and the
# librarian's terminal. Three rows each, as the books' are.
MORE_ITEMS = [
    ("THE NIGHT OPERATOR", "THE ANNEXE, 1966", "NOT WRITTEN YET"),
    ("THE LIBRARIAN", "A TERMINAL, 1966", "NOT WIRED UP YET"),
]
SHELF_HEAD = "CHOOSE A BOOK"


class PackError(Exception):
    pass


def enc(text: str) -> bytes:
    """Text as the cartridge stores it: one byte a cell."""
    for ch in SIGN.sub("", text):
        if not 32 <= ord(ch) <= 95:
            raise PackError(f"{ch!r} is not in the font: {text!r}")
    try:
        return to_cells(text).encode("ascii")
    except ValueError as e:
        raise PackError(f"{e}: {text!r}")


def row(text: str) -> bytes:
    b = enc(text)
    if len(b) > WIDTH:
        raise PackError(f"wider than a line: {text!r}")
    return b + b" " * (WIDTH - len(b))


def centred(text: str) -> bytes:
    b = enc(text)
    if len(b) > WIDTH:
        raise PackError(f"wider than a line: {text!r}")
    left = (WIDTH - len(b)) // 2
    return (b" " * left + b).ljust(WIDTH)


def screen(lines: list) -> bytes:
    if len(lines) > ROWS:
        raise PackError(f"a screen of {len(lines)} lines, more than {ROWS}: {lines[0]!r}")
    lines = lines + [""] * (ROWS - len(lines))
    return b"".join(row(x) for x in lines)


def template(text: str) -> bytes:
    """A reply as the engine fills it: tidy mark, cells, gap codes."""
    out = bytearray()
    if "{" in text:
        out.append(1)
    i = 0
    while i < len(text):
        if text[i] == "{":
            n = int(text[i + 1])
            if text[i + 2] != "}" or n not in (1, 2):
                raise PackError(f"a gap the cartridge cannot fill: {text!r}")
            out.append(0x80 | n)
            i += 3
            continue
        m = SIGN.match(text, i)
        out += enc(m.group(0) if m else text[i])
        i = m.end() if m else i + 1
    return bytes(out)


def asm_bytes(data: bytes, indent="        ") -> list:
    """Bytes as dasm source, 16 to a line: dasm cuts long lines short."""
    return [indent + ".byte " + ",".join(f"${b:02X}" for b in data[i:i + 16])
            for i in range(0, len(data), 16)]


def asm_list(label: str, items: list) -> list:
    items = [str(x) for x in items]
    return [label] + ["        .byte " + ",".join(items[i:i + 16]) for i in range(0, len(items), 16)]


def bcd(n: int) -> int:
    return ((n // 10) << 4) | (n % 10)


class Texts:
    """Every text a book shows, numbered 0-255."""

    def __init__(self):
        self.items = []         # (bytes, terminated?)

    def add(self, data: bytes, end=True) -> int:
        self.items.append((data, end))
        if len(self.items) > 256:
            raise PackError("more than 256 texts")
        return len(self.items) - 1

    def rows(self, data: bytes) -> int:
        """Rows of 24 cells, numbered one after another. Returns the first."""
        ids = [self.add(data[i:i + WIDTH], end=False) for i in range(0, len(data), WIDTH)]
        return ids[0]

    def pack(self, first_slice: int):
        """Fill slices in order. Returns (each slice's bytes, each text's (slice, address))."""
        slices, place = [], []
        cur, n = bytearray(), first_slice
        for data, end in self.items:
            blob = data + (b"\0" if end else b"")
            if len(cur) + len(blob) > SLICE:
                slices.append(bytes(cur))
                cur, n = bytearray(), n + 1
            place.append((n, 0xF000 + len(cur)))
            cur += blob
        slices.append(bytes(cur))
        return slices, place


def pack_pattern(book: Book, rule) -> bytes:
    """byte 0: bit 7 set for words in any order, bits 0-3 the element count.
    Then each element: $FE a gap of any length, $FD a gap of one or more,
    or a count of 1-4 and that many word numbers (any one of them matches)."""
    wi = book.word_index
    out = bytearray()
    if rule.all_of is not None:
        out.append(0x80 | len(rule.all_of))
        for s in rule.all_of:
            out.append(len(s))
            out += bytes(wi(w) for w in sorted(s))
    else:
        out.append(len(rule.pattern))
        for e in rule.pattern:
            if e.kind == "gap":
                out.append(0xFE)
            elif e.kind == "gap+":
                out.append(0xFD)
            else:
                out.append(len(e.words))
                out += bytes(wi(w) for w in sorted(e.words))
    if (out[0] & 0x0F) > 6:
        raise PackError(f"{rule.id}: more than 6 parts to its pattern")
    if rule.gaps > 2:
        raise PackError(f"{rule.id}: more than 2 gaps")
    return bytes(out)


R_COLS = ["NSET", "NCLR", "NTRUST", "NACT", "PAT", "ESET", "ECLR", "TTO", "TDEL",
          "EACT", "END", "TEACH", "TXT", "NTXT", "GID"]
W_COLS = ["TRUST0", "GUARD", "NAMETX", "LINETX", "GREETTX", "NGREET",
          "NOTHTX", "NNOTH", "WARMTX", "COOLTX"]


def prepare(book: Book) -> dict:
    """Everything of one book that does not depend on where it goes."""
    wi = book.word_index
    nwit = len(book.witnesses)
    texts = Texts()
    p = {"book": book, "texts": texts}

    # the texts every book has, first and in this order
    fixed = {}
    fixed["RULE"] = texts.add(row(RULE_LINE), end=False)
    fixed["FIRE"] = texts.add(row("----- FIRE: READ ON -----"[:WIDTH]), end=False)
    fixed["WHO"] = texts.add(row("FIRE: TALK TO THEM"), end=False)
    fixed["PLACE"] = texts.add(row(f"{book.place}, {book.year}"), end=False)
    lines = []
    for w in book.witnesses.values():
        line = enc(w.line)
        if len(line) > WIDTH - 1:
            raise PackError(f"{w.id}: its line on the list is wider than {WIDTH - 1}")
        lines.append((b" " + line).ljust(WIDTH))
    lines += [b" " * WIDTH, row(" BACK TO THE SHELF")]      # a gap, then the way out
    fixed["LINE0"] = texts.rows(b"".join(lines))
    fixed["SHELF"] = fixed["LINE0"] + nwit + 1
    op = [book.title, f"{book.place}, {book.year}", ""]
    for para in book.opening:
        op += wrap(para) + [""]
    op += [""] * (ROWS - 2 - len(op)) + [book.acts[0], "PRESS FIRE"]     # always the last two rows: mkrows.py
    fixed["OPEN"] = texts.rows(screen(op))
    names = [w.name for w in book.witnesses.values()]
    if max(len(enc(n)) for n in names) > NOTE_NAME:
        raise PackError(f"{book.id}: a witness's name leaves no room for its number in the report: {names}")
    fixed["NOTE"] = texts.rows(screen([book.title, RULE_LINE, *NOTE, "", *names, "", "RIGHT: A CODE TO SCAN", "FIRE: BACK TO THE SHELF"]))
    p["fixed"] = fixed

    # the witnesses' rules
    flagnames = sorted(book.flags_set | book.flags_used)
    if len(flagnames) > 8:
        raise PackError(f"{book.id}: more than 8 flags")
    fbit = {f: 1 << i for i, f in enumerate(flagnames)}
    p["flags"] = fbit
    ending_ids = list(book.endings)
    per, gid = [], 0
    for wid, w in book.witnesses.items():
        nw = len(book.words)
        rank, first, klist = [0xFF] * nw, [0] * nw, bytearray()
        for k, rules in w.keyrules.items():
            if not 0 <= w.keyrank[k] <= 7:
                raise PackError(f"{wid}: {k}'s rank is not 0 to 7")
            rank[wi(k)] = w.keyrank[k]
            first[wi(k)] = len(klist)
            klist += bytes(r.index for r in rules) + b"\xFF"
        bits = [(1 if x in w.calm else 0) | (2 if x in w.hard else 0) for x in book.words]
        cols = {k: [0] * len(w.rules) for k in R_COLS}
        pool, tpool = bytearray(), bytearray(b"\xFF")
        for r in w.rules:
            i = r.index
            for c in r.need:
                if c.kind == "flag":
                    cols["NSET" if c.want else "NCLR"][i] |= fbit[c.name]
                elif c.name == "trust" and c.op == ">=":
                    cols["NTRUST"][i] = c.value
                elif c.name == "act" and c.op == "=":
                    cols["NACT"][i] = c.value
                else:
                    raise PackError(f"{r.id}: the cartridge has no '{c.name} {c.op}' yet")
            if r.remember:
                raise PackError(f"{r.id}: the cartridge has no memory yet")
            cols["PAT"][i] = len(pool)
            pool += pack_pattern(book, r)
            for f in r.sets:
                cols["ESET"][i] |= fbit[f]
            for f in r.clears:
                cols["ECLR"][i] |= fbit[f]
            cols["TTO"][i] = 0xFF if r.trust_to is None else r.trust_to
            cols["TDEL"][i] = r.trust & 0xFF
            cols["EACT"][i] = r.act or 0
            cols["END"][i] = ending_ids.index(r.ending) + 1 if r.ending else 0
            if r.teach:
                cols["TEACH"][i] = len(tpool)
                tpool += bytes(wi(x) for x in r.teach) + b"\xFF"
            ids = [texts.add(template(s)) for s in r.say]
            cols["TXT"][i] = ids[0]
            cols["NTXT"][i] = len(ids)
            cols["GID"][i] = gid
            gid += 1
        per.append({"rank": rank, "first": first, "bits": bits, "cols": cols,
                    "K_LIST": bytes(klist), "P_POOL": bytes(pool), "T_POOL": bytes(tpool)})
    if gid > 128:
        raise PackError(f"{book.id}: {gid} rules; the counters have room for 128")
    p["per"], p["nrules"] = per, gid

    # the witnesses' other texts
    winfo = {k: [] for k in W_COLS}
    for n, w in enumerate(book.witnesses.values()):
        g = [texts.add(enc(s)) for s in w.greet]
        nth = [texts.add(enc(s)) for s in w.nothing]
        winfo["TRUST0"].append(w.trust)
        winfo["GUARD"].append(w.guard)
        winfo["NAMETX"].append(texts.add(row(w.name), end=False))
        winfo["LINETX"].append(fixed["LINE0"] + n)
        winfo["GREETTX"].append(g[0])
        winfo["NGREET"].append(len(g))
        winfo["NOTHTX"].append(nth[0])
        winfo["NNOTH"].append(len(nth))
        winfo["WARMTX"].append(texts.add(enc(f"({w.warmer})")) if w.warmer else 0)
        winfo["COOLTX"].append(texts.add(enc(f"({w.cooler})")) if w.cooler else 0)
    p["winfo"] = winfo

    p["acts"] = [texts.add(enc(a)) for a in book.acts]
    p["actrows"] = [texts.add(row(a), end=False) for a in book.acts]
    if len(book.endings) > MAX_ENDINGS:
        raise PackError(f"{book.id}: more than {MAX_ENDINGS} endings")
    p["endings"] = []
    for e in book.endings.values():
        el = [RULE_LINE, e.title, RULE_LINE] + wrap(e.text) + [RULE_LINE]
        el += [""] * (ROWS - 1 - len(el)) + ["FIRE: YOUR REPORT"]
        p["endings"].append(texts.rows(screen(el)))

    # the groups
    gnames = list(book.groups) + ["TALK"]
    grow = " ".join(gnames)
    if len(enc(grow)) + 2 > WIDTH:
        raise PackError(f"the group names take more than a line: {grow}")
    gstart, gpos, glist, col = [], [], [], 0
    for g in gnames:
        gpos.append(col)
        col += len(enc(g)) + 1
    for g in book.groups:
        gstart.append(len(glist))
        glist += [wi(x) for x in book.groups[g]]
    p["groups"] = (gstart + [len(glist)], gpos + [col], glist, row(" " + grow))
    p["talk"] = [texts.add(enc(t).ljust(11), end=False) for t in TALK]
    return p


def build(books: list, first_slice: int):
    preps = [prepare(b) for b in books]
    first = preps[0]
    for p in preps[1:]:
        for what, a, b in (("witnesses", len(first["book"].witnesses), len(p["book"].witnesses)),
                           ("acts", len(first["book"].acts), len(p["book"].acts)),
                           ("groups", len(first["book"].groups), len(p["book"].groups))):
            if a != b:
                raise PackError(f"every book needs the same number of {what}: {p['book'].id} has {b}, not {a}")
        if p["fixed"] != first["fixed"]:
            raise PackError(f"{p['book'].id}: its fixed texts are numbered differently")
    nwit = len(first["book"].witnesses)
    nacts = len(first["book"].acts)
    ngroups = len(first["book"].groups)
    nw = max(len(p["book"].words) for p in preps)
    heldlen = (nw + 7) // 8
    nt = max(len(p["texts"].items) for p in preps)
    rmax = max(len(w["cols"]["TXT"]) for p in preps for w in p["per"])
    sizes = {k: max(len(w[k]) for p in preps for w in p["per"]) for k in ("K_LIST", "P_POOL", "T_POOL")}
    for k, v in sizes.items():
        if v > 256:
            raise PackError(f"{k} is {v} bytes for one witness, more than 256")

    # the witness slice's layout, the same for all
    wlayout, addr = [], 0xF000
    for name, size in [("K_RANK", nw), ("K_FIRST", nw), ("K_BITS", nw)] + \
            [("R_" + k, rmax) for k in R_COLS] + [(k, v) for k, v in sizes.items()]:
        wlayout.append((name, addr, size))
        addr += size
    if addr > 0xF800:
        raise PackError(f"a witness's rules take {addr - 0xF000} bytes, more than a slice")

    # the book slice's layout, the same for all
    news = {"NewTpl1": enc("NEW WORD: ") + b"\xA0\x00", "NewTplN": enc("NEW WORDS: ") + b"\xA0\x00"}
    blayout, addr = [], 0xF000
    for name, size in [("TxtSl", nt), ("TxtLo", nt), ("TxtHi", nt)] + \
            [("W_" + k, nwit) for k in W_COLS] + \
            [("ActTx", nacts), ("ActRow", nacts), ("EndScr", MAX_ENDINGS), ("TalkTx", len(TALK)),
             ("GrStart", ngroups + 1), ("GrPos", ngroups + 2), ("GrRow", WIDTH),
             ("StartHeld", heldlen), ("GrWords", nw), ("WordLo", nw), ("WordHi", nw),
             ("WordLen", nw), ("Reflect", nw), ("EchoTpl", 2)] + \
            [(k, len(v)) for k, v in news.items()]:
        blayout.append((name, addr, size))
        addr += size
    words_at = addr

    out, lib, n = [], [], first_slice
    info = []
    for p in preps:
        book, texts = p["book"], p["texts"]
        wi = book.word_index
        book_slice = n
        tslices, tplace = texts.pack(book_slice + 1 + nwit)

        # the words, after the tables
        cells_ = bytearray()
        wlo, whi, wlen = [], [], []
        for w in book.words:
            a = words_at + len(cells_)
            wlo.append(a & 0xFF)
            whi.append(a >> 8)
            e = enc(w)
            wlen.append(len(e))
            cells_ += e
        if words_at + len(cells_) > 0xF800:
            raise PackError(f"{book.id}: its book slice is {words_at + len(cells_) - 0xF000} bytes")
        for w in book.words:
            if len(enc(w)) > MAX_WORD:
                raise PackError(f"{book.id}: {w} is wider than {MAX_WORD} cells; the engine's "
                                f"UFill is timed for {MAX_WORD} (src/engine.inc, UnitNeed)")
        refl = []
        for w in book.words:
            r = book.reflect.get(w, w)
            refl.append(wi(r) if r in book.words else wi(w))
        held = [0] * heldlen
        for x in book.start:
            held[wi(x) >> 3] |= 1 << (wi(x) & 7)
        gstart, gpos, glist, grow = p["groups"]
        blobs = {
            "TxtSl": bytes(s for s, _ in tplace), "TxtLo": bytes(a & 0xFF for _, a in tplace),
            "TxtHi": bytes(a >> 8 for _, a in tplace),
            "ActTx": bytes(p["acts"]), "ActRow": bytes(p["actrows"]), "EndScr": bytes(p["endings"]),
            "TalkTx": bytes(p["talk"]), "GrStart": bytes(gstart), "GrPos": bytes(gpos), "GrRow": grow,
            "StartHeld": bytes(held), "GrWords": bytes(glist), "WordLo": bytes(wlo),
            "WordHi": bytes(whi), "WordLen": bytes(wlen), "Reflect": bytes(refl),
            "EchoTpl": b"\x90\x00", **news,
        }
        for k, v in p["winfo"].items():
            blobs["W_" + k] = bytes(v)
        out.append(f"; {book.title}: the book")
        out.append(f"        org {book_slice} * $800")
        out.append("        rorg $F000")
        for name, a, size in blayout:
            b = blobs[name]
            if len(b) > size:
                raise PackError(f"{book.id}: {name} is {len(b)} bytes, its place {size}")
            out.append(f"        ; {name}")
            out += asm_bytes(b.ljust(size, b"\xFF"))
        out.append("        ; the words")
        out += asm_bytes(bytes(cells_))
        n += 1

        for wid, w in zip(book.witnesses, p["per"]):
            out.append(f"; {book.title}: {wid}")
            out.append(f"        org {n} * $800")
            out.append("        rorg $F000")
            blobs = {"K_RANK": bytes(w["rank"]), "K_FIRST": bytes(w["first"]),
                     "K_BITS": bytes(w["bits"]), "K_LIST": w["K_LIST"],
                     "P_POOL": w["P_POOL"], "T_POOL": w["T_POOL"]}
            for k, v in w["cols"].items():
                blobs["R_" + k] = bytes(v)
            for name, a, size in wlayout:
                out.append(f"        ; {name}")
                out += asm_bytes(blobs[name].ljust(size, b"\xFF"))
            n += 1
        for data in tslices:
            out.append(f"; {book.title}: texts")
            out.append(f"        org {n} * $800")
            out.append("        rorg $F000")
            out += asm_bytes(data)
            n += 1
        info.append({"id": book.id, "slice": book_slice, "slices": n - book_slice,
                     "texts": len(texts.items), "rules": p["nrules"], "flags": p["flags"]})

    # ---------------------------------------------------------- the shelf
    years = [b.year for b in books]
    if years != art.SHELF_YEARS[:len(books)]:
        raise PackError(f"the books' years {years} are not the shelf's {art.SHELF_YEARS}")
    items = [(b.title, f"{b.place}, {b.year}", "FIRE: OPEN THE BOOK") for b in books]
    items += MORE_ITEMS[len(books) + len(MORE_ITEMS) - len(art.ITEM_CELLS):]
    if len(items) != len(art.ITEM_CELLS):
        raise PackError("the shelf's items and its pictures disagree")
    lib.append("; Made by tools/cart.py. Do not edit.")
    lib.append(f"NBOOKS  = {len(books)}")
    lib += asm_list("BookSl", [i["slice"] for i in info])
    lib += asm_list("BookYrLo", [f"${bcd(b.year % 100):02X}" for b in books])
    lib += asm_list("BookYrHi", [f"${bcd(b.year // 100):02X}" for b in books])
    rem = [abs(LIB_YEAR - b.year) * SPIN_ROWS for b in books]
    if not all(r < 65536 for r in rem):
        raise PackError("a book's year is too far from the librarian's to spin")
    lib += asm_list("BookRemLo", [r & 0xFF for r in rem])
    lib += asm_list("BookRemHi", [r >> 8 for r in rem])
    lib += asm_list("BookFwd", [int(b.year > LIB_YEAR) for b in books])   # the spin rolls forward
    lib.append(f"LIB_YRLO = ${bcd(LIB_YEAR % 100):02X}")
    lib.append(f"LIB_YRHI = ${bcd(LIB_YEAR // 100):02X}")
    lib.append("HeadTx")
    lib += asm_bytes(centred(SHELF_HEAD))
    lib.append("ItemTx                          ; three rows an item")
    for it in items:
        lib += asm_bytes(b"".join(centred(t) for t in it))

    # ---------------------------------------------------------- equates
    equ = ["; Made by tools/cart.py from " + ", ".join(str(b.path.parent) for b in books) + ". Do not edit."]
    for k, v in (("NWORDS", nw), ("HELDLEN", heldlen), ("NWIT", nwit), ("NACTS", nacts),
                 ("NGROUPS", ngroups), ("GR_TALK", ngroups), ("RMAX", rmax), ("NTEXTS", nt)):
        equ.append(f"{k:8s}= {v}")
    for k, v in first["fixed"].items():
        equ.append(f"TX_{k:5s} = {v}")
    for name, a, size in blayout + wlayout:
        equ.append(f"{name:9s}= ${a:04X}             ; {size} bytes")
    equ.append(f"FIRST_BOOK_SL = {first_slice}")
    equ.append(f"SL_END  = {n}            ; the first slice after the books")
    for i in info:
        equ.append(f"; {i['id']}: slices {i['slice']}-{i['slice'] + i['slices'] - 1}, "
                   f"{i['texts']} texts, {i['rules']} rules")
        for f, b in i["flags"].items():
            equ.append(f";   flag {f} = ${b:02X}")
    return equ, out, lib, info


def main(argv):
    if len(argv) < 4:
        print(__doc__.strip())
        return 2
    books = [load_book(p) for p in argv[3:]]
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    try:
        equ, slices, lib, info = build(books, int(argv[2]))
    except PackError as e:
        print(f"cart.py: {e}")
        return 1
    (out / "book_equ.inc").write_text("\n".join(equ) + "\n")
    (out / "book_slices.inc").write_text("\n".join(slices) + "\n")
    (out / "lib_books.inc").write_text("\n".join(lib) + "\n")
    for b, i in zip(books, info):
        print(f"cart.py: {b.title}: slices {i['slice']}-{i['slice'] + i['slices'] - 1}, "
              f"{i['texts']} texts, {i['rules']} rules")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
