; NFPS - controller, music and sound effects, run on every vblank
; ---------------- audio: called on every vblank
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
audio:
 lda #1           ; the controller is read here, 60 times a second
 sta $4016
 lda #0
 sta $4016
 ldx #8
: lda $4016
 lsr
 rol padn
 dex
 bne :-
 lda padn
 ora pada
 sta pada
 lda preq
 beq :+
 tay
 lda pidl,y
 clc
 adc #<pst
 sta psp
 lda pidh,y
 adc #>pst
 sta psp+1
 lda #0
 sta preq
 lda #$ff
 sta p2h
: lda nreq
 beq :+
 sta nsp
 lda #0
 sta nreq
: ldx mustart     ; number of the song to start
 beq :+
 stx msong
 lda sbeg,x
 sta mord
 lda #0
 sta mustart
 sta mrow
 sta psp+1
 lda #1
 sta mtk
 sta muson
: lda muson
 bne :+
 sta v1
 sta v2
 lda #$80
 sta $4008
 jmp env
: dec mtk
 beq :+
 jmp env
: ldx msong       ; ticks for each row
 lda stem,x
 sta mtk
 ldx mord
.macro GETP song
 lda song,x
 jsr getnote
.endmacro
 GETP song0
 beq n1
 cmp #1
 bne :+
 lda #0
 sta v1
 beq n1
: tay
 lda perl,y
 sta $4002
 lda perh,y
 sta $4003
 lda #8
 sta v1
n1: GETP song1
 beq n2
 cmp #1
 bne :+
 lda #0
 sta v2
 beq n2
: tay
 lda #6
 sta v2
 lda psp+1
 bne n2
 lda perl,y
 sta $4006
 lda perh,y
 sta $4007
n2: GETP song2
 beq n3
 cmp #1
 bne :+
 lda #$80
 sta $4008
 bne n3
: clc              ; the triangle sounds an octave lower: compensate
 adc #12
 tay
 lda #$ff
 sta $4008
 lda perl,y
 sta $400a
 lda perh,y
 sta $400b
n3: GETP song3
 beq n4
 tay
 lda drums-1,y
 sta dsp
n4: inc mrow
 lda mrow
 cmp #32
 bcc env
 lda #0
 sta mrow
 inc mord
 lda mord
 ldx msong
 cmp send,x
 bcc env
 lda sloop,x      ; loop back, skipping the introduction
 sta mord
env:
 lda cnt
 and #3
 bne :+
 lda v2           ; the rhythm guitar dies away quickly, the lead slowly
 cmp #3
 bcc :+
 dec v2
: lda cnt
 and #7
 bne :+
 lda v1
 cmp #6
 bcc :+
 dec v1
: lda v1
 ora #$b0
 sta $4000
 lda psp+1
 beq :++
 ldy #0
 lda (psp),y
 bne :+
 sta psp+1
 sta v2
 beq :++
: sta $4004
 iny
 lda (psp),y
 sta $4006
 iny
 lda (psp),y
 cmp p2h          ; rewriting it would make the channel click
 beq *+7
 sta p2h
 sta $4007
 clc
 lda psp
 adc #3
 sta psp
 bcc noise
 inc psp+1
 bne noise
: lda v2
 ora #$70
 sta $4004
noise:
 ldx dsp
 lda nzt,x
 beq :+
 inc dsp
 inc dsp
: ldy nsp          ; gunshots override the drums
 lda nzt,y
 beq :+
 inc nsp
 inc nsp
 tya
 tax
: lda nzt,x
 bne :+
 lda #$30
 sta $400c
 rts
: sta $400c
 lda nzt+1,x
 sta $400e
 rts
drums: .byte N_KICK,N_SNARE,N_HAT
getnote:         ; A = pattern -> note at row mrow (32 per pattern)
 sta sp5
 lsr
 lsr
 lsr
 clc
 adc #>pats
 sta sp5+1
 lda sp5
 asl
 asl
 asl
 asl
 asl
 ora mrow
 sta sp5
 ldy #0
 lda (sp5),y
 cmp #0
 rts
