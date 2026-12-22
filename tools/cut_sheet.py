# Turns a drawn sheet (figures on solid magenta) into a clean sheet of equal cells on the game's colours.
# usage: python3 tools/cut_sheet.py in.png out.png soldier|boss|weapon|items
# items: objects in one row; one more argument, how wide each is in the game when near: 25,25,18
# soldier, boss: 10 figures in 2 rows of 5, see README. weapon: 3 frames in one row.
# weapon takes one more argument for each of its 3 frames: panel,x,y,scale,tilt
#   panel of the drawing, from 0 (its panels are square, side by side); its point x,y goes to column 24, row 32 of the 48x48 frame, usually where hand and metal
#   meet, because each 8x16 piece has one palette; scale = pixels of the drawing for one of the game; tilt in degrees
#   then, for light metal, the light (0-1) that becomes grey and white: 0.35,0.8
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
import sys
from PIL import Image
from sprites import C
K=4                                      # a sheet is 4 times the largest size in the game
KIND={'soldier':(5,2,40,80),'boss':(5,2,64,96),'weapon':(3,1,48,48)}
def clean(im):
  im=im.convert('RGB');w,h=im.size;o=Image.new('RGBA',im.size,(0,0,0,0));a=im.load();b=o.load();memo={}
  for y in range(h):
    for x in range(w):
      r,g,bl=p=a[x,y]
      if p not in memo:
        # magenta, also where it blends into an outline. Skin in shadow is not orange
        memo[p]=None if r>90 and bl>90 and g<min(r,bl)*.6 else min((C[n] for n in('BK','GY','LG','WH')),key=lambda q:abs(q[1]-g)) if max(r,g,bl)-min(r,g,bl)<22 else C['SK'] if r>150 and r>g*1.12>g>=bl>r*.36 else min((q for q in C.values() if q!=C['OR'] or bl<r*.36),key=lambda q:(q[0]-r)**2*.3+(q[1]-g)**2*.59+(q[2]-bl)**2*.2)
      c=memo[p]
      if c: b[x,y]=c+(255,)
  return o
