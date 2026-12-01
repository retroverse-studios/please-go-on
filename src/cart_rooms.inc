; The kit's table of rooms. This cartridge has one: the game, with the
; kit's own picture.
RoomSlice  .byte SL_MENU
RoomInitLo .byte <(GmInit-1)
RoomInitHi .byte >(GmInit-1)
RoomWorkLo .byte <(GmWork-1)
RoomWorkHi .byte >(GmWork-1)
RoomKernLo .byte 0
RoomKernHi .byte 0
