; NFPS - controls, movement and collisions
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
rpad:
 lda pad
 sta olda
 lda padn
 ora pada
 sta pad
 lda #0
 sta pada
 lda olda
 eor #$ff
 and pad
 sta newp
 rts
move:
 lda pad        ; A B Select Start Up Down Left Right
 and #3
 cmp tlast
 beq :+
 sta tlast       ; direction changed: start slowly again
 ldx #0
 stx thold
: cmp #0
 beq turned
 bit pad
 bvs turned      ; B held: strafe, or circle with up; see below
 ldx thold
 inx
 bne :+
 dex
: stx thold
 cpx #30
 bcs :+
 cpx #12
 bcs :++
 txa             ; at first: a small step every other frame
 lsr
 bcs :++
 bcc turned
: lda #8
 bne :++
: lda #4
: sta t
 lda pad
 lsr
 bcc :+
 lda angl         ; C=1
 clc
 adc t
 sta angl
 bcc turned
 inc angh
 jmp turned
: lda angl
 sec
 sbc t
 sta angl
 bcs turned
 dec angh
turned:
lda angh
 and #3
 sta angh
 lsr            ; 8-bit angle
 sta t+1
 lda angl
 ror
 lsr t+1
 ror
 sta dir
 bit pad
 bvc nostr
 lda pad
 and #3
 beq nostr
 lsr
 lda dir
 bcc :+
 adc #63         ; right: +64 (C=1)
 jmp :++
: sbc #63         ; left: -64 (C=0)
: sta dir
 jmp slow
nostr:
 lda pad
 and #$08
 bne slow
 lda pad
 and #$04
 bne :+
 sta mhold
 rts
: lda dir
 eor #$80
 sta dir
slow:            ; walking also starts slowly
 ldx mhold
 inx
 bne :+
 dex
: stx mhold
 cpx #10
 bcs go
 txa
 lsr
 bcs go
 rts
go:
 ldy dir
 lda movx,y
 ldx #0
 jsr axis
 ldy dir
 lda movy,y
 ldx #2
axis:           ; X=0 x axis, X=2 y axis, A=signed step
 sta side
 ldy #0
 cmp #0
 bne :+
 rts
:
 bpl :+
 dey
: sty hi
 clc
 adc pxl,x
 sta d
 tya
 adc pxh,x
 sta d+1
; check a point 1/4 of a cell ahead
 lda hi
 bmi :+
 lda d
 clc
 adc #$40
 lda d+1
 adc #0
 jmp :++
: lda d
 sec
 sbc #$40
 lda d+1
 sbc #0
: cpx #0
 bne ay
 sta t
 lda pyh
 asl
 asl
 asl
 asl
 ora t
 jmp :+
ay:
 asl
 asl
 asl
 asl
 ora pxh
: tay
 lda map,y
 beq :+
 jmp game_wall
: stx m           ; living soldiers block the way
 ldy nmen         ; they come before the items
 dey
 bmi free
blk:
 lda est,y
 cmp #E_DOWN
 bcs bnext
 lda m
 beq :+
 lda d
 sec
 sbc eyl,y
 lda d+1
 sbc eyh,y
 jmp :++
: lda d
 sec
 sbc exl,y
 lda d+1
 sbc exh,y
: beq :+
 cmp #$ff
 bne bnext
: lda m
 beq :+
 sec
 lda pxl
 sbc exl,y
 lda pxh
 sbc exh,y
 jmp :++
: sec
 lda pyl
 sbc eyl,y
 lda pyh
 sbc eyh,y
: beq nogo
 cmp #$ff
 beq nogo
bnext: dey
 bpl blk
free:
 lda d
 sta pxl,x
 lda d+1
 sta pxh,x
 lda pad          ; B, up and left or right: circle around a point 1.6 cells ahead.
 and #$48         ; The step was sideways; the view turns the other way, and only
 cmp #$48         ; as much as this axis has really moved: against a wall it stops too
 bne nogo
 lda pad
 and #3
 beq nogo
 lda #0
 sta thold        ; when B is released the turn changes direction: from slow again
 lda side
 bpl :+
 eor #$ff
 clc
 adc #1
: tay
 lda pad
 lsr
 bcs :+
 lda angl         ; to the left: turn right. C=0
 adc orbit,y
 sta angl
 lda angh
 adc #0
 jmp :++
: lda angl         ; C=1
 sbc orbit,y
 sta angl
 lda angh
 sbc #0
: and #3
 sta angh
nogo: rts
orbit: .byte 0,0,0,0,1,1,1,2,3,3,4 ; 4*(step/10)^2 for a step of 0-10 (movx, movy): 4 in all, in any direction

