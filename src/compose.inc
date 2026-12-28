; The rows the screen code makes itself: the open group's words, the
; groups, the four rows of words, the sentence, and the cursor. In slice
; SL_COMPOSE, because slice 0 is full.

; CompUnit: the rows the game makes itself, a unit at a time. Called with
; FarCall from ComposeUnit in game.inc, once the row queue is empty; returns
; carry set if it did something.
        SUBROUTINE
CompUnit
        TIME_LEFT 35            ; 31, and 3 for a round of units with nothing to do
        bcs .go
        clc
        jmp FarRet
.go     lda todo
        lsr
        bcc .1
        jmp CList
.1      lsr
        bcc .2
        jmp CGroups
.2      lsr
        bcc .3
        jmp CWRows
.3      lsr
        bcc .4
        jmp CSent
.4      lsr
        bcc .5
        jmp CSClr
.5      lsr
        bcc .6
        jmp CCursor
.6      jmp CNote               ; the report's numbers (log.inc)

; The open group's words.
CList   lda grp
        cmp #GR_TALK
        bne .w
        lda #4
        bne .n
.w      jsr GroupList
.n      sta gn
        lda #T_LIST
        jmp Did

; The groups, with the open one between < and >.
CGroups lda #ROW_GROUPS
        jsr CRowPtr
        lda #<GrRow
        sta dptr
        lda #>GrRow
        sta dptr+1
        lda bsl
        ldx #24
        jsr CopyIn
        ldx #ROW_GROUPS
        jsr CDirty
        lda #ROW_RULE           ; the rule above, with arrows over the open group
        jsr CRowPtr
        lda #"-"
        ldx #24
        jsr RamFill
        ldy grp
        BREAD GrPos             ; a space, an arrow over each letter, a space
        sta tmp
        iny
        BREAD GrPos
        sta tmp+1
        ldx #RAM_SCR
        ldy tmp
        lda #" "
        jsr RamWr
.a      iny
        cpy tmp+1
        bcs .b
        lda #"#"
        jsr RamWr
        bne .a
.b      cpy #24
        bcs .c
        lda #" "
        jsr RamWr
.c
        ldx #ROW_RULE
        jsr CDirty
        lda #T_GROUPS
        jmp Did

; The words: four rows of two, a row a unit. wr counts the rows.
        SUBROUTINE
CWRows  lda wr
        clc
        adc #ROW_WORDS
        tax
        jsr CDirty
        txa
        jsr CRowPtr
        lda #" "
        ldx #24
        jsr RamFill
        lda wr                  ; the row's first word
        asl
        sta tmp
        lda gcur
        and #$F8
        ora tmp
        jsr CWord
        lda wr
        clc
        adc #ROW_WORDS
        jsr CRowPtr
        lda wr
        asl
        sta tmp
        lda gcur
        and #$F8
        ora tmp
        ora #1
        ldy #13
        jsr CWordY
        lda wr                  ; an arrow at the right: more words above, or below
        bne .a3
        lda gcur
        cmp #8
        bcc .arr
        lda #"@"
        bne .put
.a3     cmp #3
        bne .arr
        lda gcur
        ora #7
        clc
        adc #1                  ; the next page's first word
        cmp gn
        bcs .arr
        lda #"#"
.put    pha
        lda wr
        clc
        adc #ROW_WORDS
        jsr CRowPtr
        pla
        ldy #23
        ldx #RAM_SCR
        jsr RamWr
.arr    inc wr
        lda wr
        cmp #4
        bcc .more
        lda #0
        sta wr
        lda #T_WROWS
        jmp Did
.more   sec
        jmp FarRet

; CWord: entry A of the open group at column 1 of word row wr (CWordY:
; column Y). Nothing if the group has no such entry.
        SUBROUTINE
CWord   ldy #1
CWordY  cmp gn
        bcs .x
        sty tmp
        ldx grp
        cpx #GR_TALK
        beq .talk
        clc                     ; a word: its number from the list
        adc #C_GROUP
        tay
        jsr CCntPage
        ldx #RAM_WRK
        jsr RamRd
        pha
        jsr .row
        pla
        ldy tmp
        jmp CCopyWord
.talk   tay                     ; a TALK command: its text
        BREAD TalkTx
        tay
        BREAD TxtSl
        pha
        BREAD TxtHi
        pha
        BREAD TxtLo
        sta dptr
        pla
        sta dptr+1
        jsr .row
        lda rp
        clc
        adc tmp
        sta rp
        pla
        ldx #11
        jmp CopyIn
.row    lda wr
        clc
        adc #ROW_WORDS
        jmp CRowPtr
.x      rts

