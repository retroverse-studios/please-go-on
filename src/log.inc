; The log of a case, in slice SL_COMPOSE: what the report will hold is noted
; as the case goes, in RAM banks of its own (code_zp.inc), and the report's
; own screen. Slice 0 calls these with FarCall:
;
;   LogNew    a book is opened: nothing noted yet
;   LogUnit   phase EP_LOG: a sentence has had its reply, so count it, and
;             note it if anything is different after it
;
; tools/report.py's Log is this one in Python, and tests/reports.py plays
; them side by side.

        SUBROUTINE
LogNew  jsr LogHead
        ldy #LH_LAST+NWIT-1
.l      lda #$FF
        cpy #LH_LAST
        bcs .w
        lda #0
.w      jsr RamWr
        dey
        bpl .l
        jmp FarRet

; LogHead: rp and X on the log's counts, for RamRd and RamWr.
LogHead lda #<LH
        sta rp
        lda #>LH
        sta rp+1
        ldx #RAM_LOG
        rts

LOG_TICKS = 30                  ; tests/reports.py measures it
        SUBROUTINE
LogUnit TIME_LEFT LOG_TICKS
        bcs .go
        jmp FarRet
.go     lda #EP_JOB
        sta phase
        jsr LogHead
        lda wid                 ; one more for this witness
        clc
        adc #LH_ASKED
        tay
        jsr LogInc

        lda #0
        sta lgKind
        sta lgSmall
        ldy rule                ; what is different?
        iny
        beq .words              ; ($FF: nothing fitted)
        lda evts
        and #EV_END
        ora nnew
        bne .turn
        lda flags
        cmp goff
        bne .turn
        lda act
        cmp goff+1
        bne .turn
        ldx wid
        lda trust,x
        cmp ppos
        beq .none
        inc lgSmall             ; trust alone. By the rule,
        dey
        WREAD R_TDEL
        cmp #0
        bne .turn
        WREAD R_TTO
        cmp #0
        bpl .turn
        dec lgSmall
.words  ldx wid                 ; or by a word that warms or cools
        lda trust,x
        cmp ppos
        beq .none
        lda #1                  ; K_BITS: calm,
        bcs .bit
        asl                     ; or hard
.bit    sta lgBit
        inc lgKind
        ldx #0
.find   stx lgI
        ldy sent,x
        sty lgWord
        WREAD K_BITS
        and lgBit
        bne .turn
        ldx lgI
        inx
        cpx slen
        bne .find

.none   jsr LogHead             ; nothing changed
        ldy #LH_GAP
        jsr LogInc
        bcc .far
        ldy #LH_LOST            ; more than a byte can count
        jsr RamWr
.far    jmp FarRet

.turn   jsr LogHead
        ldy #LH_N
        jsr RamRd
        sta lgN
        cmp #LG_BANK            ; half full: trust goes with the trust before it
        bcc .new
        lda lgKind
        ora lgSmall
        beq .new
        lda wid
        clc
        adc #LH_LAST
        tay
        jsr RamRd
        cmp #$FF
        beq .new
        jsr LogAt
        ldy #LR_KIND
        jsr RamRd
        cmp #0
        bne .old
        ldy #LR_SMALL
        jsr RamRd
        beq .new
.old    lda #2
        ldy #LR_KIND
        jsr RamWr
        jsr LogTrust
        jsr LogHead
        lda #1
        ldy #LH_LOST
        jsr RamWr
        jmp .gap

.new    lda lgN                 ; a new one
        cmp #LG_MOST
        bcc .room               ; (there always is: tools/report.py, Log)
        jmp FarRet
.room
        jsr LogAt
        lda lgKind
        ldy #LR_KIND
        jsr RamWr
        lda wid
        iny
        jsr RamWr
        lda lgReply
        ldy #LR_REPLY
        jsr RamWr
        lda rule
        iny
        jsr RamWr
        jsr LogTrust
        lda lgSmall
        iny
        jsr RamWr
        lda lgKind
        beq .sent
        lda lgWord              ; the one word
        ldy #LR_WORDS
        jsr RamWr
        lda #1
        bne .len
