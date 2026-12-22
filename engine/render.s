; NFPS - ray casting and wall drawing
; One copy of the ray code for each quadrant: signs and tables are known when assembling
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
.macro RAYMUL tabl,tabh,dst,dist   ; dst = table entry, dist = entry * multiplier
 lda tabl,y
 sta dst
 sta $5206
 lda $5206
 sta dist
 lda tabh,y
 sta dst+1
 sta $5206
 lda $5205
 clc
 adc dist
 sta dist
 lda $5206
 adc #0
 sta dist+1
.endmacro
.macro FRAC src  ; A = fractional part of src * multiplier, C clear
 lda src
 sta $5206
 lda $5206
 sta t
 lda src+1
 sta $5206
 lda $5205
 clc
 adc t
 clc
.endmacro
.macro POSU quad,neg,pos   ; A = pos + A or pos - A
.if neg
 sta t
 lda pos
 sec
 sbc t
.else
 adc pos
.endif
.endmacro
.macro RAY quad
.local dda,xs,ys,hitx,hity,CQ,SQ,LEFT,UP,sh,shy,hx2,hy2
CQ = quad*256
SQ = ((quad+3)&3)*256     ; sine = cosine one quadrant earlier
LEFT = (quad=1)||(quad=2)
UP = quad>=2
 lda short
 beq :+
 jmp sh
: lda pxl
.if !LEFT
 eor #$ff
.endif
 sta $5205
 RAYMUL ddl+CQ,ddh+CQ,dx,tx
 lda pyl
.if !UP
 eor #$ff
.endif
 sta $5205
 RAYMUL ddl+SQ,ddh+SQ,dy,ty
 ldx idx0
dda:
 lda tx+1          ; the high bytes are nearly always enough
 cmp ty+1
 bcc xs
 bne ys
 lda tx
 cmp ty
 bcs ys
xs:
.if LEFT
 dex
.else
 inx
.endif
 lda map,x
 bne hitx
 lda tx           ; C=0 from the comparison
 adc dx
 sta tx
 lda tx+1
 adc dx+1
 sta tx+1
 jmp dda
ys:
 txa              ; C=1 from the comparison
.if UP
 sbc #16
.else
 adc #15
.endif
 tax
 lda map,x
 bne hity
 clc
 lda ty
 adc dy
 sta ty
 lda ty+1
 adc dy+1
 sta ty+1
 jmp dda
hitx:
 stx hidx
 tax
 lda cm+SQ,y
 sta $5205
 ldy col
 lda ftype,x
 sta fa,y
 lda hidx
 sta hc,y
 and #15
 sta ka,y
hx2: FRAC tx
 POSU quad,UP,pyl
.if LEFT
 eor #$ff         ; always growing from left to right
.endif
 jmp hittx
hity:
 stx hidx
 tax
 lda cm+CQ,y
 sta $5205
 ldy col
 lda ftype,x
 ora #1
 sta fa,y
 lda hidx
 sta hc,y
 and #$f0
 lsr
 ora #$80
 sta ka,y
hy2: FRAC ty
 POSU quad,LEFT,pxl
.if !UP
 eor #$ff
.endif
 jmp hitty
; The rays on both sides hit the same wall, so this one does too: go straight there
sh:
 bmi shy
 lda pxl
.if !LEFT
 eor #$ff
.endif
 sta $5205
 RAYMUL ddl+CQ,ddh+CQ,dx,tx
 ldx col
 lda fa+1,x
 sta fa,x
 lda ka+1,x
 sta ka,x
.if LEFT
 eor #$ff
 clc
 adc pxh          ; sides to cross before the last: pxh - ka - 1
.else
 clc
 sbc pxh          ; ka - pxh - 1
.endif
 tax
 beq :++
: clc
 lda tx
 adc dx
 sta tx
 lda tx+1
 adc dx+1
 sta tx+1
 dex
 bne :-
: lda cm+SQ,y
 sta $5205
 ldy col
 jmp hx2
shy:
 lda pyl
.if !UP
 eor #$ff
.endif
 sta $5205
 RAYMUL ddl+SQ,ddh+SQ,dy,ty
 ldx col
 lda fa+1,x
 sta fa,x
 lda ka+1,x
 sta ka,x
 and #$7f
 lsr
 lsr
 lsr
