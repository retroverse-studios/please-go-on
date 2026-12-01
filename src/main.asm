; PLEASE GO ON: a bookshelf of mysteries, told by ELIZA, for the Atari 2600.
; This build is The Dark Light on one cartridge: docs/01-spec.md, build steps
; 2 and 3. The shelf, the librarian and the workings come later.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices, with
; 1K banks of RAM. The game is the kit's room 0, in slice 0. The engine is
; in slice 1. The book is data in the slices after, packed by tools/cart.py.

        processor 6502

KIT_SCANLINES   = 1             ; a terminal's look, and no flicker
KIT_DISPLAY_SWITCH = 1          ; or the flicker picture, solid letters: the left difficulty switch
KIT_NO_MULTIPLY = 1             ; the game does not multiply
KIT_NO_CELLS    = 1             ; or shade squares

SLICES          = 64            ; 128K, as Many Worlds. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the game's screens
SL_ENGINE       = 1             ; the engine
SL_DATA         = SL_ENGINE     ; the kit's help pages: none, but it needs the labels
FIRST_BOOK      = 2             ; tools/cart.py packs the book from here
SL_COMPOSE      = SLICES - 2    ; the rows the screen code makes
SL_WORDS        = SLICES - 3    ; the book's words, as cells

RAM_SCR         = 1             ; RAM bank: the screen, and the lines waiting to print
RAM_WRK         = 2             ; RAM bank: the text being filled, and the counters

        include "kit_defs.inc"
        include "book_equ.inc"
        include "game_macros.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        IF ZPEND > $F4
            ECHO "the game's variables leave under 12 bytes for the stack:", ZPEND
            ERR
        ENDIF
        ECHO "zero page: the game's end at", ZPEND

        seg code

        org SL_MENU * $800
        rorg $F000
        include "game.inc"
        ECHO "slice 0, the screens:", [$F800 - *]d, "bytes free"

        org SL_ENGINE * $800
        rorg $F000
        include "engine.inc"
HelpLo                          ; the kit's HelpStep reads these. Nothing calls it here
HelpHi  .byte 0
        ECHO "slice 1, the engine:", [$F800 - *]d, "bytes free"

        include "book_slices.inc"

; The empty slices, up to the words'.
        org SL_END * $800
        rorg $F000
        ds (SL_WORDS - SL_END) * $800, $FF

        org SL_WORDS * $800
        rorg $F000
        include "book_words.inc"
        ECHO "slice", [SL_WORDS]d, "the words:", [$F800 - *]d, "bytes free"

        org SL_COMPOSE * $800
        rorg $F000
        include "compose.inc"
        ECHO "slice", [SL_COMPOSE]d, "the rows:", [$F800 - *]d, "bytes free"

        include "kit_fixed.inc"
