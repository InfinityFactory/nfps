; Steel Fortress - game flow, soldiers, weapons and items
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
.include "hud.s"
newlevel:         ; everything in place
 lda level
 asl
 asl
 sta skill
 lda level
 jsr loadlevel
 ldx #NENT-1
: ldy etyp,x
 lda mhp,y
 sta ehp,x
 lda #0
 sta wand,x
 dex
 bpl :-
 stx body
 stx body+1
 stx body+2
 sta key
 sta secrets
 sta pushn
 sta mtim
 sta kills
 sta kills+1
 sta lbells
 sta tframe
 sta tsec
 sta tmin
 sta hurt
 sta hflash
 rts
; what the engine asks for
game_tick:        ; 60 times a second
 lda gstate
 cmp #1
 beq play
 dec dtim         ; dead or victorious
 beq :+
 rts
: lda gstate
 cmp #2
 beq :+
 jmp nextlevel
: inc dtim
 bit newp         ; after the wait: fire to try again
 bmi :+
 rts
: jmp retry
play:
 lda newp         ; Start: the map
 and #$10
 beq :+
 jsr showmap
 lda #1
 sta hdirty
 lda #20          ; the button that closes it does not fire
 sta gcd
 rts
: lda pushed       ; the player let go of the door
 bne :+
 sta pushn
 beq :++
: dec pushed
: inc tframe       ; how long the level takes
 lda tframe
 cmp #60
 bcc :+
 lda #0
 sta tframe
 inc tsec
 lda tsec
 cmp #60
 bcc :+
 lda #0
 sta tsec
 inc tmin
: jsr move
 lda gunt
 beq :+
 dec gunt
 cmp #26
 bne :+
 ldx wpn          ; only the shotgun has a pump
 dex
 bne :+
 NSE N_PUMP
: lda gcd
 beq :+
 dec gcd
: lda hurt
 beq :+
 dec hurt
: lda mtim
 beq :+
 dec mtim
: lda newp         ; Select: next weapon found
 and #$20
 beq :++
 lda gunt
 bne :++
 ldy wpn
: iny
 tya
 and #3
 tay
 lda wbit,y
 and wown
 beq :-
 sty wpn
: bit pad          ; holding the button reloads and fires again
 bpl aj
 lda gcd
 beq :+
aj: jmp ai
:
 ldy wpn
 lda ammo
 cmp wcost,y
 bcs shoot
 lda #20          ; no ammunition: strike with the weapon, at arm's length
 sta gcd
 lda wflash,y     ; the recoil without the flash
 sta gunt
 NSE N_PUMP
 ldx eaim
 beq aj
 dex
 lda eq,x
 cmp #60
 bcc aj
 lda #1
 sta dmg
 jsr hitman
 jmp ai
shoot:
 sbc wcost,y      ; C=1
 sta ammo
 lda wtime,y
 sta gunt
 sta gcd
 sta hdirty
 lda wsound,y
 sta nreq
 ldx nent         ; the noise alerts everyone within 4 cells
 dex
hear:
 lda enty,x
 ora est,x
 bne :+
 sec
 lda exh,x
 sbc pxh
 clc
 adc #4
 cmp #9
 bcs :+
 sec
 lda eyh,x
 sbc pyh
 clc
 adc #4
 cmp #9
 bcs :+
 lda #1
 sta est,x
 txa
 asl
 asl
 asl
 ora #48
 sta efire,x
: dex
 bpl hear
 ldx eaim
 beq aj
 dex
 ldy wpn
 lda wdamage,y
 sta dmg
 lda eq,x
 cmp #30
 bcc :+
 lda wclose,y
 sta dmg
: jsr hitman
 jmp ai
wbit: .byte 1,2,4,8     ; the fourth is never found
hitman:           ; soldier X takes dmg hits
 lda est,x
 cmp #5
 bcs hmend
 sec
 lda ehp,x
 sbc dmg
 beq kill
 bcc kill
 sta ehp,x
 SFX S_HITS
 ldy etyp,x
 cpy #BIGSET      ; the boss does not flinch, it only notices you
 bne :+
 lda est,x
 bne hmend
 lda #30
 sta efire,x
 lda #1
 bne hmst
: lda #14
 sta etim,x
 lda #4
hmst: sta est,x
hmend: rts
kill:
 jsr bury
 lda #5
 sta est,x
 lda #22
 sta etim,x
 SFX S_DIE
 lda #4
 jsr addammo
 inc kills+1
 lda kills+1
 cmp #10
 bcc :+
 lda #0
 sta kills+1
 inc kills
: ldy etyp,x
 lda mpoints,y
 ldy #2
addscore:         ; add A to digit Y of the score
 clc
 adc score,y
: cmp #10
 bcc :+
 sbc #10
 pha
 lda score-1,y    ; carry; the first digit never needs it
 adc #0
 sta score-1,y
 pla
