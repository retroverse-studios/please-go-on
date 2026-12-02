; The game's own routines in the fixed slice: the ones that must run while
; another slice, or the cartridge's RAM, is in the window.
;
;   FarCall    call a routine in another slice
;   RdByte     a byte from a ROM slice
;   RamRd      a byte from a RAM bank
;   RamWr      a byte to a RAM bank
;   RamFill    a run of one byte to RAM
;   CopyIn     bytes from a ROM slice to RAM
;   RamCopy    24 bytes from one place in RAM to another, in one bank
;   PaintPair  two characters of the screen's RAM onto the picture
;   Blit       a run of bytes from a ROM slice onto the picture
;
; RAM: bank RAM_SCR holds the screen (16 rows of 32 bytes, 13 used) and the
; queue of lines waiting to be printed (16 more). Bank RAM_WRK holds the
; buffer a text is filled into, each rule's count of replies given, and the
; words of the open group. RAM is read at $F000-$F3FF and written $400 above.
; A store through (rp),y must not cross a page (KIT.md, "Things that have
; bitten already"), so every block here starts on a 32-byte boundary.

; FarCall: run the routine at fptr in slice A. It ends with jmp FarRet,
; which puts the caller's slice back and returns to the caller. Not nested.
FarCall ldx curslice
        stx farsave
        sta curslice
        sta $3F
        jmp (fptr)
FarRet  lda farsave
        sta curslice
        sta $3F
        rts

; RdByte: A = the byte at (dptr),y in ROM slice X. Keeps X and Y.
RdByte  stx $3F
        lda (dptr),y
RdBack  sta rdtmp
        lda curslice
        sta $3F
        lda rdtmp
        rts

; RamRd: A = the byte at (rp),y in RAM bank X. Keeps X and Y.
RamRd   stx $3E
        lda (rp),y
        jmp RdBack

; RamWr: the byte A to (rp),y in RAM bank X; rp points at the read half.
; Keeps A, X and Y.
RamWr   stx $3E
        sta rdtmp
        lda rp+1
        ora #$04
        sta rp+1
        lda rdtmp
        sta (rp),y
        lda rp+1
        and #$FB
        sta rp+1
        lda curslice
        sta $3F
        lda rdtmp
        rts

; RamFill: A to (rp),y for y = 0 to X-1 (X = 0: 256), in bank RAM_SCR.
; RamFillW: the same in bank RAM_WRK. Both use rdtmp.
RamFillW ldy #RAM_WRK
        bne RamFillB
RamFill ldy #RAM_SCR
RamFillB
        sty $3E
        sta rdtmp
        lda rp+1
        ora #$04
        sta rp+1
        lda rdtmp
        ldy #0
.f      sta (rp),y
        iny
        dex
        bne .f
RamBack lda rp+1
        and #$FB
        sta rp+1
        lda curslice
        sta $3F
        rts

; CopyIn: X bytes from (dptr) in ROM slice A to (rp) in bank RAM_SCR.
        SUBROUTINE
CopyIn  sta rdtmp
        stx g2
        lda rp+1
        ora #$04
        sta rp+1
        ldy #0
.c      lda rdtmp
        sta $3F
        lda (dptr),y
        ldx #RAM_SCR
        stx $3E
        sta (rp),y
        iny
        cpy g2
        bne .c
        jmp RamBack

; PaintPair: the two characters at column Y (even) of screen row X, from
; the screen's RAM onto the picture. Row X's top is picture row 6X.
        SUBROUTINE
PaintPair
        sty tcol
        txa
        asl
        sta trow
        asl
        adc trow                ; 6X
        sta trow
        txa                     ; the row's RAM: $F000 + 32X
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
        lda #RAM_SCR
        sta $3E
        lda (rp),y
        sec
        sbc #32
        sta g1
        iny
        lda (rp),y
        sec
        sbc #32
        sta g2
        jmp PutPair             ; which puts curslice back

; XCopy: X bytes from (rp) in RAM bank g1 to (rq) in RAM_SCR. Both
; pointers at read halves; neither run may cross a page.
        SUBROUTINE
XCopy   stx rdtmp
        lda rq+1
        ora #$04
        sta rq+1
        ldy #0
.c      lda g1
        sta $3E
        lda (rp),y
        ldx #RAM_SCR
        stx $3E
        sta (rq),y
        iny
        cpy rdtmp
        bne .c
        lda rq+1
        and #$FB
        sta rq+1
        lda curslice
        sta $3F
        rts

; GroupList: the open group's words that the player holds, into RAM_WRK
; at CNT + C_GROUP. A = the group. Returns how many in A.
        SUBROUTINE
GroupList
        tax
        lda bsl
        sta $3F
        lda GrStart+1,x
        sta rdtmp               ; the end
        lda GrStart,x
        tax                     ; the word's place in GrWords
        ldy #0                  ; how many so far
.w      cpx rdtmp
        beq .x
        lda bsl
        sta $3F
        lda GrWords,x
        sta tmp
        lsr
        lsr
        lsr
        sty tmp+1
        tay
        lda tmp
        and #7
        sta g1
        lda held,y
        ldy g1
        and BitF,y
        ldy tmp+1
        inx
        cmp #0
        beq .w
        lda #RAM_WRK
        sta $3E
        lda tmp
        sta CNT+$400+C_GROUP,y
        iny
        bne .w
.x      tya
        pha
        lda curslice
        sta $3F
        pla
        rts

BitF    .byte $01,$02,$04,$08,$10,$20,$40,$80

; Match: does the sentence match rule's pattern, at ppos in the witness's
; slice? Carry set if it does, with each gap's words in gs and ge.
; engine.match: gaps take as few words as they can, and the last gap
; opened takes one more when the rest will not match.
        SUBROUTINE
Match   lda wsl
        sta $3F
        ldy ppos
        lda P_POOL,y
        bpl .ord
        jmp .all
.ord    and #$0F
        sta mne
        iny
        sty mpc
        lda #0
        sta mj
        sta mng
.loop   lda mne
        bne .el
        lda mj                  ; the pattern is used up: so must the sentence be
        cmp slen
        bne .back
        jmp .yes
.el     ldy mpc
        lda P_POOL,y
        cmp #$FD
        bcs .gap
        sta mc                  ; a part of words: the sentence's next word is one of them
        ldx mj
        cpx slen
        bcs .bk
        lda sent,x
        ldx mc
.wl     iny
        cmp P_POOL,y
        beq .hit
        dex
        bne .wl
.bk     jmp .back
.hit    lda mpc
        sec
        adc mc
        sta mpc
        inc mj
        dec mne
        jmp .loop
.gap    ldx mng                 ; a gap: as few words as it may
        ldy mj
        sty gs,x
        cmp #$FE
        beq .g0
        iny                     ; $FD: one at least
.g0     cpy slen
        beq .gok
        bcs .bk
.gok    sty ge,x
        sty mj
        ldy mpc
        iny
        sty mpc
        sty goff,x
        dec mne
        lda mne
        sta gne,x
        inc mng
        jmp .loop
.back   ldx mng                 ; the last gap opened takes a word more
        beq .no
        dex
        lda ge,x
        cmp slen
        bcs .pop
        adc #1
        sta ge,x
        sta mj
        lda goff,x
        sta mpc
        lda gne,x
        sta mne
        jmp .loop
.pop    stx mng                 ; it can take no more: close it
        jmp .back

.all    and #$0F                ; words in any order: each part has one in the sentence
        sta mne
        iny
.aset   lda P_POOL,y
        sta mc
        iny
.aw     lda P_POOL,y
        ldx slen
.as     dex
        bmi .anext
        cmp sent,x
        bne .as
        tya                     ; found: on to the next part
        clc
        adc mc
        tay
        dec mne
        bne .aset
.yes    lda curslice
        sta $3F
        sec
        rts
.anext  iny
        dec mc
        bne .aw
.no     lda curslice
        sta $3F
        clc
        rts

; Blit: X bytes (1-255) from (dptr) in ROM slice A to (wp) in the picture's
; RAM, wp at the write half. The library's pictures and the spin's digits.
; A run must stay inside one column (KIT.md: no write may cross a page).
        SUBROUTINE
Blit    sta g1
        stx g2
        ldy #0
.b      lda g1
        sta $3F
        lda (dptr),y
        ldx #RAM_PIC
        stx $3E
        sta (wp),y
        iny
        cpy g2
        bne .b
        lda curslice
        sta $3F
        rts
