; The game's zero page: 86 bytes from ROOMZP to $F3. The kit's own are
; before ROOMZP. The multiply is left out (KIT_NO_MULTIPLY), so its pointers
; pSL to pDH are free, and named here for what the game uses them for.

dptr    = pSL                   ; 2: a pointer into a ROM slice, for RdByte
rp      = pSH                   ; 2: a pointer into cartridge RAM (the read half)
fptr    = pDL                   ; 2: FarCall's routine
rq      = pDH                   ; 2: a second RAM pointer, for RamCopy
rdtmp   = t0                    ; the helpers' scratch
farsave = mb                    ; FarCall's caller's slice

; ---------------------------------------------------------------- the case
held    ds HELDLEN              ; the words the player holds, a bit each
flags   ds 1                    ; the book's flags
trust   ds NWIT                 ; each witness's trust, 0-7
act     ds 1                    ; 1 or 2
wsl     ds 1                    ; the talking witness's slice: bsl + 1 + wid
bsl     ds 1                    ; the open book's slice: its texts' table, its words
lsel    ds 1                    ; the shelf's chosen item

; ---------------------------------------------------------------- the sentence
sent    ds 8                    ; word numbers
slen    ds 1
wid     ds 1                    ; the witness being talked to

; ---------------------------------------------------------------- the engine
phase   ds 1                    ; what the engine does next: EP_ in engine.inc. 0 idle
tnew    ds 1                    ; trust after the sentence's own words
gs      ds 2                    ; each gap's first word in the sentence (2 gaps at most)
ge      ds 2                    ; and the word after its last
jobs    ds 5                    ; texts to print: text numbers, or JOB_ECHO, JOB_NEW
njob    ds 1
nnew    ds 1                    ; how many words were just taught (in RAM at C_NEW)
; Choosing a rule, then filling its text: the two never at once, so the
; second block is laid over the first. Both are 13 bytes.
EngA
krank   ds 1                    ; the rank whose keywords are being looked for
ktok    ds 1                    ; and the word of the sentence the search is at
lpos    ds 1                    ; where in the keyword's list of rules. $FF: find the next keyword
rule    ds 1                    ; the rule being tried, this witness's number
ppos    ds 1                    ; the pattern's start in P_POOL
goff    ds 2                    ; matching: for each gap, the pattern after it
gne     ds 2                    ; and the parts of the pattern left after it
mne     ds 1                    ; the parts left
mpc     ds 1                    ; the part being matched
mj      ds 1                    ; the sentence's word being matched
mng     ds 1                    ; gaps open
mc      ds 1                    ; a part's count of words
EngAEnd
        org EngA
; filling a text into the buffer, then wrapping it into lines
tsl     ds 1                    ; the text's slice
tpos    ds 2                    ; and where the engine is in it
pw      ds 1                    ; a gap or list being filled: the next word
pend    ds 1                    ; and where it stops
pmode   ds 1                    ; $80 reflect, $90 the sentence, $A0 the new words. 0 none
tidy    ds 1                    ; not 0: tidy the text as engine.fill does
flen    ds 1                    ; the buffer's length
prev1   ds 1                    ; its last character
prev2   ds 1                    ; and the one before
wpos    ds 1                    ; wrapping: where in the buffer
lc      ds 1                    ; cells used on the line
wwidth  ds 1                    ; the line's width: 24, or 23 after a >
        ds 1
EngBEnd
        IF EngBEnd != EngAEnd
            ECHO "the engine's two blocks of zero page differ in size"
            ERR
        ENDIF
qtail   ds 1                    ; the next line of the queue to write, 0-15
lopen   ds 1                    ; not 0: a line is open at qtail
evts    ds 1                    ; what happened, for the sounds: EV_ in engine.inc

; ---------------------------------------------------------------- the screen
scr     ds 1                    ; which screen: S_ in game.inc
qhead   ds 1                    ; the next line of the queue to print
talkrow ds 1                    ; the talk row the printer is on, 1-6
pcol    ds 1                    ; and the column, 0-24. 24: no line printing
pwait   ds 1                    ; frames to the next pair
fast    ds 1                    ; not 0: print without waiting
dirty   ds 2                    ; a bit for each screen row to paint
drow    ds 1                    ; the row being painted. $FF none
dcol    ds 1                    ; and the next pair's column
grp     ds 1                    ; the open group of words
gcur    ds 1                    ; the chosen word in it
gn      ds 1                    ; how many words it shows
hold    ds 1                    ; frames fire has been held
rpt     ds 1                    ; the stick's repeat count
snd     ds 1                    ; channel 1: the sound playing, an index into SndTab. 0 none
sndt    ds 1                    ; and its frames left
click   ds 1                    ; channel 0: frames left of a click
tmp     ds 2
rqh     ds 1                    ; the row queue: the next entry to load
rqt     ds 1                    ; and the next free one
todo    ds 1                    ; rows to make: T_ in game.inc
wr      ds 1                    ; the word row being made, 0-3

; ---------------------------------------------------------------- the library
; The shelf, the title and the date spin (lib.inc) run with no book open, so
; they use the case's sentence and words held, which a book sets afresh.
lart    = sent                  ; the next piece of the picture to copy
lend    = sent+1                ; and the piece after the last
ltodo   = sent+2                ; rows of text still to write: L_ in lib.inc
lyr     = sent+3                ; the spin: the year on the counter, BCD, 2 bytes
lsub    = sent+5                ; and rows on from it toward the next year, 0-23
lrem    = sent+6                ; rows still to roll, 2 bytes
lwait   = held                  ; frames to wait once it has landed
ldrawn  = held+1                ; 4: each digit's place in its strip as drawn, $FF none