.if UP
 eor #$ff
 clc
 adc pyh
.else
 clc
 sbc pyh
.endif
 tax
 beq :++
: clc
 lda ty
 adc dy
 sta ty
 lda ty+1
 adc dy+1
 sta ty+1
 dex
 bne :-
: lda cm+CQ,y
 sta $5205
 ldy col
 jmp hy2
.endmacro
.macro HEIGHT src          ; wall height from the distance along the ray
 sta ua,y
 lda cosf,y
 sta $5205
 MUL16 src,t
 lsr t+1
 ror t
 lsr t+1
 ror t
 lda t+1
 cmp #4
 bcc :+
 lda #$ff
 sta t
 lda #3
: clc
 adc #>hgt
 sta p+1
 ldy t
 lda (p),y
 ldx col
 sta qa,x
 dex
 dex
 bmi :+
 stx col
 jmp column
: jmp rowend
.endmacro
cast:
 jsr game_message ; same view as the last image, with nothing written over it?
 ora dirty
 bne moving
 ldx #5
: lda pxl,x
 cmp opose,x
 bne moving
 dex
 bpl :-
 lda #1           ; then only the sprites change
 sta still
 jmp fill
moving:
 ldx #5
: lda pxl,x
 sta opose,x
 dex
 bpl :-
 lda #0
 sta still
 sta p
 lda pyh
 asl
 asl
 asl
 asl
 ora pxh
 sta idx0
 ldx #26          ; 27 rays, one for each strip edge: first the even ones
 stx col
column:
 lda #0
 sta short
 txa
 lsr
 bcc full
 lda ka-1,x       ; an odd ray between two that hit the same side of the same wall?
 cmp ka+1,x
 bne full
 tay
 lda fa-1,x
 cmp fa+1,x
 bne full
 lda qa-1,x       ; beyond 9 cells something could hide between them
 cmp #8
 bcc full
 sec              ; the cells must touch, or there could be a gap between them
 lda hc-1,x
 sbc hc+1,x
 clc
 cpy #$80
 bcs :+
 adc #16
 cmp #33
 bcs full
 inc short
 bne full
: clc
 adc #1
 cmp #3
 bcs full
 lda #$80
 sta short
full:
 clc
 lda angl
 adc offl,x
 tay
 lda angh
 adc offh,x
 and #3
 beq ray0
 cmp #2
 bcc jray1
 beq jray2
 jmp ray3
jray1: jmp ray1
jray2: jmp ray2
ray0: RAY 0
ray1: RAY 1
ray2: RAY 2
ray3: RAY 3
; What each kind of wall looks like. Bit 6 = second palette, bit 7 = door.
; 1, 2 walls, 3 exit, 4 locked door, 5 door, 6, 7 secret doors that look like 1 and 2
ftype: .byte 0,0,$40,$c0,$c0,$80,0,$40
rowend:           ; X = -2 after the even rays, -1 after the odd ones
 cpx #$ff
 bne :+
 jmp fill
: ldx #25
 stx col
 jmp column
hittx: HEIGHT tx
hitty: HEIGHT ty
fill:
 lda still
 bne :++
 ldx #26          ; remember for the map what the rays hit, and what is around the player
 lda #1
: ldy hc,x
 sta known,y
 dex
 dex
 bpl :-
 ldx idx0
 sta known-17,x
 sta known-16,x
 sta known-15,x
 sta known-1,x
 sta known,x
 sta known+1,x
 sta known+15,x
 sta known+16,x
 sta known+17,x
: jsr projall
: lda ready
 bne :-
 lda still
 bne :+
 jsr strips
 jsr message
 jmp :++
: lda #0
 sta nch0
 sta nch1
: jsr sprites
 jsr crosshair
 jsr game_hud
 ldx #4           ; few columns changed: replace them in the image on screen
 lda dirty
 bne :+
 lda nch0
 beq :++
 cmp #FAST+1
 bcs :+
 jsr chlist
 ldx #4
 bne :++
: ldx #1           ; otherwise draw all of it in the hidden name table, over two vblanks
: stx ready
 jmp main
chlist:           ; lists of the columns that changed, for the vblank
 ldx #25
 ldy #0
: lda chg,x
 beq :+
 lda colo,x
 sta chx+FAST,y
 txa
 clc
 adc #$43
 sta cha+FAST,y
 iny
