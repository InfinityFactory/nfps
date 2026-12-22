; NFPS - entities (soldiers and items) and random numbers
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
rnd8:
 lda seed
 asl
 bcc :+
 eor #$1d
: sta seed
 rts
; What linfo holds: start of the player (cell and quarter turns), how many soldiers and entities,
; 1 + the entity that is the boss (0 = none), if there is a key, how many secret doors and entities
; of the kind the game counts, then the wall colours
L_X=0
L_Y=1
L_ANG=2
L_MEN=3
L_ENT=4
L_BOSS=5
L_KEY=6
L_SECRET=7
L_PRIZE=8
L_PAL=9
loadlevel:        ; level A: map, player and entities in place
 tax
 lda #WLEVELS
 sta $5115
 txa
 clc
 adc #>lvmap
 sta p+1
 lda #0
 sta p
 tay
: lda (p),y
 sta map,y
 iny
 bne :-
 lda lvil,x
 sta p
 lda lvih,x
 sta p+1
 ldy #15
: lda (p),y
 sta linfo,y
 dey
 bpl :-
 lda lvel,x
 sta p
 lda lveh,x
 sta p+1
 ldy #0           ; four tables: kind of item, type of soldier, x, y
 ldx #0
.macro LVTAB dst
.local l
 ldx #0
l: lda (p),y
 sta dst,x
 iny
 inx
 cpx #NENT
 bne l
.endmacro
 LVTAB enty
 LVTAB etyp
 LVTAB exh
 LVTAB eyh
 dex
ldent:
 lda #$80
 sta exl,x
 sta eyl,x
 lda #0
 sta est,x
 sta evis,x
 sta eq,x
 dex
 bpl ldent
 sta eaim
 sta gunt
 sta mhold
 sta thold
 sta angl
 lda #$80
 sta pxl
 sta pyl
 lda linfo+L_X
 sta pxh
 lda linfo+L_Y
 sta pyh
 lda linfo+L_ANG
 sta angh
 lda linfo+L_MEN
 sta nmen
 lda linfo+L_ENT
 sta nent
 lda #WRENDER
 sta $5115
redraw:           ; the map changed: draw again even if the player stands still
 lda #$ff
 sta opose+5
 rts
rel:             ; rx = entity X - player
 sec
 lda exl,x
 sbc pxl
 sta rx
 lda exh,x
 sbc pxh
 sta rx+1
 sec
 lda eyl,x
 sbc pyl
 sta rx+2
 lda eyh,x
 sbc pyh
 sta rx+3
 rts
