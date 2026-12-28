; The library, in slice SL_LIB: the title, the shelf and the date spin.
; docs/01-spec.md, "The shelf" and "The date spin".
;
; Slice 0 calls these with FarCall:
;
;   LibTitle  power on: the title page
;   LibShelf  to the shelf: from the title, RESET, the list of witnesses,
;             or an ending, which marks the book solved
;   LibIn     once a frame on these screens: the stick, and the spin.
;             Carry set: the chosen book's date has landed, so open it
;             (slice 0 then runs NewGame on bsl)
;   LibStep   a unit of drawing. Carry set if it did something
;
; A screen here is a whole picture, copied from ROM a piece at a time
; (tools/art.py makes them), and then rows of text over it, written into
; the screen's RAM and painted as every other row is. The library uses the
; case's sentence and words held for its own variables (game_zp.inc): no
; book is open while it runs.

L_HEAD          = $01           ; ltodo: row 0, the shelf's heading
L_ARROW         = $02           ; row 1, an arrow over the chosen item
L_MARKS         = $04           ; row 9, a star under each book solved
L_INFO0         = $08           ; rows 10 to 12: the chosen item's three rows
L_INFO1         = $10
L_INFO2         = $20
C_SOLVED        = $E0           ; RAM_WRK's counter page: a bit a book solved. NewGame leaves it be
SPIN_WAIT       = 45            ; frames the year stays once it has landed

; ---------------------------------------------------------------- entries
        SUBROUTINE
LibTitle
        jsr LReset
        jsr LCnt                ; nothing solved, nothing ended
        lda #0
        sta lsel
        ldx #RAM_WRK
        ldy #C_SOLVED
        jsr RamWr
        ldy #C_ENDING
        jsr RamWr
        lda #S_TITLE
        sta scr
        ldx #ART_TITLE
        ldy #ART_SHELF
        jsr LArt
        jmp FarRet

LibShelf
        jsr ShelfGo
        jmp FarRet

; ShelfGo: to the shelf, with the arrow on the book that was open. If that
; book has just ended, it is marked solved.
        SUBROUTINE
ShelfGo jsr LReset
        ldx #NBOOKS-1
.f      lda BookSl,x
        cmp bsl
        beq .got
        dex
        bpl .f
        bmi .go                 ; no book yet
.got    stx lsel
        stx tmp
        jsr LCnt
        ldx #RAM_WRK
        ldy #C_ENDING
        jsr RamRd
        beq .go
        lda #0                  ; marked once
        jsr RamWr
        ldy #C_SOLVED
        jsr RamRd
        ldy tmp
        ora LBits,y
        ldy #C_SOLVED
        jsr RamWr
.go     lda #S_SHELF
        sta scr
        ldx #ART_SHELF
        ldy #ART_SPIN
        jsr LArt
        lda #L_HEAD|L_ARROW|L_MARKS|L_INFO0|L_INFO1|L_INFO2
        sta ltodo
        rts

; SpinGo: the chosen book. The year rolls back from the librarian's 1966,
; or forward to a book after it (BookFwd). A book of 1966 has nothing to
; roll: the year shows, and lands at once.
        SUBROUTINE
SpinGo  jsr LReset
        lda #S_SPIN
        sta scr
        ldx #ART_SPIN
        ldy #ART_END
        jsr LArt
        lda #L_INFO0|L_INFO1    ; its title and place, under the counter
        sta ltodo
        lda #LIB_YRLO
        sta lyr
        lda #LIB_YRHI
        sta lyr+1
        lda #0
        sta lsub
        ldx lsel
        lda BookRemLo,x
        sta lrem
        lda BookRemHi,x
        sta lrem+1
        lda #SPIN_WAIT
        sta lwait
        lda lrem
        ora lrem+1
        bne .roll
        lda #SN_ACT
        jsr LTune
.roll   lda #$FF                ; no digit drawn yet
        ldx #3
.d      sta ldrawn,x
        dex
        bpl .d
        rts

; ---------------------------------------------------------------- input
        SUBROUTINE
LibIn   lda lart                ; nothing until the picture is in
        cmp lend
        bne .no
        lda scr
        cmp #S_SPIN
        beq LSpin
        cmp #S_SHELF
        beq .shelf
        bit btnNew              ; the title: fire for the shelf
        bpl .no
        jsr ShelfGo
.no     clc
        jmp FarRet

.shelf  lda joyNew              ; left and right along the shelf
        and #$C0
        beq .fire
        asl
        bcc .left
        ldx lsel
        inx
        cpx #NITEMS
        bcc .set
        ldx #0
        beq .set
.left   ldx lsel
        dex
        bpl .set
        ldx #NITEMS-1
.set    stx lsel
        jsr LRows               ; the shelf in its colour
        lda ltodo
        ora #L_ARROW|L_INFO0|L_INFO1|L_INFO2
        sta ltodo
        jsr LTick
        jmp .no
.fire   bit btnNew
        bpl .no
        lda lsel                ; a book, or one not written yet
        cmp #NBOOKS
        bcc .open
        lda #SN_BUZZ
        jsr LTune
        jmp .no
