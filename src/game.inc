; The screens, in slice 0: the kit's room 0. docs/01-spec.md, "Screens" and
; "Controls".
;
; The screen is kept in RAM as 13 rows of 24 cells (RAM_SCR), and painted
; onto the picture a pair of cells at a time, row by row, wherever a row is
; marked dirty. Everything that changes the screen changes the RAM and
; marks the row. The work is in units (kit/KIT.md, "Work in units"):
;
;   RowUnit      a row from a text of the book, or a blank one
;   ComposeUnit  the rows made here: the sentence, the groups, the words
;   EngUnit      the engine, in its own slice
;   PrintUnit    the next pair of a line the engine wrote, at teletype speed
;   LibUnit      the library's pictures and rows, in its own slice (lib.inc)
;   PaintUnit    the next pair of a dirty row onto the picture

S_OPEN          = 0
S_WHO           = 1
S_TALK          = 2
S_ENDWAIT       = 3             ; talking, and the case is over: fire to read on
S_END           = 4
S_BOOT          = 5             ; the case is being set up
S_TITLE         = 6             ; the library's screens, lib.inc: the title page
S_SHELF         = 7             ; the shelf
S_SPIN          = 8             ; the date spinning back to a book's year
S_NOTE          = 9             ; after an ending: the report of the case

T_LIST          = $01           ; ComposeUnit's jobs, in todo
T_GROUPS        = $02
T_WROWS         = $04
T_SENT          = $08
T_SCLR          = $10
T_CURSOR        = $20
T_NOTE          = $40

PAIR_FRAMES     = 6             ; frames between pairs of letters: 20 a second
SAY_HOLD        = 40            ; frames fire is held to say the sentence
ROW_SENT        = 6
ROW_RULE        = 7             ; a rule, with arrows over the open group
ROW_GROUPS      = 8
ROW_WORDS       = 9

cw              = wpos          ; composing the sentence: the next word, $FF to start
ccol            = lc            ; and the column. Both the engine's, which is idle then
RQ              = $C0           ; the row queue, in the counter page of RAM_WRK: 8 of 4 bytes

; ---------------------------------------------------------------- start
        SUBROUTINE
GmInit  FAR LibTitle, SL_LIB    ; power on: the title page
        rts

; NewGame: the open book (bsl) from the start. The counters and the
; screen's state now; the words and trust on the next frame (InBoot), for time.
NewGame jsr CntPage             ; the counters, the witnesses met, the ending
        lda #0
        ldx #C_GROUP
        jsr RamFillW
        FAR LogNew, SL_COMPOSE  ; and what the report will hold
        lda #S_BOOT
        sta scr
        lda #0
        sta flags
        sta phase
        sta qhead
        sta qtail
        sta lopen
        sta dirty
        sta dirty+1
        sta rqh
        sta rqt
        sta todo
        sta snd
        sta sndt
        sta AUDV0
        sta AUDV1
        sta evts
        sta slen
        sta grp
        sta gcur
        sta wid
        sta fast
        sta pwait
        sta rpt
        lda #1
        sta act
        sta talkrow
        lda #24                 ; no line printing
        sta pcol
        lda #$FF
        sta drow
        sta cw
        lda #$FF
        sta hold
        rts

        SUBROUTINE
InBoot  ldy #HELDLEN-1          ; the starting words
.h      BREAD StartHeld
        sta held,y
        dey
        bpl .h
        ldy #NWIT-1             ; and trust
.t      BREAD W_TRUST0
        sta trust,y
        dey
        bpl .t

GoOpen  lda #S_OPEN
        sta scr
        lda #$FF
        sta cur
        lda #0
        ldx #TX_OPEN
        ldy #13
        jmp PushRows

GoWho   lda #S_WHO
        sta scr
        lda #0
        ldx #TX_PLACE
        ldy #1
        jsr PushRows
        ldy act
        dey
        BREAD ActRow
        tax
        lda #1
        ldy #1
        jsr PushRows
        lda #2
        ldx #$FF
        ldy #1
        jsr PushRows
        lda #3                  ; the witnesses, a gap, and the way back to the shelf
        ldx #TX_LINE0
        ldy #NWIT+2
        jsr PushRows
        lda #5+NWIT
        ldx #$FF
        ldy #7-NWIT
        jsr PushRows
        lda #12
        ldx #TX_WHO
        ldy #1
        jsr PushRows
        lda #T_CURSOR
        sta todo
        rts

        SUBROUTINE
