# Precomputes all graphics and tables of a game: walls, edges, status panel, sprites, level, music.
# usage: GAME_DIR=games/<name> python3 tools/build_assets.py <output folder>
# The game describes itself in look.py and level.py. Writes chr.bin, tables.inc and sizes.inc
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
import math,os,sys
from sprites import *
sys.path.insert(0,GAME)
from look import *
OUT=sys.argv[1].rstrip('/')+'/';os.makedirs(OUT,exist_ok=True)
BAY=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
consts=[];const=lambda n,v:consts.append('%s=%d\n'%(n,v))
bank=[]                        # banks of 256 tiles (4K)
# ---- slanted edges: index (slope+7)*8+fraction
geo={};eU=[];eL=[]
def gid(g):
  if g not in geo: geo[g]=len(geo)
  return geo[g]
for s in range(-7,8):
  for fr in range(8):
    a,b=(fr,fr+s) if s>=0 else (fr-s,fr)
    eU.append(gid((a,b))); eL.append(gid((a-8,b-8)) if max(a,b)>8 else 255)
# Steeper ones cross up to five tiles. es[eb[slope/2]+fraction/2] is the highest, four entries before is the one below it, 255 = done
STEEP=[(10,2),(14,4),(20,4),(30,4)]          # slope, and the highest point is a multiple of
eS=[];eB=[0]*32
for s,st in STEEP:
  for sg in(1,-1):
    eS+=[255]*4;eB[sg*s//2&31]=len(eS)-1+s//2
    for o in range(2-s,8,2): eS.append((gid((o+s,o)) if sg>0 else gid((o,o+s))) if o%st==0 else 255)
print("edge shapes",len(geo)); assert len(geo)<=255
EB=len(bank)
for sh in(0,1):
  for bot in(0,1):
    for bd in range(2):
      ts=[]
      for (a,b) in geo:
        t=[[0]*8 for _ in range(8)]
        for x in range(8):
          e=a+(b-a)*(x+.5)/8
          for y in range(8):
            Y=7-y if bot else y
            k=Y+.5-e
            t[y][x]=(fringe(bot,bd,x,y) if k<0 else edge(sh,bot,bd,k,x,Y))
        ts.append(t)
      bank.append(ts)
# ---- wall interiors: columns of tiles, one for each height, texture, side and slope of the courses
LV=[*range(4,15),*range(16,31,2),33,36,39,42,46,50,55,60,65,71,78,86,95,105,115,126]
LS=[4,6,8,10,12,14,16,18,20,22,24,27,30,33,36,40,44,48,52,57,62,67,72,77,83,89,96,103,110,118,126]
NLV=len(LV)
near=lambda L:[min(range(len(L)),key=lambda i:abs(L[i]-q)) for q in range(130)]
lv=near(LV);lvs=near(LS)
PAD=[[[0]*8]*8]*8          # the engine may count up to 8 tiles before a wall: never cross tile 0
def column(n):              # room for n tiles in a row -> bank, first tile. Columns as tall as the view need no space before them
  for b in range(len(bank)):
    if len(bank[b])+n<=256: return b,len(bank[b])
  bank.append([] if n==16 else PAD[:]);return len(bank)-1,len(bank[-1])
def wall(L,f,least=lambda q:True,plain=None):   # -> NLV first tiles, NLV banks
  t=[0]*2*NLV
  for l,q in enumerate(L):
    if not least(q): t[l]=plain[l];t[NLV+l]=plain[NLV+l];continue
    r0=max(0,(64-q)>>3);r1=min(15,(63+q)>>3);b,o=column(r1-r0+1)
    t[l]=(o-r0)&255;t[NLV+l]=b
    for r in range(r0,r1+1): bank[b].append([[f(q,x,r*8+j) for x in range(8)] for j in range(8)])
  return t
# Textures: 0 plain, 1-8 with a vertical joint, 9-15 the other seven pieces of a brick, for walls near enough to see them.
# The last piece before a joint is so rare that it shares the tiles of the one before; very near, so do the first two
# Slanted walls have fewer of each. Many share a row of the table: ktr says which row
FLAT=[*range(9),9,10,12,13,14];SLANT=[0,1.5,3.5,5.5,7.5,12]
krow=[];ktr=[]
for sl in(0,7,-7):
  for sh in(0,1):
    base=len(krow);C=SLANT if sl else FLAT
    for c in C:
      cut=lambda q,x,y,c=c:tex(sh,q,c,x,min(max(y,64-q),63+q)) if not sl else tex(sh,q,c,x,y,sl if q<44 else sl*9/7)
      krow.append(wall(LS if sl else LV,cut,lambda q:not c or (q>=14 if c<9 else varied(sh,q) and not(q>=77 and c in(9,13))),krow[-1] if c==13 else krow[base] if c else None))
    for c in range(16):
      if c<9: k=(c+1)//2 if sl else c
      elif sl: k=5 if c>11 else 0
      else: k=[9,10,10,11,12,13,13][c-9]
      ktr.append(base+k)
kdoor=wall(LV,lambda q,x,y:door(q,x,min(max(y,64-q),63+q)))
print("tiles of walls and edges",sum(map(len,bank)),"banks",len(bank),"rows",len(krow),"heights",len(LV),len(LS))
assert len(bank)<64,len(bank)
while len(bank)<63: bank.append(PAD[:])
HB=len(bank); assert HB<64,HB
# ---- status panel
panel()
ht_=[];ix={}
def tid(t):
  t=tuple(map(tuple,t))
  if t not in ix: ix[t]=len(ht_);ht_.append(t)
  return ix[t]
# Ceiling and floor: ground(bot,X,k) = colour k pixels from the edge of the view. They repeat every 8 columns
ct=[tid([[ground(r>7,c*8+x,(127-r*8-y) if r>7 else r*8+y) for x in range(8)] for y in range(8)]) for c in range(8) for r in range(16)]
tt=lambda x,y:tid([bg[y+j][x:x+8] for j in range(8)])
nt=[];xs=[]
for r in range(30):
  for c in range(32):
    win=2<=r<18 and 3<=c<29
    nt.append(ct[(c-3)%8*16+r-2] if win else tt(c*8,r*8))
    xs.append(HB if win else HB|(0xC0 if 22<=r<26 and 12<=c<16 else 0x80))
nt+=[0xAA]*64; xs+=[0]*64      # the palette of the panel, for the first tiles of the picture: see window in screen.s
big=[[],[],[],[]];small=[]
for q in range(10):
  box(0,0,16,24,0); text(2,0,str(q),3,2); text(0,16,str(q),3)
  for i in range(4): big[i].append(tt(i%2*8,i//2*8))
  small.append(tt(0,16))
chars={}
for ch in "ABCDEFGHIKLMNOPRSTUVWXY!/0123456789 ":
  box(0,0,8,8,0); text(1,0,ch,3); chars[ch]=tt(0,0)
def label(s):
  v=[]
  for ch in s: box(0,0,8,8,0); text(1,0,ch,2); v.append(tt(0,0))
  return v
labels={n:label(s) for n,s in LABELS.items()}
print("status panel tiles",len(ht_),"background banks",HB+1); assert len(ht_)<=256
bank.append(ht_)
def pieces(im,force=None,rule=({},(0,1,2,3),{})):
  a=[];t=[]
  for ty in range(0,im.size[1],16):
    for tx in range(0,im.size[0],8):
      n,p=piece(im,tx,ty,force and force(tx,ty),rule); a.append(n);t+=p
  return a,t
HS=[12,14,16,18,21,24,27,31,35,40,46,52,59,66,73,80]     # sizes of soldiers and items
HX=[14,17,20,24,28,32,37,42,48,54,61,68,75,82,89,96]     # sizes of the boss
ew=[math.ceil(k/16) for k in HS]+[2*math.ceil(k/24) for k in HX];eh=[math.ceil(k/16) for k in HS+HX]
# Sprites use 1K banks (64 tiles) in the last three quarters of CHR.
# Each quarter also keeps a copy of the status panel, which is on screen while the banks change.
sbank={};cursor=[256,0]
def reserved(b): return b%256//4==HB
def put(t,span=1):                   # span = banks a picture may cover. -> (bank, first tile)
  b,o=cursor
  while o+len(t)>64*span or any(reserved(b+k) for k in range(span)): b+=1;o=0
  first=(b,o)
  for x in t:
    if o==64: b+=1;o=0
    sbank.setdefault(b,[[[0]*8]*8]*64)[o]=x;o+=1
  cursor[:]=[b,o];assert b<1024
  return first
sets=[];seen={}
def pose(im,force,rule,k,boss=0):
  hh=(HX if boss else HS)[k];w=round(hh*2/3) if boss else round(hh/2);i=k+16*boss
  bx=Image.new('RGBA',(ew[i]*8,eh[i]*16),(0,0,0,0));bx.paste(shrink(im,w,hh),((ew[i]*8-w)//2,eh[i]*16-hh))
  a,t=pieces(bx,force,rule);key=str((a,t))
  if key not in seen: seen[key]=(put(t,1+boss),a)
  return seen[key]
for t in range(len(TYPES)): sets.append([pose(soldier(t,p),None,RULE[t],k,t==BIG) for p in range(10) for k in range(16)])
sets.append([pose(item(p),None,IRULE[p],k) for p in range(len(IRULE)) for k in range(16)])
print("soldier banks",len(sbank))
# ---- weapons: 7 frames each, with the muzzle flash and the crosshair in the same bank
fl=Image.new('P',(24,16));d=ImageDraw.Draw(fl)
d.polygon([(12,0),(14,5),(20,2),(18,8),(23,11),(17,12),(16,15),(8,15),(6,12),(0,11),(5,8),(3,2),(9,5)],fill=1)
d.polygon([(12,3),(14,7),(18,6),(16,10),(15,15),(9,15),(8,10),(5,6),(10,7)],fill=2);d.ellipse((9,8,14,15),fill=3)
NG=18;NB=NG*4;NF=12;FT_=NG*2;CR=FT_+7
gunt=[];flo=[];gbank=[]
for w in range(len(WEAPONS)):
  own=gunpal(w)
  fr=[pieces(shrink(weapon(w,f),48,48),own,GRULE) for f in range(7)]
  lay=[k for k in range(18) if any(a[k]!=255 for a,_ in fr)]
  # one palette for each piece in all frames: the one that loses least over the seven
  def loss(k,n):
    e=0
    for f in range(7):
      if fr[f][0][k]!=255: piece(shrink(weapon(w,f),48,48),k%6*8,k//6*16,n,GRULE);e+=piece.err
    return e
  pal={k:own(k%6*8,k//6*16) if own else min((3,1,0),key=lambda n:loss(k,n)) for k in lay}
  fr=[pieces(shrink(weapon(w,f),48,48),lambda x,y:pal.get(x//8+y//16*6,1),GRULE) for f in range(7)]
  # the end of the barrel, in the recoil frame, goes under the crosshair, and the flash on it
  im=shrink(weapon(w,3),48,48);top=im.getbbox()[1]
  end=[x for y in range(top,top+5) for x in range(48) if im.getpixel((x,y))[3]];mid=round((min(end)+max(end)+1)/2)
  for n in range(NG): gunt+=[95+lay[n]//6*16,n*2+1,pal[lay[n]],128-mid+lay[n]%6*8] if n<len(lay) else [255,1,0,0]
  for k in range(3): flo+=[95+top-12,FT_+k*2+1,2,116+k*8]
  for a,t in fr:
    b=[]
    for k in lay: b+=t[k*2:k*2+2]
    b+=[[[0]*8]*8]*(FT_-len(b))
    for k in range(3): b+=[[[fl.getpixel((k*8+i,j+z)) for i in range(8)] for j in range(8)] for z in(0,8)]
    for rows in(["...#....","...#....","........","##...##.","........","...#....","...#....","........"],["##...##.","#.....#.","...#....","..###...","...#....","#.....#.","##...##.","........"]):
      b.append([[3 if ch=='#' else 0 for ch in r] for r in rows]);b.append([[0]*8]*8)
    b+=[[[0]*8]*8]*(64-len(b));gbank.append(put(b)[0])
  gbank.append(0)
print("sprite banks",len(sbank),"last",max(sbank))
esz=[min(range(16),key=lambda i:abs(HS[i]-1.6*q)) for q in range(130)]
eszb=[min(range(16),key=lambda i:abs(HX[i]-2.9*q)) for q in range(130)]
enc=lambda ts,n:b''.join(bytes(sum((row[i]>>p&1)<<(7-i) for i in range(8)) for row in t) for t in ts for p in(0,1)).ljust(n*16,b'\0')
chr_=bytearray(1<<20)
# ---- pictures of the story, from the top of CHR down: two banks each, and one for the font
import picture
exec(open(GAME+'story.py').read());exec(open(GAME+'levels.py').read());NLEVELS=len(LEVELS)
FONT=254;pics=[]
for i,n in enumerate(PICTURES):
  nes,own,ts=picture.read(ART+'story/'+n+'.png');b=FONT-2*(i+1);assert b*4>max(sbank),'no room for pictures'
  chr_[b*4096:b*4096+8192]=enc(ts,512);pics.append((nes,[sum(own[k+j]<<(6-2*j) for j in range(4)) for k in range(0,512,4)],b&63))
FCH=''.join(chr(32+i) for i in range(64));fts=[]
for col in(3,2):
  for ch in FCH:
    box(0,0,8,8,0)
    text(1,0,ch,col);fts.append([r[:8] for r in bg[:8]])
assert len(fts)==128                   # then the map: four tiles for each icon, then for eight directions of the player
for f in[lambda x,y,k=k:mapicon(k,x,y) for k in range(6)]+[lambda x,y,d=d:maparrow(d,x,y) for d in range(8)]:
  fts+=[[[f(h*8+x,v*8+y) for x in range(8)] for y in range(8)] for v in(0,1) for h in(0,1)]
chr_[FONT*4096:FONT*4096+4096]=enc(fts,256)
print('pictures',len(pics),'down to bank',FONT-2*len(pics),'sprites end at',max(sbank)/4)
for n,b in enumerate(bank): chr_[n*4096:n*4096+4096]=enc(b,256)
for n,b in sbank.items(): chr_[n*1024:n*1024+1024]=enc(b,64)
for k in(1,2,3): o=k*262144+HB*4096;chr_[o:o+4096]=enc(bank[HB],256)
open(OUT+'chr.bin','wb').write(chr_)
# ---- tables
out=open(OUT+'tables.inc','w')
def T(n,v,al=0):
  if al: out.write('.align 256\n')
  out.write(n+':\n')
  for i in range(0,len(v),16): out.write(' .byte '+','.join(str(int(q)&255) for q in v[i:i+16])+'\n')
# RENDER: window bank used while casting and drawing walls. START: only read at power on.
# SPR0-SPR3: where the sprites are. The rest is always mapped.
seg=lambda n:out.write('.segment "%s"\n'%n)
seg('RENDER')
A=[(i+.5)*2*math.pi/1024 for i in range(1024)]
v=[min(round(256/abs(math.cos(a))),0x7fff) for a in A]
T('ddl',v,1);T('ddh',[q>>8 for q in v],1);T('cm',[min(255,round(256*abs(math.cos(a)))) for a in A],1)
T('hgt',[min(128,round(75*64/max(i+.5,1))) for i in range(1024)],1)
T('mpk',[128+4*k for k in MAPKIND]);T('mpp',[(FONT&63)|MAPOF[k]<<6 for k in MAPKIND]);T('mpal',[v for p in MAPPAL for v in(15,*p)]);T('lvs',lvs);T('es',eS);T('eb',eB);out.write('ktl: .lobytes '+','.join('ktab+%d'%(c*2*NLV) for c in ktr)+'\nkth: .hibytes '+','.join('ktab+%d'%(c*2*NLV) for c in ktr)+'\n')
seg('RODATA')
T('rowt',[(i>>3)-8 for i in range(256)],1);T('rst',[min(7,max(0,(i>>3)-8)) for i in range(256)],1)
T('rec',[min(255,round(180.6*64/max(i+.5,1))) for i in range(512)],1)
T('movx',[round(10*math.cos(i*2*math.pi/256)) for i in range(256)],1)
T('movy',[round(10*math.sin(i*2*math.pi/256)) for i in range(256)],1)
T('cosm',[min(255,round(256*abs(math.cos(i*math.pi/128)))) for i in range(256)],1)
T('coss',[128 if math.cos(i*math.pi/128)<-1e-9 else 0 for i in range(256)],1)
of=[math.atan((c-13)/14*.62) for c in range(27)]
o=[round(a*1024/2/math.pi) for a in of]
T('offl',o);T('offh',[q>>8 for q in o]);T('cosf',[min(255,round(256*math.cos(a))) for a in of])
T('lv',lv)
T('eu',eU);T('el',eL);T('ct',ct,1);T('esz',esz);T('ew',ew);T('eh',eh);T('flo',flo)
for i in range(4): T('big%d'%i,big[i])
T('small',small);T('kdoor',kdoor,1);T('eszb',eszb)
seg('START');T('nt',nt,1);T('xs',xs,1);T('ktrom',sum(krow,[]),1);seg('RODATA')
T('gunoam',gunt);NW=len(WEAPONS);out.write('gunl: .lobytes '+','.join('gunoam+%d'%(i*NB) for i in range(NW))+'\ngunh: .hibytes '+','.join('gunoam+%d'%(i*NB) for i in range(NW))+'\n');T('flast',[(i+1)*NF-1 for i in range(NW)]);T('gbl',gbank);T('gbh',[b>>8 for b in gbank])
# For each set of sprites (one for each type, then the items), 160 pictures (pose*16+size) and four tables:
# bank, bank high bits + first tile*4, address of the piece palettes (low, high)
room=[0x2000]*4;SEG=[]                 # each set goes to the first of the four banks with room for it
for v in sets:
  n=640+sum(map(len,{str(a):a for _,a in v}.values()));k=next((k for k in range(4) if room[k]>=n),None)
  assert k is not None,'too many sprites';room[k]-=n;SEG.append(k)
for i,v in enumerate(sets):
  seg('SPR%d'%SEG[i]);uni={}
  for _,a in v: uni.setdefault(str(a),(len(uni),a))
  v=v+[v[0]]*(160-len(v))
  T('set%d'%i,[p[0]&255 for p,_ in v]+[p[0]>>8|p[1]<<2 for p,_ in v])
  for part in('lo','hi'):
    for k in range(0,160,8): out.write(' .%sbytes '%part+','.join('at%d_%d'%(i,uni[str(a)][0]) for _,a in v[k:k+8])+'\n')
  for n,a in uni.values(): T('at%d_%d'%(i,n),a)
seg('RODATA')
out.write('setl: .lobytes '+','.join('set%d'%i for i in range(len(sets)))+'\nseth: .hibytes '+','.join('set%d'%i for i in range(len(sets)))+'\n')
T('setb',[0x83+k for k in SEG])
T('pal',[*BG[0],*BG[1],*BG[2],*BG[3],*SPN])
# ---- story: pictures, then pages
def page(t):
  v=[];ls=t.rstrip().split('\n');assert len(ls)<6,t
  for l in ls:
    l=l.rstrip();hi=l[:1]=='*';l=l[hi:];assert len(l)<=28 and all(32<=ord(c)<96 and (c==' ' or c in F) for c in l),l
    v+=[ord(c)-32+64*hi for c in l]+[254]
  return v[:-1]+[255]
seg('STORY')
T('picpal',[c for n,_,_ in pics for c in n])
for i,(_,o,_) in enumerate(pics): T('pic%d'%i,o)
order=['INTRO',*range(1,NLEVELS+1),'END'] if len(STORY)>NLEVELS else list(STORY)
for i,k in enumerate(order):
  lab=[]
  for j,(_,t) in enumerate(STORY[k]): T('page%d_%d'%(i,j),page(t))
  out.write('story%d:\n'%i);prev=None
  for j,(p,_) in enumerate(STORY[k]): out.write(' .byte %d\n .word page%d_%d\n'%(254 if p==prev else PICTURES.index(p),i,j));prev=p
  out.write(' .byte 255\n')
MARK='@#$&[\\]^_<=;{'                                  # signs that become digits: X_<text>_<number> says where they are
for k,t in TEXTS.items():
  t='\n'.join(l.rstrip() for l in t.split('\n'));v=[]
  for l in t.split('\n'):
    hi=l[:1]=='*'
    for c in l[hi:]:
      if c in MARK: const('X_%s_%d'%(k,MARK.index(c)),len(v));c='0'
      v.append(ord(c)-32+64*hi)
    v.append(254)
  v[-1]=255;assert len(v)<=160;T('text'+k,v)
T('codes',[ord(c)-32 for w in CODES for c in w])
seg('RODATA')
out.write('picl: .lobytes '+','.join('pic%d'%i for i in range(len(pics)))+'\npich: .hibytes '+','.join('pic%d'%i for i in range(len(pics)))+'\n');T('picb',[b for _,_,b in pics])
out.write('stol: .lobytes '+','.join('story%d'%i for i in range(len(order)))+'\nstoh: .hibytes '+','.join('story%d'%i for i in range(len(order)))+'\n')
# ---- what level.py can use
# message M_<name>: rows of (row, text), centred
msgs=[]
def msg(n,lines):
  v=[]
  for row,t in lines: v+=[ (26-len(t))//2,row,len(t)]+[chars[c] for c in t]
  T('msg'+n,v+[255]);msgs.append(n)
# music: 32 sixteenth notes in a pattern, '.' = hold, '-' = rest; drums: k, s, h
N={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def note(t):
  if t=='.': return 0
  if t=='-': return 1
  return 2+(int(t[-1])-1)*12+N[t[:-1]]-9          # 2 = A1
CPU=1789773
per=[0,0]+[round(CPU/(16*55*2**(k/12)))-1 for k in range(60)]
pat=[]
def P32(s):
  v=[note(t) for t in s.split()]; assert len(v)==32,(len(v),s); pat.append(v); return len(pat)-1
def arp(*ch): return P32(' '.join(' '.join(c.split()*4) for c in ch))
def dr(s):
  v=[{'.':0,'k':1,'s':2,'h':3}[c] for c in s]; assert len(v)==32; pat.append(v); return len(pat)-1
# noise effect N_<name>: (volume, period) for each tick
nz=[0];nid={}
def noise(n,fr): nid[n]=len(nz);[nz.extend((0x30|v,p)) for v,p in fr];nz.append(0)
# pulse effect S_<name>: (duty|volume, frequency) for each tick
ps=[0];pid={}
def pulse(n,fr): 
  pid[n]=len(ps)
  for v,f in fr: q=min(2047,round(CPU/(16*f))-1);ps.extend((0x30|v,q&255,q>>8))
  ps.append(0)
PRIZE=0;song=[];songs=[]
tempos=[7]
def tune(n,rows,loop=0,tempo=7): tempos.append(tempo);songs.append((len(song),len(song)+loop,len(song)+len(rows)));song.extend(rows);const('MUS_'+n,len(songs))   # loop: row to go back to at the end; tempo: ticks for each note
exec(open(GAME+'level.py').read())
# ---- levels (see levels.py): map, soldiers, items, colours
NENT=32
KIND={'#':1,'%':2,'X':3,'L':4,'D':5,'?':6,'!':7}
def flood(m,start,closed):                                # cells that can be reached without crossing the kinds in closed
  seen={start};todo=[start]
  while todo:
    x,y=todo.pop()
    for c in((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
      if c not in seen and m[c[1]][c[0]] not in closed: seen.add(c);todo.append(c)
  return seen
seg('LEVELS');infos=[];ents=[]
maps=[]
for n,L in enumerate(LEVELS):
  bad=lambda t:'level %d: %s'%(n+1,t)
  rows_=L['map'].split();assert len(rows_)==16 and all(len(r)==16 for r in rows_),bad('must be 16 x 16')
  m=[[KIND.get(c,0) for c in r] for r in rows_];maps+=sum(m,[])
  assert all(m[0][i] and m[15][i] and m[i][0] and m[i][15] for i in range(16)),bad('border open')
  at={}
  for y in range(16):
    for x in range(16):
      c=rows_[y][x]
      if c not in KIND and c!='.': at.setdefault(c,[]).append((x,y))
  start=[(x,y,'>v<^'.index(c)) for c in '>v<^' for x,y in at.pop(c,[])];assert len(start)==1,bad('one start')
  men=[(t,x,y) for t,c in enumerate(SOLDIERS) for x,y in at.pop(c,[])]
  its=[(t,x,y) for t,c in enumerate(THINGS) if c!=' ' for x,y in at.pop(c,[])]
  assert not at,bad('unknown characters '+str(at))
  assert len(men)+len(its)<=NENT,bad('%d soldiers and items, %d at most'%(len(men)+len(its),NENT))
  boss=[i for i,q in enumerate(men) if q[0]==BIG];keys=[(x,y) for t,x,y in its if THINGS[t]=='k']
  assert len(boss)<2 and len(keys)<2,bad('one boss and one key at most')
  s0=start[0][:2];first=flood(m,s0,(1,2,6,7,3,4) if keys else (1,2,6,7,3))
  assert all(k in first for k in keys),bad('key out of reach')
  all_=flood(m,s0,(1,2,6,7,3));every=flood(m,s0,(1,2,3))
  assert any(m[y+j][x+i]==3 for x,y in all_ for i,j in((1,0),(-1,0),(0,1),(0,-1))),bad('exit out of reach')
  assert all((x,y) in all_ for _,x,y in men),bad('soldier behind a secret door')
  assert all((x,y) in every for _,x,y in its),bad('item out of reach')
  infos.append([*start[0],len(men),len(men)+len(its),boss[0]+1 if boss else 0,len(keys),sum(r.count(6)+r.count(7) for r in m),sum(t==PRIZE for t,_,_ in its),*L['pal'][0],*L['pal'][1],0])
  pad=NENT-len(men)-len(its)
  ents.append([0]*len(men)+[t for t,_,_ in its]+[1]*pad+[t for t,_,_ in men]+[0]*(NENT-len(men))+[x for _,x,_ in men+its]+[0]*pad+[y for _,_,y in men+its]+[0]*pad)
T('lvmap',maps,1)
for i in range(NLEVELS): T('lvi%d'%i,infos[i]);T('lve%d'%i,ents[i])
seg('RODATA')
for n in 'ie': out.write(''.join('lv%s%s: .%sbytes %s\n'%(n,h,h,','.join('lv%s%d'%(n,i) for i in range(NLEVELS))) for h in('lo','hi')).replace('lo:','l:').replace('hi:','h:'))
out.write('msl: .lobytes '+','.join('msg'+n for n in msgs)+'\nmsh: .hibytes '+','.join('msg'+n for n in msgs)+'\n')
for i,n in enumerate(msgs): const('M_'+n,i+1)
T('pats',[b for p in pat for b in p],1)
for k in range(4): T('song%d'%k,[s[k] for s in song])
T('stem',tempos);T('sbeg',[0]+[a for a,_,_ in songs]);T('sloop',[0]+[a for _,a,_ in songs]);T('send',[0]+[a for _,_,a in songs])
T('perl',per);T('perh',[p>>8 for p in per])
assert len(ps)<=1024
T('nzt',nz);T('pst',ps)
for k,v in nid.items(): out.write('N_%s=%d\n'%(k,v))
T('pidl',[0]+list(pid.values()));T('pidh',[0]+[v>>8 for v in pid.values()])
for i,k in enumerate(pid): out.write('S_%s=%d\n'%(k,i+1))
assert len(nz)<256
print("music",len(pat),"patterns; effects",len(nz),len(ps))
for n,v in(('NB',NB),('KROWS',len(krow)),('NLV',NLV),('MAPME',128+24),('MAPMEP',(FONT&63)|MAPOF[6]<<6),('NF',NF),('CR',CR),('EB',EB),('HB',HB),('NENT',NENT),('ITEMSET',len(TYPES)),('BIGSET',BIG),('WRENDER',0x81),('WSTART',0x82),('WLEVELS',0x87),('WSTORY',0x88),('FONTB',FONT&63),('NLEVELS',NLEVELS),*(('PIC_'+n.upper(),i) for i,n in enumerate(PICTURES))): const(n,v)
open(OUT+'sizes.inc','w').write(''.join(consts))
out.close()
