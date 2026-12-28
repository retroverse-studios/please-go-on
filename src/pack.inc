; The report of the case, in slice SL_PACK, for code.inc: tools/report.py
; (pack) makes the same one. message.inc makes it a QR code's message.
;
; The log (log.inc) has the turning points. How many bits
; they take is counted. If that is too many the gaps are left out; then trust
; moves of one witness are put together, the oldest first; then the longest
; sentences lose their words; and last, sentences that changed only trust are
; put together like trust. Then it is written, to RAM_QR.
PK_MOST = 95                    ; bytes of the report there is room for, with its check
PK_BITS = 8*(PK_MOST-1)
PK_FIRST = 8+2+1+6+8*NWIT       ; the bits before the turning points

        SUBROUTINE
PackWork
        ldx QST
        lda INTIM
        bmi .out
        cpx #QS_TEXT
        bcs .hop
        cmp PkNeed-QS_INIT,x
        bcc .out
        jsr .do
        jmp PackWork
.hop    lda #SL_MESS
        jmp PkHop
.out    rts
.do     lda PkHi-QS_INIT,x
        pha
        lda PkLo-QS_INIT,x
        pha
        rts
PkNeed  .byte 6, 32, 22, 26, 36, 20       ; the timer ticks for a piece of each kind: tests/reports.py measures them
PkLo    .byte <(PkInit-1), <(PkCount-1), <(PkMerge-1), <(PkShort-1), <(PkTop-1), <(PkRecs-1)
PkHi    .byte >(PkInit-1), >(PkCount-1), >(PkMerge-1), >(PkShort-1), >(PkTop-1), >(PkRecs-1)

; ---------------------------------------------------------------- how long
        SUBROUTINE
PkInit  jsr PkHead0
        ldy #LH_N
        jsr RamRd
        sta PNUM
        sta PLIVE
        lda #0
        sta PGAPS
        sta PTOT+1
        sta PGAPB
        sta PGAPB+1
        sta QI
        lda #PK_FIRST
        sta PTOT
        inc QST                 ; QS_COUNT
        rts

PkHead0 lda #<LH                ; rp and X on the log's counts
        sta rp
        lda #>LH
        sta rp+1
        ldx #RAM_LOG
        rts

; PkCount: a turning point's bits, and its gap's. After the last, the gaps go
; in if they add up and there is room.
        SUBROUTINE
PkCount lda QI
        cmp PNUM
        beq .end
        jsr PkRec
        ldy #LR_GAP
        jsr PkGet
        ldx #3                  ; three bits, and three more for each seven
.g      cmp #7
        bcc .add
        sbc #7
        inx
        inx
        inx
        bne .g
.add    txa
        clc
        adc PGAPB
        sta PGAPB
        bcc .c
        inc PGAPB+1
.c      jsr PkCost
        clc
        adc PTOT
        sta PTOT
        bcc .d
        inc PTOT+1
.d      inc QI
        rts
.end    jsr PkHead0
        ldy #LH_LOST
        jsr RamRd
        bne .out
        lda PTOT
        clc
        adc PGAPB
        pha
        lda PTOT+1
        adc PGAPB+1
        tax
        pla
        jsr PkOver
        bcs .out
        inc PGAPS
.out    lda #0
        jmp PkPair0             ; QS_MERGE

; PkOver: carry set if XA bits, or PLIVE turning points, are too many. PkFull: if PTOT bits are.
PkOver  ldy PLIVE
        cpy #64
        bcs PkRts
PkOver2 cpx #>(PK_BITS+1)
        bcc PkRts
        bne PkRts
        cmp #<(PK_BITS+1)
PkRts   rts
PkFull  lda PTOT
        ldx PTOT+1
        jmp PkOver2

; PkRec: rp and PBANK on turning point A. PkGet: A = its byte Y. PkSet: the other way.
PkRec   jsr PkLogAt
        stx PBANK
        rts
PkGet   ldx PBANK
        jmp RamRd
PkSet   ldx PBANK
        jmp RamWr

; PkCost: A = the bits of the turning point at rp, without its gap.
        SUBROUTINE
PkCost  ldy #LR_KIND
        jsr PkGet
        cmp #2
        bcc .words
        beq .two
        lda #12
        rts
.two    lda #7
        rts
.words  tax
        lda #9
        cpx #0
        beq .s
        lda #4
.s      sta PCOST
        ldy #LR_LEN
        jsr PkGet
        sta PNW
.w      lda PNW
        clc
        adc #LR_WORDS-1
        tay
        jsr PkGet
        jsr PkCodeOf
        tya
        clc
        adc PCOST
        sta PCOST
        dec PNW
        bne .w
        lda PCOST
        rts