GoTalk  lda #S_TALK
        sta scr
        ldy wid
        BREAD W_NAMETX
        tax
        lda #0
        ldy #1
        jsr PushRows
        lda #1                  ; the rest blank: the game makes the rule and below
        ldx #$FF
        ldy #12
        jsr PushRows
        lda #0
        sta slen
        sta gcur
        lda #1
        sta talkrow
        lda #24
        sta pcol
        lda qtail               ; nothing left over to print
        sta qhead
        lda #T_LIST|T_GROUPS|T_WROWS|T_SCLR|T_CURSOR
        sta todo
        lda #$FF                ; the press that chose them is not a pick
        sta hold
        FAR EngGreet, SL_ENGINE
        rts

GoEnd   lda #S_END
        sta scr
        lda #$FF
        sta cur
        jsr CntPage
        ldy #C_ENDING
        ldx #RAM_WRK
        jsr RamRd
        tay
        dey
        BREAD EndScr
        tax
        lda #0
        ldy #13
        jmp PushRows

; GoNote: the report of the case that has just ended. Its rows are the
; book's, and the numbers go over them (CNote, log.inc).
GoNote  lda #S_NOTE
        sta scr
        lda #T_NOTE
        sta todo
        lda #0
        sta wr
        ldx #TX_NOTE
        ldy #13
        bne PushRows

; PushRows: rows A to A+Y-1 from texts X, X+1, ... ($FF: blank rows).
        SUBROUTINE
PushRows
        sta tmp
        stx tmp+1
        tya
        pha
        jsr CntPage
        lda rqt
        asl
        asl
        clc
        adc #RQ
        tay
        ldx #RAM_WRK
        lda tmp
        jsr RamWr
        iny
        lda tmp+1
        jsr RamWr
        iny
        pla
        jsr RamWr
        lda rqt
        clc
        adc #1
        and #7
        sta rqt
        rts

; ---------------------------------------------------------------- the frame
; GmWork: twice a frame, A = 0 the first time.
        SUBROUTINE
GmWork  cmp #0
        bne .units
        lda SWCHB               ; the left difficulty switch: A flicker, B scanlines
        and #$40
        sta flicker
        jsr Sounds
        lda pwait
        beq .in
        dec pwait
.in     jsr Input
.units  jsr RowUnit
        bcs .units
        jsr ComposeUnit
        bcs .units
        jsr EngUnit
        jsr PrintUnit
        bcs .units
        jsr LibUnit
        bcs .units
        jsr PaintUnit
        bcs .units
        rts

; ---------------------------------------------------------------- input
        SUBROUTINE
Input   lda btnNew              ; RESET: back to the shelf
        lsr
        bcc .nr
        jmp GoShelf
.nr     ldx scr
        lda InLo,x
        sta tmp
        lda InHi,x
        sta tmp+1
        jmp (tmp)

InLo    .byte <InOpen, <InWho, <InTalk, <InTalk, <InEnd, <InBoot, <InLib, <InLib, <InLib, <InNote
InHi    .byte >InOpen, >InWho, >InTalk, >InTalk, >InEnd, >InBoot, >InLib, >InLib, >InLib, >InNote

InOpen  lda rqh                 ; once the page is up, fire
        cmp rqt
        bne .x
        bit btnNew
        bpl .x
        jmp GoWho
.x      rts

        SUBROUTINE
InWho   lda rqh
        cmp rqt
        bne .x
        bit btnNew
        bpl .ud
        lda wid                 ; a witness, or the last line: back to the shelf
        cmp #NWIT
        bcc .talk
        jmp GoShelf
.talk   jmp GoTalk
.ud     lda joyNew
        and #$10                ; up
        beq .nu
        dec wid
        bpl .c
        lda #NWIT
        sta wid
        bpl .c
