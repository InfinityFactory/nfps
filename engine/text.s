; NFPS - messages over the scene
; ---------------- messages over the scene
; Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
message:
 jsr game_message
 sta dirty
 tay
 bne :+
 rts
: lda msl-1,y
 sta p
 lda msh-1,y
 sta p+1
 ldy #0
mline:
 lda (p),y
 bpl :+
 jmp game_written
:
 sta col
 iny
 lda (p),y
 sta row
 iny
 lda (p),y
 sta c1
 iny
 lda #0           ; np = buf + col*16 + row
 sta np+1
 lda col
 asl
 asl
 asl
 asl
 rol np+1
 ora row
 sta t
 clc
 adc #<buf
 sta np
 lda np+1
 pha
 adc #>buf
 sta np+1
 lda t
 clc
 adc #<ebuf
 sta ex
 pla
 adc #>ebuf
 sta ex+1
mch:
 ldx col
 lda #0
 sta prs,x         ; the next image has to clean this up
 inc col
 lda (p),y
 iny
 sty t
 ldy #0
 sta (np),y
 lda #HB|$80
 sta (ex),y
 clc
 lda np
 adc #16
 sta np
 bcc :+
 inc np+1
 clc
: lda ex
 adc #16
 sta ex
 bcc :+
 inc ex+1
: ldy t
 dec c1
 bne mch
 beq mline
