; NFPS - sprite projection and drawing
; ---------------- sprites
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
projall:         ; screen position of every entity
 lda angh
 lsr
 sta t+1
 lda angl
 ror
 lsr t+1
 ror
 sta dir
 tay
 lda cosm,y
 sta cosa
 lda coss,y
 sta cosg
 tya
 sec
 sbc #64
 tay
 lda cosm,y
 sta sina
 lda coss,y
 sta sing
 ldx nent
 dex
 lda #0
 sta nproj
proj:
 stx ei
 lda #0
 sta evis,x
 lda est,x
 ldy enty,x
 beq :+
 cmp #1           ; item already taken
 bcs pnext
: cmp #E_GONE
 bcs pnext
 sec              ; beyond 8 cells: skip the maths. First a quick look at the cells
 lda exh,x
 sbc pxh
 clc
 adc #8
 cmp #17
 bcs pnext
 sec
 lda eyh,x
 sbc pyh
 clc
 adc #8
 cmp #17
 bcs pnext
 sec              ; the same as rel
 lda exl,x
 sbc pxl
 sta rx
 lda exh,x
 sbc pxh
 sta rx+1
 clc
 adc #8
 cmp #16
 bcs pnext
 sec
 lda eyl,x
 sbc pyl
 sta rx+2
 lda eyh,x
 sbc pyh
 sta rx+3
 clc
 adc #8
 cmp #16
 bcs pnext
 jsr project
pnext:
 ldx ei
 dex
 bpl proj
 rts
sprites:
 ldy wpn
 cpy wshown
 beq :++
 sty wshown       ; new weapon: its flash
 tya
 asl
 asl
 asl
 sta wbase
 lda wflash,y
 sta ftmr
 lda #$ff
 sta gshown
 lda flast,y
 tax
 ldy #NF-1
: lda flo,x
 sta flash,y
 dex
 dey
 bpl :-
: ldx gunt        ; frame of the weapon
 beq :+
 txa
 ldy wpn
 clc
 adc wseqo,y
 tax
 lda wseq,x
 bpl gset
: lda mhold
 beq gset         ; standing still: pose 0
 lda cnt
 lsr
 lsr
 lsr
 and #3
 tay
 lda bobs,y
gset:
 clc
 adc wbase
 tax
 lda gbl,x
 sta sbk+4
 lda gbh,x
 sta sbkh+4
 cpx gshown       ; each frame has its own sprites
 beq :++
 stx gshown
 lda gunl,x
 sta p
 lda gunh,x
 sta p+1
 lda #WGUN
 sta $5115
 ldy #NB-1
: lda (p),y
 sta $0200,y
 dey
 bpl :-
 lda #WRENDER
 sta $5115
:
 ldx #NF-1
 lda ftmr
 cmp gunt
 bcs :++
: lda flash,x
 sta $0200+NB,x
 dex
 bpl :-
 bmi :+++
: lda #$ff
: sta $0200+NB,x
 dex
 bpl :-
: ldx #NB+NF+4
 lda #$ff
: sta $0200,x
 inx
 inx
 inx
 inx
 bne :-
 stx eaim
 stx nsl
; The first entries win where more than 8 sprites share a line. On alternate images fill them
; from the end, so that the farthest entity wins instead of the nearest: they flicker, none vanishes.
; Not if two of them could overlap, or the farther one would show in front.
 ldy #NB+NF+4
 ldx #4
 stx ostep
 ldx #0
 stx oend
 lda drawn
 lsr
 bcc oset
 ldx nproj
 cpx #8
 bcs oset
opair:            ; each entity against the ones before it in the list
 dex
 bmi oback
 stx c1
 lda plist,x
 tay
 lda escx,y
 sta sx
 lda eq,y
 sta t
ocmp:
 dex
 bmi onext
 ldy plist,x
 clc
 lda t
 adc eq,y         ; half of each is at most half its q wide
 ror
 clc
 adc #8
 sta t+1
 sec
 lda sx
 sbc escx,y
 bcs :+
 eor #$ff
 adc #1
: cmp t+1
 bcs ocmp
 ldy #NB+NF+4      ; too near to each other
 bne oset
onext:
 ldx c1
 jmp opair
oback:
 lda #$fc
 sta ostep
 lda #NB+NF
 sta oend
 ldy #252
oset:
 sty oamx
