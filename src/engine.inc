; The engine, in slice SL_ENGINE: docs/01-spec.md, "The engine", and
; tools/engine.py, which it must match letter for letter.
;
; The screen's code calls three routines here with FarCall:
;
;   EngSay    start on the sentence in sent and slen, said to witness wid
;   EngGreet  start on wid's greeting
;   EngStep   do what there is time for. phase is 0 when all is done
;
; The work is cut into units, each started only if the timer has room
; (kit/KIT.md, "Work in units"). A unit's phase picks it:
;
;   EP_KEYS    the trust change of the sentence's own words
;   EP_RULE    the next keyword, highest rank first, or one of its rules
;   EP_NONE    no rule fired: a nothing-fits reply
;   EP_APPLY   a rule fired: its reply and its effects
;   EP_LOG     what the sentence changed, noted for the report (log.inc, in another slice)
;   EP_JOB     the next text to print: the echo, the reply, the mood, new words, the act
;   EP_FILL    a piece of the text into the buffer, its gaps filled
;   EP_WRAP    a word of the buffer onto the queue of lines
;
; What comes out is lines on the queue in RAM, for the screen to print,
; and evts, saying what happened, for the sounds.

EP_KEYS         = 1
EP_RULE         = 2
EP_NONE         = 3
EP_APPLY        = 4
EP_JOB          = 5
EP_FILL         = 6
EP_WRAP         = 7
EP_LOG          = 8             ; not EngStep's: slice 0 calls LogUnit

JOB_ECHO        = $FF           ; the player's sentence, after a >
JOB_NEW         = $FE           ; NEW WORD: and the words just taught

EV_NEW          = $01
EV_WARM         = $02
EV_COOL         = $04
EV_ACT          = $08
EV_END          = $10
EV_DONE         = $80           ; set by EngSay, cleared by the screen when it has seen the rest

; RAM_WRK's layout. Its page $F1 holds the counters.
BUF             = $F000         ; the text being filled, 256 bytes
CNT             = $F100         ; page of counters: rp = CNT, y = one of these
C_RULE          = $00           ; each rule's next reply, by its number in the book
C_GREET         = $80           ; each witness's next greeting after the first
C_NOTH          = $88           ; and next nothing-fits reply
C_MET           = $90           ; a bit for each witness met
C_ENDING        = $91           ; the ending reached, 0 none
C_NEW           = $98           ; the words just taught, 4
C_GROUP         = $A0           ; the open group's words, up to 32

; ---------------------------------------------------------------- entry
        SUBROUTINE
EngSay  jsr EngWit
        lda #3
        jsr SetV
        lda #JOB_ECHO
        sta jobs
        lda #1
        sta njob
        lda #0
        sta nnew
        lda #EV_DONE
        sta evts
        lda #EP_KEYS
        sta phase
        jmp FarRet

; EngGreet: the first greeting the first time; after that, the others in turn.
        SUBROUTINE
EngGreet
        jsr EngWit
        lda #V_YOU              ; no echo: the first words are the witness's
        jsr SetV
        lda #0
        sta evts
        ldx wid
        jsr ECntPage
        ldy #C_MET
        ldx #RAM_WRK
        jsr RamRd
        ldx wid
        sta tmp+1
        and Bit,x
        bne .again
        lda tmp+1
        ora Bit,x               ; met now
        ldx #RAM_WRK
        jsr RamWr
        ldx wid
        lda #0
        beq .go
.again  ldy wid                 ; rest = greet[1:], or all of them if there is one
        BREAD W_NGREET
        sta tmp
        cmp #2
        bcc .one
        dec tmp
        lda wid
        clc
        adc #C_GREET
        jsr NextIn              ; A = which of the rest, 0 up
        clc
        adc #1
        bne .go
.one    lda #0
.go     sta tmp
        ldy wid
        BREAD W_GREETTX
        clc
        adc tmp
        sta jobs
        lda #1
        sta njob
        lda #EP_JOB
        sta phase
        jmp FarRet

; EngWit: the witness's slice, for WREAD. The witnesses follow the book.
EngWit  lda wid
        sec
        adc bsl
        sta wsl
        rts

; SetV: A into C_VOICE.
SetV    pha
        jsr ECntPage
        pla
        ldy #C_VOICE
        ldx #RAM_WRK
        jmp RamWr