; PkCodeOf: word A's bits, from the top of A, and in Y how many.
PkCodeOf
        tay
        ldx lsel                ; the shelf's item is the open book
        lda PkCodeLo,x
        sta dptr
        lda PkCodeHi,x
        sta dptr+1
        lda (dptr),y
        ldy PkShortN,x
        cmp #$80
        bcc .got
        ldy PkLongN,x
.got    rts

; ---------------------------------------------------------------- made to fit
; PkPair0: begin putting together, mode A.
        SUBROUTINE
PkPair0 sta PMODE
        lda #0
        sta QI
        lda #$FF
        ldx #NWIT-1
.p      sta PPEND,x
        dex
        bpl .p
        lda #QS_MERGE
        sta QST
        rts

; PkMerge: a turning point. If it can be put together with the witness's one before, it is.
        SUBROUTINE
PkMerge lda PTOT
        ldx PTOT+1
        ldy PGAPS               ; (if the gaps went in, all is well)
        bne .fits
        jsr PkOver
        bcs .over
.fits   lda #QS_HEAD
        sta QST
        rts
.over   lda QI
        cmp PNUM
        bne .do
        ldx #QS_SHORT           ; the end. Then the longest sentences
        lda PMODE
        beq .set
        ldx #QS_HEAD            ; (never: tools/report.py, pack)
.set    stx QST
        lda #0
        sta QI
        lda #8
        sta PLONG
        rts
.do     jsr PkRec
        inc QI
        ldy #LR_KIND
        jsr PkGet
        cmp #$FF
        beq .out
        sta PKIND
        ldy #LR_WIT
        jsr PkGet
        sta PWHO
        lda PKIND
        beq .small
        cmp #3
        bcc .trust
.small  lda PMODE
        beq .stop
        ldy #LR_SMALL
        jsr PkGet
        bne .trust
.stop   ldx PWHO                ; what this one changed depends on trust: nothing goes over it
        lda #$FF
        sta PPEND,x
.out    rts
.trust  ldx PWHO
        lda PPEND,x
        cmp #$FF
        beq .keep
        jsr PkRec               ; the one before is gone,
        jsr PkLess
        lda #$FF
        ldy #LR_KIND
        jsr PkSet
        dec PLIVE
        lda QI
        sec
        sbc #1
        jsr PkRec               ; and this one says what trust came to
        jsr PkLess
        lda #2
        ldy #LR_KIND
        jsr PkSet
        lda #7
        jsr PkMore
.keep   ldx PWHO
        lda QI
        sec
        sbc #1
        sta PPEND,x
        rts

; PkLess: PTOT less the bits of the one at rp. PkMore: PTOT and A more.
PkLess  jsr PkCost
        sta PCOST
        lda PTOT
        sec
        sbc PCOST
        sta PTOT
        bcs .r
        dec PTOT+1
.r      rts
PkMore  clc
        adc PTOT
        sta PTOT
        bcc .r
        inc PTOT+1
        rts

; PkShort: a turning point. If it is a sentence of PLONG words, it loses them.
        SUBROUTINE
PkShort jsr PkFull
        bcs .over
        lda #1                  ; it fits, unless there are too many turning points
        jmp PkPair0
.over   lda QI
        cmp PNUM
        bne .do
        lda #0
        sta QI
        dec PLONG
        bne .out
        lda #1
        jmp PkPair0
.do     jsr PkRec
        inc QI
        ldy #LR_KIND
        jsr PkGet
        cmp #0
        bne .out
        ldy #LR_LEN
        jsr PkGet
        cmp PLONG
        bne .out
        jsr PkLess
        lda #3
        ldy #LR_KIND
        jsr PkSet
        lda #12
        jmp PkMore
.out    rts

; ---------------------------------------------------------------- written
; PkBits: the top Y bits of A to the report. PkByte: all eight.
        SUBROUTINE
PkByte  ldy #8
PkBits  sta QT
        sty QT2
.b      asl QT
        rol PKACC
        bcc .n
        lda PKJ                 ; eight, and the 1 has come out: a byte
        inc PKJ
        jsr PkRep
        lda PKACC
        jsr RamWr
        lda #1
        sta PKACC
.n      dec QT2
        bne .b
        rts

; PkRep: rp, X and Y on byte A of the report, for RamRd and RamWr.
PkRep   sta rp
        lda #>$F000
        sta rp+1
        ldx #RAM_QR
        ldy #0
        rts

; PkTop: the edition, the book, whether there are gaps, how many turning points, and the sentences said to each.
        SUBROUTINE
