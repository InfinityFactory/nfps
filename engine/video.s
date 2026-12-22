; NFPS - transfers in vblank (NMI) and mid-frame (IRQ)
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
.macro HALF first,num
.repeat num,C
 stx $2006
 lda #$43+first+C
 sta $2006
.repeat 16,R
 lda buf+(first+C)*16+R
 sta $2007
.endrepeat
.endrepeat
.endmacro
.macro CHCOL first ; column Y of the list, page "first" of buf
 lda hib
 sta $2006
 lda cha+first*FAST,y
 sta $2006
 ldx chx+first*FAST,y
.repeat 16,R
 lda buf+first*256+R,x
 sta $2007
.endrepeat
.endmacro
.macro CHATT first
 ldx cha+first*FAST,y
 lda chx+first*FAST,y
 sty hiy
 tay
.repeat 16,R
 lda ebuf+first*256+R,y
 sta $5c00+R*32,x
.endrepeat
 ldy hiy
.endmacro
.segment "ZEROPAGE"
hiy: .res 1
hib: .res 1      ; high byte of the name table on screen
.segment "CODE2"
.macro PUT adr,src,num
 lda #>(adr)
 sta $2006
 lda #<(adr)
 sta $2006
.repeat num,I
 lda src+I
 sta $2007
.endrepeat
.endmacro
nmi:
 pha
 txa
 pha
 tya
 pha
 inc cnt
 lda ready
 bne :++
 lda nobg         ; no 3D view: see screen.s
 beq :+
 jmp nview
: jmp fin
: cmp #4
 bcs :+
 jmp whole
: bne :+
 jmp fin          ; sprite banks not set yet: wait for the next vblank
: bit $2002       ; sprites and the columns that changed, in the image on screen
 lda #2
 sta $4014
 lda #$ac
 sta $2000
 lda vis
 asl
 asl
 ora #$20
 sta hib
 ldy nch0
 dey
 bmi :++
: CHCOL 0
 dey
 bpl :-
: ldy nch1
 dey
 bmi :++
: CHCOL 1
 dey
 bpl :-
: jmp shown
whole:            ; all of it, in the hidden name table
 bit $2002
 lda vis
 bne :+
 lda #$24        ; write to the hidden name table
 bne :++
: lda #$20
: tax
 lda #$ac
 sta $2000
 lda ready
 cmp #3
 bne :+
 jmp h3
: cmp #2
 bne :+
 jmp h2
:
 HALF 0,15
 inc ready
 jmp fin2
h2:
 HALF 15,11
 lda #2
 sta $4014
 lda vis
 eor #1
 sta vis
shown:
 ldx #0
 lda hready
 bpl :+
 ldx #3
: stx ready
 inc drawn
 bne :+
 inc drawn+1
: jmp fin
h3:
 lda #$a8
 sta $2000
 PANEL
 lda #0
 sta ready
 sta hready
fin:
 bit $2002
 lda #$3f
 sta $2006
 lda #0
 sta $2006
 lda bgc
 sta $2007
fin2:
 lda #$1e
 sta $2001
 lda #0
 sta $2005
 sta $2005
 lda vis
 ora #$a8
 sta $2000
nview:
 jsr audio
 pla
 tay
 pla
 tax
 pla
 rti
; Line 144: the window is already drawn and the HUD does not use these cells.
; Prepare banks and palettes for the scene shown from the next vblank.
.macro SPRBANKS
 ; each quarter of CHR has a copy of the status panel, so it does not change
.repeat 8,N
 lda sbkh+N
 sta $5130
 lda sbk+N
 sta $5120+N
.endrepeat
 lda #0
 sta $5130
 lda #(HB*4+3)&255 ; the first tiles of the picture use the set of registers written last,
 sta $512b       ; $5120-7 or $5128-b: it has to be this one, see window
.endmacro
irq:
 pha
 lda $5204
 lda #$0e         ; no sprites over the status panel
 sta $2001
 lda ready
 cmp #2
 bne :+
 jmp excopy
: cmp #4
 beq sprbank
 pla
 rti
sprbank:
 txa
 pha
 tya
 pha
 SPRBANKS
 ldy nch0
att0:
 dey
 bmi att1
 CHATT 0
 jmp att0
att1:
 ldy nch1
att2:
 dey
 bmi attend
 CHATT 1
 jmp att2
attend:
 inc ready        ; everything is in place for the next vblank
 pla
 tay
 pla
 tax
 pla
 rti
excopy:
 SPRBANKS
.repeat 26,C
.repeat 16,R
 lda ebuf+C*16+R
 sta $5c43+R*32+C
.endrepeat
.endrepeat
 pla
 rti
.segment "BOOT"
boot:
 sei
 lda #3
 sta $5100
 lda #$80
 sta $5114
 lda #WSTART
 sta $5115
 lda #$8e
 sta $5116
 lda #$8f
 sta $5117
 lda #2           ; RAM on the cartridge: allow writing, bank 0
 sta $5102
 lda #1
 sta $5103
 lda #0
 sta $5113
 jmp reset
.segment "CODE2"
loadnt:
 sta $2006
 lda #0
 sta $2006
 sta p
 lda #>nt
 sta p+1
 ldx #4
 ldy #0
: lda (p),y
 sta $2007
 iny
 bne :-
 inc p+1
 dex
 bne :-
 rts