: dex
 cpx #16
 bcs :--
 sty nch1
 ldy #0
: lda chg,x
 beq :+
 lda colo,x
 sta chx,y
 txa
 clc
 adc #$43
 sta cha,y
 iny
: dex
 bpl :--
 sty nch0
 rts
quart: .byte 0,9,10,11,12,13,14,15,0,9,10,11,12,13,14,15
colo: .repeat 26,I
 .byte (I*16)&255
.endrepeat
cobh: .repeat 26,I  ; high bytes of a column in buf and ebuf, never 0
 .byte >(buf+I*16)
.endrepeat
coeh: .repeat 26,I
 .byte >(ebuf+I*16)
.endrepeat

strips:
 lda dirty        ; the last image had a message on it: draw everything
 beq :++
 ldx #25
 lda #$ff
: sta swb,x
 dex
 bpl :-
: ldx #25
 lda #0
: sta chg,x
 dex
 bpl :-
 ldx #0
 stx nch0
 stx nch1
strip:
 stx col
 ldy #0
 lda ka,x
 cmp ka+1,x
 beq same
 sty combo
 lda qa,x
 cmp qa+1,x
 bcc rnear
; different faces, left one nearer: extend its slope
 sta qq
 sta qq+1
 ldy fa,x
 sty face
 cpx #0
 beq gj
 ldy ka,x
 tya
 cmp ka-1,x
 bne gj
 lda qa,x
 asl
 bcs lmax
 sbc qa-1,x      ; C=0: subtracts 1 too many, which does not matter
 bcc gj
 cmp #129
 bcc :+
lmax: lda #128
: sta qq+1
gj: jmp geom
rnear:
 lda qa+1,x
 sta qq
 sta qq+1
 lda fa+1,x
 sta face
 cpx #25
 beq gj
 lda ka+1,x
 cmp ka+2,x
 bne gj
 lda qa+1,x
 asl
 bcs rmax
 sbc qa+2,x
 bcc gj
 cmp #129
 bcc :+
rmax: lda #128
: sta qq
 jmp geom
same:
; vertical joint between two bricks: where in the strip?
 lda ua,x
 eor ua+1,x
 and #$c0
 bne joint
 lda ua,x         ; no: which piece of the brick is it?
 lsr
 lsr
 lsr
 lsr
 tay
 lda quart,y
 tay
sgeom:            ; same face at both sides, Y = joint
 sty combo
 lda fa,x
 sta face
 lda qa,x
 sta qq
 clc
 adc qa+1,x
 ror
 sta q
 sec
 lda qa+1,x
 sbc qa,x
 jmp slope
joint:
 sec
 lda ua+1,x
 sbc ua,x
 bmi jneg
 sta m            ; n = difference
 lda ua,x
 and #$c0
 clc
 adc #$40
 sta t
 sec
 sbc ua,x
 jmp jpos
jneg:
 eor #$ff
 clc
 adc #1
 sta m
 lda ua,x
 and #$c0
 sta t
 lda ua,x
 sec
 sbc t
jpos:             ; position = 4*A/n
 ldy #1
 asl
 cmp m
 bcc :+
 sbc m
 iny
 iny
: asl
 cmp m
 bcc :+
 iny
: bit t
 bvc :+
 iny
 iny
 iny
 iny
: jmp sgeom
geom:
 clc
 lda qq
 adc qq+1
 ror
 sta q
 sec
 lda qq+1
 sbc qq
slope:
 sta dd
 clc
 adc #7
 cmp #15
 bcc gok
; steeper: only some slopes exist, and their highest point is a multiple of 2 or 4
 ldx #5
 ldy dd
 tya
 bpl :+
 eor #$ff
 clc
 adc #1
: dex
 cmp sfrom,x
 bcc :-
 lda q
 adc shalf,x      ; C=1: + half the slope, rounded
 and smask,x
 cmp #129
 bcc :+
 lda #128
: sta qq
 lda sval,x
 sta dd
 tya
 bmi :+
 sec
 lda qq
 sbc dd
 sta qq
 jmp gok
: sec
 lda #0
 sbc dd
 sta dd
gok:
 ldx combo
 lda face
 bmi isdoor
 lsr
 bcc :+
 txa
 adc #15          ; C=1: +16, shaded side
 tax