: sta score,y
 dey
 beq :+
 lda score,y
 bcc :--
: lda #1
 sta hdirty
 rts
bury:             ; soldier X falls: three bodies at most, the oldest goes
 ldy body+2
 bmi :+
 lda #E_GONE
 sta est,y
: lda body+1
 sta body+2
 lda body
 sta body+1
 stx body
 rts
ai:
 ldx nent
 dex
ailoop:
 stx ei
 lda enty,x
 beq soldier
 jmp item
soldier:
 ldy est,x
 lda aijh,y
 pha
 lda aijl,y
 pha
 rts
aijl: .lobytes aidle-1,awalk-1,aaim-1,afire-1,ahit-1,ady-1,anext-1,anext-1
aijh: .hibytes aidle-1,awalk-1,aaim-1,afire-1,ahit-1,ady-1,anext-1,anext-1
aidle:
 lda evis,x
 beq anext
 lda #1
 sta est,x
 lda seed
 and #31
 ora #32
 sta efire,x
 SFX S_ALERT
anext:
 ldx ei
 dex
 bpl ailoop
 rts
ahit:
afire:
 dec etim,x
 bne anext
 lda #1
 sta est,x
 bne anext
ady:
 dec etim,x
 bne anext
 lda #6
 sta est,x
 bne anext
aaim:
 dec etim,x
 bne anext
 lda evis,x
 bne :+
 lda #1           ; the player hid in time
 sta est,x
 bne anext
: lda #3
 sta est,x
 lda #9
 sta etim,x
 NSE N_ESHOT
 jsr rnd8
 ldy etyp,x
 lda eq,x         ; the closer, the more accurate
 clc
 adc maccur,y
 bcs :+
 adc skill        ; and they get better from level to level
 bcc :++
: lda #255
:
 ldy mhold
 beq :+
 sec
 sbc #35          ; a moving player is harder to hit
: cmp seed
 bcc anext
 lda #10
 sta hurt
 sta hdirty
 SFX S_HURT
 lda seed
 and #3
 ldy etyp,x
 clc
 adc mdamage,y
 sta t
 sec
 lda hp
 sbc t
 beq dead
 bcc dead
 sta hp
 jmp anext
dead:
 lda #0
 sta hp
 sta muson
 lda #2
 sta gstate
 lda #90
 sta dtim
 SFX S_DIE
 rts
awalk:
 ldy etyp,x
 lda mspeed,y
 sta espd
 dec efire,x
 bne wk
 jsr rnd8
 ldx ei
 ldy etyp,x
 and mwait,y
 clc
 adc mwmin,y
 sta efire,x
 lda evis,x
 beq wk
 lda #2
 sta est,x
 lda maim,y
 sta etim,x
 jmp anext
wk:
 jsr rel
 lda wand,x
 beq :+
 dec wand,x
 lda wx,x
 sta rx+1
 lda wy,x
 sta rx+3
 jmp go2
: txa             ; too close to a comrade? go another way
 clc
 adc cnt
 and #NENT-1
 tay
 lda enty,y
 bne nomate
 cpy ei
 beq nomate
 lda est,y
 cmp #5
 bcs nomate
 lda exh,x
 cmp exh,y
 bne nomate
 lda eyh,x
 cmp eyh,y
 bne nomate
 jmp turn
nomate:
 ldy #1
 lda evis,x
 beq :+
 iny
: sty t
 tya
 asl
 sta t+1
 lda rx+1
 clc
 adc t
 cmp t+1
 bcs go2
 lda rx+3
 clc
 adc t
 cmp t+1
 bcs go2
 lda evis,x
 beq turn
 jmp anext
go2:
 lda #0
 sta moved
 tax
 jsr estep
 ldx #2
 jsr estep
 ldx ei
 lda moved
 ora wand,x
 beq turn
 jmp anext
turn:
 ldx ei
 jsr rnd8
 ora #40
 and #127
 sta wand,x
 lda seed
 and #2
 asl
 sec
 sbc #2
 sta wx,x
 lda seed
 and #4
 sec
 sbc #2
 sta wy,x
 jmp anext
estep:
 lda ei
 cpx #0
 beq :+
 clc
 adc #2*NENT
: sta m
 tay
 lda rx+1,x
 bmi eplus
 bne eminus
 lda rx,x
 cmp #$20
 bcc er2
eminus:
 sec
 lda exl,y
 sbc espd
 sta d
 lda exh,y
 sbc #0
 sta d+1
 sec
 lda d
 sbc #$50
 lda d+1
 sbc #0
 jmp echk
eplus:
 cmp #$ff
 bne :+
 lda rx,x
 cmp #$e0
 bcs er2
: clc
 lda exl,y
 adc espd
 sta d
 lda exh,y
 adc #0
 sta d+1
 clc
 lda d
 adc #$50
 lda d+1
 adc #0
