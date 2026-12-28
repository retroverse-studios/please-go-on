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

; BREAD table: A = table[Y] in the open book's slice. Keeps Y.
        MAC BREAD
        lda #<{1}
        sta dptr
        lda #>{1}
        sta dptr+1
        ldx bsl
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

; FARX routine, slice: the same, with X handed to it.
        MAC FARX
        stx tmp+1
        FAR {1}, {2}
        ENDM

; WDREAD table: A = table[Y] from the book's words, in its slice. Keeps Y.
        MAC WDREAD
        lda #<{1}
        sta dptr
        lda #>{1}
        sta dptr+1
        ldx bsl
        jsr RdByte
        ENDM