; The sentence: > and its words and a cursor. When it is wider than the
; line, the first words go and the > becomes a <. A word a unit.
        SUBROUTINE
CSent   lda phase               ; it uses the engine's variables
        beq .ok
        clc
        jmp FarRet
.ok     lda cw
        cmp #$FF
        beq .start
        cmp slen
        bcs .end
        lda #ROW_SENT           ; a word, and a space after it
        jsr CRowPtr
        ldx cw
        lda sent,x
        ldy ccol
        jsr CCopyWord
        sec
        adc ccol                ; and one for the space after it
        sta ccol
        inc cw
        sec
        jmp FarRet
.end    lda #ROW_SENT           ; the cursor: after the last word, or after the >
        jsr CRowPtr
        ldy ccol
        cpy #1
        beq .c1
        dey
.c1     lda #"_"
        ldx #RAM_SCR
        jsr RamWr
        ldx #ROW_SENT
        jsr CDirty
        lda #$FF
        sta cw
        lda #T_SENT
        jmp Did
.start  ldx #0                  ; how wide: > and each word with the space or cursor after it
        lda #1
        sta tmp
.w      cpx slen
        beq .wide
        jsr LenOf
        sec
        adc tmp
        sta tmp
        inx
        bne .w
.wide   ldx #0                  ; drop words from the front until it fits
.drop   lda tmp
        cmp #25
        bcc .fit
        jsr LenOf
        clc
        adc #1
        eor #$FF
        sec
        adc tmp
        sta tmp
        inx
        bne .drop
.fit    stx cw
        lda #ROW_SENT
        jsr CRowPtr
        lda #" "
        ldx #24
        jsr RamFill
        lda #">"
        ldx cw
        beq .p
        lda #"<"
.p      ldy #0
        ldx #RAM_SCR
        jsr RamWr
        lda #1
        sta ccol
        sec
        jmp FarRet

; LenOf: A = the width of the sentence's word X. Keeps X.
LenOf   ldy sent,x
        lda #<WordLen
        sta dptr
        lda #>WordLen
        sta dptr+1
        stx tmp+1
        ldx bsl
        jsr RdByte
        ldx tmp+1
        rts

; The sentence row cleared: > and a cursor.
        SUBROUTINE
CSClr   lda #ROW_SENT
        jsr CRowPtr
        lda #" "
        ldx #24
        jsr RamFill
        ldy #0
        lda #">"
        ldx #RAM_SCR
        jsr RamWr
        iny
        lda #"_"
        jsr RamWr
        ldx #ROW_SENT
        jsr CDirty
        lda #$FF
        sta cw
        lda #T_SCLR
        jmp Did

; The cursor: a dot beside the chosen line or word.
        SUBROUTINE
CCursor lda scr
        cmp #S_WHO
        bne .talk
        lda wid                 ; the witnesses from row 3, then a gap and the shelf
        cmp #NWIT
        adc #3
        bne .row
.talk   cmp #S_TALK
        bne .hide
        lda gcur
        and #1
        beq .l
        lda #48
.l      clc
        adc #1
        sta tmp
        lda gcur
        and #7
        lsr
        clc
        adc #ROW_WORDS
        jmp .rowc
.row    ldx #1
        stx tmp
.rowc   sta tmp+1               ; picture row: 6 x the text row, + 2
        asl
        adc tmp+1
        asl
        adc #2
        tay
        lda tmp
        jsr SetCursor
        jmp .done
.hide   lda #$FF
        sta cur
.done   lda #T_CURSOR
Did     eor #$FF                ; this job is done
        and todo
        sta todo
        sec
        jmp FarRet


; CCopyWord: word A's cells to (rp)+Y in RAM_SCR. Returns its width in A.
CCopyWord
        pha
        tya
        clc
        adc rp                  ; a row's 32 bytes never cross a page
        sta rp
        pla
        tay
        WDREAD WordLen
        sta g1
        WDREAD WordHi
        pha
        WDREAD WordLo
        sta dptr
        pla
        sta dptr+1
        ldx g1
        lda bsl
        jsr CopyIn
        lda g1
        rts

; CCntPage: rp at the counter page of RAM_WRK.
CCntPage
        lda #<CNT
        sta rp
        lda #>CNT
        sta rp+1
        rts

; CRowPtr: rp at screen row A.
CRowPtr tax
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

; CDirty: mark row X to be painted.
        SUBROUTINE
CDirty  cpx #8
        bcs .hi
        lda CBits,x
        ora dirty
        sta dirty
        rts
.hi     lda CBits-8,x
        ora dirty+1
        sta dirty+1
        rts

CBits   .byte $01,$02,$04,$08,$10,$20,$40,$80