echk:
 ldy ei
 cpx #0
 bne :+
 sta t
 lda eyh,y
 asl
 asl
 asl
 asl
 ora t
 jmp :++
: asl
 asl
 asl
 asl
 ora exh,y
: tay
 lda map,y
 bne er2
 ldy m
 lda d
 sta exl,y
 lda d+1
 sta exh,y
 inc moved
er2: rts
addammo:
 clc
 adc ammo
 cmp #100
 bcc :+
 lda #99
: sta ammo
 lda #1
 sta hdirty
 rts
item:
 lda est,x
 bne iq
 sec              ; first a quick look at the cells
 lda exh,x
 sbc pxh
 clc
 adc #1
 cmp #3
 bcs iq
 sec
 lda eyh,x
 sbc pyh
 clc
 adc #1
 cmp #3
 bcc :+
iq: jmp anext
: jsr rel
 ldy #2
: lda rx+1,y      ; within half a cell on both axes
 beq :+
 cmp #$ff
 bne iq2
 lda rx,y
 cmp #$70
 bcc iq2
 bcs :++
: lda rx,y
 cmp #$90
 bcs iq2
: dey
 dey
 bpl :---
 ldy enty,x
 dey
 bne notmed
 lda hp
 cmp #100
 bcs iq2          ; full health: leave it there
 adc #25
 cmp #100
 bcc :+
 lda #100
: sta hp
 lda #1
 sta hdirty
 bne take
iq2: jmp anext
notmed:
 dey
 bne iskey
 lda ammo
 cmp #99
 bcs inext
 lda #20
 jsr addammo
take:
 SFX S_PICK
 bne gone
iskey:
 dey
 beq :+
 cpy #PRIZE-3
 beq abell
 lda wbit,y        ; a weapon: Y = 1-2
 ora wown
 sta wown
 lda gunt
 bne inext        ; not while firing
 sty wpn
 lda #15
 jsr addammo
 jmp take
: lda #1
 sta key
 sta hdirty
 SFX S_KEYS
 bne gone
abell:
 inc bells
 inc lbells
 lda #5           ; 500 points
 ldy #2
 jsr addscore
 SFX S_BELL
gone:
 lda #1
 sta est,x
 lda #6
 sta hflash
inext: jmp anext

game_wall:        ; the player pushes against a wall of kind A, cell Y
 cmp #3
 bcs :+
 rts
: sty m
 sta m+1
 cpy pushc        ; how long has it been pushed?
 beq :+
 sty pushc
 lda #0
 sta pushn
: lda pushn
 cmp #250
 bcs :+
 inc pushn
: lda #2
 sta pushed
 ldx m+1
 cpx #5
 bcs :+
 jmp nokey        ; exit or locked door
:
 lda pushn
 cmp pushmin-5,x
 bne nodoor
 cpx #5
 beq open
 inc secrets
 lda #2           ; 200 points
 tay
 jsr addscore
 lda #M_SECRET
 sta mtype
 lda #90
 sta mtim
 SFX S_KEYS
open:             ; the wall disappears
 NSE N_DOOR
 ldy m
 lda #0
 sta map,y
 jmp redraw
pushmin: .byte 5,30,30 ; ticks to push: door, secret doors
nokey:
 ldy #M_KEY       ; first the key, then the boss
 lda key
 cmp linfo+L_KEY
 bcc shut
 cpx #4
 beq open
 ldx linfo+L_BOSS
 beq won
 lda est-1,x
 cmp #5
 bcs won
 ldy #M_BOSS
shut:
 sty mtype
 lda mtim
 bne nodoor
 lda #90
 sta mtim
 SFX S_NOPE
nodoor: rts
won: lda gstate
 cmp #1
 bne nodoor
 lda #3
 sta gstate
 lda #90
 sta dtim
 lda #0
 sta muson
 SFX S_WIN
 rts

game_pose:        ; soldier X, on screen -> A = pose, Y = set of sprites
 ldy est,x
 cpy #1
 bne :+
 lda cnt          ; walk: 4 frames, out of step between soldiers
 lsr
 lsr
 lsr
 adc ei
 and #3
 jmp gp1
: cpy #5
 bne :+
 lda etim,x
 cmp #11
 lda #8
 bcc gp1
 lda #7
 bne gp1
: lda poses,y
gp1: ldy etyp,x
 rts
poses: .byte 1,1,4,5,6,7,9

game_message:     ; -> A = message over the scene, 0 = none
 ldy gstate
 cpy #1
 beq :+
 lda mstate,y
 rts
: lda mtim
 beq :+
 lda mtype
: rts
mstate: .byte 0,0,M_DEAD,M_WIN
game_written:     ; the message is in buf: nothing to change
 rts
.segment "CODE"
.include "screens.s"
.segment "CODE2"
