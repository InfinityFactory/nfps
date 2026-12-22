; Steel Fortress - title, codes, story and results: everything that happens between one level and the next
; a page of story.py, all at once
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
.macro PAGE text
 lda #WSTORY
 sta $5115
 jsr cleartext
 lda #<text
 sta p
 lda #>text
 sta p+1
 lda #28
 sta fast
 jsr typeon
.endmacro
.macro COPYTEXT text
 lda #<text
 sta p
 lda #>text
 sta p+1
 jsr copytext
.endmacro
game_init:        ; at power on, and after the end
title:
 lda #0
 sta gstate
 sta level
 lda #MUS_GAME
 sta mustart
 lda #PIC_TITLE
 jsr picture
titletext:
 PAGE textTITLE
: jsr frame
 jsr rpad
 inc seed
 lda newp
 and #$20
 bne entercode
 lda newp
 and #$90
 beq :-
 lda #MUS_STORY   ; the introduction
 sta mustart
 lda #0
 jsr tell
 jsr newgame
 jmp briefing
newgame:
 ldx #4
 lda #0
 sta wpn
 sta bells
: sta score,x
 dex
 bpl :-
 lda #100
 sta hp
 lda #25
 sta ammo
 lda #1           ; only the pistol
 sta wown
 rts
entercode:
 PAGE textCODE
 ldx #3
 lda #'A'-32
: sta code,x
 dex
 bpl :-
 inx
 stx cpos
codeloop:
 jsr frame
 lda #$22          ; the four letters, the one being changed blinks
 sta $2006
 lda #$ed
 sta $2006
 ldx #0
: lda code,x
 cpx cpos
 bne :+
 ldy cnt
 cpy #0
 bmi :+
 clc
 adc #64
: sta $2007
 lda #0
 sta $2007
 inx
 cpx #4
 bne :--
 jsr scroll0
 jsr rpad
 ldx cpos
 lda newp
 lsr
 bcc :+
 inx
: lsr
 bcc :+
 dex
: pha
 txa
 and #3
 sta cpos
 tax
 pla
 ldy code,x
 lsr
 bcc :+
 dey
: lsr
 bcc :+
 iny
: cpy #'A'-33
 bne :+
 ldy #'Z'-32
: cpy #'Z'-31
 bne :+
 ldy #'A'-32
: tya
 sta code,x
 lda newp
 and #$20
 bne :+
 lda newp
 and #$90
 beq codeloop
 ldx #1           ; is it the code of a level?
codelev:
 txa
 asl
 asl
 tay
 lda codes,y
 cmp code
 bne codeno
 lda codes+1,y
 cmp code+1
 bne codeno
 lda codes+2,y
 cmp code+2
 bne codeno
 lda codes+3,y
 cmp code+3
 beq codeyes
codeno:
 inx
 cpx #NLEVELS
 bcc codelev
 SFX S_NOPE
: jmp titletext
codeyes:
 stx level
 SFX S_KEYS
 jsr newgame
 lda #60
 sta ammo
 ldx level        ; the weapons of the levels before
 lda cweap,x
 sta wown
briefing:         ; the story of the level, then the level
 ldx level
 inx
 txa
 jsr tell
keep:             ; what the player has now, in case they die
 lda hp
 sta saved
 lda ammo
 sta saved+1
 lda wown
 sta saved+2
 lda wpn
 sta saved+3
 ldx #4
: lda score,x
 sta saved+4,x
 dex
 bpl :-
 lda bells
 sta saved+9
 jsr forget
 jsr newlevel
 jsr window
playing:
 lda #1
 sta gstate
 sta hdirty
 lda #30          ; the button that skips the story does not fire
 sta gcd
 lda #MUS_GAME
 ldx level
 cpx #NLEVELS-1
 bne :+
 lda #MUS_BOSS
: sta mustart
 rts
cweap: .byte 1,1,3,3,3,7,7,7,7,7
retry:            ; the same level again
 lda saved
 cmp #60          ; at least this much health
 bcs :+
 lda #60
: sta hp
 lda saved+1
 cmp #25          ; and this much ammunition
 bcs :+
 lda #25
: sta ammo
 lda saved+2
 sta wown
 lda saved+3
 sta wpn
 ldx #4
: lda saved+4,x
 sta score,x
 dex
 bpl :-
 lda saved+9
 sta bells
 jsr newlevel
 jmp playing
nextlevel:
 lda #0
 sta gstate
 lda level
 cmp #NLEVELS-1
 beq ending
 clc
 adc #PIC_DRAIN
 jsr picture
 lda #MUS_STORY
 sta mustart
 jsr results
 inc level
 jmp briefing
ending:
 lda #MUS_STORY
 sta mustart
 lda #NLEVELS+1
 jsr tell
 lda #WSTORY
 sta $5115
 COPYTEXT textTHEEND
 lda bells
 ldx #X_THEEND_11
 jsr two
 ldx #4
: lda score,x
 clc
 adc #16
 sta tbuf+X_THEEND_12,x
 dex
 bpl :-
 jsr showbuf
 jmp title
results:          ; how it went
 lda #WSTORY
 sta $5115
 COPYTEXT textCLEAR
 ldx level
 inx
 txa
 ldx #X_CLEAR_0
 jsr two
 lda kills
 clc
 adc #16
 sta tbuf+X_CLEAR_1
 lda kills+1
 clc
 adc #16
 sta tbuf+X_CLEAR_1+1
 lda nmen
 ldx #X_CLEAR_2
 jsr two
 lda secrets
 clc
 adc #16
 sta tbuf+X_CLEAR_3
 lda linfo+L_SECRET
 clc
 adc #16
 sta tbuf+X_CLEAR_4
 lda lbells
 clc
 adc #16
 sta tbuf+X_CLEAR_5
 lda linfo+L_PRIZE
 clc
 adc #16
 sta tbuf+X_CLEAR_6
 lda tmin
 ldx #X_CLEAR_7
 jsr two
 lda tsec
 ldx #X_CLEAR_8
 jsr two
 ldx #4
: lda score,x
 clc
 adc #16
 sta tbuf+X_CLEAR_9,x
 dex
 bpl :-
 lda level        ; the code of the next level
 asl
 asl
 tay
 ldx #0
: lda codes+4,y
 sta tbuf+X_CLEAR_10,x
 iny
 inx
 cpx #4
 bne :-
showbuf:
 lda #<tbuf
 sta p
 lda #>tbuf
 sta p+1
 jmp typetext
two:              ; number A, two digits, at tbuf+X
 stx m
 jsr tens
 ldx m
 tya
 clc
 adc #16
 sta tbuf,x
 lda t
 clc
 adc #16
 sta tbuf+1,x
 rts
copytext:
 ldy #0
: lda (p),y
 sta tbuf,y
 iny
 cpy #160
 bne :-
 rts
