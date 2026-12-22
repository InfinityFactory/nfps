# Turns pictures into NES sprites. They are drawn in RGB, then each 8x16 piece picks the best of 4 palettes.
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
from PIL import Image, ImageDraw
import math,os
GAME=os.environ.get('GAME_DIR','games/steel-fortress').rstrip('/')+'/'   # set by the Makefile
ART=GAME+'art/'
C={'DG':(0,64,0),'G':(0,143,50),'SK':(247,216,165),'BK':(0,0,0),'GY':(102,102,102),'LG':(173,173,173),'RD':(181,49,32),'DR':(86,29,0),'OR':(234,158,34),'WH':(255,255,255)}
SPP=[('DG','G','SK'),('BK','LG','WH'),('RD','OR','WH'),('DR','RD','SK')]
SPN=[15,0x0A,0x1A,0x37,15,0x0F,0x10,0x30,15,0x16,0x27,0x30,15,0x06,0x16,0x37]   # the same palettes as NES colours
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
def show(im,out,X0,Y0,k,f=None,rule=({},(0,1,2,3),{})):  # quantized preview
  for ty in range(0,im.size[1],16):
    for tx in range(0,im.size[0],8):
      n,t=piece(im,tx,ty,f and f(tx,ty),rule)
      if n==255: continue
      for y in range(16):
        for x in range(8):
          c=t[y//8][y%8][x]
          if c: out.paste(C[SPP[n][c-1]],(X0+(tx+x)*k,Y0+(ty+y)*k,X0+(tx+x+1)*k,Y0+(ty+y+1)*k))
