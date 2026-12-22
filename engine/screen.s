; NFPS - pictures with text: title, story, results. While one is on screen the game waits.
; A picture is 32 x 16 tiles, each with its own palette; below there is room for five lines of 28 characters.
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
SCREENQ=3        ; quarter of CHR with the pictures and the font
TXROW=19         ; first row of the text
.segment "WRAM"
pbuf: .res 32    ; the 32 colours on screen
bright: .res 1   ; 0 = black, 4 = full light
fast: .res 1     ; characters for each vblank
txl: .res 1      ; first character of the line on screen
txh: .res 1
.segment "CODE"
frame:           ; wait for the vblank: afterwards it is safe to write to the screen for about 1500 cycles
 lda cnt
: cmp cnt
 beq :-
 rts
blank:           ; turn the screen off and leave the 3D view
 lda nobg
 bne :++
: lda ready      ; the last image has to be complete
 bne :-
 lda #1
 sta nobg
: jsr frame
 lda #0
 sta $5204
 sta $2001
 lda #$88
 sta $2000
 rts
exfill:          ; ExRAM as plain RAM: it can be filled only while the screen is off
 lda #2
 sta $5104
 rts
window:          ; back to the 3D view: panel, colours of the level, everything to be drawn again
 jsr blank
 lda #WSTART
 sta $5115
 jsr exfill
 ldx #0
: lda xs,x
 sta $5c00,x
 lda xs+256,x
 sta $5d00,x
 lda xs+512,x
 sta $5e00,x
 lda xs+768,x
 sta $5f00,x
 inx
 bne :-
 lda #1          ; then: bank and palette for each tile
 sta $5104
 lda #0
 sta $5130
 ldx #3          ; the MMC5 starts to use ExRAM a few tiles after the start of the picture:
: txa             ; the first ones come from here, and their palette from the name table
 ora #(HB*4)&255
 sta $5128,x
 dex
 bpl :-
 lda #$20
 jsr loadnt
 lda #$24
 jsr loadnt
 ldx #31
: lda pal,x
 sta pbuf,x
 dex
 bpl :-
 ldx #2
: lda linfo+L_PAL,x
 sta pbuf+1,x
 lda linfo+L_PAL+3,x
 sta pbuf+5,x
 dex
 bpl :-
 ldx #25
 lda #0
: sta prs,x
 dex
 bpl :-
 stx wshown
 stx dirty       ; draw every column the first time
 sta hready
 ldx #0
 lda #$ff
: sta $0200,x
 inx
 bne :-
 lda #WRENDER
 sta $5115
 jsr frame
 lda #4
 sta bright
 jsr colours
 jsr scroll0
 jsr frame
 lda #2
 sta $4014
 lda #0
 sta nobg
 lda #$80
 sta $5204
 lda cnt
 sta last
 lda #1          ; no more ticks before the next image
 sta n
 rts
scroll0:
 lda #0
 sta $2005
 sta $2005
 lda #$88
 sta $2000
 rts
colours:         ; send pbuf, as bright as "bright" says
 lda #$3f
 sta $2006
 ldx #0
 stx $2006
 lda #4
 sec
 sbc bright
 asl
 asl
 asl
 asl
 sta t
: lda pbuf,x
 sec
 sbc t
 bcs :+
 lda #$0f
: sta $2007
 inx
 cpx #32
 bne :--
 rts
picture:         ; show picture A and clear the text
 pha
 jsr blank
 lda #WSTORY
 sta $5115
 pla
 pha
 asl
 asl
 asl
 asl
 tay
 ldx #0
: lda picpal,y
 sta pbuf,x
 iny
 inx
 cpx #16
 bne :-
 lda #$0f
: sta pbuf,x
 inx
 cpx #32
 bne :-
 pla
 tay
 lda picl,y
 sta p
 lda pich,y
 sta p+1
 lda picb,y      ; bank of its first half
 sta m
 jsr exfill
 ldx #0          ; the text: font, fourth palette
 lda #FONTB|$c0
: sta $5c00,x
 sta $5d00,x
 sta $5e00,x
 sta $5f00,x
 inx
 bne :-
 lda #<($5c00+64) ; the picture: two bits for each tile
 sta q1
 lda #>($5c00+64)
 sta q1+1
half:
 ldy #0
