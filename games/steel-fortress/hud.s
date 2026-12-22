; Steel Fortress - status panel
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
.macro DIG k     ; digit Y, position k
 lda big0,y
 sta hb+k*2
 lda big1,y
 sta hb+k*2+1
 lda big2,y
 sta hb2+k*2
 lda big3,y
 sta hb2+k*2+1
.endmacro
; the engine copies these tiles in vblank, once the panel is ready (hready): time is short, keep it small
.macro PANEL
.repeat 2,N
 PUT $22e4+N*$400,hb,6
 PUT $2304+N*$400,hb2,6
 PUT $22f2+N*$400,hb+6,4
 PUT $2312+N*$400,hb2+6,4
 PUT $22f8+N*$400,hs,5
 PUT $2339+N*$400,hk,3
.endrepeat
.endmacro
game_hud:         ; once per image
 ; backdrop colour (red when hit), then the digits
 lda #$0f
 ldx hurt
 beq :+
 lda #$06
: ldx gstate
 cpx #2
 bne :+
 lda #$16
: ldx hflash
 beq :+
 dec hflash
 lda #$18        ; yellow flash when something is picked up
: sta bgc
 lda hdirty
 bne :+
 rts
: lda hp
 ldy #0
 cmp #100
 bcc :+
 iny
 sbc #100
: pha
 DIG 0
 pla
 jsr tens
 DIG 1
 ldy t
 DIG 2
 lda ammo
 jsr tens
 DIG 3
 ldy t
 DIG 4
 ldx #4
: ldy score,x
 lda small,y
 sta hs,x
 dex
 bpl :-
 lda key
 eor #1
 beq :+
 lda #3
: tay
 ldx #0
: lda keyt,y
 sta hk,x
 iny
 inx
 cpx #3
 bne :-
 lda #0
 sta hdirty
 lda #$80        ; ready for vblank
 sta hready
 rts
tens:
 ldy #$ff
 sec
: iny
 sbc #10
 bcs :-
 adc #10
 sta t
 rts
