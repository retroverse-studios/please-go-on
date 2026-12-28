; The kit's table of rooms: the game, with the kit's own picture, and the
; code's page, with a kernel of its own (code.inc). The game goes to that page
; and back by itself, without the kit starting a room.
ROOM_CODE = 1
RoomSlice  .byte SL_MENU, SL_CODE
RoomInitLo .byte <(GmInit-1), 0
RoomInitHi .byte >(GmInit-1), 0
RoomWorkLo .byte <(GmWork-1), <(CodeWork-1)
RoomWorkHi .byte >(GmWork-1), >(CodeWork-1)
RoomKernLo .byte 0, <(CodeKernel-1)
RoomKernHi .byte 0, >(CodeKernel-1)
