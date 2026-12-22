# Turns a picture of 256 x 128 pixels into one the NES can show: each tile of 8 x 8 uses black and
# the three colours of one of four palettes. Needs numpy. The build only reads the result.
# usage: python3 tools/picture.py in.png out.png     (or call convert from a program)
# The result is an indexed PNG: index = palette*4 + colour. The last colour of the fourth palette is
# white and the one before is light, because the text below the picture uses them.
# Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
import sys
from PIL import Image
from nescolors import RGB
def convert(im,out,seed=1,contrast=1.0,fixed={}):   # fixed: palettes to keep as they are, {number: [three colours]}
  import numpy as np
  rng=np.random.default_rng(seed)
  pal=np.array(RGB,float);lin=lambda c:(np.asarray(c,float)/255)**1.6
  W=np.array([.62,1.0,.62])                      # how much each channel matters
  P=lin(pal)*W;T=lin(np.asarray(im.convert('RGB').resize((256,128),Image.LANCZOS)))*W
  tiles=T.reshape(16,8,32,8,3).transpose(0,2,1,3,4).reshape(512,64,3)
  use=[i for i in range(64) if i&15<13 and i not in(0x20,)]
  bright=[i for i in use if pal[i]@[.3,.59,.11]>120]
  PEN=.17*contrast
  def cost(px,cols):                             # best mix of two colours for each pixel: cost, pair, amount
    C=P[[0x0F]+list(cols)];best=None
    for a in range(4):
      for b in range(a,4):
        d=C[b]-C[a];L=d@d
        t=np.clip(((px-C[a])@d)/L,0,1) if L>1e-9 else np.zeros(px.shape[:-1])
        e=((px-C[a]-t[...,None]*d)**2).sum(-1)+PEN*L*t*(1-t)
        if best is None: best=[e,np.full(e.shape,a),np.full(e.shape,b),t]
        else:
          m=e<best[0]
          for k,v in enumerate((e,a,b,t)): best[k]=np.where(m,v,best[k])
    return best
  sub=tiles[:,rng.permutation(64)[:20]]
  # start from tiles of different colours
  mean=sub.mean(1);cent=mean[[int(np.argmax(mean.sum(1)))]]
  while len(cent)<4: cent=np.vstack([cent,mean[np.argmax(((mean[:,None]-cent)**2).sum(-1).min(1))]])
  own=((mean[:,None]-cent)**2).sum(-1).argmin(1);cent=[None]*4
  pals=[[0x00,0x10,0x30],[0x07,0x17,0x27],[0x01,0x11,0x21],[0x00,0x27,0x30]]
  for k,p in fixed.items(): pals[k]=list(p)
  if fixed: own=np.stack([cost(sub,p)[0].sum(1) for p in pals],1).argmin(1)
  for it in range(9):
    for k in range(4):
      px=sub[own==k].reshape(-1,3)
      if len(px)==0: px=sub[rng.permutation(512)[:12]].reshape(-1,3)
      if len(px)>1500: px=px[rng.permutation(len(px))[:1500]]
      if k in fixed: continue
      cols=pals[k]
      for sweep in range(2):
        for s in range(3):
          if k==3 and s==2: continue
          c=[]
          for i in (bright if k==3 and s==1 else use): q=cols[:];q[s]=i;c.append((cost(px,q)[0].sum(),i))
          cols[s]=min(c)[1]
      pals[k]=cols
    e=np.stack([cost(sub,p)[0].sum(1) for p in pals],1);new=e.argmin(1)
    if (new==own).all(): break
    own=new
  E=np.stack([cost(tiles,p)[0].sum(1) for p in pals],1);own=E.argmin(1)
  for _ in range(6):                             # tiles that lose little take the palette of their neighbours: fewer seams
    g=np.pad(own.reshape(16,32),1,mode='edge');n=sum((np.stack([g[1+a:17+a,1+b:33+b]==k for k in range(4)],-1)).astype(float) for a,b in((0,1),(0,-1),(1,0),(-1,0))).reshape(512,4)
    own=(E-n*(.10+.10*E.min(1))[:,None]).argmin(1)
  B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]);B=np.tile((B+.5)/16,(2,2)).reshape(64)
  o=np.zeros((512,64),np.uint8)
  for k in range(4):
    m=own==k
    if m.any(): _,a,b,t=cost(tiles[m],pals[k]);o[m]=np.where(t>B,b,a)+k*4
  o=o.reshape(16,32,8,8).transpose(0,2,1,3).reshape(128,256)
  r=Image.fromarray(o,'P');v=[]
  for p in pals: v+=list(RGB[0x0F])+[c for i in p for c in RGB[i]]
  r.putpalette(v);r.save(out);return r
def read(f):                                     # -> NES colours of the four palettes, palette of each tile, tiles
  im=Image.open(f);assert im.mode=='P' and im.size==(256,128),f
  v=im.getpalette()[:48];nes=[min((sum((a-b)**2 for a,b in zip(RGB[i],v[k:k+3])),i==0x20,i) for i in range(64) if i&15<14 or i==15)[2] for k in range(0,48,3)]
  for k in(0,4,8,12): nes[k]=0x0F
  px=im.load();own=[];tiles=[]
  for r in range(16):
    for c in range(32):
      t=[[px[c*8+x,r*8+y] for x in range(8)] for y in range(8)];p={q>>2 for l in t for q in l};assert len(p)==1,(f,r,c)
      own.append(p.pop());tiles.append([[q&3 for q in l] for l in t])
  return nes,own,tiles
if __name__=='__main__': convert(Image.open(sys.argv[1]),sys.argv[2])