.nu     lda joyNew
        and #$20                ; down
        beq .x
        inc wid
        lda wid
        cmp #NWIT+1
        bcc .c
        lda #0
        sta wid
.c      lda todo
        ora #T_CURSOR
        sta todo
        jsr Tick
.x      rts

        SUBROUTINE
InEnd   lda rqh                 ; once the page is up, fire: the report
        cmp rqt
        bne .x
        bit btnNew
        bpl .x
        jmp GoNote
.x      rts

InNote  lda todo                ; the report: once its numbers are in, fire goes to the shelf,
        bne .n
        bit btnNew
        bmi GoShelf
        bit joyNew              ; and right to its code, a room of its own (code.inc)
        bpl .n
        sta QST                 ; A is 0
        sta QI
        lda #ROOM_CODE
        sta room
.n      rts

; GoShelf: to the library's shelf (lib.inc), from RESET, the list of
; witnesses or an ending.
GoShelf FAR LibShelf, SL_LIB
        rts

; InLib: the library's screens take the stick in their own slice. Carry
; set: a book has been chosen and its year has come round, so open it.
        SUBROUTINE
InLib   FAR LibIn, SL_LIB
        bcc .x
        jmp NewGame
.x      rts

; LibUnit: on the library's screens, its pictures and rows. Before its
; own gates it looks over the spin's four digits, about 6 ticks, so it
; starts only with time for that.
        SUBROUTINE
LibUnit lda scr
        cmp #S_TITLE
        bcc .x
        cmp #S_NOTE
        bcs .no
        TIME_LEFT 8
        bcc .x
        FAR LibStep, SL_LIB
.x      rts
.no     clc
        rts

        SUBROUTINE
InTalk  lda phase               ; busy while the engine works or lines print
        bne .busy
        lda qhead
        cmp qtail
        bne .busy
        lda pcol                ; 24: no line printing, nor scrolling
        cmp #24
        bne .busy
        lda rqh
        cmp rqt
        bne .busy
        lda evts                ; a sentence's reply has all printed
        bpl .idle
        jsr Done
.idle   lda #0
        sta fast
        lda scr
        cmp #S_ENDWAIT
        bne .talk
        bit btnNew
        bpl .x
        jmp GoEnd
.busy   bit btnNew              ; fire prints the rest at once
        bpl .x
        lda #1
        sta fast
        lda #$FF                ; and is not the start of a press
        sta hold
.x      rts

.talk   lda btnNew              ; SELECT: take back the last word
        and #$02
        beq .nsel
        jmp TakeBack
.nsel   lda joyNew
        and #$C0                ; left or right: another group
        beq .ud
        asl
        bcc .left
        inc grp
        lda grp
        cmp #NGROUPS+1
        bcc .g
        lda #0
        sta grp
        beq .g
.left   dec grp
        bpl .g
        lda #NGROUPS
        sta grp
.g      lda #0
        sta gcur
        lda todo
        ora #T_LIST|T_GROUPS|T_WROWS|T_CURSOR
        sta todo
        jmp Tick

.ud     lda joy                 ; up and down, repeating while held
        and #$30
        beq .norpt
        inc rpt
        lda joyNew
        and #$30
        bne .move
        lda rpt
        cmp #18
        bcc .fire
        lda frame
        and #3
        bne .fire
.move   lda joy
        and #$10
        beq .down
        lda gcur
        beq .fire
        dec gcur
        jmp .moved
.down   ldx gcur
        inx
        cpx gn
        bcs .fire
        stx gcur
.moved  lda gcur                ; a new page of words when it crosses eight
        and #7
        cmp #7
        beq .page
        cmp #0
        bne .cur
.page   lda todo
        ora #T_WROWS
        sta todo
.cur    lda todo
        ora #T_CURSOR
        sta todo
        jsr Tick
        jmp .fire
.norpt  sta rpt

.fire   bit btn                 ; fire: a press picks, a long hold says
        bpl .up
        lda hold
        cmp #$FF
        beq .y
        inc hold
        lda hold
        cmp #SAY_HOLD
        bne .y
        lda #$FF
        sta hold
        jmp Say
