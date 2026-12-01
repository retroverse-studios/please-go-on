; The game's macros.

; WREAD table: A = table[Y] in the talking witness's slice (wsl). Keeps Y.
        MAC WREAD
        lda #<{1}
        sta dptr
        lda #>{1}
        sta dptr+1
        ldx wsl
        jsr RdByte
        ENDM

; BREAD table: A = table[Y] in the book's slice. Keeps Y.
        MAC BREAD
        lda #<{1}
        sta dptr
        lda #>{1}
        sta dptr+1
        ldx #SL_BOOK
        jsr RdByte
        ENDM

; FAR routine, slice: call a routine in another slice (FarCall).
        MAC FAR
        lda #<{1}
        sta fptr
        lda #>{1}
        sta fptr+1
        lda #{2}
        jsr FarCall
        ENDM

; WDREAD table: A = table[Y] in the words' slice. Keeps Y.
        MAC WDREAD
        lda #<{1}
        sta dptr
        lda #>{1}
        sta dptr+1
        ldx #SL_WORDS
        jsr RdByte
        ENDM
