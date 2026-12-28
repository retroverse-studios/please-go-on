; The colour of each row of text, in slice KIT_FAR after the kit's own part
; and the lists of tools/mkrows.py, which says what the colours mean.
;
; ColRow: the colour of screen row tmp+1, just before it is painted. FARX.
; Its colour is in ScrCol, by screen and row; an odd number is worked out:
;   1  leave it    3  the book's own colour
;   5  a row of talk: whose words they are is in the row's 25th byte (V_)
;   7  a page: white, or the book's colour for a rule of dashes
;   9  the shelf's last line: yellow if fire opens the item, else grey

V_YOU           = 1             ; whose words: the player's
V_WIT           = 0             ; the witness's
V_NEWS          = 2             ; news of the case
C_VOICE         = $9C           ; RAM_WRK's counter page: the text being filled is whose
AT_VOICE        = 24            ; and in a row of the screen, or a line of the queue

        SUBROUTINE
ColRow  ldy scr
        lda tmp+1               ; the row (FARX)
        clc
        adc ScrAt,y
        tay
        lda ScrCol,y
        lsr
        bcc .plain
        beq .out                ; 1
        cmp #2
        bcc .book               ; 3
        beq .voice              ; 5
        cmp #4
        bcs .opens              ; 9
        ldy #0                  ; 7
        jsr .cell
        cmp #"-"
        beq .book
        lda #COL_SAYS
        bne .fill
.opens  ldy lsel
        cpy #NBOOKS
        lda #COL_DOES
        bcc .fill
        lda #COL_DIM
        bne .fill
.voice  ldy #AT_VOICE
        jsr .cell
        tay
        beq .book
        lda VoiceCol-1,y
        bne .fill
.book   ldy lsel                ; the shelf's item is the open book too
        lda ItemCol,y
        bne .fill
.plain  asl
.fill   sta tmp                 ; the six rows of dots of a line of text
        lda tmp+1
        asl
        adc tmp+1
        asl
        eor #$FF                ; 79 - 6 x row
        sec
        adc #79
        tay
        lda tmp
        ldx #6
        jsr FillRows
.out    jmp FarRet

.cell   lda tmp+1               ; the byte at column Y of this row
        lsr
        lsr
        lsr
        ora #$F0
        sta rp+1
        lda tmp+1
        asl
        asl
        asl
        asl
        asl
        sta rp
        ldx #RAM_SCR
        jmp RamRd

ScrAt   .byte 0,13,26,39,52,65,78,91,104,117
VoiceCol .byte COL_SAYS, COL_NEWS