.up     lda hold
        beq .y
        cmp #SAY_HOLD
        lda #0
        sta hold
        bcs .y
        jmp Pick
.y      rts

; Pick: the chosen word into the sentence, or a TALK command.
        SUBROUTINE
Pick    lda grp
        cmp #GR_TALK
        bne .word
        lda gcur
        beq Say
        cmp #2
        bcc TakeBack
        beq .again
        jmp GoWho               ; GOODBYE
.again  lda #0                  ; START AGAIN
        sta slen
        beq SentTodo
.word   lda slen
        cmp #8
        bcs Buzz
        lda gcur
        clc
        adc #C_GROUP
        tay
        jsr CntPage
        ldx #RAM_WRK
        jsr RamRd
        ldx slen
        sta sent,x
        inc slen
        jsr Tick
SentTodo
        lda #$FF                ; the sentence row, made again from its start
        sta cw
        lda todo
        ora #T_SENT
        sta todo
        rts

TakeBack
        lda slen
        beq Buzz
        dec slen
        jmp SentTodo

Buzz    lda #SN_BUZZ
        jmp Play

; Say: the sentence to the witness.
Say     lda slen
        beq Buzz
        lda todo
        ora #T_SCLR
        and #$FF-T_SENT
        sta todo
        lda #SN_BELL
        jsr Play
        FAR EngSay, SL_ENGINE
        rts

; Done: the reply to a sentence has printed. The sounds, a fresh sentence,
; the words again (some may be new), and the end of the case.
        SUBROUTINE
Done    lda #0
        sta slen
        jsr SentTodo
        lda todo
        ora #T_LIST|T_WROWS|T_CURSOR
        sta todo
        lda evts
        ldx #0
        stx evts
        lsr
        bcc .nn
        pha
        lda #SN_CHIME
        jsr Play
        pla
.nn     lsr
        bcc .nw
        pha
        lda #SN_WARM
        jsr Play
        pla
.nw     lsr
        bcc .nc
        pha
        lda #SN_COOL
        jsr Play
        pla
.nc     lsr
        bcc .na
        pha
        lda #SN_ACT
        jsr Play
        pla
.na     lsr
        bcc .x
        lda #SN_END
        jsr Play
        lda #S_ENDWAIT
        sta scr
        lda #$FF
        sta cur
        ldx #ROW_GROUPS         ; grey now, as the words will be
        jsr Dirty
        lda #ROW_RULE
        ldx #TX_FIRE
        ldy #1
        jmp PushRows
.x      rts

; ---------------------------------------------------------------- units
; Each returns carry set if it did something, so the round starts again.

; RowUnit: one row from the queue.
        SUBROUTINE
RowUnit lda rqh
        cmp rqt
        beq .none
        TIME_LEFT 28
        bcs .go
.none   clc
        rts
.go     jsr CntPage
        lda rqh
        asl
        asl
        adc #RQ
        sta tmp+1               ; the entry
        tay
        ldx #RAM_WRK
        jsr RamRd
        pha                     ; its row
        iny
        jsr RamRd               ; its text
        cmp #$FF
        bne .text
        pla
        pha
        jsr RowPtr
        lda #" "
        ldx #24
        jsr RamFill
        jmp .next
.text   tay
        BREAD TxtSl
        sta tmp                 ; the slice
        BREAD TxtHi
        pha
        BREAD TxtLo
        sta dptr
        pla
        sta dptr+1
        pla                     ; the row
        pha
        jsr RowPtr
        lda tmp
        ldx #24
        jsr CopyIn
.next   pla
        tax
        jsr Dirty
        jsr CntPage             ; the entry moves on, or is done
        ldy tmp+1
        ldx #RAM_WRK
        jsr RamRd
        clc
        adc #1
        jsr RamWr
        iny
        jsr RamRd
        cmp #$FF
        beq .blank
        adc #1
        jsr RamWr
.blank  iny
        jsr RamRd
        sec
        sbc #1
        jsr RamWr
        bne .more
        lda rqh
        clc
        adc #1
        and #7
        sta rqh