: lda dd           ; do the courses of stones slant too?
 clc
 adc #SLANTED-1
 cmp #2*SLANTED-1
 bcc flat
 txa
 ldy dd
 bmi :+
 ora #32
 bne :++
: ora #64
: tax
 ldy q
 lda lvs,y
 bcs :+           ; always
flat:
 ldy q
 lda lv,y
: tay
 lda ktl,x        ; for each texture and side: NLV tiles, then NLV banks
 sta p
 lda kth,x
 sta p+1
 lda (p),y
 sta k0
 tya
 clc
 adc #NLV
 tay
 lda face
 and #$40
 ora (p),y
 sta wb
 jmp nodr
SLANTED=4         ; from this slope on
sfrom: .byte 0,9,12,17,25   ; slopes from here are drawn as
sval: .byte 7,10,14,20,30
shalf: .byte 3,5,8,11,16    ; half of it, plus half the step, minus one
smask: .byte $ff,$fe,$fc,$fc,$fc
isdoor:           ; the door has its own tiles
 ldx q
 ldy lv,x
 lda kdoor,y
 sta k0
 lda face
 and #$40
 ora kdoor+NLV,y
 sta wb
nodr:
; top edge: row and fraction of the highest point (y+64)
 lda #128
 sec
 sbc qq
 ldy dd
 bmi :+
 sec
 sbc dd
 bcs :+
 lda #0
: sta mn
 ldx col          ; the same as in the last image?
 cmp smn,x
 bne draw
 lda k0
 cmp sk0,x
 bne draw
 lda wb
 cmp swb,x
 bne draw
 lda dd
 cmp sdd,x
 bne draw
snext:
 inx
 cpx #26
 beq :+
 jmp strip
: rts
draw:
 lda mn
 sta smn,x
 lda k0
 sta sk0,x
 lda wb
 sta swb,x
 lda dd
 sta sdd,x
 lda colo,x        ; np = its place in buf, ex in ebuf
 sta np
 sta ex
 and #$70         ; floor and ceiling repeat every eight columns
 sta fp
 lda #>ct
 sta fp+1
 lda coeh,x
 sta ex+1
 lda cobh,x
 sta np+1
 sta chg,x         ; mark it as changed
 inc nch0
 ldy mn
 lda rowt,y
 sta row
 lda rst,y
 sta rs
; ceiling and floor: only the cells that used to be wall
 ldy prs,x
 sta prs,x
 cpy rs
 bcs wall
: lda (fp),y
 sta (np),y
 lda #HB
 sta (ex),y
 tya
 eor #15
 tay
 lda (fp),y
 sta (np),y
 lda #HB
 sta (ex),y
 tya
 eor #15
 tay
 iny
 cpy rs
 bne :-
wall:
 ldx rs
 lda np+1
 cmp #>buf
 beq :+
 lda rs            ; columns 16-25 are in the second page
 ora #8
 tax
: lda walll,x
 sta p
 lda wallh,x
 sta p+1
 ldy np
 lda k0
 clc
 adc rs
 clc
 jmp (p)
walled:
; edge tiles, top and (mirrored) bottom
 lda dd
 clc
 adc #7
 cmp #15
 bcs steep
 lda row
 cmp #$ff
 beq :+
 bmi sdraw
: lda #7
 sec
 sbc dd
 asl
 asl
 asl
 sta t
 lda mn
 and #7
 ora t
 tax
 lda face
 and #1
 beq :+
 lda #4
: clc
 adc #EB
 sta t
 lda face
 and #$40
 ora t
 sta t            ; base bank of the edges
 ldy row
 bmi :+
 lda eu,x
 jsr edge
: lda el,x
 cmp #$ff
 beq sdraw
 ldy row
 iny
 cpy #8
 bcs sdraw
 jsr edge
sdraw:
 ldx col
 jmp snext
steep:            ; up to five of them, one under the other
 lda face
 and #1
 beq :+
 lda #4
: clc
 adc #EB
 sta t
 lda face
 and #$40
 ora t
 sta t
 lda dd
 lsr
 and #31
 tay
 lda mn
 and #7
 lsr
 clc
 adc eb,y
 tax
: lda es,x
 cmp #$ff
 beq sdraw
 ldy row
 bmi :+
 cpy #8
 bcs sdraw
 jsr edge
