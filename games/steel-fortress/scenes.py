# Steel Fortress - the pictures of the story, one function each. Run by paint.py
# Code: GPL-3.0-only. Contents (what it draws, says or plays): CC BY-NC-ND 4.0. See LICENSING.md
def night(moon=(.55,.62),low=(0,.075,.30),cloud=(.0,.05,.2)):
  def f(D,x,y):
    g=np.clip(.85-(y+.25)*1.1,0,1)**1.5;c=g[:,None]*V(*low)
    d=np.hypot((x-moon[0])*2,y-moon[1]);cl=fbm(np.stack([x*3+y*2,y*7,0*x+3],-1),4)
    c=c+(np.clip((cl-.55)*3,0,1)*np.exp(-(d/.9)**2))[:,None]*V(*cloud)*1.6
    c+=np.exp(-(d/.36)**2)[:,None]*V(0,.08,.32);m=d<.2;c[m]=V(1.3,1.3,1.2)*(.55+.6*fbm(np.stack([x*16,y*8,0*x],-1),3))[m][:,None]
    s=R[((x+1)*256).astype(int)//2&63,((y+1)*128).astype(int)//2&63,9]>.994;c[s&(y>.1)&(d>.3)]=V(1,1,1)
    return c
  return f
def ridge(q,z,h,fr,seed): return (q[...,1]-h*(fbm(np.stack([q[...,0]*fr+seed,0*q[...,0],q[...,2]*fr],-1),5)*2-.55)-0*z)*.5
def castle(q):                                           # the fortress on its rock
  d=box(q,(0,3.4,0),(2.2,1.2,1.2));d=np.minimum(d,box(q,(-1.2,5,0),(.5,2.2,.5)));d=np.minimum(d,box(q,(1.5,4.8,-.2),(.7,1.5,.7)))
  d=np.minimum(d,box(q,(.3,5.2,.2),(.42,3.1,.42)));d=np.minimum(d,rod(q,(2.6,4.2,.6),.28,2.3));d=np.minimum(d,rod(q,(-2.4,3.6,.6),.7,1.6))
  for x,y,w in((-1.2,7.3,.5),(1.5,6.4,.7),(.3,8.4,.42)):
    for i in(-1,0,1): d=np.minimum(d,box(q,(x+i*w*.8,y,.0),(w*.18,.16,w)))
  return d
def crag(q): p=q-V(0,-1.5,0);n=fbm(q*.9,5);return (np.hypot(p[...,0]*.62,p[...,2]*.8)*.8+p[...,1]*.62-3.0-(n-.5)*2.6)*.42
def windows(q):
  d=9e9
  for x,y in((-1.35,6.3),(-1.05,5.2),(1.3,5.6),(1.75,4.9),(.3,7.4),(.3,6.2),(-.5,3.7),(.2,3.7),(.9,3.7),(-1.6,3.6)): d=np.minimum(d,box(q,(x,y,1.0 if y<4 else .4),(.07,.16,.35)))
  return d
@scene
def title():
  im=render([(castle,STONE,.1),(crag,snow),(lambda q:windows(q),glow(1.9,1.0,.25))],(0,1.6,15),(-4.7,4.3,0),[((12,14,6),(1.9,2.0,2.2),14),((-6,3,8),(.5,.25,.1),6)],amb=(.015,.03,.09),sky=night(moon=(.84,.66)),fog=(0,.03,.12),dens=.01,fov=.95,bump=.5)
  im=flakes(im,90)
  from canvas import F                                   # the name, in letters of steel
  def word(t,x0,y0,kx,ky,gap):
    a=np.asarray(im).copy()
    for pas in(0,1):
      x=x0
      for ch in t:
        for r in range(7):
          b=int(F[ch][r*2:r*2+2],16)
          for i in range(5):
            if b>>(4-i)&1:
              X,Y=x+i*kx,y0+r*ky
              if pas==0: a[Y-4:Y+ky+8,X-4:X+kx+8]=0
              else: v=1-r/6;a[Y:Y+ky,X:X+kx]=[(110,20,0),(188,25,0),(188,25,0),(247,150,30),(247,150,30),(255,255,255),(255,255,255)][6-r]
        x+=5*kx+gap
    return Image.fromarray(a)
  im=word('STEEL',26,34,10,10,8);im=word('FORTRESS',26,122,6,10,6);return im
HINT['title']=dict(fixed={3:[0x16,0x27,0x30]})
def house(x,z,s=1,ry=0):
  def body(q): return box(q,(x,s*.55,z),(s*.8,s*.6,s*.6))
  def roof(q): p=q-V(x,s*1.15,z);return np.maximum(np.abs(p[...,2])*.75+p[...,1]*.75-s*.62,np.maximum(np.abs(p[...,0])-s*.95,-p[...,1]-.02))*.8
  def win(q): return np.minimum(box(q,(x-s*.35,s*.55,z+s*.6),(s*.13,s*.16,.03)),box(q,(x+s*.35,s*.55,z+s*.6),(s*.13,s*.16,.03)))
  return [(body,plain(.42,.3,.22)),(roof,snow),(win,glow(1.8,1.1,.3))]
@scene
def valley():                                            # the village, with the church in the middle
  S=[(lambda q:(q[...,1]-.5*fbm(q*.35,3)+.2)*.7,snow)]
  for a in((-4.6,-1,1),(-2.7,1.6,.8),(3.0,1.0,.9),(4.9,-1.5,1.1),(-6.4,-4,1.1),(1.6,3.2,.7),(6.9,1.5,.9)): S+=house(*a)
  S+=[(lambda q:np.minimum(box(q,(0,1.2,-3),(1.1,1.4,1.6)),box(q,(-1.5,2.4,-2.5),(.62,2.6,.62))),STONE),(lambda q:np.minimum((np.hypot(q[...,0]+1.5,q[...,2]+2.5)*.9+(q[...,1]-7.6)*.36)*.8+0*np.maximum(0,5-q[...,1]),9).clip(-1)+np.maximum(0,4.95-q[...,1])*2,snow),
   (lambda q:np.minimum(box(q,(-1.5,4.2,-1.86),(.3,.42,.06)),box(q,(-.86,4.2,-2.5),(.06,.42,.3))),glow(0,0,.01)),(lambda q:box(q,(0,1.5,-1.38),(.3,.6,.04)),glow(1.7,1.0,.3))]
  far=lambda q:ridge(q-V(0,0,-26),0,9,.12,3)+np.maximum(0,q[...,2]+17)
  S.append((far,snow));S.append((lambda q:castle((q-V(9,7.2,-26))/.62)*.62,DARK));S.append((lambda q:windows((q-V(9,7.2,-26))/.62)*.62,glow(2,.5,.1)))
  im=render(S,(0,3.4,11.5),(.6,2.9,-3),[((14,16,8),(1.0,1.2,1.7),15),((-2,2,6),(.5,.28,.1),4)],amb=(.02,.045,.14),sky=night(moon=(-.62,.62)),fog=(0,.05,.2),dens=.018,far=60,steps=110)
  return flakes(im,130,8)
@scene
def train():                                             # bells on their way to the furnace
  S=[(lambda q:(q[...,1]-.25*fbm(q*.8,3))*.8,snow)]
  S.append((lambda q:np.minimum(box(q,(0,.42,.9),(30,.07,.05)),box(q,(0,.42,-.5),(30,.07,.05))),STEEL,.6))
  S.append((lambda q:box(np.stack([rep(q[...,0],.9),q[...,1],q[...,2]],-1),(0,.3,.2),(.2,.09,1.2)),WOOD))
  def cars(q): x=q[...,0];p=np.stack([rep(x-.4,4.6),q[...,1],q[...,2]],-1);return np.minimum(box(p,(0,1.05,.2),(2.0,.16,1.0)),np.minimum(box(p,(0,1.45,1.15),(2.0,.05,.05)),np.minimum(box(p,(-1.95,1.3,1.15),(.05,.3,.05)),box(p,(1.95,1.3,1.15),(.05,.3,.05)))))
  S.append((cars,planks((.42,.2,.1),0,.4)))
  S.append((lambda q:np.minimum(rod(np.stack([rep(q[...,0]-.4,4.6)-0,q[...,1],q[...,2]],-1)*V(1,1,1)-V(-1.2,0,0),(0,.75,1.0),.33,.09,2),rod(np.stack([rep(q[...,0]-.4,4.6),q[...,1],q[...,2]],-1)-V(1.2,0,0),(0,.75,1.0),.33,.09,2)),STEEL,.5))
  for c in((-4.9,2.2,.1,.98),(-3.1,1.9,.3,.7),(-.6,2.35,.1,1.12),(1.4,1.95,.35,.74),(4.6,2.25,.1,1.02),(6.4,1.9,.3,.7)): S.append((lambda q,c=c:bell(q,c[:3],c[3]),plain(1.15,.55,.05),1.1))
  S.append((lambda q:ridge(q-V(0,0,-22),0,8,.15,11)+np.maximum(0,q[...,2]+13),snow))
  im=render(S,(1.6,2.5,8.2),(.3,2.05,0),[((8,9,9),(1.2,1.15,1.1),9),((-7,3,6),(1.3,.7,.2),6),((4,4,5),(1.0,.5,.1),4)],amb=(.02,.035,.12),sky=night(moon=(.1,.66)),fog=(0,.04,.17),dens=.022,far=50)
  im=put(im,man('rifleman',1,150),440,252);return flakes(im,110,12)
def furnace(giant=True):
  S=[(lambda q:np.minimum(q[...,1],-q[...,2]+0*q[...,1]+6*0+99),DARK,.2),(lambda q:q[...,2]+7,RED),(lambda q:np.minimum(rod(q,(-5.5,4,-4),.7,9),rod(q,(5.6,4,-4.5),.7,9)),RUST,.3)]
  S.append((lambda q:np.maximum(rod(q,(-2.7,5.2,-3),1.5,1.2),-rod(q,(-2.7,5.8,-3),1.3,1.2)),STEEL,.5));S.append((lambda q:rod(q,(-1.15,2.6,-2.6),.13,3.1),glow(2.4,1.5,.35)))
  S.append((lambda q:rod(q,(-1.15,.05,-2.4),1.5,.06),glow(2.2,.9,.12)));S.append((lambda q:box(q,(-1.6,5.6,-2.9),(.7,.12,.3)),glow(2.4,1.4,.3)))
  S.append((lambda q:np.minimum(rod(np.stack([q[...,0],q[...,1],rep(q[...,2],99)],-1),(0,7.6,-3),.16,14,0),rod(q,(-2.7,7.2,-3),.06,1)),RUST,.4))
  return S
@scene
def furnaces():                                          # the giant takes shape
  im=render(furnace(),(0,2.6,8),(.1,3.0,-3),[((-1.1,2.2,-1),(3.0,1.3,.35),4.5),((-2,6.5,-1.5),(1.6,.7,.2),4),((6,7,4),(.12,.16,.3),8)],amb=(.05,.03,.04),fog=(.16,.05,.02),dens=.035)
  im=light(im,216,190,70,(120,50,5),.8);b=man('boss',1,216,dark=.62,tint=(1.05,.72,.5));im=put(im,b,372,250)
  d=ImageDraw.Draw(im);r=np.random.default_rng(4)
  for x,y in zip(216+r.normal(0,60,70),200-np.abs(r.normal(0,60,70))): d.rectangle((x,y,x+2,y+2),fill=(255,190,60))
  return im
def scale2(im):                                          # twice as large, with smooth diagonals
  a=np.asarray(im);p=np.pad(a,((1,1),(1,1),(0,0)),mode='edge');e=p[1:-1,1:-1];u,d,l,r=p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:]
  q=lambda x,y:(x==y).all(-1)[...,None];ok=~q(u,d)&~q(l,r);o=np.zeros((a.shape[0]*2,a.shape[1]*2,3),np.uint8)
  o[::2,::2]=np.where(ok&q(u,l),l,e);o[::2,1::2]=np.where(ok&q(u,r),r,e);o[1::2,::2]=np.where(ok&q(d,l),l,e);o[1::2,1::2]=np.where(ok&q(d,r),r,e);return Image.fromarray(o)