; ECntPage: rp at the page of counters in RAM_WRK.
ECntPage lda #<CNT
        sta rp
        lda #>CNT
        sta rp+1
        rts

; NextIn: the counter at offset A of the counter page, which runs 0 to
; tmp-1 and round again. Returns its value and moves it on.
        SUBROUTINE
NextIn  tay
        jsr ECntPage
        ldx #RAM_WRK
        jsr RamRd
        sta tmp+1
        clc
        adc #1
        cmp tmp
        bcc .w
        lda #0
.w      jsr RamWr
        lda tmp+1
        rts

; ---------------------------------------------------------------- the step
; Timer ticks each phase's unit needs at most, measured, and 2 more. UFill
; copies a whole word of a gap: about 140 cycles a cell, 39 for a word of
; 12 cells, the longest tools/cart.py allows.
UnitNeed .byte 14, 30, 10, 27, 12, 39, 35
UnitLo  .byte <(UKeys-1), <(URule-1), <(UNone-1), <(UApply-1), <(UJob-1), <(UFill-1), <(UWrap-1)
UnitHi  .byte >(UKeys-1), >(URule-1), >(UNone-1), >(UApply-1), >(UJob-1), >(UFill-1), >(UWrap-1)

        SUBROUTINE
EngStep
.l      ldx phase
        beq .out
        cpx #EP_LOG
        beq .out
        lda INTIM
        bpl .t
        lda #0
.t      cmp UnitNeed-1,x
        bcc .out
        jsr .go
        jmp .l
.out    jmp FarRet
.go     lda UnitHi-1,x
        pha
        lda UnitLo-1,x
        pha
        rts

; ---------------------------------------------------------------- keys
; UKeys: trust after the sentence's own words (engine.word_trust): one up
; for any calm word, one down for any hard word while trust is under the
; witness's guard. Then the search for keywords starts at rank 7.
        SUBROUTINE
UKeys   lda #0
        sta tmp
        ldy #0
.w      sty tmp+1
        lda sent,y
        tay
        WREAD K_BITS
        ora tmp
        sta tmp
        ldy tmp+1
        iny
        cpy slen
        bne .w
        ldx wid
        lda trust,x
        sta tnew
        lsr tmp                 ; a calm word
        bcc .nc
        inc tnew
.nc     lsr tmp                 ; a hard word
        bcc .clamp
        ldy wid
        BREAD W_GUARD
        sta tmp
        ldx wid
        lda trust,x
        cmp tmp
        bcs .clamp
        dec tnew
.clamp  lda tnew
        bpl .np
        lda #0
.np     cmp #8
        bcc .ok
        lda #7
.ok     sta tnew
        lda #7
        sta krank
        lda #$FF
        sta ktok
        sta lpos
        lda #EP_RULE
        sta phase
        rts

; ---------------------------------------------------------------- rules
; URule: with no keyword in hand, look along the sentence for the next at
; this rank (a word seen earlier in the sentence counts once), or drop a
; rank. With one in hand, try its next rule: its needs, then its pattern.
        SUBROUTINE
URule   lda lpos
        cmp #$FF
        bne .rule
.next   inc ktok
        ldx ktok
        cpx slen
        bcs .down
        lda sent,x              ; seen earlier?
        ldy #0
.dup    cpy ktok
        beq .new
        cmp sent,y
        beq .next
        iny
        bne .dup
.new    tay
        sty tmp
        WREAD K_RANK
        cmp krank
        bne .next
        ldy tmp
        WREAD K_FIRST
        sta lpos
        rts
.down   lda #$FF
        sta ktok
        dec krank
        bpl .r
        lda #EP_NONE
        sta phase
.r      rts

.rule   tay
        WREAD K_LIST
        cmp #$FF
        bne .try
        sta lpos                ; this keyword's rules are done
        rts
.try    sta rule
        inc lpos
        tay
        WREAD R_NSET            ; flags that must be set
        sta tmp
        and flags
        cmp tmp
        bne .no
        ldy rule
        WREAD R_NCLR            ; and clear
        and flags
        bne .no
        ldy rule
        WREAD R_NTRUST          ; trust at least
        sta tmp
        lda tnew
        cmp tmp
        bcc .no
        ldy rule
        WREAD R_NACT            ; the act, 0 for any
        beq .pat
        cmp act
        bne .no