.sent   ldy slen
.w      dey
        lda sent,y
        sty lgI
        pha
        tya
        clc
        adc #LR_WORDS
        tay
        pla
        jsr RamWr
        ldy lgI
        bne .w
        lda slen
.len    ldy #LR_LEN
        jsr RamWr
        jsr LogHead
        ldy #LH_GAP
        jsr RamRd
        pha
        lda lgN
        jsr LogAt
        pla
        ldy #LR_GAP
        jsr RamWr
        jsr LogHead
        lda wid
        clc
        adc #LH_LAST
        tay
        lda lgN
        jsr RamWr
        ldy #LH_N
        clc
        adc #1
        jsr RamWr
.gap    lda #0
        ldy #LH_GAP
        jsr RamWr
        jmp FarRet

LogTrust
        stx lgBank
        ldx wid
        lda trust,x
        ldx lgBank
        ldy #LR_TRUST
        jmp RamWr

; LogInc: one more at (rp),Y. Carry set if it is 255 already, and it stays.
LogInc  jsr RamRd
        cmp #255
        bcs .max
        adc #1
        jsr RamWr
.max    rts

        LOG_AT LogAt

; ---------------------------------------------------------------- the report's screen
; CNote: the numbers, put over the end of the book's rows of words, one a
; unit. wr counts them.
        SUBROUTINE
CNote   jsr LogHead
        lda #0
        sta tmp+1
        ldy wr
        beq .sum
        dey
        beq .few
        dey
        beq .turns
        tya                     ; a witness's: 1 to 4
        clc
        adc #LH_ASKED-1
        tay
        jsr RamRd
        jmp .show
.turns  ldy #LH_N
        jsr RamRd
        jmp .show
.few    jsr CCntPage            ; the fewest this ending could be reached in
        ldx #RAM_WRK
        ldy #C_ENDING
        jsr RamRd
        sta tmp
        lda lsel                ; (the shelf's item is the open book too)
        asl
        asl
        adc tmp
        tax
        lda Fewest-1,x
        jmp .show
.sum    ldy #LH_ASKED+NWIT-1
        sty tmp
        lda #0
.s      ldy tmp
        sta g1
        jsr RamRd
        clc
        adc g1
        bcc .c
        inc tmp+1
.c      dec tmp
        ldy tmp
        cpy #LH_ASKED
        bcs .s
        ldy tmp+1               ; 999 at most
        cpy #3
        bcc .show
        cmp #<999
        bcc .show
        lda #<999
.show   sta tmp
        ldy wr
        lda NoteRow,y
        pha
        jsr CRowPtr
        ldy #21                 ; three figures, no 0 in front
        ldx #0
        stx g2
        jsr .digit
        inx
        jsr .digit
        lda tmp
        ora #"0"
        ldx #RAM_SCR
        jsr RamWr
        pla
        tax
        jsr CDirty
        inc wr
        lda wr
        cmp #3+NWIT
        bcc .more
        lda #0
        sta wr
        lda #T_NOTE
        jmp Did
.more   sec
        jmp FarRet
.digit  lda #"0"
        sta g1
.d      lda tmp
        sec
        sbc NoteTen,x
        pha
        lda tmp+1
        sbc #0
        bcc .put
        sta tmp+1
        pla
        sta tmp
        inc g1
        inc g2
        bne .d
.put    pla
        lda g2
        beq .skip
        lda g1
        stx rq
        ldx #RAM_SCR
        jsr RamWr
        ldx rq
.skip   iny
        rts
NoteTen .byte 100, 10
NoteRow .byte 2, 3, 4, 6, 7, 8, 9
        FEWEST_TABLE
        SUBROUTINE              ; (the kit's fixed slice starts its own labels)