.more   sec
        rts

; ComposeUnit: in its own slice (compose.inc).
        SUBROUTINE
ComposeUnit
        lda rqh                 ; once the row queue is empty
        cmp rqt
        bne .none
        lda todo
        beq .none
        FAR CompUnit, SL_COMPOSE
        rts
.none   clc
        rts

; EngUnit: the engine, while it has work and the timer has room.
        SUBROUTINE
EngUnit lda phase
        beq .x
        cmp #EP_LOG
        beq .log
        FAR EngStep, SL_ENGINE
.x      rts
.log    FAR LogUnit, SL_COMPOSE
        rts

; PrintUnit: the next pair of the line being printed, or the start of the
; next line on the queue. A full talk area scrolls up a row first.
        SUBROUTINE
PrintUnit
        lda rqh
        cmp rqt
        bne .none
        lda pcol
        cmp #24
        bcc .line
        bne .scroll             ; 25-29: scrolling
        lda qhead               ; a new line?
        cmp qtail
        beq .none
        lda talkrow
        cmp #6
        bcc .begin
        lda #25                 ; the talk area is full: scroll it first
        sta pcol
.scroll TIME_LEFT 20
        bcc .none
        jmp Scroll
.begin  TIME_LEFT 14            ; whose words they are, and so the row's colour
        bcc .none
        ldx #0
        stx pcol
        lda qhead
        jsr QPtr
        ldy #AT_VOICE
        ldx #RAM_SCR
        jsr RamRd
        pha
        lda talkrow
        jsr RowPtr
        pla
        ldy #AT_VOICE
        ldx #RAM_SCR
        jsr RamWr
        ldx talkrow
        FARX ColRow, KIT_FAR
        sec
        rts
.line   lda fast
        bne .now
        lda pwait
        bne .none
.now    TIME_LEFT 20            ; 16, and a round of units with nothing to do is 3 more
        bcs .go
.none   clc
        rts
.go     lda qhead               ; the pair, from the queue's line to the screen's row
        jsr QPtr
        ldy pcol
        ldx #RAM_SCR
        jsr RamRd
        sta tmp
        iny
        jsr RamRd
        sta tmp+1
        lda talkrow
        jsr RowPtr
        ldy pcol
        ldx #RAM_SCR
        lda tmp
        jsr RamWr
        iny
        lda tmp+1
        jsr RamWr
        ldx talkrow
        ldy pcol
        jsr PaintPair
        lda tmp                 ; a click, unless both are spaces
        cmp #" "
        bne .loud
        lda tmp+1
        cmp #" "
        beq .quiet
.loud   jsr Click
        lda #PAIR_FRAMES
        sta pwait
.quiet  inc pcol
        inc pcol
        lda pcol
        cmp #24
        bcc .y
        lda qhead
        clc
        adc #1
        and #15
        sta qhead
        inc talkrow
.y      sec
        rts

; Scroll: the talk rows 2-5 up to 1-4, and row 5 blank: a row a unit,
; while pcol counts 25 to 29.
        SUBROUTINE
Scroll  lda pcol
        sec
        sbc #24                 ; the row to copy into, 1-5
        sta tmp
        cmp #5
        beq .blank
        jsr RowPtr
        lda rp
        sta rq
        lda rp+1
        sta rq+1
        lda tmp
        clc
        adc #1
        jsr RowPtr
        lda #RAM_SCR
        sta g1
        ldx #AT_VOICE+1         ; and whose words they are
        jsr XCopy
        ldx tmp
        jsr Dirty
        inc pcol
        sec
        rts
.blank  jsr RowPtr
        lda #" "
        ldx #24
        jsr RamFill
        ldx #5
        jsr Dirty
        dec talkrow
        lda #24
        sta pcol
        sec
        rts

; PaintUnit: the next pair of a dirty row onto the picture.
        SUBROUTINE
PaintUnit
        TIME_LEFT 11            ; finding a row, then a pair: about 8 ticks
        bcc .none
        lda drow
        bpl .go
        ldx #0                  ; the first dirty row
        lda dirty
        bne .find
        ldx #8
        lda dirty+1
        beq .none