; nearest to farthest, 7 at most
 lda nproj
 sta nleft
nearest:
 dec nleft
 bmi sdone
 lda #0
 tay
: ldx plist,y
 cmp eqs,x
 bcs :+
 lda eqs,x
 stx ei
: iny
 cpy nproj
 bcc :--
 ldx ei
 lda eqs,x
 sta q
 lda #0
 sta eqs,x
 jsr drawent
 lda oamx
 cmp oend
 beq sdone
 lda nsl
 cmp #7
 bcc nearest
sdone:
 lda #WRENDER
 sta $5115
 rts
bobs: .byte 0,1,2,1
slots: .byte 0,1,2,3,5,6,7
slott: .byte 0,64,128,192,65,129,193

.macro ABS16 src,dst
.local pos,done
 lda src+1
 bpl pos
 sec
 lda #0
 sbc src
 sta dst
 lda #0
 sbc src+1
 sta dst+1
 jmp done
pos:
 sta dst+1
 lda src
 sta dst
done:
.endmacro
.macro ROT sa,sb     ; acc = first product (sign sa) + second product (sign sb)
.local neg,done
 lda sa            ; add the sizes, or subtract them, then give the sign of the first
 eor sb
 bmi neg
 clc
 lda acc
 adc res
 sta acc
 lda acc+1
 adc res+1
 sta acc+1
 jmp done
neg:
 sec
 lda acc
 sbc res
 sta acc
 lda acc+1
 sbc res+1
 sta acc+1
done:
 lda sa
 bpl :+
 sec
 lda #0
 sbc acc
 sta acc
 lda #0
 sbc acc+1
 sta acc+1
:
.endmacro
project:
 lda rx+1         ; signs of the two halves of the depth
 eor cosg
 sta sgn
 lda rx+3
 eor sing
 sta hi
 and sgn
 bpl :+
 rts              ; both negative: behind the player
:
 ABS16 rx,absx
 ABS16 rx+2,absy
 lda cosa
 SETMUL
 MUL16 absx,acc
 lda sina
 SETMUL
 MUL16 absy,res
 ROT sgn,hi        ; depth
 lda acc+1
 bmi sr
 bne :+
 lda acc
 cmp #$80
 bcs :+
sr: rts
: lsr acc+1
 ror acc
 lsr acc+1
 ror acc
 ldy acc
 lda acc+1
 beq :+
 cmp #2
 bcs sr
 ldx hgt+256,y
 lda rec+256,y
 jmp :++
: ldx hgt,y
 lda rec,y
: stx q
 pha
 lda cosa
 SETMUL
 MUL16 absy,acc
 lda sina
 SETMUL
 MUL16 absx,res
 lda rx+3
 eor cosg
 sta sgn
 lda rx+1
 eor sing
 eor #$80
 sta hi
 ROT sgn,hi        ; lateral offset
 lda acc+1
 sta flip
 bpl :+
 sec
 lda #0
 sbc acc
 sta acc
 lda #0
 sbc acc+1
 sta acc+1
: pla
 SETMUL
 MUL16 acc,res
 lda res+1
 bne sr2
 lda res
 cmp #120
 bcc :+
sr2: rts
:
 ldx ei
 lda flip
 bmi :+
 lda #128
 clc
 adc res
 jmp :++
: lda #128
 sec
 sbc res
: sta escx,x
 lda q
 sta eq,x
 sta eqs,x
 txa
 ldy nproj
 sta plist,y
 inc nproj
 rts

nextt:            ; next of the four tables of a set
 lda p
 clc
 adc #160
 sta p
 bcc dskip
 inc p+1
dskip: rts
drawent:         ; entity ei, half height q
 ldx ei
 lda enty,x
 beq :+
 sec              ; an item: the last set
 sbc #1
 ldy #ITEMSET
 bne pose
: jsr game_pose
pose:             ; A = pose, Y = set
 sty set
 asl
 asl
 asl
 asl
 sta t
 ldx q
 lda esz,x
 cpy #BIGSET
 bne :+
 lda nsl          ; the boss takes two banks in a row
 cmp #6
 bcs dskip
 cmp #3
 bne :++
 inc nsl
: jmp :++
: lda eszb,x
 clc
 adc #16
: sta siz
 tax
 lda ew,x
 sta wid
 sta r1           ; all of it behind walls? Then there is nothing to do
 asl
 asl
 sta sx
 ldy ei
 sec
 lda escx,y
 sbc sx
 sta sx
