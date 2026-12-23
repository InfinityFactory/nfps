# Turns pictures into NES sprites. They are drawn in RGB, then each 8x16 piece picks the best of 4 palettes.
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
from PIL import Image, ImageDraw
import math,os,random
GAME=os.environ.get('GAME_DIR','games/steel-fortress').rstrip('/')+'/'   # set by the Makefile
ART=GAME+'art/'
C={'DG':(0,64,0),'G':(0,143,50),'SK':(247,216,165),'BK':(0,0,0),'GY':(102,102,102),'LG':(173,173,173),'RD':(181,49,32),'DR':(86,29,0),'OR':(234,158,34),'WH':(255,255,255)}
SPP=[('DG','G','SK'),('BK','LG','WH'),('RD','OR','WH'),('DR','RD','SK')]
SPN=[15,0x0F,0x1A,0x37,15,0x0F,0x10,0x30,15,0x16,0x27,0x30,15,0x07,0x16,0x37]   # the same palettes as NES colours
# The same colours as they come out of the console: greener greens, darker brown
SEEN={'G':(0,168,0),'SK':(255,216,160),'BK':(0,0,0),'LG':(188,188,188),'WH':(255,255,255),'RD':(181,49,32),'DR':(62,24,0)}
S=8
class Cv:
  def __init__(s,w,h): s.im=Image.new('RGBA',(w*S,h*S),(0,0,0,0));s.d=ImageDraw.Draw(s.im)
  def P(s,c,*p): s.d.polygon([(x*S,y*S) for x,y in p],fill=C[c]+(255,))
  def R(s,c,a,b,e,f): s.d.rectangle((a*S,b*S,e*S-1,f*S-1),fill=C[c]+(255,))
  def E(s,c,a,b,e,f): s.d.ellipse((a*S,b*S,e*S,f*S),fill=C[c]+(255,))
  def L(s,c,w,*p):
    q=[(x*S,y*S) for x,y in p];s.d.line(q,fill=C[c]+(255,),width=int(w*S),joint='curve')
    for x,y in q: s.d.ellipse((x-w*S/2,y-w*S/2,x+w*S/2,y+w*S/2),fill=C[c]+(255,))
def sheet(n): return Image.open(ART+n+'.png').convert('RGBA')
def cell(im,k,cols,w=160,h=320): x,y=k%cols*w,k//cols*h;return im.crop((x,y,x+w,y+h))
def shrink(im,w,h):
  im=im.resize((w,h),Image.BOX) if w>14 else im.resize((w*2,h*2),Image.BOX).resize((w,h),Image.BOX)
  o=Image.new('RGBA',(w,h),(0,0,0,0))
  for y in range(h):
    for x in range(w):
      r,g,b,a=im.getpixel((x,y))
      if a>120: o.putpixel((x,y),(r,g,b,255))
  return o
def dist(a,b): 
  return (a[0]-b[0])**2*.3+(a[1]-b[1])**2*.59+(a[2]-b[2])**2*.2
# What each colour loses in each palette: outlines may turn dark green or brown,
NEAR={}
for c in C:
  for n,pal in enumerate(SPP):
    k=min(range(3),key=lambda i:dist(C[c],C[pal[i]]));NEAR[C[c],n]=(k,dist(C[c],C[pal[k]])*(5 if c in('SK','G','DG','OR','WH') else 1))
NEAR[C['BK'],0]=(0,700);NEAR[C['BK'],3]=(0,400);NEAR[C['GY'],0]=(1,3000);NEAR[C['GY'],1]=(1,400);NEAR[C['LG'],1]=(1,0);NEAR[C['SK'],1]=(2,60000);NEAR[C['RD'],0]=(0,30000);NEAR[C['OR'],0]=(2,60000);NEAR[C['OR'],3]=(1,40000);NEAR[C['LG'],0]=(2,5000);NEAR[C['WH'],0]=(2,3000);NEAR[C['WH'],3]=(2,500);NEAR[C['DR'],0]=(0,300);NEAR[C['LG'],3]=(2,1500)
# On screen the first palette has black in place of dark green, so that hands and sleeves keep the outlines of the drawings
SPP[0]=('BK','G','SK')
def piece(im,X,Y,only=None,rule=({},(0,1,2,3),{})):
  """-> (palette, or 255 if empty, [top tile, bottom tile])"""
  px=[[im.getpixel((X+i,Y+j)) if X+i<im.size[0] and Y+j<im.size[1] else (0,0,0,0) for i in range(8)] for j in range(16)]
  if not any(p[3] for r in px for p in r): return 255,[[[0]*8]*8]*2
  swap,allow,chg,*blood=rule            # blood: share of red from which a piece takes the palette with red and skin
  name={v:k for k,v in C.items()};near=lambda p:name[min(C.values(),key=lambda q:dist(p,q))]
  px=[[swap.get(near(p),near(p)) if p[3] else None for p in r] for r in px]
  seen=[p for r in px for p in r if p]
  if only is None and sum(p=='OR' for p in seen)*7>len(seen) and 'WH' in seen: only=2   # muzzle flash
  elif only is None and blood and seen.count('RD')>blood[0]*len(seen): only=3
  best=None
  for n,pal in enumerate(SPP):
    if (n!=only) if only is not None else n not in allow: continue
    e=0;o=[]
    for r in px:
      l=[]
      for p in r:
        if not p: l.append(0);continue
        k,w=chg.get((p,n)) or NEAR[C[p],n];e+=w;l.append(k+1)
      o.append(l)
    if best is None or e<best[0]: best=(e,n,o)
  piece.err=best[0]
  return best[1],[best[2][:8],best[2][8:]]
