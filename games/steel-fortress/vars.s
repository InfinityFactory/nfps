; Steel Fortress - variables of the game
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
.segment "ZEROPAGE"
hp: .res 1       ; health
ammo: .res 1     ; ammunition
hurt: .res 1     ; red flash timer
dtim: .res 1     ; wait after death or victory
hdirty: .res 1   ; HUD must be redrawn
key: .res 1      ; player has the key
mtim: .res 1     ; time left for the message
gstate: .res 1   ; 0 pictures, 1 playing, 2 dead, 3 won
kills: .res 2    ; soldiers killed, tens and units
hflash: .res 1   ; pick-up flash timer
wown: .res 1     ; weapons found, one bit each
mtype: .res 1    ; message shown while playing
dmg: .res 1      ; damage of the shot
hs: .res 5       ; score tiles
espd: .res 1     ; speed of the soldier
.segment "WRAM"
level: .res 1    ; 0-9
skill: .res 1    ; how much better soldiers aim than in the first level
lbells: .res 1   ; bells found in this level
tframe: .res 1   ; time spent in it
tsec: .res 1
tmin: .res 1
saved: .res 10   ; what the player had at the start of the level: see keep
code: .res 4     ; code being entered
cpos: .res 1     ; and letter being changed
tbuf: .res 160   ; page of text with numbers to fill in
secrets: .res 1  ; secret doors opened
pushc: .res 1    ; the door being pushed
pushn: .res 1    ; for how many ticks
pushed: .res 1   ; not zero if pushed just now
hb: .res 13      ; digit tiles, top row: health 0-5, ammo 6-9
hb2: .res 10     ; digit tiles, bottom row
bells: .res 1    ; bells found in all levels
score: .res 5    ; score digits
etim: .res NENT   ; time left in the state
efire: .res NENT  ; time before aiming
ehp: .res NENT    ; hits left
wand: .res NENT   ; time left wandering
wx: .res NENT     ; wander direction
wy: .res NENT
body: .res 3     ; soldiers left on the floor, the last one first; $ff = none
hk: .res 3       ; key indicator tiles