: lda sx
 cmp #24
 bcc :+
 cmp #225
 bcs :+
 sec
 sbc #20
 lsr
 lsr
 lsr
 tay
 lda q
 cmp qa,y
 bcc :+
 cmp qa+1,y
 bcs seen
: lda sx
 clc
 adc #8
 sta sx
 dec r1
 bne :--
 rts
seen:
 lda eh,x
 sta rows
 txa
 and #15
 ora t
 tay
 ldx set
 lda setb,x
 sta $5115
 lda setl,x
 sta p
 lda seth,x
 sta p+1
 lda (p),y
 sta ebank
 jsr nextt
 lda (p),y
 sta t
 and #3
 sta bankh
 lda t
 lsr
 lsr
 ldx nsl
 clc
 adc slott,x
 sta tbase
 jsr nextt
 lda (p),y
 pha
 jsr nextt
 lda (p),y
 sta p+1
 pla
 sta p
 lda wid
 asl
 asl
 sta sx
 ldx ei
 lda #0
 sta caim
 lda enty,x       ; possible target?
 ora eaim
 bne noaim
 lda est,x
 cmp #E_DOWN
 bcs noaim
 inc caim
noaim:
 sec
 lda escx,x
 sbc sx
 sta sx
 lda rows
 asl
 asl
 asl
 asl
 sta t
 ldy q
 lda enty,x
 bne :+            ; things on the floor slide out of view under the player
 lda est,x
 cmp #E_DOWN
 bcs :+
 cpy #48
 bcc :+
 ldy #47           ; soldiers keep their feet in view
: tya
 clc
 adc #79
 sta yend
 sec
 sbc t
 sta sy
 lda #0
 sta c1
 lda #8
 sta sdx
 lda drawn         ; start from the other side on alternate images:
 lsr               ; with too many sprites on a line, flicker instead of vanishing
 bcc :+
 bit ostep         ; not if the list is being filled from the end: that already turns the columns round
 bmi :+
 ldy wid
 dey
 sty c1
 tya
 asl
 asl
 asl
 clc
 adc sx
 sta sx
 lda #$f8
 sta sdx
: lda wid
 sta r1
ecol:
 lda sx
 cmp #24
 bcc enext
 cmp #225
 bcs enext
 sec
 sbc #20
 lsr
 lsr
 lsr
 tay
 lda q
 cmp qa,y        ; hidden if the wall is nearer at either edge of the strip
 bcc enext
 cmp qa+1,y
 bcc enext
 ldx ei
 inc evis,x
 lda caim         ; a visible column near the crosshair can be hit
 beq :+
 lda sx
 sec
 sbc #112
 cmp #25
 bcs :+
 inx
 stx eaim
 lda #0
 sta caim
: lda sy
 sta t
 ldx oamx
 ldy c1
erow:
 lda (p),y
 bmi eskip        ; empty piece: no sprite
 sta $0202,x
 lda t
 sta $0200,x
 tya
 asl
 adc tbase
 sta $0201,x
 lda sx
 sta $0203,x
 txa
 clc
 adc ostep
 tax
 cpx oend
 beq efull
eskip:
 lda t
 clc
 adc #16
 sta t
 tya
 clc
 adc wid
 tay
 lda t
 cmp yend
 bcc erow
 stx oamx
enext:
 lda sx
 clc
 adc sdx
 sta sx
 lda c1
 ldy sdx
 bmi :+
 clc
 adc #1
 bne :++
: sec
 sbc #1
: sta c1
 dec r1
 beq eend
 jmp ecol
efull:
 stx oamx
eend:
 ldx ei
 lda evis,x
 beq :+
 ldy nsl
 ldx slots,y
 lda ebank
 sta sbk,x
 lda bankh
 sta sbkh,x
 inc nsl
 lda set
 cmp #BIGSET
 bne :+
 inc nsl
 clc
 lda ebank
 adc #1
 sta sbk+1,x
 lda bankh
 adc #0
 sta sbkh+1,x
: rts
crosshair:
 lda #75
 sta $0200+NB+NF
 lda #125
 sta $0203+NB+NF
 lda #2
 sta $0202+NB+NF
 ldx #CR
 lda eaim
 beq :+
 ldx #CR+2
: txa
 sta $0201+NB+NF
 rts
