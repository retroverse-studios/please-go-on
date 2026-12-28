; PLEASE GO ON: a bookshelf of mysteries, told by ELIZA, for the Atari 2600.
; This build has the title, the shelf, the date spin, and four books, The
; Dark Light, One Passenger Short, The Night Operator and Signs of Life,
; which is in signs: docs/01-spec.md, build steps 2 to 4.
; The librarian and the workings come later.
;
; Built on the lab kit (kit/KIT.md): a 3E cartridge of 2K ROM slices, with
; 1K banks of RAM. The game is the kit's room 0, in slice 0. The engine is
; in slice 1. The books are data in the slices after, packed by
; tools/cart.py; the open book's first slice is in bsl. The library's code
; is near the end, after its pictures (tools/art.py).

        processor 6502

KIT_SCANLINES   = 1             ; a terminal's look, and no flicker
KIT_DISPLAY_SWITCH = 1          ; or the flicker picture, solid letters: the left difficulty switch
KIT_NO_MULTIPLY = 1             ; the game does not multiply
KIT_NO_CELLS    = 1             ; or shade squares
KIT_NO_DOTS     = 1             ; or plot dots: its room is the font's glyphs
KIT_NO_HELP     = 1             ; or show the kit's help pages
KIT_ROW_COLOUR  = 1             ; every row of the picture has a colour of its own
KIT_ROW_RAM     = 3             ; in this RAM bank
KIT_KEEP_SELECT = 1             ; SELECT on the code's page must not start the cartridge again

SLICES          = 64            ; 128K, as Many Worlds. Each slice is 2K; the last is the kit's fixed slice
SL_MENU         = 0             ; room 0: the game's screens
SL_ENGINE       = 1             ; the engine
FIRST_BOOK      = 2             ; tools/cart.py packs the books from here (the Makefile says so too)
SL_COMPOSE      = SLICES - 2    ; the rows the screen code makes
SL_LIB          = SLICES - 3    ; the library: title, shelf, date spin
KIT_FAR         = SLICES - 6    ; the colours: the kit's part, the lists and ColRow
SL_CODE         = SLICES - 7    ; the report's QR code: its page and its kernel
SL_PACK         = SLICES - 8    ; the report, from the log,
SL_MESS         = SLICES - 9    ; and its message
SL_ART0         = SLICES - 5    ; tools/art.py packs the library's pictures from here (the Makefile too)

RAM_SCR         = 1             ; RAM bank: the screen, and the lines waiting to print
RAM_WRK         = 2             ; RAM bank: the text being filled, and the counters
                                ; and 4 to 6 the report's: code_zp.inc

        include "kit_defs.inc"
        include "book_equ.inc"
        include "send.inc"
        include "game_macros.inc"

        org ROOMZP
        include "game_zp.inc"
ZPEND
        include "code_zp.inc"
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
        ECHO "slice 1, the engine:", [$F800 - *]d, "bytes free"

        include "book_slices.inc"
        ECHO "the books: slices", [FIRST_BOOK]d, "to", [SL_END - 1]d

; The empty slices, up to the report's.
        IF SL_END > SL_MESS
            ECHO "the books run into the report's code"
            ERR
        ENDIF
        org SL_END * $800
        rorg $F000
        ds (SL_MESS - SL_END) * $800, $FF
        ECHO [SL_MESS - SL_END]d, "slices free"

        org SL_MESS * $800
        rorg $F000
        include "message.inc"

        org SL_PACK * $800
        rorg $F000
        include "pack.inc"

        org SL_CODE * $800
        rorg $F000
        include "code.inc"

        org KIT_FAR * $800
        rorg $F000
        include "kit_far.inc"
        include "rows.inc"
        include "colour.inc"
        ECHO "slice", [KIT_FAR]d, "the colours:", [$F800 - *]d, "bytes free"
        ds $F800 - *, $FF

        include "art_slices.inc"
        IF SL_ARTEND != SL_LIB
            ECHO "the library's pictures take", [SL_ARTEND - SL_ART0]d, "slices; main.asm has room for", [SL_LIB - SL_ART0]d
            ERR
        ENDIF

        org SL_LIB * $800
        rorg $F000
        include "lib.inc"
        ECHO "slice", [SL_LIB]d, "the library:", [$F800 - *]d, "bytes free"

        org SL_COMPOSE * $800
        rorg $F000
        include "compose.inc"
        include "log.inc"
        ECHO "slice", [SL_COMPOSE]d, "the rows:", [$F800 - *]d, "bytes free"

        include "kit_fixed.inc"