.find   lsr
        bcs .got
        inx
        bne .find
.got    stx drow
        lda #0
        sta dcol
        lda Bits,x              ; no longer dirty
        cpx #8
        bcc .lo
        lda Bits-8,x
        eor #$FF
        and dirty+1
        sta dirty+1
        jmp .col
.lo     eor #$FF
        and dirty
        sta dirty
.col    ldx drow                ; its colour first, then its pairs
        FARX ColRow, KIT_FAR
        sec
        rts
.none   clc
        rts
.go     ldx drow
        ldy dcol
        jsr PaintPair
        inc dcol
        inc dcol
        lda dcol
        cmp #24
        bcc .y
        lda #$FF
        sta drow
.y      sec
        rts

; ---------------------------------------------------------------- sound
; Channel 0: the teletype's clicks and the word blips. Channel 1: tunes from
; SndTab, four bytes a note (AUDC, AUDF, AUDV, frames), ended by frames 0.

SN_CHIME        = 1
SN_WARM         = SN_CHIME+12
SN_COOL         = SN_WARM+12
SN_ACT          = SN_COOL+12
SN_END          = SN_ACT+16
SN_BELL         = SN_END+20
SN_BUZZ         = SN_BELL+16

SndTab  .byte 0
        .byte 4,17,6,5, 4,14,6,10, 0,0,0,0                      ; a new word: A, high C
        .byte 12,19,4,6, 12,15,4,10, 0,0,0,0                    ; warmer: C, E
        .byte 12,15,4,6, 12,23,4,12, 0,0,0,0                    ; cooler: E, down
        .byte 4,19,5,8, 4,15,5,8, 4,14,6,16, 0,0,0,0            ; a new act: G, B, high C
        .byte 12,19,6,12, 12,15,6,12, 12,14,6,12, 4,14,6,30, 0,0,0,0     ; the end
        .byte 4,9,6,2, 4,9,4,4, 4,9,2,8, 0,0,0,0                ; said: a bell
        .byte 6,31,5,10, 0,0,0,0                                ; no: a buzz

        SUBROUTINE
Sounds  lda click
        beq .t
        dec click
        bne .t
        lda #0
        sta AUDV0
.t      lda sndt
        beq .x
        dec sndt
        bne .x
        lda snd
        clc
        adc #4
        sta snd
        bne Note
.x      rts

; Play: tune A on channel 1.
Play    sta snd
Note    ldx snd
        lda SndTab+3,x
        beq .off
        sta sndt
        lda SndTab,x
        sta AUDC1
        lda SndTab+1,x
        sta AUDF1
        lda SndTab+2,x
        sta AUDV1
        rts
.off    lda #0
        sta AUDV1
        sta snd
        rts

; Click: a teletype's key. Tick: a softer one, for the stick.
Click   lda #8
        sta AUDC0
        lda #2
        sta AUDF0
        lda #5
        sta AUDV0
        lda #2
        sta click
        rts
Tick    lda #4
        sta AUDC0
        lda #20
        sta AUDF0
        lda #3
        sta AUDV0
        lda #2
        sta click
        rts

; CntPage: rp at the counter page of RAM_WRK.
CntPage lda #<CNT
        sta rp
        lda #>CNT
        sta rp+1
        rts

; QPtr: rp at line A of the queue of lines, after the screen's 16 rows.
QPtr    ora #$10
; RowPtr: rp at screen row A.
RowPtr  tax                     ; $F000 + 32A
        lsr
        lsr
        lsr
        ora #$F0
        sta rp+1
        txa
        asl
        asl
        asl
        asl
        asl
        sta rp
        rts

; Dirty: mark row X to be painted.
        SUBROUTINE
Dirty   cpx #8
        bcs .hi
        lda Bits,x
        ora dirty
        sta dirty
        rts
.hi     lda Bits-8,x
        ora dirty+1
        sta dirty+1
        rts

Bits    .byte $01,$02,$04,$08,$10,$20,$40,$80