.open   jsr SpinGo
        jmp .no

; LSpin: a frame of the date spin. Each frame rolls a sixteenth of what is
; left, 23 rows at most (just under a year), so it slows as it lands.
        SUBROUTINE
LSpin   lda lrem
        ora lrem+1
        bne .roll
        bit btnNew              ; landed: fire, or the wait, opens the book
        bmi .open
        dec lwait
        bne .no
.open   ldx lsel
        lda BookSl,x
        sta bsl
        lda #0
        sta ltodo
        sec
        jmp FarRet
.no     clc
        jmp FarRet

.roll   bit btnNew              ; fire: land at once
        bpl .step
        ldx lsel
        lda BookYrLo,x
        sta lyr
        lda BookYrHi,x
        sta lyr+1
        lda #0
        sta lsub
        sta lrem
        sta lrem+1
        beq .land
.step   lda lrem+1
        bne .max
        lda lrem
        lsr
        lsr
        lsr
        lsr
        cmp #23
        bcs .max
        adc #1
        bne .st
.max    lda #23
.st     sta tmp
        lda lrem
        sec
        sbc tmp
        sta lrem
        lda lrem+1
        sbc #0
        sta lrem+1
        ldx lsel
        lda BookFwd,x
        bne .fwd
        lda lsub
        sec
        sbc tmp
        bcs .same
        adc #24                 ; past a year: one year back
        sta lsub
        sed
        lda lyr
        sec
        sbc #1
        sta lyr
        lda lyr+1
        sbc #0
        jmp .year
.fwd    lda lsub                ; forward: the same, the other way
        clc
        adc tmp
        cmp #24
        bcc .same
        sbc #24                 ; past a year: one year on
        sta lsub
        sed
        lda lyr
        clc
        adc #1
        sta lyr
        lda lyr+1
        adc #0
.year   sta lyr+1
        cld
        jsr LClick
        jmp .chk
.same   sta lsub
.chk    lda lrem
        ora lrem+1
        beq .land
        jmp .no
.land   jsr LRows               ; from the librarian's green to the book's colour
        lda #SN_ACT
        jsr LTune
        jmp .no

; ---------------------------------------------------------------- units
        SUBROUTINE
LibStep lda lart
        cmp lend
        beq .rows
        TIME_LEFT 28            ; a piece of the picture: 40 bytes, about 21 ticks
        bcc .none
        ldx lart
        ldy ArtCol,x
        lda ColWLo,y
        clc
        adc ArtY,x
        sta wp
        lda ColWHi,y
        adc #0
        sta wp+1
        lda ArtLo,x
        sta dptr
        lda ArtHi,x
        sta dptr+1
        ldy ArtSl,x
        lda ArtN,x
        inc lart
        tax
        tya
        jsr Blit
        lda lart                ; the last piece: out of the dark
        cmp lend
        bne .piece
        jsr LRows
.piece
        sec
        jmp FarRet
.none   clc
        jmp FarRet
.rows   lda ltodo               ; then the rows of text
        beq .digits
        TIME_LEFT 18            ; a row: about 14 ticks
        bcc .none
        jmp LRow
.digits lda scr
        cmp #S_SPIN
        bne .none
        jmp LDigit

; LRow: the first row still to write.
        SUBROUTINE
LRow    lda ltodo
        lsr
        bcc .1
        lda #<HeadTx            ; the heading
        ldy #>HeadTx
        ldx #0
        jsr LCopy
        lda #L_HEAD
        jmp LDone
.1      lsr
        bcc .2
        lda #1                  ; the arrow
        jsr LRowPtr
        lda #" "
        ldx #24
        jsr RamFill
        ldx lsel
        ldy ItemCell,x
        lda #"#"
        ldx #RAM_SCR
        jsr RamWr
        ldx #1
        jsr LDirty
        lda #L_ARROW
        jmp LDone
.2      lsr
        bcc .3
        jsr LCnt                ; the stars
        ldx #RAM_WRK
        ldy #C_SOLVED
        jsr RamRd
        sta tmp
        lda #9
        jsr LRowPtr
        lda #" "
        ldx #24
        jsr RamFill
        ldx #0
.m      lsr tmp
        bcc .mn
        stx tmp+1
        ldy ItemCell,x
        lda #"*"
        ldx #RAM_SCR
        jsr RamWr
        ldx tmp+1
.mn     inx
        cpx #NBOOKS
        bne .m
        ldx #9
        jsr LDirty
        lda #L_MARKS
        jmp LDone
.3      ldx #0                  ; the chosen item's rows: which of the three?
.k      lsr
        bcs .info
        inx
        bne .k
.info   stx tmp
        lda lsel
        asl
        adc lsel
        adc tmp
        tay                     ; its row in ItemTx
        lda InfoLo,y
        pha
        lda InfoHi,y
        tay
        lda tmp
        clc
        adc #10
        tax
        pla
        jsr LCopy
        ldx tmp
        lda LInfoBit,x
