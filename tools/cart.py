#!/usr/bin/env python3
"""Pack a book into the cartridge's data slices, as dasm source.

    python3 tools/cart.py books/dark-light build/gen FIRST_SLICE

Writes, into build/gen:

  book_equ.inc     equates: sizes, slice numbers, the witness slices' layout
  book_words.inc   the word table, reflection and the fixed texts the engine
                   uses. Included in the engine's slice
  book_slices.inc  every data slice, each with its own org and rorg

Text on the cartridge is stored as cells, one byte a cell: an M is `[\\`
and a W `]^`, the two halves of the wide letters in tools/font.py. So a
text's length in bytes is its width on screen.

The layout of each witness's slice is the same, so the engine reads it at
fixed addresses whichever witness is talking:

  K_RANK   a byte a word: the word's rank as this witness's keyword, $FF if not
  K_FIRST  a byte a word: where its rules start in K_LIST
  K_BITS   a byte a word: bit 0 a calm word, bit 1 a hard word
  R_*      a byte a rule, RMAX of each: the rule's needs, pattern, effects, replies
  K_LIST   each keyword's rules, in order, ended by $FF
  P_POOL   the patterns (see pack_pattern)
  T_POOL   the words each rule teaches, ended by $FF

A text is its bytes and a 0. A reply with gaps starts with $01, which
asks the engine to tidy it as engine.fill does, and has $81 or $82 where
the words of gap 1 or 2 go.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine import WIDTH, Book, load_book, wrap  # noqa: E402
from font import cells as to_cells  # noqa: E402

SLICE = 2048
ROWS = 13
RULE_LINE = "-" * WIDTH
TALK = ["SAY IT", "TAKE BACK", "START AGAIN", "GOODBYE"]


class PackError(Exception):
    pass


def enc(text: str) -> bytes:
    """Text as the cartridge stores it: one byte a cell."""
    out = to_cells(text)
    for ch in out:
        if not 32 <= ord(ch) <= 95:
            raise PackError(f"{ch!r} is not in the font: {text!r}")
    return out.encode("ascii")


def row(text: str) -> bytes:
    b = enc(text)
    if len(b) > WIDTH:
        raise PackError(f"wider than a line: {text!r}")
    return b + b" " * (WIDTH - len(b))


def screen(lines: list) -> bytes:
    if len(lines) > ROWS:
        raise PackError(f"a screen of {len(lines)} lines, more than {ROWS}: {lines[0]!r}")
    lines = lines + [""] * (ROWS - len(lines))
    return b"".join(row(x) for x in lines)


def template(text: str) -> bytes:
    """A reply as the engine fills it: tidy mark, cells, gap codes."""
    out = bytearray()
    tidy = "{" in text
    if tidy:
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
        out += enc(text[i])
        i += 1
    return bytes(out)


def asm_list(label: str, items: list) -> list:
    """A table as dasm source, 16 to a line: dasm cuts long lines short."""
    items = [str(x) for x in items]
    lines = [f"{label}"]
    for i in range(0, len(items), 16):
        lines.append("        .byte " + ",".join(items[i:i + 16]))
    return lines


def asm_bytes(data: bytes, indent="        ") -> list:
    lines = []
    for i in range(0, len(data), 16):
        lines.append(indent + ".byte " + ",".join(f"${b:02X}" for b in data[i:i + 16]))
    return lines


class Texts:
    """Every text the cartridge shows, numbered 0-255, packed into slices."""

    def __init__(self):
        self.items = []         # (bytes, terminated?)

    def add(self, data: bytes, end=True) -> int:
        self.items.append((data, end))
        if len(self.items) > 256:
            raise PackError("more than 256 texts")
        return len(self.items) - 1

    def pack(self, first_slice: int):
        """Fill slices in order. Returns (slices as lists of asm lines, placement)."""
        slices, place = [], {}
        cur, used, n = [], 0, first_slice
        for tid, (data, end) in enumerate(self.items):
            size = len(data) + (1 if end else 0)
            if used + size > SLICE:
                slices.append(cur)
                cur, used, n = [], 0, n + 1
            cur.append(f"Tx{tid}")
            cur += asm_bytes(data + (b"\0" if end else b""))
            place[tid] = (n, f"Tx{tid}")
            used += size
        slices.append(cur)
        return slices, place


def add_screen(texts: Texts, lines: list) -> int:
    """A whole screen as 13 rows of 24 cells, numbered one after another."""
    data = screen(lines)
    ids = [texts.add(data[i * WIDTH:(i + 1) * WIDTH], end=False) for i in range(ROWS)]
    return ids[0]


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


def build(book: Book, first_slice: int):
    nw = len(book.words)
    wi = book.word_index
    texts = Texts()
    equ, words, data = [], [], []

    # ---------------------------------------------------------- words
    words.append("; The book's words, as cells. Made by tools/cart.py from " + book.path.name)
    words += asm_list("WordLo", [f"<Wd{i}" for i in range(nw)])
    words += asm_list("WordHi", [f">Wd{i}" for i in range(nw)])
    words += asm_list("WordLen", [len(enc(w)) for w in book.words])
    refl = []
    for w in book.words:
        r = book.reflect.get(w, w)
        refl.append(wi(r) if r in book.words else wi(w))
    words += asm_list("Reflect", refl)
    for i, w in enumerate(book.words):
        words.append(f"Wd{i}     .byte " + ",".join(f"${b:02X}" for b in enc(w)))
    words.append('EchoTpl .byte $90,0')
    for name, text in (("NewTpl1", "NEW WORD: "), ("NewTplN", "NEW WORDS: ")):
        words.append(f"{name} .byte " + ",".join(f"${b:02X}" for b in enc(text)) + ",$A0,0")

    # ---------------------------------------------------------- witnesses
    wids = list(book.witnesses)
    rmax = max(len(w.rules) for w in book.witnesses.values())
    flagnames = sorted(book.flags_set | book.flags_used)
    if len(flagnames) > 8:
        raise PackError("more than 8 flags")
    fbit = {f: 1 << i for i, f in enumerate(flagnames)}
    ending_ids = list(book.endings)

    per = []
    gid = 0
    for wid in wids:
        w = book.witnesses[wid]
        rank = [0xFF] * nw
        first = [0] * nw
        klist = bytearray()
        for k, rules in w.keyrules.items():
            if not 0 <= w.keyrank[k] <= 7:
                raise PackError(f"{wid}: {k}'s rank is not 0 to 7")
            rank[wi(k)] = w.keyrank[k]
            first[wi(k)] = len(klist)
            klist += bytes(r.index for r in rules) + b"\xFF"
        bits = [(1 if x in w.calm else 0) | (2 if x in w.hard else 0) for x in book.words]
        cols = {k: [0] * rmax for k in
                ["NSET", "NCLR", "NTRUST", "NACT", "PAT", "ESET", "ECLR", "TTO", "TDEL",
                 "EACT", "END", "TEACH", "TXT", "NTXT", "GID"]}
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
        per.append((w, rank, first, bits, cols, klist, pool, tpool))

    klmax = max(len(p[5]) for p in per)
    pmax = max(len(p[6]) for p in per)
    tmax = max(len(p[7]) for p in per)
    for name, size in (("K_LIST", klmax), ("P_POOL", pmax), ("T_POOL", tmax)):
        if size > 256:
            raise PackError(f"{name} is {size} bytes for one witness, more than 256")

    # the witness slices' shared layout
    addr = 0xF000
    layout = []
    for name, size in [("K_RANK", nw), ("K_FIRST", nw), ("K_BITS", nw)] + \
            [("R_" + k, rmax) for k in per[0][4]] + \
            [("K_LIST", klmax), ("P_POOL", pmax), ("T_POOL", tmax)]:
        layout.append((name, addr, size))
        addr += size
    if addr > 0xF800:
        raise PackError(f"a witness's rules take {addr - 0xF000} bytes, more than a slice")

    # ---------------------------------------------------------- witness texts
    winfo = {k: [] for k in ["TRUST0", "GUARD", "NAMETX", "LINETX", "GREETTX", "NGREET",
                             "NOTHTX", "NNOTH", "WARMTX", "COOLTX"]}
    line_ids = []                   # the list of who to talk to: one row each, together
    for w in book.witnesses.values():
        line = enc(w.line)
        if len(line) > WIDTH - 1:
            raise PackError(f"{w.id}: its line on the list is wider than {WIDTH - 1}")
        line_ids.append(texts.add((b" " + line).ljust(WIDTH), end=False))
    for w in book.witnesses.values():
        g = [texts.add(enc(s)) for s in w.greet]
        nth = [texts.add(enc(s)) for s in w.nothing]
        winfo["TRUST0"].append(w.trust)
        winfo["GUARD"].append(w.guard)
        winfo["NAMETX"].append(texts.add(row(w.name), end=False))
        winfo["LINETX"].append(line_ids[len(winfo["LINETX"])])
        winfo["GREETTX"].append(g[0])
        winfo["NGREET"].append(len(g))
        winfo["NOTHTX"].append(nth[0])
        winfo["NNOTH"].append(len(nth))
        winfo["WARMTX"].append(texts.add(enc(f"({w.warmer})")) if w.warmer else 0)
        winfo["COOLTX"].append(texts.add(enc(f"({w.cooler})")) if w.cooler else 0)
        for k in ("WARMTX", "COOLTX"):
            if winfo[k][-1] == 0 and (w.warmer if k == "WARMTX" else w.cooler):
                raise PackError("text 0 cannot be a mood line")

    acts = [texts.add(enc(a)) for a in book.acts]
    actrows = [texts.add(row(a), end=False) for a in book.acts]
    place = texts.add(row(f"{book.place}, {book.year}"), end=False)

    # the opening, as a whole screen
    op = [book.title, f"{book.place}, {book.year}", ""]
    for para in book.opening:
        op += wrap(para) + [""]
    op += [book.acts[0]]
    op += [""] * (ROWS - 1 - len(op)) + ["PRESS FIRE"]
    opening = add_screen(texts, op)

    endings = []
    for e in book.endings.values():
        lines = [RULE_LINE, e.title, RULE_LINE] + wrap(e.text) + [RULE_LINE]
        lines += [""] * (ROWS - 1 - len(lines)) + ["RESET: READ AGAIN"]
        endings.append(add_screen(texts, lines))

    # ---------------------------------------------------------- groups
    gnames = list(book.groups) + ["TALK"]
    grow = " ".join(gnames)
    if len(enc(grow)) + 2 > WIDTH:
        raise PackError(f"the group names take more than a line: {grow}")
    gstart, gpos, glist = [], [], []
    col = 0
    for g in gnames:
        gpos.append(col)
        col += len(enc(g)) + 1
    for g in book.groups:
        gstart.append(len(glist))
        glist += [wi(x) for x in book.groups[g]]
    talk = [texts.add(enc(t).ljust(11), end=False) for t in TALK]
    rule_row = texts.add(row(RULE_LINE), end=False)
    fire_row = texts.add(row("----- FIRE: READ ON -----"[:WIDTH]), end=False)
    who_row = texts.add(row("FIRE: TALK TO THEM"), end=False)

    # ---------------------------------------------------------- the book slice
    data.append("BkTop")
    for k, v in winfo.items():
        data += asm_list(f"W_{k}", v)
    data += asm_list("ActTx", acts)
    data += asm_list("ActRow", actrows)
    data += asm_list("EndScr", endings)
    data += asm_list("TalkTx", talk)
    data += asm_list("GrStart", gstart + [len(glist)])
    data += asm_list("GrPos", gpos + [col])
    data += asm_list("GrWords", glist)
    data.append("GrRow")
    data += asm_bytes(row(" " + grow))
    data.append(f"StartHeld")
    held = [0] * ((nw + 7) // 8)
    for x in book.start:
        held[wi(x) >> 3] |= 1 << (wi(x) & 7)
    data += asm_bytes(bytes(held))

    # ---------------------------------------------------------- equates
    equ.append("; Made by tools/cart.py from " + str(book.path) + ". Do not edit.")
    equ.append(f"NWORDS  = {nw}")
    equ.append(f"HELDLEN = {len(held)}")
    equ.append(f"NWIT    = {len(wids)}")
    equ.append(f"NACTS   = {len(book.acts)}")
    equ.append(f"NGROUPS = {len(book.groups)}")
    equ.append(f"GR_TALK = {len(book.groups)}")
    equ.append(f"NRULES  = {gid}")
    equ.append(f"RMAX    = {rmax}")
    equ.append(f"TX_OPEN = {opening}")
    equ.append(f"TX_PLACE = {place}")
    equ.append(f"TX_RULE = {rule_row}")
    equ.append(f"TX_FIRE = {fire_row}")
    equ.append(f"TX_WHO  = {who_row}")
    equ.append(f"TX_LINE0 = {line_ids[0]}")
    for name, a, size in layout:
        equ.append(f"{name:8s}= ${a:04X}             ; {size} bytes")
    for f, b in fbit.items():
        equ.append(f"; flag {f} = ${b:02X}")

    # ---------------------------------------------------------- slices
    out = []
    n = first_slice
    out.append(f"SL_BOOK = {n}")
    out.append(f"        org {n} * $800")
    out.append("        rorg $F000")
    out += data
    book_slice = n
    n += 1
    wslices = []
    for wid, (w, rank, first, bits, cols, klist, pool, tpool) in zip(wids, per):
        wslices.append(n)
        out.append(f"; {w.name}")
        out.append(f"        org {n} * $800")
        out.append("        rorg $F000")
        blobs = {"K_RANK": bytes(rank), "K_FIRST": bytes(first), "K_BITS": bytes(bits),
                 "K_LIST": bytes(klist), "P_POOL": bytes(pool), "T_POOL": bytes(tpool)}
        for k, v in cols.items():
            blobs["R_" + k] = bytes(v)
        for name, a, size in layout:
            b = blobs[name]
            out.append(f"        ; {name}")
            out += asm_bytes(b.ljust(size, b"\xFF"))
        n += 1
    tslices, tplace = texts.pack(n)
    for lines in tslices:
        out.append(f"        org {n} * $800")
        out.append("        rorg $F000")
        out += lines
        n += 1
    # the text table goes back in the book slice: emitted as equates-free data there
    n_t = len(texts.items)
    tab = (asm_list("TxtSl", [tplace[i][0] for i in range(n_t)])
           + asm_list("TxtLo", [f"<{tplace[i][1]}" for i in range(n_t)])
           + asm_list("TxtHi", [f">{tplace[i][1]}" for i in range(n_t)]))
    out[3:3] = tab
    equ.append(f"SL_WIT0 = {wslices[0]}")
    equ.append(f"SL_END  = {n}            ; the first slice after the book")
    return equ, words, out, {"texts": len(texts.items), "slices": n - first_slice,
                             "rmax": rmax, "flags": fbit, "book_slice": book_slice}


def main(argv):
    if len(argv) != 4:
        print(__doc__.strip())
        return 2
    book = load_book(argv[1])
    out = Path(argv[2])
    out.mkdir(parents=True, exist_ok=True)
    try:
        equ, words, slices, info = build(book, int(argv[3]))
    except PackError as e:
        print(f"cart.py: {e}")
        return 1
    (out / "book_equ.inc").write_text("\n".join(equ) + "\n")
    (out / "book_words.inc").write_text("\n".join(words) + "\n")
    (out / "book_slices.inc").write_text("\n".join(slices) + "\n")
    print(f"cart.py: {book.title}: {info['texts']} texts, {info['slices']} slices, "
          f"{info['rmax']} rules at most a witness")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
