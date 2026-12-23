; NFPS - an engine for first-person shooters on the NES (MMC5)
; Variables, startup and main loop. The game is in games/<name>: see "What a game provides" in the README.
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
.include "sizes.inc"
E_DOWN=5         ; entities in this state or a later one are down: no target, no obstacle
E_GONE=7         ; soldiers in this state or a later one are not drawn
; play a pulse or a noise effect
.macro SFX id
 lda #id
 sta preq
.endmacro
.macro NSE id
 lda #id
 sta nreq
.endmacro
.segment "HEADER"
 .byte "NES",$1a,8,128,$51,0,1   ; 128K of program, 1 MB of graphics, 8K of RAM
 .res 7,0
.segment "ZEROPAGE"
cnt: .res 1      ; vblanks counted
drawn: .res 2    ; images completed (16 bit)
ready: .res 1    ; 0 idle, 1 first half, 2 second half, 3 HUD, 4-5 only the columns that changed
vis: .res 1      ; visible name table (0/1)
last: .res 1     ; cnt at the previous image
n: .res 1        ; ticks to run
pad: .res 1      ; buttons held
pxl: .res 1      ; player x (8.8)
pxh: .res 1
pyl: .res 1      ; player y (8.8)
pyh: .res 1
angl: .res 1     ; player angle, 0-1023
angh: .res 1
dir: .res 1      ; angle in 8 bits
idx0: .res 1     ; map cell of the player
idx: .res 1
tx: .res 2       ; ray distance to the next x side
ty: .res 2       ; ray distance to the next y side
dx: .res 2       ; distance between x sides
dy: .res 2       ; distance between y sides
d: .res 2        ; scratch
t: .res 2        ; scratch
col: .res 1      ; column being processed
p: .res 2        ; scratch pointer
q1: .res 2
q2: .res 2
q3: .res 2
q4: .res 2
hi: .res 1       ; quadrant of the ray, or sign
nmen: .res 1     ; soldiers in this level: they are the first entities
nent: .res 1     ; and all its entities
eaim: .res 1     ; entity in the crosshair + 1, 0 none
rx: .res 4       ; entity - player, x and y (8.8)
acc: .res 2      ; rotated coordinate
m: .res 2        ; scratch
res: .res 2      ; product
sgn: .res 1      ; sign
q: .res 1        ; half height on screen
siz: .res 1      ; sprite size, 0-15
wid: .res 1      ; width in 8-pixel columns
rows: .res 1     ; height in 16-pixel rows
sx: .res 1       ; sprite x
sy: .res 1       ; sprite y
flip: .res 1     ; sign of the lateral offset
att: .res 1
tile: .res 1
c1: .res 1       ; column counter
r1: .res 1       ; columns left
gunt: .res 1     ; weapon animation timer: the game sets it, then counts it down
olda: .res 1     ; buttons held on the previous tick
hready: .res 1   ; $80 = status panel ready to upload
thold: .res 1    ; ticks spent turning
tlast: .res 1    ; last turning direction
mhold: .res 1    ; ticks spent walking
ebank: .res 1    ; sprite bank of the entity
qq: .res 2       ; wall height at both sides of the strip
dd: .res 1       ; slope of the strip
combo: .res 1    ; vertical joint in the strip
face: .res 1     ; wall face flags
wb: .res 1       ; wall bank and palette
k0: .res 1       ; first wall tile
rs: .res 1       ; first wall row
row: .res 1      ; edge row
mn: .res 1       ; highest point of the edge
ex: .res 2       ; pointer into ebuf
np: .res 2       ; pointer into buf
fp: .res 2       ; floor and ceiling tiles of the column
bgc: .res 1      ; backdrop colour
moved: .res 1    ; axes moved on
gcd: .res 1      ; time before the next shot
side: .res 1     ; current step
hidx: .res 1     ; map cell hit by the ray
newp: .res 1     ; buttons just pressed
seed: .res 1     ; random seed
ei: .res 1       ; entity being processed
nsl: .res 1      ; sprite bank slots used
oamx: .res 1     ; next free OAM entry
ostep: .res 1    ; from an entry to the next: 4 or -4
oend: .res 1     ; where the entries for entities end
tbase: .res 1    ; first tile of the slot
sdx: .res 1      ; column direction
yend: .res 1     ; bottom line of the sprite
caim: .res 1     ; entity can still be aimed at
preq: .res 1     ; pulse effect requested
nreq: .res 1     ; noise effect requested
mustart: .res 1  ; number of the song to start
msong: .res 1    ; song being played
muson: .res 1    ; music playing
mtk: .res 1      ; frames left in the music row
mrow: .res 1     ; music row
mord: .res 1     ; position in the song
v1: .res 1       ; lead volume
v2: .res 1       ; harmony volume
p2h: .res 1      ; last high period of pulse 2
psp: .res 2      ; pulse effect pointer
nsp: .res 1      ; noise effect position
dsp: .res 1      ; drum position
padn: .res 1     ; buttons read in vblank
pada: .res 1     ; buttons pressed since the last image
sp5: .res 2      ; pattern pointer
still: .res 1    ; same view as the last image
nch0: .res 1     ; columns that changed, 0-15 and 16-25
nch1: .res 1
short: .res 1    ; ray between two others on the same wall: 1 x side, $80 y side
nproj: .res 1    ; entities on screen
nleft: .res 1    ; and how many are still to draw
dirty: .res 1    ; a message was written over the last image
absx: .res 2     ; distance of the entity in x and y, without sign
absy: .res 2
cosa: .res 1     ; cosine and sine of the view: size, then sign in bit 7
sina: .res 1
cosg: .res 1
sing: .res 1
qa: .res 28      ; wall height per ray (0-128)
prs: .res 26     ; first wall row in the previous image
wpn: .res 1      ; weapon in hand
wshown: .res 1   ; weapon whose sprites are in OAM
wbase: .res 1    ; first frame of the weapon in gbl
gshown: .res 1   ; frame of the weapon whose sprites are in OAM
set: .res 1      ; sprite set of the entity
bankh: .res 1    ; high bits of its bank
ftmr: .res 1     ; shot timer above which the flash is visible
flash: .res NF   ; sprites of the muzzle flash
FAST=10          ; columns that fit in one vblank with the sprites
.segment "COLUMNS" ; what each column of the window shows: if it is the same, it is not drawn again
sk0: .res 26     ; first wall tile
swb: .res 26     ; wall bank and palette, $ff = draw it anyway
smn: .res 26     ; highest point
sdd: .res 26     ; slope
chx: .res FAST*2 ; the columns that changed, 0-15 and then 16-25: offset in their page of buf
cha: .res FAST*2 ; and low byte of the screen address
chg: .res 26     ; not zero: the column changed
hc: .res 28      ; map cell hit by each even ray
.segment "BSS"
buf: .res 416    ; tiles of the window, by column (starts on a page)
ua: .res 28      ; position along the wall
ka: .res 28      ; which face
opose: .res 6    ; position and angle of the last image drawn
fa: .res 28      ; bit7 = door, bit6 = colour, bit0 = shaded side
 .res 6