LDone   eor #$FF                ; that row is done
        and ltodo
        sta ltodo
        sec
        jmp FarRet

; LDigit: a digit of the counter whose place in its strip has moved, drawn
; again. A digit rolls with the one below it only while that one shows 9.
        SUBROUTINE
LDigit  lda lsub
        sta tmp+1               ; the roll
        ldx #0                  ; units first
.d      txa
        lsr
        tay
        lda lyr,y
        bcc .lo                 ; tens and thousands: the high half
        lsr
        lsr
        lsr
        lsr
.lo     and #$0F
        sta tmp                 ; the digit
        asl
        asl
        asl
        sta g1
        asl
        adc g1                  ; 24 rows a digit
        adc tmp+1
        cmp ldrawn,x
        bne .draw
        lda tmp
        cmp #9
        beq .n
        lda #0
        sta tmp+1
.n      inx
        cpx #4
        bne .d
.no     clc
        jmp FarRet

.draw   pha
        TIME_LEFT 36            ; two runs of 24: 32 ticks, and 3 for a round of idle units
        pla
        bcc .no
        sta ldrawn,x
        eor #$FF                ; the strips are stored bottom up: start at 240 - place
        sec
        adc #240
        sta tmp
        txa                     ; units at the right
        eor #3
        asl
        adc #SPIN_COL
        sta tmp+1
        lda #<StripL
        ldy #>StripL
        jsr .run
        inc tmp+1
        lda #<StripR
        ldy #>StripR
        jsr .run
        sec
        jmp FarRet

.run    clc                     ; 24 rows of strip A,Y from tmp into column tmp+1
        adc tmp
        sta dptr
        tya
        adc #0
        sta dptr+1
        ldy tmp+1
        lda ColWLo,y
        clc
        adc #79-SPIN_TOP-23
        sta wp
        lda ColWHi,y
        adc #0
        sta wp+1
        lda #STRIP_SL
        ldx #24
        jmp Blit

; ---------------------------------------------------------------- helpers
; LReset: no book's work left over: the engine, the printing, the rows,
; the sounds.
LReset  lda #0
        sta phase
        sta todo
        sta dirty
        sta dirty+1
        sta evts
        sta fast
        sta snd
        sta sndt
        sta AUDV1
        lda qtail
        sta qhead
        lda rqt
        sta rqh
        lda #24
        sta pcol
        lda #$FF
        sta drow
        sta cur
        sta hold
        rts

; LRows: the colours of the library's screen: the shelf's by its item, the
; date's by its book and whether it has landed.
        SUBROUTINE
LRows   ldx scr
        lda #ROWS_SHELF
        cpx #S_SHELF
        beq .item
        lda #0                  ; the title's
        bcc .put
        lda #ROWS_ROLL
        ldx lrem
        bne .item
        ldx lrem+1
        bne .item
        lda #ROWS_LAND
.item   clc
        adc lsel
.put    ora #$80                ; as the kit's ROWS
        sta nextroom
        rts

; LArt: copy pieces X to Y-1 of the pictures; no rows to write yet. In the
; dark, so that the old picture is not seen being covered.
LArt    stx lart
        sty lend
        ROWS ROWS_DARK
        lda #0
        sta ltodo
        rts

; LCopy: row X of the screen from the 24 cells at A (low), Y (high) here.
LCopy   sta dptr
        sty dptr+1
        txa
        pha
        jsr LRowPtr
        lda #SL_LIB
        ldx #24
        jsr CopyIn
        pla
        tax
; LDirty: mark row X to be painted.
        SUBROUTINE
LDirty  cpx #8
        bcs .hi
        lda LBits,x
        ora dirty
        sta dirty
        rts
.hi     lda LBits-8,x
        ora dirty+1
        sta dirty+1
        rts

; LRowPtr: rp at screen row A.
LRowPtr tax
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

; LCnt: rp at the counter page of RAM_WRK.
LCnt    lda #<CNT
        sta rp
        lda #>CNT
        sta rp+1
        rts

; LTune: tune A on channel 1, from the next frame (Sounds, in slice 0).
LTune   sec
        sbc #4
        sta snd
        lda #1
        sta sndt
        rts

; LClick: the counter's tick. LTick: the stick's, as slice 0's Tick.
LClick  lda #8
        sta AUDC0
        lda #2
        sta AUDF0
        lda #5
        bne LSnd0
LTick   lda #4
        sta AUDC0
        lda #20
        sta AUDF0
        lda #3
LSnd0   sta AUDV0
        lda #2
        sta click
        rts

LBits   .byte $01,$02,$04,$08,$10,$20,$40,$80
LInfoBit .byte L_INFO0,L_INFO1,L_INFO2

        include "lib_books.inc"
        include "art.inc"

; Where each item's rows start in ItemTx.
InfoLo
N       SET 0
        REPEAT NITEMS*3
        .byte <(ItemTx + N*24)
N       SET N+1
        REPEND
InfoHi
N       SET 0
        REPEAT NITEMS*3
        .byte >(ItemTx + N*24)
N       SET N+1
        REPEND