PkTop   lda #0
        sta PKJ
        sta QI
        sta PSUB
        lda #1
        sta PKACC
        lda #PK_EDITION
        jsr PkByte
        lda lsel
        lsr
        ror
        ror
        ldy #2
        jsr PkBits
        lda PGAPS
        lsr
        ror
        ldy #1
        jsr PkBits
        lda PLIVE
        asl
        asl
        ldy #6
        jsr PkBits
        ldy #0
.a      sty PWI
        jsr PkHead0
        lda PWI
        clc
        adc #LH_ASKED
        tay
        jsr RamRd
        jsr PkByte
        ldy PWI
        iny
        cpy #NWIT
        bne .a
        inc QST                 ; QS_RECS
        rts

; PkRecs: a piece of a turning point: three bits of its gap, what it is, or a word of it.
        SUBROUTINE
PkRecs  lda QI
        cmp PNUM
        bne .rec
        jmp PkEnd
.rec    jsr PkRec
        ldx PSUB
        beq .open
        dex
        beq .gap
        dex
        beq .what
        jmp .word
.next   lda #0
        sta PSUB
        inc QI
        rts
.open   ldy #LR_KIND            ; which it is
        jsr PkGet
        cmp #$FF
        beq .next
        sta PKIND
        ldy #LR_GAP
        jsr PkGet
        sta PGAP
        inc PSUB
        lda PGAPS
        bne .out
        inc PSUB
.out    rts
.gap    lda PGAP
        cmp #7
        bcc .last
        sbc #7
        sta PGAP
        lda #$E0
        bne .three
.last   inc PSUB
        asl
        asl
        asl
        asl
        asl
.three  ldy #3
        jmp PkBits
.what   inc PSUB
        ldy #LR_WIT
        jsr PkGet
        sta PWHO
        lda PKIND               ; the kind and the witness
        asl
        asl
        ora PWHO
        asl
        asl
        asl
        asl
        ldy #4
        jsr PkBits
        ldy #0
        sty PWI
        ldy #LR_LEN
        sty PNW
        lda PKIND
        beq .many
        cmp #2
        bcc .one
        beq .trust
        lda QI                  ; the rule, and the reply
        jsr PkRec
        ldy #LR_RULE
        jsr PkGet
        asl
        asl
        ldy #6
        jsr PkBits
        jmp .reply
.trust  lda QI
        jsr PkRec
        ldy #LR_TRUST
        jsr PkGet
        asl
        asl
        asl
        asl
        asl
        ldy #3
        jsr PkBits
        jmp .next
.one    lda #1
        sta PNW
        rts
.many   lda QI
        jsr PkRec
        ldy #LR_LEN
        jsr PkGet
        sta PNW
        sec
        sbc #1
        asl
        asl
        asl
        asl
        asl
        ldy #3
        jmp PkBits
.word   lda PWI
        clc
        adc #LR_WORDS
        tay
        jsr PkGet
        jsr PkCodeOf
        jsr PkBits
        inc PWI
        lda PWI
        cmp PNW
        bne .out2
        lda PKIND
        beq .reply
        jmp .next
.reply  lda QI
        jsr PkRec
        ldy #LR_REPLY
        jsr PkGet
        lsr
        ror
        ror
        ldy #2
        jsr PkBits
        jmp .next
.out2   rts

; PkEnd: noughts to the end of a byte. Then the letters are counted, and the message is begun.
        SUBROUTINE
PkEnd   lda PKACC
        cmp #1
        beq .full
        lda #0
        ldy #1
        jsr PkBits
        jmp PkEnd
.full   lda PKJ                 ; the check goes here. So many bytes and it make
        sta PKEND               ; four letters for every three, and two or three for what is over
        clc
        adc #1
        ldx #2                  ; the # and the game's letter
        sec
.three  sbc #3
        bcc .over
        inx
        inx
        inx
        inx
        bcs .three
.over   adc #3                  ; (carry clear) 0, 1 or 2 over
        beq .len
        inx
        inx
        cmp #2
        bcc .len
        inx
.len    stx PKLEN
        lda #PK_CHECK
        sta PKSUM
        lda #0
        sta QI
        sta PKJ
        sta PKBITS
        lda #$40                ; the mark of a piece of any letters, before their count
        sta PKCAR
        inc QST                 ; QS_TEXT
        rts

        LOG_AT PkLogAt
        PK_CODES_TABLE

        ECHO "the report:", [$F7F9 - *]d, "bytes free"
        ds [$F7F9 - *], $FF
PkHop   sta curslice            ; to slice A: the three slices of the code's page have this at one address
        sta $3F
        jmp PackWork
        SUBROUTINE              ; (the next file starts its own labels)