@scene
def hero():                                              # his file, on somebody's desk
  im=render([(lambda q:q[...,1],planks((.55,.3,.13),0,1.1),.15),(lambda q:bell(q,(3.3,.95,-.6),.95),plain(1.1,.55,.06),1.2)],(0,7,4.2),(0,0,.35),[((-2,5,1),(1.7,1.2,.7),4),((6,4,3),(.25,.35,.7),5)],amb=(.05,.04,.05),fov=.62)
  f=Image.open(HERE+'art/face.png').convert('P');C=[(0,0,0),(188,25,0),(247,150,30),(255,225,170)];g=Image.new('RGB',(32,32));g.putdata([C[f.getpixel((x,y))&3] for y in range(32) for x in range(32)])
  for _ in range(3): g=scale2(g)
  card=Image.new('RGBA',(400,226),(226,216,190,255));d=ImageDraw.Draw(card);d.rectangle((3,3,396,222),outline=(150,130,100,255),width=2);card.paste(g.resize((190,190)),(18,18));d.rectangle((17,17,208,208),outline=(0,0,0,255),width=3)
  for k,w in enumerate((150,110,140,90,150,120)): d.rectangle((228,30+k*22,228+w,38+k*22),fill=(60,50,50,255))
  d.rectangle((232,168,372,206),outline=(190,30,10,255),width=6);d.line((240,198,364,176),fill=(190,30,10,255),width=6)
  card=card.rotate(5,expand=True,resample=Image.BICUBIC);sh=Image.new('L',im.size,0);sh.paste(card.split()[3].point(lambda v:v*150//255),(12,16));im.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(5)));im.paste(card,(2,4),card);return im
@scene
def drain():
  def pipe(q): return 2.1-np.hypot(q[...,0],q[...,1]-1.5)
  def tex(q): a=np.arctan2(q[...,1]-1.5,q[...,0]);p=np.stack([a*2.1,q[...,2],0*a],-1);return bricks((.3,.36,.3),(.5,.52,.42),.9,.45)(p)
  water=lambda q:q[...,1]-.32-.03*np.sin(q[...,0]*5+q[...,2]*3)*np.sin(q[...,2]*4)
  bars=lambda q:np.minimum(rod(np.stack([rep(q[...,0],.62),q[...,1],q[...,2]],-1)+V(0,0,0),(0,2,-7),.075,3),box(q,(0,2.3,-7),(3,.08,.08)))
  im=render([(pipe,tex,.2),(water,lambda q:V(.05,.32,.3)*(.7+.6*fbm(q*4,3))[...,None],1.4),(bars,STEEL,.5)],(-.3,1.7,5),(.1,1.4,-6),[((.3,3,-10),(1.0,1.5,1.9),7),((-.8,2.9,2.0),(.7,.42,.14),2.6)],amb=(.02,.035,.04),fog=(.05,.3,.42),dens=.05,sky=lambda D,x,y:np.zeros((len(x),3))+V(.3,.7,.95),far=30)
  return put(im,man('rifleman',4,104,dark=.75),296,214)
@scene
def barracks():
  z=lambda q:np.stack([np.abs(q[...,0]),q[...,1],rep(q[...,2],3.6)],-1)
  def beds(q): p=z(q);d=np.minimum(box(p,(2.9,.75,0),(.75,.07,1.35)),box(p,(2.9,2.0,0),(.75,.07,1.35)));return np.minimum(d,rod(np.stack([np.abs(p[...,0]-2.9),p[...,1],np.abs(p[...,2])],-1),(.72,1.4,1.35),.06,1.4))
  def cloth(q): p=z(q);return np.minimum(box(p,(2.9,.95,.15),(.7,.12,1.1),.08),box(p,(2.9,2.2,.15),(.7,.12,1.1),.08))
  def pillow(q): p=z(q);return np.minimum(box(p,(2.9,1.1,-1),(.5,.13,.28),.1),box(p,(2.9,2.35,-1),(.5,.13,.28),.1))
  S=[(lambda q:np.minimum(q[...,1],np.minimum(4-np.abs(q[...,0]),np.minimum(q[...,2]+9,4.2-q[...,1]))),lambda q:np.where((q[...,1]<.02)[...,None],planks((.5,.3,.16),0,.5)(q),np.where((q[...,1]>4.1)[...,None],planks((.3,.2,.12),2,.6)(q),bricks((.4,.42,.4),(.52,.54,.5))(q)))),(beds,DARK,.4),(cloth,plain(.15,.42,.16)),(pillow,plain(.95,.92,.85)),
   (lambda q:np.maximum(np.hypot(q[...,0],rep(q[...,2]+1,5))*.7+q[...,1]*.7-2.75,-(q[...,1]-3.3)),STEEL),(lambda q:ball(np.stack([q[...,0],q[...,1],rep(q[...,2]+1,5)],-1),(0,3.3,0),.16),glow(2.4,1.8,.8))]
  im=render(S,(0,1.9,6.3),(.1,1.6,-3),[((0,3.1,-1),(1.7,1.2,.55),3.6),((0,3.1,4),(1.2,.85,.4),2.6),((0,3.1,-6),(1.5,1.1,.5),3)],amb=(.04,.04,.05),dens=.03,fog=(.03,.02,.02))
  im=put(im,man('rifleman',1,128),210,214);return put(im,man('officer',1,170),318,246)
def chalk(q):                                            # a bell drawn with chalk on the wall
  x,y=q[...,0]-.35,(q[...,1]-1.75)/.95;t=np.clip((1-y)/2,0,1);w=.4+.13*t+.38*t**4;a=np.abs(np.abs(x)-w*.95);on=(a<.055)&(np.abs(y)<1)|(np.abs(y+1)<.055)&(np.abs(x)<.92)|(np.abs(y-1)<.055)&(np.abs(x)<.4)|(np.hypot(x,y+1.18)<.13)
  on|=(np.abs(x-.12*np.sin(y*9)-.1)<.05)&(y>-.6)&(y<.6)
  return np.where((on&(fbm(q*14,2)>.32))[...,None],V(1.7,1.7,1.7),bricks((.3,.32,.38),(.45,.46,.52))(q))
@scene
def cells():
  p=lambda q:np.stack([rep(q[...,0],.62),q[...,1],q[...,2]],-1)
  bars=lambda q:np.maximum(np.minimum(rod(p(q),(0,2,1),.06,3),np.minimum(box(q,(0,.5,1),(9,.07,.07)),box(q,(0,3.3,1),(9,.07,.07)))),-box(q,(1.95,1.5,1),(1.2,2.2,.6)))
  gate=lambda q:np.minimum(np.minimum(rod(np.stack([q[...,0],q[...,1],rep(q[...,2]-.3,.55)],-1),(3.2,1.75,0),.06,1.6),box(q,(3.2,3.3,2.2),(.06,.07,1.2))),box(q,(3.2,.3,2.2),(.06,.07,1.2)))
  gate2=lambda q:np.maximum(gate(q),np.abs(q[...,2]-2.2)-1.25)
  S=[(lambda q:np.minimum(np.minimum(q[...,1],4.2-q[...,1]),4.3-np.abs(q[...,0])),STONE),(lambda q:np.maximum(q[...,2]+2.5,-box(q,(-2.6,3.0,-2.5),(.55,.45,1))),chalk),(bars,STEEL,.7),(gate2,STEEL,.7),(lambda q:box(q,(-2.7,.75,-1.6),(1.3,.1,.6)),WOOD),(lambda q:rod(np.stack([rep(q[...,0]+2.6,.35),q[...,1],q[...,2]],-1),(0,3,-2.5),.04,.5),DARK)]
  return render(S,(-.6,1.9,6.6),(.15,1.8,-2),[((-2.6,3.1,-1.7),(.8,1.2,1.9),3.2),((3.2,3.7,5),(1.5,.85,.3),4)],amb=(.025,.035,.06),dens=.02,fog=(0,.02,.05),sky=lambda D,x,y:np.zeros((len(x),3))+V(.35,.7,1.1))
@scene
def ice():
  B=[(-3.6,1,-1,1.2,1,1),(-3.3,2.7,-1.4,1,.7,.9),(-1.6,.8,-3,.8,.8,.8),(3.5,1.2,-1.6,1.1,1.2,1.1),(1.5,.7,-4,.9,.7,.8),(3.2,3.1,-2,.9,.7,.9),(-3.8,4.1,-1.8,.8,.7,.8),(-.2,.6,-6,1,.6,.7)]
  cubes=lambda q:np.stack([box(q,b[:3],b[3:],.12) for b in B],0).min(0)
  icicle=lambda q:(np.hypot(rep(q[...,0]+.3*np.sin(np.round(q[...,2]/.9)*3),.7),rep(q[...,2],.9))+(-(q[...,1]-5.3)-1.3*R[np.round(q[...,0]/.7).astype(int)&63,np.round(q[...,2]/.9).astype(int)&63,2])*.13)*.7
  S=[(lambda q:np.minimum(q[...,1]-.12*fbm(q,3),np.minimum(q[...,2]+9,5-np.abs(q[...,0]))),snow,.3),(lambda q:5.3-q[...,1],ICE),(cubes,ICE,1.5),(icicle,ICE,1),(lambda q:bell(q,(.3,1.55,-2.6),1.15),plain(.9,.5,.12),1),(lambda q:np.maximum(box(q,(.3,.5,-2.5),(1.5,.6,1.4),.1),q[...,1]-1.0-.25*fbm(q*2,3)),ICE,1.5)]
  im=render(S,(0,2.1,6.6),(0,2.0,-2),[((1.5,4.6,1),(1.0,1.35,1.5),5),((-3,3.5,-6),(.2,.6,1.4),5)],amb=(.02,.06,.13),dens=.025,fog=(.0,.09,.26),bump=.25)
  return flakes(put(im,man('trooper',4,178),392,250),60,4)
@scene
def rails():
  S=[(lambda q:np.minimum(np.minimum(q[...,1]+.02*fbm(q*9,2),np.maximum(3.4-np.abs(q[...,0]),0*q[...,1])),4.3-np.hypot(q[...,0],(q[...,1]-1.4)*1.15)),bricks((.36,.3,.27),(.5,.42,.36))),(lambda q:box(np.stack([np.abs(q[...,0]+.2),q[...,1],q[...,2]],-1),(.95,.24,-10),(.06,.07,30)),plain(.7,.75,.85),1.5),(lambda q:box(np.stack([q[...,0],q[...,1],rep(q[...,2],.95)],-1),(-.2,.1,0),(1.5,.08,.2)),planks((.4,.22,.1),0,2)),
   (lambda q:np.minimum(box(q,(-.2,1.0,-5),(1.35,.2,2)),box(q,(-.2,.7,-3.2),(1.1,.3,.1))),planks((.5,.25,.12),0,.4)),(lambda q:bell(q,(-.2,2.4,-4.6),1.2),plain(1.2,.6,.06),1.2),(lambda q:ball(np.stack([np.abs(q[...,0]),q[...,1],rep(q[...,2]-1.5,5)],-1),(2.9,3.2,0),.17),glow(2.4,1.8,.7))]
  im=render(S,(1.0,1.7,6.2),(-.1,1.65,-4),[((2.7,3.1,1.5),(1.6,1.05,.4),3),((-2.7,3.1,1.5),(1.6,1.05,.4),3),((2.6,3.1,-8.5),(1.6,1.05,.4),3.4),((-2.6,3.1,-3.5),(1.3,.9,.35),3)],amb=(.03,.03,.045),dens=.045,fog=(.0,.01,.035))
  im=put(im,man('heavy',4,190),398,254);return im
@scene
def foundry():
  S=furnace();S+=[(lambda q:np.maximum(np.abs(q[...,0]-3+.5*np.sin(q[...,2]*.8))-.55,np.abs(q[...,1]-.03)-.04),glow(2.3,.85,.1)),(lambda q:np.maximum(rod(q,(3.6,4.6,-4.5),1.2,1),-rod(q,(3.6,5.2,-4.5),1.0,1)),STEEL,.5),(lambda q:rod(q,(3.0,2.3,-5),.1,2.4),glow(2.4,1.5,.35)),(lambda q:np.minimum(rod(np.stack([q[...,0],q[...,1],q[...,2]],-1),(3.6,7,-4.5),.05,1.5),box(q,(0,.5,-5.6),(5,.5,.5))),RUST,.2)]
  im=render(S,(1.4,2.2,7.6),(.6,2.6,-3),[((-1.1,2.2,-1),(3.0,1.3,.35),4),((2.8,1.4,-1),(2.4,.9,.2),3.5),((-6,7,4),(.12,.16,.3),8)],amb=(.05,.03,.04),fog=(.2,.05,.01),dens=.035)
  im=put(im,man('trooper',1,120,tint=(1.0,.55,.12)),330,196);return put(im,man('trooper',4,196,tint=(1.0,.62,.16)),110,254)
@scene
def archive():
  def books(q):
    n=np.floor(q[...,2]/.13).astype(int);k=np.floor(q[...,1]/.8).astype(int);h=R[n&63,k&63,7];C=np.array([(.5,.12,.08),(.6,.4,.15),(.2,.35,.25),(.7,.6,.42),(.25,.2,.3)])
    top=(q[...,1]/.8-k)>.62+.3*h;e=np.abs(q[...,2]/.13-n-.5)>.42;b=C[(h*4.99).astype(int)]*(.8+.4*R[n&63,k&63,1])[...,None];return np.where((top|e)[...,None],V(.03,.02,.02),b)
  sh=lambda q:np.minimum(box(np.stack([np.abs(q[...,0]),rep(q[...,1],.8),q[...,2]],-1),(2.4,.0,-6),(.55,.05,14)),box(np.stack([np.abs(q[...,0]),q[...,1],rep(q[...,2],2.8)],-1),(2.4,4,0),(.55,4.5,.07)))
  S=[(lambda q:q[...,1],planks((.45,.25,.12),0,.5),.2),(lambda q:np.minimum(2.15-0*q[...,0]+.1-np.abs(q[...,0])+.05,q[...,2]+16),books),(sh,planks((.55,.33,.15),2,9)),(lambda q:np.minimum(rod(np.stack([np.abs(q[...,0]+1.35-(q[...,1])*.13),q[...,1],q[...,2]],-1),(.0,2.5,-1.2),.05,2.6),box(np.stack([q[...,0],rep(q[...,1],.42),q[...,2]],-1),(-1.1,0,-1.05),(.05,.03,.35))),WOOD),
   (lambda q:ball(np.stack([q[...,0],q[...,1],rep(q[...,2]+2,6)],-1),(0,4.6,0),.22),glow(2.4,1.8,.8)),(lambda q:np.minimum(box(q,(.7,.12,1.6),(.32,.12,.4)),box(q,(1.1,.22,.4),(.3,.2,.32))),plain(.9,.8,.6))]
  im=render(S,(.1,2.0,6.2),(-.05,2.3,-4),[((0,4.3,-2),(1.7,1.2,.55),4),((0,4.3,4),(1.4,1.0,.45),3.2),((0,4.3,-8),(1.7,1.2,.5),4)],amb=(.04,.03,.04),dens=.05,fog=(.02,.01,.0))
  return put(im,man('officer',4,132),268,226)
@scene
def mirrors():
  m=lambda q:np.stack([np.abs(q[...,0]),q[...,1],rep(q[...,2],3.6)],-1)
  col=lambda q:np.minimum(rod(m(q),(3.1,2.6,0),.33,2.8),np.minimum(box(m(q),(3.1,.2,0),(.5,.2,.5)),box(m(q),(3.1,5,0),(.5,.2,.5))))
  S=[(lambda q:q[...,1],checks((1.0,.95,.85),(.12,.05,.06),1.2),1),(col,plain(.95,.9,.8),.6),(lambda q:np.minimum(np.minimum(4.6-np.abs(q[...,0]),5.6-q[...,1]),q[...,2]+13),plain(.5,.1,.09)),(lambda q:box(np.stack([np.abs(q[...,0]),q[...,1],rep(q[...,2]-1.8,3.6)],-1),(4.6,2.3,0),(.08,1.7,.95)),plain(.65,.8,.95),2),
   (lambda q:np.stack([ball(q,(.75*np.cos(a),4.2,-3+.75*np.sin(a)),.12) for a in np.arange(8)*np.pi/4],0).min(0),glow(2.5,2.0,1.0)),(lambda q:np.minimum(np.maximum(np.abs(np.hypot(q[...,0],q[...,2]+3)-.75)-.05,np.abs(q[...,1]-4.05)-.05),rod(q,(0,5,-3),.04,1)),BRONZE,1),(lambda q:box(q,(0,2.4,-12.9),(1.2,2.0,.1)),plain(.7,.85,1.0),1)]
  im=render(S,(0,1.9,7),(0,2.15,-4),[((0,4.0,-3),(1.9,1.45,.8),5),((0,4.8,4),(1.2,.9,.5),4),((0,4,-9),(1.5,1.1,.6),4)],amb=(.05,.04,.05),dens=.02,fog=(.03,.01,.01))
  g=lambda f,h:man('officer',1,h,flip=f,coat=(1.1,.16,.08))
  for f,x in((0,-1),(1,1)): im=put(im,g(f,120),256+x*62,204);im=put(im,g(f,192),256+x*158,252)
  return im
@scene
def baron():                                             # he waits at the window
  S=[(lambda q:q[...,1],lambda q:np.where((np.abs(q[...,0])<1.7)[...,None],np.where((np.abs(np.abs(q[...,0])-1.45)<.09)[...,None],V(1.0,.65,.15),V(.62,.07,.05)*(.8+.4*fbm(q*8,2))[...,None]),planks((.42,.22,.1),0,.6)(q)),.1),
   (lambda q:np.maximum(np.minimum(np.abs(q[...,2]+4.2)-.2,4.6-np.abs(q[...,0])),-box(q,(0,3.0,-14),(1.7,2.0,11))),lambda q:np.where((q[...,1]<1.3)[...,None],planks((.4,.2,.09),0,.7)(q),V(.12,.3,.17)*(.8+.35*(np.abs(rep(q[...,0]+q[...,2],.6))>.15))[...,None])),
   (lambda q:np.minimum(np.minimum(box(q,(0,3,-4),(.05,2,.05)),box(q,(0,3.2,-4),(1.7,.05,.05))),np.maximum(box(q,(0,3,-3.95),(1.85,2.15,.12)),-box(q,(0,3,-4),(1.65,1.95,1)))),plain(.95,.65,.2),.6),
   (lambda q:np.minimum(box(np.stack([np.abs(q[...,0])-.06*np.sin(q[...,0]*22),q[...,1],q[...,2]],-1),(2.15,2.9,-3.7),(.42,2.4,.12)),9),CLOTH),(lambda q:np.minimum(box(q,(2.9,.9,-1.2),(1.2,.09,.8)),np.minimum(box(q,(2.1,.45,-1.2),(.25,.45,.7)),box(q,(3.7,.45,-1.2),(.25,.45,.7)))),planks((.55,.26,.1),0,3),.4),
   (lambda q:bell(q,(2.6,1.5,-1.2),.5),plain(1.2,.65,.08),1.3),(lambda q:box(q,(-3.1,.7,-1.6),(.5,.7,.5)),plain(.8,.78,.72)),(lambda q:bell(q,(-3.1,2.25,-1.6),.8),plain(1.2,.65,.08),1.3),(lambda q:np.minimum(rod(q,(3.6,1.5,-1.2),.05,.5),ball(q,(3.6,2.05,-1.2),.15)),glow(2.4,1.7,.7))]
  im=render(S,(0,2.0,5.6),(0,2.2,-3),[((3.2,2.6,-.2),(1.8,1.15,.45),3.2),((-3,4.5,2),(.9,.65,.35),4),((.4,5,-7),(.4,.6,1.3),6)],amb=(.035,.03,.04),dens=.01,sky=night(moon=(.12,.4),low=(.02,.2,.7),cloud=(.1,.2,.4)))
  return put(im,man('officer',1,136,dark=.28,tint=(.6,.5,.7)),250,204)
@scene
def crucible():
  n=np.arange(12)*np.pi/6
  S=[(lambda q:q[...,1],lambda q:bricks((.3,.24,.24),(.4,.3,.28),1.4,1.4)(np.stack([q[...,0],q[...,2],0*q[...,0]],-1)),.4),(lambda q:np.maximum(np.abs(np.hypot(q[...,0],q[...,2]+2)-3.6)-.35,np.abs(q[...,1])-.05),glow(2.4,.9,.1)),(lambda q:7.5-np.hypot(q[...,0],q[...,2]+1.0),bricks((.4,.17,.1),(.55,.26,.14))),(lambda q:np.stack([rod(q,(6.4*np.cos(a),4,-2+6.4*np.sin(a)),.45,6) for a in n[6:12]],0).min(0),RUST,.4),(lambda q:bell(q,(0,6.3,-4),1.5),plain(.9,.45,.08),1)]
  im=render(S,(0,1.1,6),(0,2.7,-2),[((-3,1.0,-1),(2.2,.85,.2),4),((3,1.0,-1),(2.2,.85,.2),4),((0,1.4,-5),(2.0,.7,.15),4),((0,6,4),(.35,.4,.6),6)],amb=(.05,.025,.03),fog=(.2,.04,.01),dens=.03)
  b=man('boss',4,236);return put(im,b,256,254)
@scene
def cracked():                                           # the giant is down, and the bell above rings
  n=np.arange(12)*np.pi/6
  S=[(lambda q:q[...,1],lambda q:bricks((.34,.3,.34),(.46,.4,.42),1.4,1.4)(np.stack([q[...,0],q[...,2],0*q[...,0]],-1)),.3),(lambda q:8-np.hypot(q[...,0],q[...,2]+1.0),STONE),(lambda q:np.stack([rod(q,(6.4*np.cos(a),4,-2+6.4*np.sin(a)),.45,6) for a in n[6:12]],0).min(0),STONE),(lambda q:bell(q,(.0,4.0,-3),1.35),plain(1.25,.65,.08),1.3),(lambda q:rod(q,(0,7,-3),.05,2),DARK)]
  im=render(S,(0,1.5,6),(0,2.5,-2),[((1,9,1.5),(1.6,1.7,1.9),7),((-5,1,1),(1.2,.45,.1),4)],amb=(.03,.04,.07),fog=(.02,.05,.11),dens=.025)
  im=light(im,256,40,120,(60,80,110),.7);return put(im,man('boss',9,300),256,256)
@scene
def morning():                                           # the bells are home, and the cow has hers
  def dawn(D,x,y): g=np.clip(1-(y+.05)*1.1,0,1);c=V(.12,.45,1.0)*(1-g)[:,None]+V(1.25,.72,.35)*g[:,None];d=np.hypot((x+.45)*2,y-.13);c[d<.22]=V(1.6,1.4,.6);cl=fbm(np.stack([x*3,y*9,0*x+8],-1),4);return c+np.clip((cl-.56)*4,0,1)[:,None]*V(.7,.5,.4)
  S=[(lambda q:(q[...,1]-.5*fbm(q*.35,3)+.2)*.7,lambda q:np.where((fbm(q*.9,3)>.5)[...,None],V(.25,.55,.15),V(.9,.95,1.0))*(.75+.4*fbm(q*5,2))[...,None])]
  for a in((-5.6,-2,1),(3.4,-1.0,.9),(6.2,-3,1.1),(-7.6,-5,1.1)): S+=house(*a)[:2]
  S+=[(lambda q:np.minimum(box(q,(-1.2,1.2,-4),(1.1,1.4,1.6)),np.maximum(box(q,(-2.7,2.9,-3.5),(.8,3.1,.8)),-np.minimum(box(q,(-2.7,4.8,-3.5),(.52,.7,2)),box(q,(-2.7,4.8,-3.5),(2,.7,.52))))),bricks((.75,.68,.55),(.9,.82,.68))),(lambda q:(np.hypot(q[...,0]+2.7,q[...,2]+3.5)*.9+(q[...,1]-8.6)*.42)*.75+np.maximum(0,5.95-q[...,1])*2,RUST),(lambda q:bell(q,(-2.7,4.75,-3.5),.42),plain(1.5,.8,.1),1)]
  c=V(3.0,.45,4.6);s=1.0
  cow=lambda q:(lambda p:np.stack([box(p,(0,1.15,0),(1.0,.45,.42),.25),box(p,(-1.35,1.6,.1),(.38,.27,.25),.14),box(p,(-1.0,1.4,0),(.35,.3,.25),.15)]+[rod(p,(x,.42,z),.13,.45) for x in(-.7,.75) for z in(-.25,.25)]+[rod(p,(1.05,.95,0),.05,.45),ball(p,(-1.2,1.93,-.2),.09),ball(p,(-1.2,1.93,.38),.09)],0).min(0))(q-c)
  hide=lambda q:np.where((fbm(q*1.5+3,2)>.52)[...,None],V(.1,.08,.08),V(1.05,1.0,.95));S+=[(cow,hide),(lambda q:box(q-c,(-1.72,1.52,.1),(.08,.17,.2),.06),plain(1.0,.55,.5)),(lambda q:bell(q-c,(-1.05,.92,.38),.2),plain(1.5,.85,.1),1.3),(lambda q:ridge(q-V(0,0,-26),0,7,.12,3)+np.maximum(0,q[...,2]+17),snow)]
  return render(S,(0,3.0,11.5),(.2,2.7,-3),[((-7,7,9),(2.0,1.6,1.1),14),((8,9,6),(.5,.6,.9),10)],amb=(.13,.15,.2),sky=dawn,fog=(.6,.45,.35),dens=.012,far=60)