: tya
 and #3
 bne :+
 tya              ; the next byte
 lsr
 lsr
 sty t
 tay
 lda (p),y
 sta t+1
 ldy t
: lda t+1
 and #$c0
 ora m
 sta (q1),y
 asl t+1
 asl t+1
 iny
 bne :--
 lda p
 clc
 adc #64
 sta p
 bcc :+
 inc p+1
: inc m
 inc q1+1
 lda q1+1
 cmp #>($5c00+64)+2
 bne half
 lda #1
 sta $5104
 lda #SCREENQ
 sta $5130
 lda #$20        ; name table: the tiles of the picture are in order
 sta $2006
 lda #0
 sta $2006
 sta vis
 ldx #64
: sta $2007
 dex
 bne :-
 ldy #2
: stx $2007
 inx
 bne :-
 dey
 bne :-
 txa
: sta $2007
 sta $2007
 inx
 bne :-
 sta bright
fade:            ; lights up
 jsr frame
 jsr colours
 jsr scroll0
 lda #$0a
 sta $2001
 ldx #3
: jsr frame
 dex
 bne :-
 inc bright
 lda bright
 cmp #5
 bne fade
 dec bright
 rts
cleartext:
 lda #TXROW
 sta t
: jsr frame      ; a row for each vblank, two at a time
 jsr clrow
 jsr clrow
 jsr scroll0
 lda t
 cmp #TXROW+10
 bcc :-
 rts
clrow:
 lda t
 jsr txadr
 lda txh
 sta $2006
 lda txl
 sta $2006
 ldx #28
 lda #0
: sta $2007
 dex
 bne :-
 inc t
 rts
txadr:           ; row A -> address of its first character
 sta txh
 lda #0
 lsr txh
 ror
 lsr txh
 ror
 lsr txh
 ror
 ora #2
 sta txl
 lda txh
 ora #$20
 sta txh
 rts
; Write the text at p, a character for each vblank. Fire shows the rest at once.
; $fe = new line, $ff = end; 0-127 = tile of the font. Then wait for fire. -> Z clear if Start was pressed
typetext:
 jsr cleartext
 lda #1
 sta fast
 jsr typeon
waitfire:
 ldx #0           ; an arrow blinks
: jsr frame
 inx
 lda #$23
 sta $2006
 lda #$7d
 sta $2006
 txa
 and #32
 beq :+
 lda #0
 beq :++
: lda #'>'-32
: sta $2007
 jsr scroll0
 txa
 pha
 jsr rpad
 pla
 tax
 lda newp
 and #$90
 beq :---
 and #$10
 rts
typeon:          ; write without clearing or waiting
 lda #TXROW
 jsr txadr
 ldy #0
tyline:
 lda #0
 sta col
tynext:
 jsr frame
 lda txh
 sta $2006
 lda txl
 clc
 adc col
 sta $2006
 ldx fast
: lda (p),y
 bmi tyctl
 sta $2007
 inc col
 iny
 bne :+
 inc p+1
: dex
 bne :--
 jsr scroll0
 tya
 pha
 lda col
 and #1
 ora nreq
 bne :+
 lda fast
 cmp #2
 bcs :+
 NSE N_TYPE
: jsr rpad
 pla
 tay
 lda newp
 and #$90
 beq tynext
 lda #28
 sta fast
 bne tynext
tyctl:
 pha
 jsr scroll0
 pla
 iny
 bne :+
 inc p+1
: cmp #$ff
 beq :+
 lda txl          ; two rows down
 clc
 adc #64
 sta txl
 bcc tyline
 inc txh
 bne tyline
: rts
tell:            ; story A: pictures and pages, see STORY in the README. Start skips all of it
 tax
 lda #WSTORY
 sta $5115
 lda stol,x
 sta np
 lda stoh,x
 sta np+1
tnext:
 ldy #0
 lda (np),y       ; picture, $fe = the same one, $ff = end
 cmp #$ff
 beq tend
 cmp #$fe
 beq :+
 jsr picture
: ldy #1
 lda (np),y
 sta p
 iny
 lda (np),y
 sta p+1
 jsr typetext
 bne tend
 lda np
 clc
 adc #3
 sta np
 bcc tnext
 inc np+1
 bne tnext
tend:
 lda #WRENDER
 sta $5115
 rts
.segment "CODE2"