def weaponcut(im,most=6,pals=(0,1,3)):
  """A weapon, 48x48 -> for each row of 16 lines, sprites (x, palette, 16 lines of 8 pixels), at most 6 on a line.
  They start at any x and may overlap: each pixel comes from the one with the colour closest to the drawing"""
  rnd=random.Random(1);px=[[im.getpixel((x,y)) for x in range(48)] for y in range(48)];out=[];memo={}
  def near(p,q):                                              # -> cost, colour. A colour that is not the one drawn costs more
    if (p,q) not in memo:
      want=min(C,key=lambda c:sum((a-b)**2 for a,b in zip(C[c],q)));want='BK' if want=='DG' else want
      memo[p,q]=min((dist(SEEN[c],q)+1500*(c!=want),k) for k,c in enumerate(SPP[p]))
    return memo[p,q]
  for r in range(3):
    pts=[(x,j) for x in range(48) for j in range(16) if px[r*16+j][x][3]];n=range(len(pts))
    N={p:[near(p,px[r*16+j][x][:3]) for x,j in pts] for p in pals}
    def cost(L):                                              # of each pixel, with these sprites
      cur=[300000]*len(pts)
      for x,p in L:
        for i in n:
          if x<=pts[i][0]<x+8: cur[i]=min(cur[i],N[p][i][0])
      return cur
    def add(cur):                                             # the sprite that helps most: gain, x, palette
      b=(-1,)
      for p in pals:
        g=[0]*48
        for i in n: g[pts[i][0]]+=max(0,cur[i]-N[p][i][0])
        b=max(b,max((sum(g[x:x+8]),x,p) for x in range(41)))
      return b
    best=None
    for start in range(8):                                    # one by one, then from random places; then move each while it helps
      L=[(rnd.randrange(41),rnd.choice(pals)) for _ in range(most)] if start else []
      while len(L)<most: L.append(add(cost(L))[1:])
      v=sum(cost(L));go=True
      while go:
        go=False
        for k in range(most):
          M=L[:k]+L[k+1:];c=cost(M);b=add(c)
          if sum(c)-b[0]<v: L=M+[b[1:]];v=sum(c)-b[0];go=True
      if best is None or v<best[0]: best=(v,L)
    L=best[1];T=[[[0]*8 for _ in range(16)] for _ in L]
    for i in n:
      x,j=pts[i];o=[(*N[p][i],s) for s,(a,p) in enumerate(L) if a<=x<a+8]
      if o: _,k,s=min(o);T[s][j][x-L[s][0]]=k+1
    out.append([(x,p,t) for (x,p),t in zip(L,T) if any(map(any,t))])
  return out
def showcut(im,out,X0,Y0,k):
  for r,row in enumerate(weaponcut(im)):
    for x,p,t in reversed(row):
      for j in range(16):
        for i in range(8):
          if t[j][i]: out.paste(SEEN[SPP[p][t[j][i]-1]],(X0+(x+i)*k,Y0+(r*16+j)*k,X0+(x+i+1)*k,Y0+(r*16+j+1)*k))
def show(im,out,X0,Y0,k,f=None,rule=({},(0,1,2,3),{})):  # quantized preview
  for ty in range(0,im.size[1],16):
    for tx in range(0,im.size[0],8):
      n,t=piece(im,tx,ty,f and f(tx,ty),rule)
      if n==255: continue
      for y in range(16):
        for x in range(8):
          c=t[y//8][y%8][x]
          if c: out.paste(C[SPP[n][c-1]],(X0+(tx+x)*k,Y0+(ty+y)*k,X0+(tx+x+1)*k,Y0+(ty+y+1)*k))