ebuf: .res 416   ; bank and palette of the window, by column (starts on a page)
exl: .res NENT    ; entity positions (8.8)
exh: .res NENT
eyl: .res NENT
eyh: .res NENT
est: .res NENT    ; entity state: the game decides, but see E_DOWN; an item with a state was taken
evis: .res NENT   ; visible columns
eq: .res NENT     ; half height on screen
eqs: .res NENT    ; same, consumed while sorting: only for the entities in plist
escx: .res NENT   ; screen x of the centre
plist: .res NENT ; the nproj entities on screen
sbk: .res 8      ; sprite banks
sbkh: .res 8     ; and their high bits
.segment "WRAM"
ktab: .res KROWS*2*NLV ; first tile and bank of every column of wall, by height: copied from ktrom
map: .res 256    ; the level: kind of wall of each cell, 0 = none. The game may change it, then calls redraw
known: .res 256   ; not zero: the player has seen this cell, see showmap
enty: .res NENT  ; 0 = soldier, otherwise kind of item
etyp: .res NENT  ; type of soldier
linfo: .res 16   ; what else level.py says about the level: see L_... in entities.s
nobg: .res 1     ; not zero: no 3D view, in vblank there is only the sound
.include "vars.s"    ; variables of the game
.assert <buf=0 && <ebuf=0,error,"buf and ebuf must start on a page"
.segment "CODE"
; set A as the multiplier
.macro SETMUL
 sta $5205
.endmacro
.macro MUL16 src,dst
 lda src
 sta $5206
 lda $5206
 sta dst
 lda src+1
 sta $5206
 lda $5205
 clc
 adc dst
 sta dst
 lda $5206
 adc #0
 sta dst+1
.endmacro
reset:
 sei
 cld
 ldx #$ff
 txs
 inx
 stx $2000
 stx $2001
 stx $4010
 lda #$40
 sta $4017
 bit $2002
: bit $2002
 bpl :-
 txa
: sta $00,x
 sta $0200,x
 sta $0300,x
 sta $0400,x
 sta $0500,x
 sta $0600,x
 sta $0700,x
 inx
 bne :-
 lda #$60        ; the RAM on the cartridge too
 sta p+1
 txa
 tay
 ldx #$20
: sta (p),y
 iny
 bne :-
 inc p+1
 dex
 bne :-
; the table of the walls is too large to stay in the bank of the renderer
 stx p
 stx m
 lda #>ktrom
 sta p+1
 lda #>ktab
 sta m+1
 ldx #>(KROWS*2*NLV+255)
: lda (p),y
 sta (m),y
 iny
 bne :-
 inc p+1
 inc m+1
 dex
 bne :-
: bit $2002
 bpl :-
 lda #$44        ; two name tables side by side
 sta $5105
 lda #3
 sta $5101
 lda #1
 sta $5130       ; sprites in the second half of CHR
 lda #64
 sta $5124
 lda #0
 sta $5120
 sta $5130
 lda #144
 sta $5203
 ldx #7
 lda #1
: sta sbkh,x
 dex
 bpl :-
 lda #$0f        ; audio
 sta $4015
 lda #$30
 sta $4000
 sta $4004
 sta $400c
 lda #$08
 sta $4001
 sta $4005
 sta $400f
 lda #0
 sta $2003
 lda #$5a
 sta seed
 sta nobg         ; the game starts with the 3D view off, and turns it on with "window"
 lda #$88
 sta $2000
 cli
 jsr game_init
main:
 lda cnt
 tax
 sec
 sbc last
 stx last
 sta n
 beq cast
: jsr rpad
 jsr rnd8
 jsr game_tick
 dec n
 bne :-
.include "render.s"
.include "sprites.s"
.segment "CODE2"
.include "entities.s"
.include "screen.s"
.include "player.s"
.include "text.s"
.include "audio.s"
.include "game.s"
.include "video.s"
.segment "RODATA"
.include "tables.inc"
.segment "VECTORS"
 .word nmi,boot,irq
.segment "CHARS"
 .incbin "chr.bin"
