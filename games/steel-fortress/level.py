# Steel Fortress - level, soldiers, weapons, messages, music and sound effects.
# T(name, bytes) and const(name, value) make them known to game.s.
# The maps are in levels.py.
# ---- one column for each soldier type
#              rifle off. heavy comm. snow  boss  stoker red guard
# Code: GPL-3.0-only. Contents (what it draws, says or plays): CC BY-NC-ND 4.0. See LICENSING.md
T('mhp',      [2,    2,   6,    3,    4,    40,    4,    4])    # hits
T('mspeed',   [5,    5,   3,    8,    5,    4,    4,    7])     # speed, 1/256 of a cell per tick
T('maim',     [24,   18,  30,   14,   26,   22,    20,   18])    # ticks between aiming and firing
T('mwait',    [63,   63,  31,   63,   63,   15,    31,   31])    # wait before aiming: random part (a mask)
T('mwmin',    [40,   40,  32,   40,   40,   24,    28,   32])    # and fixed part
T('maccur',   [80,   95,  70,   65,   120,  85,    80,   95])    # accuracy
T('mdamage',  [6,    6,   9,    5,    8,    10,    8,    7])
T('mpoints',  [1,    2,   4,    2,    2,    9,    3,    3])     # hundreds of points
PRIZE=THINGS.index('b')                       # the item to be counted in each level: the bells
const('PRIZE',PRIZE)
# ---- one column for each weapon
#              pistol shotgun machine-gun
T('wcost',    [1,     1,      1])       # ammo for each shot
T('wtime',    [16,    36,     6])       # ticks between shots
T('wflash',   [12,    32,     3])       # flash while the timer is above this
T('wdamage',  [1,     2,      1])
T('wclose',   [2,     6,      2])       # damage at close range
sq=[[0]*3+[2]*2+[1]*3+[4]*5+[3]*4,[0,1,2]+[5]*6+[6]*11+[5]*4+[1,1,2]+[4]*6+[3]*4,[0,0,4,3,3,3,3]]
wsq=[];wso=[]
for v in sq: wso.append(len(wsq));wsq+=v
T('wseq',wsq);T('wseqo',wso)
# messages: row, text (centred)
msg('DEAD',[(3," YOU DIED "),(5," PRESS FIRE ")])
msg('KEY',[(3," FIND THE KEY ")])
msg('BOSS',[(3," DEFEAT THE BOSS ")])
msg('SECRET',[(3," A SECRET! ")])
msg('WIN',[(4," LEVEL CLEAR! ")])
T('keyt',labels['KEY']+[chars[' ']]*3)
# ------------ music (original): sixteenth-note rows, '.' = hold, '-' = rest. Columns of a song: lead, rhythm guitar, bass, drums
# Gothic metal in E minor. The guitar plays the fifth above the bass: together, a power chord
FIFTH=lambda s:' '.join(t if t in'.-' else (lambda k:NAMES[k%12]+str(k//12))(N[t[:-1]]+12*int(t[-1])+7) for t in s.split())
NAMES=list(N)
def riff(s): return P32(FIFTH(s)),P32(s)                     # guitar and bass
def gallop(*r): return ' '.join('%s . %s %s'%(n,n,n) for n in r)
E_=P32('- '*32)
RA=riff("E2 . E2 E2 E2 . E2 E2 G2 . E2 E2 A#2 . A2 . E2 . E2 E2 E2 . E2 E2 C3 . B2 . G2 . F#2 .")      # the main riff, with its tritone
RB=riff(gallop('E2','E2','E2','G2','C2','C2','C2','D2'));RC=riff(gallop('A2','A2','A2','C3','B2','B2','B2','D#3'))
RD=riff(gallop('E2','E2','A2','A2','D2','D2','G2','G2'));RE=riff(gallop('C2','C2','F#2','F#2','B2','B2','B2','B2'))
RF=riff("E2 . . . . . E2 E2 A#2 . . . A2 . . . E2 . . . . . E2 E2 F2 . . . D#2 . . .")                 # slow and heavy
LA=P32("E4 . . . . . F#4 . G4 . . . B4 . . . C5 . . . . . B4 . A4 . G4 . F#4 . G4 .")
LB=P32("A4 . . . . . G4 . A4 . . . C5 . E5 . D#5 . . . . . . . F#5 . E5 . D#5 . B4 .")
LC=P32("E5 . . D5 . . B4 . G4 . . . E4 . G4 . C5 . . B4 . . G4 . E4 . G4 . C5 . D5 .")
LD=P32("E5 . . C5 . . A4 . C5 . E5 . A5 . G5 . F#5 . . . D#5 . . . B4 . D#5 . F#5 . A5 .")
LE=P32("B4 G4 E4 G4 B4 E5 B4 G4 C5 A4 E4 A4 C5 E5 C5 A4 A4 F#4 D4 F#4 A4 D5 A4 F#4 B4 G4 D4 G4 B4 D5 B4 G4")   # an organ toccata
LF=P32("G4 E4 C4 E4 G4 C5 G4 E4 A4 F#4 C4 F#4 A4 C5 A4 F#4 B4 F#4 D#4 F#4 B4 D#5 B4 F#4 A4 C5 B4 A4 G4 F#4 E4 D#4")
LG=P32("E4 . . . . . . . A#4 . . . A4 . . . G4 . . . . . . . F4 . . . D#4 . . .")
D0=dr("k.......k.......k.......k...s.ss");D1=dr("k.kks.kkk.kks.kkk.kks.kkk.kks.kk");D2=dr("k.kks.kkk.kks.kkk.kks.kkssssssss")
D3=dr("k.h.s.h.k.k.s.h.k.h.s.hkk.k.s.h.");D4=dr("k.....kks.......k.....kks...k.ss");D5=dr("kkkkskkkkkkkskkkkkkkskkkkkkkssss")
row=lambda l,r,d:(l,r[0],r[1],d)
tune('GAME',[row(E_,RA,D0),row(E_,RA,D1),row(E_,RA,D2),row(LA,RB,D3),row(LB,RC,D3),row(LC,RB,D3),row(LD,RC,D2),row(LE,RD,D1),row(LF,RE,D1),row(LE,RD,D1),row(LF,RE,D5),row(LG,RF,D4),row(LG,RF,D4),
 row(E_,RA,D1),row(E_,RA,D2)],loop=3,tempo=6)
# The story: a slow song of bells, without drums
ZD=dr('.'*32)
SA=P32("B4 . . . . . . . G4 . . . . . . . E4 . . . . . F#4 . G4 . . . . . . .");SB=P32("C5 . . . . . . . B4 . . . . . . . A4 . . . . . F#4 . D#4 . . . . . . .")
SC=P32("E5 . . . . . D#5 . B4 . . . . . . . G4 . . . . . A#4 . B4 . . . . . . .");SD=P32("C5 . . . B4 . . . A4 . . . F#4 . . . D#4 . . . . . . . . . . . . . . .")
SE=P32("E3 . . . B3 . . . G3 . . . B3 . . . E3 . . . B3 . . . G3 . . . B3 . . .");SF=P32("C3 . . . G3 . . . E3 . . . G3 . . . B2 . . . F#3 . . . D#3 . . . A3 . . .")
SG=P32("E2 . . . . . . . . . . . . . . . E2 . . . . . . . . . . . . . . .");SH=P32("C2 . . . . . . . . . . . . . . . B1 . . . . . . . . . . . . . . .")
tune('STORY',[(E_,SE,SG,ZD),(SA,SE,SG,ZD),(SB,SF,SH,ZD),(SC,SE,SG,ZD),(SD,SF,SH,ZD)],loop=1)
# The last level: the giant walks. Faster, and never at rest: tritones and diminished chords
XB=riff("E2 . E2 E2 E2 . E2 F2 E2 . E2 E2 E2 . E2 G2 E2 . E2 E2 E2 . E2 A#2 . . A2 . G2 . F2 .");XD=riff(gallop('E2','E2','G2','G2','A#2','A#2','C#3','D#3'))
XA=P32("E4 . . . . . F4 . . . E4 . . . D#4 . E4 . . . G4 . . . A#4 . A4 . F4 . D#4 .");XC=P32("B4 . . . A#4 . . . A4 . . . F4 . . . G4 . F4 . E4 . D#4 . E4 . . . . . - .")
XE=P32("E4 G4 A#4 G4 E4 G4 A#4 C#5 G4 A#4 C#5 A#4 G4 A#4 C#5 E5 A#4 C#5 E5 C#5 A#4 C#5 E5 G5 A5 G5 F5 E5 D#5 C5 B4 A#4")
tune('BOSS',[row(E_,XB,D0),row(E_,XB,D5),row(XA,XB,D1),row(XC,XB,D1),row(XE,XD,D5),row(XA,XB,D1),row(XC,XB,D2),row(XE,XD,D5)],loop=1,tempo=5)
# ------------ sound effects. Noise: volume|$30, period ; end = 0
noise('KICK',[(13,9),(12,13),(9,14),(5,15),(2,15)]);noise('SNARE',[(12,5),(10,6),(9,7),(6,7),(4,8),(2,8),(1,8)]);noise('HAT',[(5,1),(2,1)])
noise('SHOT',[(15,8),(15,10),(15,11),(14,12),(13,12),(12,13),(11,13),(10,13),(9,14),(8,14),(7,14),(6,14),(5,14),(4,15),(3,15),(2,15),(1,15)])
noise('PUMP',[(9,3),(7,4),(4,4),(1,4),(1,4),(1,4),(1,4),(1,4),(10,5),(8,3),(5,3),(2,3)])
noise('ESHOT',[(12,6),(12,8),(10,9),(9,10),(7,10),(5,11),(4,11),(3,12),(2,12),(1,12)])
noise('GUN',[(13,5),(11,7),(9,9),(6,10),(4,11),(2,12),(1,12)])
noise('DOOR',[(9,11),(7,12),(5,12),(3,13),(6,13),(8,14),(9,14),(8,14),(7,14),(6,14),(5,14),(10,9),(7,10),(4,11),(2,12)])
noise('TYPE',[(3,3)])
noise('CLICK',[(8,2),(3,2)])
D=0x80;Q=0x40
pulse('HITS',[(Q|13-i,420-i*30) for i in range(8)])
pulse('DIE',[(D|max(2,13-i//2),500*.9**i+(40 if i%4<2 else 0)) for i in range(22)])
pulse('ALERT',[(Q|10,300)]*3+[(Q|10,390)]*4+[(Q|6,360)]*3)
pulse('PICK',[(D|11,f) for f in(660,660,880,880,1320,1320,1320)]+[(D|v,1320) for v in(8,6,4,2)])
pulse('KEYS',[(D|12,f) for f in(523,523,523,659,659,659,784,784,784,1046,1046,1046,1046)]+[(D|v,1046) for v in(9,7,5,3,1)])
pulse('BELL',[(Q|max(1,15-i//3),1568 if i%2 else 988) for i in range(42)])
pulse('HURT',[(Q|14-i,170-i*8) for i in range(12)])
pulse('NOPE',[(Q|11,140)]*5+[(Q|1,140)]*3+[(Q|11,110)]*8)
win=[]
for f,n in((523,6),(659,6),(784,6),(1046,12),(784,6),(1046,24)): win+=[(D|max(3,13-i//2),f) for i in range(n)]
pulse('WIN',win[::2])
T('wsound',[nid[k] for k in('GUN','SHOT','GUN')])     # one for each weapon