: inc row
 txa
 sec
 sbc #4
 tax
 bcs :--
 jmp sdraw
edge:             ; tile A at row Y and row 15-Y
 sta tile
 sta (np),y
 tya
 lsr
 lsr
 clc
 adc t
 sta (ex),y
 clc
 adc #2
 sta t+1
 tya
 eor #15
 tay
 lda tile
 sta (np),y
 lda t+1
 sta (ex),y
 rts
; One straight run of code per wall height and page: tiles in sequence, then their attribute
.macro WALLRUN page,first
.repeat 16-2*first,R
 sta buf+page*256+first+R,y
.if R<15-2*first
 adc #1           ; C stays 0: the tiles of a column never wrap
.endif
.endrepeat
 lda wb
.repeat 16-2*first,R
 sta ebuf+page*256+first+R,y
.endrepeat
 jmp walled
.endmacro
.repeat 2,G
.repeat 8,F
.ident(.sprintf("wall%d_%d",G,F)): WALLRUN G,F
.endrepeat
.endrepeat
.macro WTAB g
 .byte g(wall0_0),g(wall0_1),g(wall0_2),g(wall0_3),g(wall0_4),g(wall0_5),g(wall0_6),g(wall0_7)
 .byte g(wall1_0),g(wall1_1),g(wall1_2),g(wall1_3),g(wall1_4),g(wall1_5),g(wall1_6),g(wall1_7)
.endmacro
walll: WTAB .lobyte
wallh: WTAB .hibyte

; ---------------- the map
forget:           ; nothing seen yet: for a new level
 lda #0
 tax
: sta known,x
 inx
 bne :-
 rts
; Show what the player has seen of the level, as large as the screen, until a button is pressed.
; A cell is 16 pixels wide: of the border, which is always wall, only half fits
showmap:
 jsr blank
 jsr exfill
 lda angl         ; where the player looks, in eighths of a turn
 clc
 adc #64
 tax
 lda angh
 adc #0
 asl
 sta t
 txa
 asl
 lda t
 adc #0
 and #7
 asl
 asl
 adc #MAPME
 sta t+1
 lda pyh
 asl
 asl
 asl
 asl
 ora pxh
 sta m
 lda #$20
 sta $2006
 lda #0
 sta $2006
 sta q1
 lda #$5c
 sta q1+1
 lda #1
 sta row
mprow:
 ldy #0
mpcell:
 cpy #0
 beq mpno
 cpy #31
 beq mpno
 tya              ; half cells right, and twice the half cells down
 and #1
 sta t
 lda row
 lsr
 bcc :+
 inc t
 inc t
: asl
 asl
 asl
 asl
 sta tile
 tya
 lsr
 ora tile
 tax
 cpx m
 bne :+
 lda #MAPMEP
 sta (q1),y
 lda t+1
 bne mpput
: lda known,x
 beq mpno
 lda map,x
 tax
 lda mpp,x
 sta (q1),y
 lda mpk,x
mpput:
 clc
 adc t
 bne mpout
mpno:
 lda #FONTB
 sta (q1),y
 lda #0
mpout:
 sta $2007
 iny
 cpy #32
 bne mpcell
 lda q1
 clc
 adc #32
 sta q1
 bcc :+
 inc q1+1
: inc row
 lda row
 cmp #31
 bne mprow
 ldx #64          ; attributes of the name table: not used
 lda #0
: sta $2007
 dex
 bne :-
 stx vis
 ldx #15
: lda mpal,x
 sta pbuf,x
 dex
 bpl :-
 ldx #2           ; the walls have the colours of the level
: lda a:linfo+L_PAL,x
 sta pbuf+1,x
 lda a:linfo+L_PAL+3,x
 sta pbuf+5,x
 dex
 bpl :-
 lda #1
 sta $5104
 lda #SCREENQ
 sta $5130
 lda #4
 sta bright
: jsr frame
 jsr colours
 jsr scroll0
 lda #$0a
 sta $2001
 ldx mpal+15      ; the player blinks
 lda cnt
 and #16
 beq :+
 ldx mpal+13
: stx pbuf+15
 jsr rpad
 lda newp
 and #$f0         ; A, B, Select or Start
 beq :--
 jmp window