def figures(im,cols,rows):
  """Every connected part goes to the cell its centre falls in. -> one image and box for each cell"""
  w,h=im.size;s=max(1,w//500);sw,sh=w//s,h//s;al=im.getchannel('A').resize((sw,sh),Image.BOX).load()
  seen=[[al[x,y]<60 for x in range(sw)] for y in range(sh)];parts=[]
  for y in range(sh):
    for x in range(sw):
      if seen[y][x]: continue
      seen[y][x]=True;st=[(x,y)];pts=[]
      while st:
        i,j=st.pop();pts.append((i,j))
        for u,v in((i+1,j),(i-1,j),(i,j+1),(i,j-1),(i+1,j+1),(i-1,j-1),(i+1,j-1),(i-1,j+1)):
          if 0<=u<sw and 0<=v<sh and not seen[v][u]: seen[v][u]=True;st.append((u,v))
      if len(pts)>6: parts.append(pts)
  # rows: split at the emptiest band near the middle
  count=[0]*sh
  for p in parts:
    for _,j in p: count[j]+=1
  cuts=[0]+[min(range(sh*r//rows-sh//8,sh*r//rows+sh//8),key=lambda j:(count[j],abs(j-sh*r//rows))) for r in range(1,rows)]+[sh]
  out=[]
  for r in range(rows):
    row=[p for p in parts if cuts[r]<=sum(j for _,j in p)/len(p)<cuts[r+1]]
    big=sorted(sorted(row,key=len)[-cols:],key=lambda p:sum(i for i,_ in p)/len(p));assert len(big)==cols,(r,len(big))
    ctr=[(min(i for i,_ in p)+max(i for i,_ in p))/2 for p in big]
    for c in range(cols):
      o=Image.new('RGBA',im.size,(0,0,0,0));m=Image.new('L',(sw,sh),0);ml=m.load()
      for p in row:
        if min(range(cols),key=lambda k:abs(ctr[k]-sum(i for i,_ in p)/len(p)))==c:
          for i,j in p: ml[i,j]=255
      m=m.resize((sw*s,sh*s),Image.NEAREST);q=Image.new('L',im.size,0);q.paste(m,(0,0));o.paste(im,(0,0),q);out.append(o.crop(o.getbbox()))
  return out
def feet(p):                             # centre of the lowest part of a figure
  w,h=p.size;b=p.crop((0,int(h*.88),w,h)).getbbox();return (b[0]+b[2])/2
BAYER=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
RAMP={'metal':('BK','LG','WH'),'skin':('DR','DR','SK'),'cloth':('BK','DG','G'),'wood':('DR','DR','RD')}
LIGHT={'metal':(.05,.15,.5),'skin':(.2,.36,.68),'cloth':(.05,.13,.26),'wood':(.1,.2,.4)}   # where each colour of the ramp is pure
def paint(p,x,y):                        # one pixel at game size: tell the material by its hue, then dither its light
  r,g,b=p;l=(r*.3+g*.59+b*.11)/255
  m='wood' if r>90 and b<r*.25 and g<r*.6 else 'skin' if r>g*1.22 and r>60 else 'cloth' if g>r*1.12 and g>b*1.25 else 'metal'
  a=LIGHT[m];n=0 if l<a[1] else 1;t=(l-a[n])/(a[n+1]-a[n])
  return C[RAMP[m][n+(t>.2+.6*(BAYER[y&3][x&3]+.5)/16)]]
def weapon(im,frames):                   # the arms go on below the drawing, down to the edge of the frame
  im=im.convert('RGBA');w,h=im.size;px=im.load();o=Image.new('RGBA',(144,48),(0,0,0,0));N=round(w/h)
  for y in range(h):
    for x in range(w):
      r,g,b,_=px[x,y]
      if r>90 and b>90 and g<min(r,b)*.6: px[x,y]=(0,0,0,0)
  low=im.crop((0,h-4,w,h-3)).resize((w,h//4+4));q=Image.new('RGBA',(w,h+h//4),(0,0,0,0));q.paste(im,(0,0));q.paste(low,(0,h-4));im=q;h=im.size[1]
  for n,(k,cx,cy,sc,tilt) in enumerate(frames):
    p=Image.new('RGBA',im.size,(0,0,0,0));B=(int(k)*w//N,0,(int(k)+1)*w//N,h);p.paste(im.crop(B),B)
    p=p.rotate(tilt,Image.BICUBIC,center=(cx,cy)).crop((round(cx-24*sc),round(cy-32*sc),round(cx+24*sc),round(cy+16*sc)))
    p=p.resize((48,48),Image.BOX)
    for y in range(48):
      for x in range(48):
        c=p.getpixel((x,y))
        if c[3]>127: o.putpixel((n*48+x,y),paint(c[:3],x,y)+(255,))
  return o.resize((144*K,48*K),Image.NEAREST)
def squeeze(p,cx,W):                     # too wide for its cell: head and chest stay almost as they are, the arms come closer
  w,h=p.size;mid=W*min(.6,max(.4,cx/w));k=max(.9,W/w);o=Image.new('RGBA',(W,h),(0,0,0,0));xs=[]
  for x in range(W):
    d=x+.5-mid;room,has=(mid,cx) if d<0 else (W-mid,w-cx);core=min(W*.3,room);a=abs(d)
    if has<=room: v=a
    elif a<=core*k: v=a/k
    else: v=core+(a-core*k)*(has-core)/(room-core*k)
    xs.append(int(cx+(v if d>=0 else -v)))
  a,b=p.load(),o.load()
  for x,v in enumerate(xs):
    if 0<=v<w:
      for y in range(h): b[x,y]=a[v,y]
  return o
def items(im,wide):
  n=len(wide);W,H=40*K,80*K;o=Image.new('RGBA',(W*n,H),(0,0,0,0))
  for i,p in enumerate(figures(im,n,1)):
    w=round(wide[i]*K);h=round(p.size[1]*w/p.size[0]);o.paste(p.resize((w,h),Image.NEAREST),(i*W+(W-w)//2,H-h))
  return o
if __name__=='__main__':
  if sys.argv[3]=='items':
    items(clean(Image.open(sys.argv[1])),[float(v) for v in sys.argv[4].split(',')]).quantize(16).save(sys.argv[2],optimize=True);sys.exit()
  if len(sys.argv)>4:
    if len(sys.argv)>7: LIGHT['metal']=(.05,*[float(v) for v in sys.argv[7].split(',')])
    o=weapon(Image.open(sys.argv[1]),[[float(v) for v in a.split(',')] for a in sys.argv[4:7]]);o.quantize(16).save(sys.argv[2],optimize=True);sys.exit()
  src,dst,kind=sys.argv[1:];cols,rows,W,H=KIND[kind];W*=K;H*=K
  f=figures(clean(Image.open(src)),cols,rows);o=Image.new('RGBA',(W*cols,H*rows),(0,0,0,0))
  if kind=='weapon': sc=min(W/max(p.size[0] for p in f),H/max(p.size[1] for p in f))
  else:
    sc=H/max(p.size[1] for p in f[:5])
    if kind=='boss': sc=min(sc,W*1.12/max(p.size[0] for p in f[:4]))
  for n,p in enumerate(f):
    w,h=round(p.size[0]*sc),round(p.size[1]*sc);cx=(feet(p) if n in(0,1,2,3,4,5,6) and kind!='weapon' else p.size[0]/2)*sc
    if w>W and n>6: h=h*W//w;w=W;cx=W/2
    if h>H: h=H
    p=p.resize((w,h),Image.NEAREST)
    if w>W: print('figure',n+1,'is',w-W,'pixels of',W,'too wide: squeezed');p=squeeze(p,cx,W);w=W
    X=round(W/2-cx)
    if w<=W: X=max(0,min(W-w,X))
    c=Image.new('RGBA',(W,H),(0,0,0,0));c.paste(p,(X,H-h));o.paste(c,(n%cols*W,n//cols*H))
  o.quantize(16).save(dst,optimize=True)
