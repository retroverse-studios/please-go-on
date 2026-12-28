; The report of a closed case: the log kept while a book is played (log.inc),
; and the variables of the page that shows it as a QR code (code.inc,
; pack.inc). tools/report.py says what a report holds, and its Log is this
; one in Python.
RAM_LOG = 4                     ; RAM bank, and the next: the turning points, 16 bytes each, LG_BANK in a bank
LG_BANK = 62
LG_MOST = 2*LG_BANK
RAM_QR  = 6                     ; RAM bank: the report's bytes from 0, and
MSG_PAGE = $F1                  ; from $100 the code's message, 156 bytes, and its correction, 40
; a turning point
LR_KIND = 0                     ; 0 a sentence, 1 trust only, 2 trust put together, 3 a sentence without its words. $FF gone
LR_WIT  = 1
LR_GAP  = 2                     ; sentences that changed nothing, before it
LR_LEN  = 3                     ; how many words
LR_REPLY = 4
LR_RULE = 5
LR_TRUST = 6                    ; what trust came to
LR_SMALL = 7                    ; a sentence that changed trust and nothing else
LR_WORDS = 8                    ; 8 bytes
; after the first bank's turning points: LH
LH      = $F3E0
LH_N    = 0                     ; how many turning points
LH_GAP  = 1                     ; sentences since the last
LH_LOST = 2                     ; not 0: the gaps do not add up, so they are not sent
LH_ASKED = 4                    ; the sentences said to each witness, 255 at most
LH_LAST = 8                     ; and the last turning point of each, $FF none

; What log.inc needs while it notes a sentence: the engine's choosing block,
; which is done with, and says what the rule was. UApply leaves the flags and
; the act from before in goff, and which of the replies it was in gne.
lgBank  = krank
lgN     = ktok
lgBit   = lpos
lgReply = gne
lgKind  = gne+1
lgSmall = mne
lgWord  = mpc
lgI     = mj

; The code's page runs with the case over and its report on the screen, so
; what the case was played with is free: the words held to the act, 15 bytes,
        IF act + 1 - held < 15
            ECHO "the code's page takes 15 bytes from held"
            ERR
        ENDIF
QST     = held                  ; what is being done: QS_WORDS on
QI      = held+1                ; how far it has got
QK      = held+2                ; the byte of the code, 0 to 195, or the block of the message. Leaving: 1 for the shelf
QB      = held+3                ; its bits, as they go
QROW    = held+4                ; the walk: the row of squares, from the bottom,
QS      = held+5                ; 0 the right of its two columns, 1 the left,
QDIR    = held+6                ; 0 up, 1 down,
QC      = held+7                ; and which the right one is
QCNT    = held+8
QT      = held+9                ; short-lived
QT2     = held+10
QF0     = held+11               ; 2 bytes: where the right column's fixed squares are listed,
QF1     = held+13               ; and the left one's,
; the sentence and what follows it, 12 bytes,
QM0     = sent                  ; and the dot of each in its strip
QM1     = sent+1
QLINE   = sent+2                ; the kernel's
QHOLD   = sent+3
PKJ     = sent+4                ; the next byte of the report
PKSUM   = sent+5                ; the check, as the bytes go by,
PKEND   = sent+6                ; and where it goes
PKBUF   = sent+7                ; the report's byte being read, a bit at a time,
PKBITS  = sent+8                ; and the bits left in it
PKCAR   = sent+9                ; the low half of the last letter, at the top of the byte
PKLEN   = sent+10               ; letters after the address, with the #
PKACC   = sent+11               ; bits on their way to a byte. The 1 put in first comes out when it is full
; and the engine's, 25 bytes from gs
QEC     = gs                    ; the 20 bytes that correct a block, while they are worked out, and one more
        IF QEC + 21 > EngAEnd
            ECHO "QEC runs past the engine's variables"
            ERR
        ENDIF
; pack.inc's own, over QEC's: it is done with them before that begins
PTOT    = QEC                   ; 2 bytes: the bits of the report without its gaps,
PGAPB   = QEC+2                 ; 2 bytes: and of the gaps
PNUM    = QEC+4                 ; how many turning points were kept,
PLIVE   = QEC+5                 ; and how many will be sent
PGAPS   = QEC+6                 ; 1: with their gaps
PMODE   = QEC+7                 ; putting together: 0 trust only, 1 what changed only trust too
PPEND   = QEC+8                 ; 4 bytes: each witness's last that might be put with the next, $FF none
PLONG   = QEC+12                ; losing words: sentences of this many
PBANK   = QEC+13                ; the RAM bank of the turning point at rp
PSUB    = QEC+14                ; writing one: which part comes next
PGAP    = QEC+15                ; what is left of its gap
PKIND   = QEC+16
PWI     = QEC+17                ; its next word
PNW     = QEC+18                ; and how many there are
PCOST   = QEC+19
PWHO    = QEC+20

QS_WORDS = 0                    ; the two lines of text
QS_COPY = 1                     ; the kernel and the empty code to the RAM (code.inc)
QS_INIT = 2                     ; the report (pack.inc, to QS_FIX): how long it would be,
QS_COUNT = 3
QS_MERGE = 4                    ; made to fit, if it does not,
QS_SHORT = 5
QS_HEAD = 6                     ; and written: its first bytes,
QS_RECS = 7                     ; and the turning points
QS_TEXT = 8                     ; the message
QS_FIX  = 9                     ; its correction
QS_WALK = 10                    ; the message's squares, a byte at a time (code.inc)
QS_DONE = 11
QS_LEAVE = 12