.pat    ldy rule
        WREAD R_PAT
        sta ppos
        jsr Match               ; in the fixed slice: carry set if it matches
        bcc .no
        lda #EP_APPLY
        sta phase
.no     rts

; ---------------------------------------------------------------- nothing fits
        SUBROUTINE
UNone   ldy wid
        BREAD W_NNOTH
        sta tmp
        lda wid
        clc
        adc #C_NOTH
        jsr NextIn
        sta tmp
        ldy wid
        BREAD W_NOTHTX
        clc
        adc tmp
        jsr Job
        ldx wid                 ; trust after the words alone
        lda trust,x
        sta ppos                ; ppos is free once the matching is done
        lda tnew
        sta trust,x
        lda ppos
        jsr Mood
        lda #$FF                ; no rule, for the log
        sta rule
        lda #EP_LOG
        sta phase
        rts

; ---------------------------------------------------------------- a rule fired
        SUBROUTINE
UApply  lda flags               ; as they were, for the log
        sta goff
        lda act
        sta goff+1
        ldy rule                ; its replies in turn
        WREAD R_NTXT
        sta tmp
        ldy rule
        WREAD R_GID
        jsr NextIn
        sta tmp
        sta gne                 ; (the log's)
        ldy rule
        WREAD R_TXT
        clc
        adc tmp
        jsr Job

        ldx wid                 ; trust: before, then its change, or set
        lda trust,x
        sta ppos                ; ppos is free once the matching is done
        ldy rule
        WREAD R_TDEL
        clc
        adc tnew
        bpl .p
        lda #0
.p      cmp #8
        bcc .q
        lda #7
.q      sta tnew
        ldy rule
        WREAD R_TTO
        bmi .t
        cmp #8
        bcc .tt
        lda #7
.tt     sta tnew
.t      lda tnew
        ldx wid
        sta trust,x

        ldy rule                ; the words it teaches that are new
        WREAD R_TEACH
        sta tmp
.teach  ldy tmp
        WREAD T_POOL
        cmp #$FF
        beq .flags
        sta tmp+1
        lsr
        lsr
        lsr
        tax
        lda tmp+1
        and #7
        tay
        lda Bit,y
        and held,x
        bne .had
        lda Bit,y
        ora held,x
        sta held,x
        jsr ECntPage
        lda nnew
        clc
        adc #C_NEW
        tay
        lda tmp+1
        ldx #RAM_WRK
        jsr RamWr
        inc nnew
.had    inc tmp
        bne .teach

.flags  ldy rule
        WREAD R_ESET
        ora flags
        sta flags
        ldy rule
        WREAD R_ECLR
        eor #$FF
        and flags
        sta flags

        lda ppos                ; the mood, from trust before
        ldx wid
        jsr Mood
        lda nnew
        beq .act
        lda evts
        ora #EV_NEW
        sta evts
        lda #JOB_NEW
        jsr Job

.act    ldy rule
        WREAD R_EACT
        beq .end
        cmp act
        beq .end
        sta act
        cmp #NACTS+1
        bcs .end
        tay
        dey
        BREAD ActTx
        jsr Job
        lda evts
        ora #EV_ACT
        sta evts

.end    ldy rule
        WREAD R_END
        beq .done
        pha
        jsr ECntPage
        pla
        ldy #C_ENDING
        ldx #RAM_WRK
        jsr RamWr
        lda evts
        ora #EV_END
        sta evts
.done   lda #EP_LOG
        sta phase
        rts

; Mood: A = trust before, X = the witness. Adds the warmer or cooler line.
        SUBROUTINE
Mood    cmp trust,x
        beq .x
        bcc .warm
        ldy wid
        BREAD W_COOLTX
        beq .x
        jsr Job
        lda #EV_COOL
        bne .ev
.warm   ldy wid
        BREAD W_WARMTX
        beq .x
        jsr Job
        lda #EV_WARM
.ev     ora evts
        sta evts
.x      rts

; Job: A = a text to print, after the others.
Job     ldx njob
        sta jobs,x
        inc njob
        rts

; ---------------------------------------------------------------- texts
; UJob: the next text, into the buffer.
        SUBROUTINE
UJob    lda njob
        bne .some
        sta phase               ; all printed
        rts
.some   lda jobs                ; take the first
        ldx #0
.shift  ldy jobs+1,x
        sty jobs,x
        inx
        cpx #4
        bne .shift
        dec njob
        ldx #0
        stx flen
        stx pmode
        stx tidy
        ldx #24
        stx wwidth
        ldx bsl                 ; the words' templates are in the book's slice
        stx tsl
        pha                     ; whose words: yours, then the witness's, then news
        jsr ECntPage
        ldy #C_VOICE
        ldx #RAM_WRK
        jsr RamRd
        tax
        lda NextV,x
        ldx #RAM_WRK
        jsr RamWr
        pla
        cmp #JOB_ECHO
        bne .nech
        dec wwidth
        lda #<EchoTpl
        ldx #>EchoTpl
        bne .set
.nech   cmp #JOB_NEW
        bne .text
        lda nnew
        cmp #2
        lda #<NewTpl1
        ldx #>NewTpl1
        bcc .set
        lda #<NewTplN
        ldx #>NewTplN
        bne .set
.text   tay                     ; a text of the book: where it is
        BREAD TxtSl
        sta tsl
        BREAD TxtHi
        sta tpos+1
        BREAD TxtLo
        sta tpos
        jmp .go
.set    sta tpos
        stx tpos+1
.go     lda #EP_FILL
        sta phase
        lda tsl                 ; a reply with gaps starts with $01: tidy it
        cmp bsl
        beq .x
        jsr TplByte
        cmp #1
        bne .x
        sta tidy
        jsr TplNext
.x      rts

; The voice of the next text, by the one before: C_VOICE is 3 for a sentence
; about to be echoed, and V_YOU for a greeting, which has no echo.
NextV   .byte V_NEWS, V_WIT, V_NEWS, V_YOU

; TplByte: A = the byte at tpos. TplNext: move on one.
TplByte lda tpos
        sta dptr
        lda tpos+1
        sta dptr+1
        ldy #0
        ldx tsl
        jmp RdByte
TplNext inc tpos
        bne .n
        inc tpos+1
.n      rts

; UFill: a character of the text, or a word of a gap, into the buffer.
        SUBROUTINE
UFill   lda pmode
        bne .word
        jsr TplByte
        jsr TplNext
        cmp #0
        beq .end
        cmp #$80
        bcs .gap
        jmp Emit
.gap    ldx #0                  ; the words a code stands for: from pw to pend
        stx pw
        cmp #$90
        bne .ng
        lda #$C0                ; the sentence, as said
        ldx slen
        bne .mode
.ng     cmp #$A0
        bne .ref
        ldx nnew                ; the words just taught
        bne .mode
.ref    and #$0F                ; gap n, reflected
        tax
        dex
        lda ge,x
        pha
        lda gs,x
        sta pw
        pla
        tax
        lda #$80
.mode   stx pend
        sta pmode
        rts
.end    lda tidy                ; no space at the end
        beq .w
        lda prev1
        cmp #" "
        bne .w
        dec flen
.w      lda #0
        sta wpos
        sta lopen
        lda #EP_WRAP
        sta phase
        rts

.word   lda pw
        cmp pend
        bcc .more
        lda #0
        sta pmode
        rts
.more   lda pmode
        and #$F0
        cmp #$A0
        bne .sent
        jsr ECntPage             ; a word just taught
        lda pw
        clc
        adc #C_NEW
        tay
        ldx #RAM_WRK
        jsr RamRd
        jmp .have
.sent   ldx pw
        lda sent,x
        bit pmode
        bvs .have               ; $C0: as said. $80: reflected
        tay
        WDREAD Reflect
.have   tay                     ; the word's text, in the words' slice
        WDREAD WordLo
        sta tmp
        WDREAD WordHi
        sta tmp+1
        WDREAD WordLen
        sta lc                  ; lc is free while filling
        lda pmode
        lsr
        bcc .first
        lda #" "
        jsr Emit
.first  lda pmode
        ora #1
        sta pmode
        lda #0
        sta wpos                ; and so is wpos
.ch     lda tmp
        sta dptr
        lda tmp+1
        sta dptr+1
        ldy wpos
        ldx bsl
        jsr RdByte
        jsr Emit
        inc wpos
        lda wpos
        cmp lc
        bne .ch
        inc pw
        rts

; Emit: the character A into the buffer, tidied as engine.fill tidies a
; reply with gaps: no space first or twice, and none before ? . , ! that
; follows a letter or a digit.
        SUBROUTINE
Emit    ldx tidy
        beq .put
        cmp #" "
        bne .np
        ldx flen
        beq .skip
        ldx prev1
        cpx #" "
        beq .skip
        bne .put
.np     cmp #"?"
        beq .punct
        cmp #"."
        beq .punct
        cmp #","
        beq .punct
        cmp #"!"
        bne .put
.punct  ldx prev1
        cpx #" "
        bne .put
        ldx flen
        cpx #2
        bcc .put
        ldx prev2               ; a word character: a digit, or A to _ (the halves of M and W are [ \ ] ^)
        cpx #"0"
        bcc .put
        cpx #"9"+1
        bcc .close
        cpx #"A"
        bcc .put
.close  dec flen                ; over the space
.put    ldx flen
        cpx #$FF
        beq .skip               ; the buffer is full
        ldy prev1
        sty prev2
        sta prev1
        ldy #<BUF
        sty rp
        ldy #>BUF
        sty rp+1
        ldy flen
        ldx #RAM_WRK
        jsr RamWr
        inc flen
.skip   rts

; ---------------------------------------------------------------- wrapping
; UWrap: the next word of the buffer onto the line at qtail, or onto a new
; line if it will not fit (engine.wrap). A line is 24 cells, or a > and 23.
        SUBROUTINE
UWrap   lda #<BUF
        sta rp
        lda #>BUF
        sta rp+1
.sk     ldy wpos
        cpy flen
        bcs .done
        ldx #RAM_WRK
        jsr RamRd
        cmp #" "
        bne .word
        inc wpos
        bne .sk
.done   lda lopen
        beq .x
        jsr Commit
.x      lda #EP_JOB
        sta phase
        rts
.word   iny                     ; find its end
        cpy flen
        bcs .len
        jsr RamRd
        cmp #" "
        bne .word
.len    tya
        sec
        sbc wpos
        sta tmp                 ; its length
        lda lopen
        beq .open
        lda lc
        sec                     ; lc + 1 + length
        adc tmp
        cmp wwidth
        beq .fits
        bcc .fits
        jsr Commit
.open   jsr Open
        jmp .copy
.fits   inc lc
.copy   jsr LineAt              ; to the line, at lc: after the > if there is one
        lda #24
        sec
        sbc wwidth              ; 1 after a >, else 0
        clc
        adc lc
        clc
        adc rp
        sta rq
        lda rp+1
        sta rq+1
        lda wpos                ; from the buffer
        sta rp
        lda #>BUF
        sta rp+1
        lda #RAM_WRK
        sta g1
        ldx tmp
        jsr XCopy
        lda wpos
        clc
        adc tmp
        sta wpos
        lda lc
        clc
        adc tmp
        sta lc
        rts

; LineAt: rp at line qtail of the queue: $F200 + 32 x qtail.
LineAt  lda qtail
        lsr
        lsr
        lsr
        ora #$F2
        sta rp+1
        lda qtail
        asl
        asl
        asl
        asl
        asl
        sta rp
        rts

; Open: a fresh line at qtail, all spaces, with a > if this is the echo.
Open    jsr ECntPage
        ldy #C_VOICE
        ldx #RAM_WRK
        jsr RamRd
        pha
        jsr LineAt
        pla
        ldy #AT_VOICE
        ldx #RAM_SCR
        jsr RamWr
        lda #" "
        ldx #24
        jsr RamFill
        lda wwidth
        cmp #24
        beq .o
        lda #">"
        ldy #0
        ldx #RAM_SCR
        jsr RamWr
.o      lda #1
        sta lopen
        lda #0
        sta lc
        rts

; Commit: the line at qtail is ready to print.
Commit  lda qtail
        clc
        adc #1
        and #15
        sta qtail
        lda #0
        sta lopen
        rts

Bit     .byte $01,$02,$04,$08,$10,$20,$40,$80
