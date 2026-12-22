# Steel Fortress - paints the pictures of the story: small 3D scenes, lit and rendered here, with the
# soldiers of the game in them. Needs numpy; the build does not run this, it reads the results in art/story.
# usage: python3 games/steel-fortress/paint.py [names...]      (all of them without names)
# Code: GPL-3.0-only. Contents (what it draws, says or plays): CC BY-NC-ND 4.0. See LICENSING.md
import sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
sys.path.insert(0,'tools');import picture
HERE='games/steel-fortress/';OUT=HERE+'art/story/';W,H=512,256
V=lambda *a:np.array(a,float)
def norm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
# ---- shapes: distance from points q (n,3) to a shape
def box(q,c,s,r=0): d=np.abs(q-V(*c))-V(*s)+r;return np.linalg.norm(np.maximum(d,0),axis=-1)+np.minimum(d.max(-1),0)-r
def ball(q,c,r): return np.linalg.norm(q-V(*c),axis=-1)-r
def rod(q,c,r,h,ax=1):                                   # cylinder: centre, radius, half length, axis
  p=q-V(*c);o=[i for i in range(3) if i!=ax];d=np.stack([np.hypot(p[...,o[0]],p[...,o[1]])-r,np.abs(p[...,ax])-h],-1)
  return np.linalg.norm(np.maximum(d,0),axis=-1)+np.minimum(d.max(-1),0)
def bell(q,c,s):                                         # a bell of height 2*s hanging at c
  p=(q-V(*c))/s;y=p[...,1];r=np.hypot(p[...,0],p[...,2]);t=np.clip((1-y)/2,0,1)
  prof=.42+.16*t+.42*t**4;d=np.maximum((r-prof)*.62,np.abs(y)-1)
  d=np.minimum(d,np.hypot(r-.93,y+.93)-.09);d=np.minimum(d,np.linalg.norm(p-V(0,1.1,0),axis=-1)-.2)
  d=np.minimum(d,np.hypot(r-.5,y-.55)-.04);return np.minimum(d,np.hypot(r-.62,y+.35)-.04)*s*.9
def rep(x,n): return x-n*np.round(x/n)
R=np.random.default_rng(5).random((64,64,64))
def noise(p):
  i=np.floor(p).astype(int);f=p-i;f=f*f*(3-2*f);o=0
  for a in(0,1):
    for b in(0,1):
      for c in(0,1):
        w=np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2]);o=o+w*R[(i[...,0]+a)&63,(i[...,1]+b)&63,(i[...,2]+c)&63]
  return o
def fbm(p,n=4): return sum(noise(p*2**k+k*7)/2**k for k in range(n))/(2-.5**(n-1))
# ---- surfaces: colour of points q
def plain(*c): return lambda q:np.broadcast_to(V(*c),q.shape)*(.8+.4*fbm(q*6,2))[...,None]
def bricks(c1,c2,w=1.1,h=.5):
  def f(q):
    u=np.where(np.abs(q[...,0]%1-.0)<9,q[...,0]+q[...,2],0);v=q[...,1]/h;k=np.floor(v);u=u/w+.5*(k%2);n=np.floor(u)
    a=np.minimum(np.abs(u-np.round(u))*w,np.abs(v-np.round(v))*h);t=R[(n.astype(int)*7)&63,(k.astype(int)*3)&63,5]
    c=V(*c1)*(1-t)[...,None]+V(*c2)*t[...,None];return c*((.7+.6*fbm(q*5,3))*np.clip(a/.05,.18,1))[...,None]
  return f
def planks(c,ax=0,w=.5): 
  def f(q):
    u=q[...,ax]/w;n=np.floor(u).astype(int);g=np.clip(np.abs(u-np.round(u))/.06,.2,1);s=q*V(9,9,9);s=s.copy();s[...,2-ax if ax!=1 else 0]*=.12
    return V(*c)*((.55+.4*R[n&63,3,4]+.5*(fbm(s,3)-.5))*g)[...,None]
  return f
def checks(a,b,w=1): return lambda q:np.where(((np.floor(q[...,0]/w)+np.floor(q[...,2]/w))%2>0)[...,None],V(*a),V(*b))*(.85+.3*fbm(q*4,2))[...,None]
def snow(q): return V(.75,.85,1.05)*(.75+.35*fbm(q*3,4))[...,None]
def glow(*c): f=lambda q:np.broadcast_to(V(*c),q.shape);f.glow=True;return f
STONE=bricks((.34,.33,.36),(.5,.48,.5));RED=bricks((.45,.2,.12),(.6,.3,.18));DARK=plain(.16,.16,.2);STEEL=plain(.45,.5,.58);BRONZE=plain(.75,.48,.16);WOOD=planks((.5,.29,.13));RUST=plain(.42,.2,.1);ICE=lambda q:V(.45,.75,1.0)*(.6+.8*fbm(q*2.3,4)**1.4)[...,None];CLOTH=plain(.55,.1,.08)
# ---- light. shapes: [(function of q -> distance, surface, shine)]; lights: [(position, colour, reach)]
def render(shapes,eye,look,lights,amb=(.05,.05,.07),fog=(0,0,0),dens=.03,fov=1.0,sky=None,far=40,steps=90,bump=0):
  eye=V(*eye);f=norm(V(*look)-eye);r=norm(np.cross(f,V(0,1,0)));u=np.cross(r,f)
  x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2);D=norm(f+r*(x*fov)[...,None]+u*(y*fov*H/W)[...,None]).reshape(-1,3)
  def near(q,which=False):
    d=np.stack([s[0](q) for s in shapes],0);return (d.min(0),d.argmin(0)) if which else d.min(0)
  t=np.full(len(D),.02);live=np.arange(len(D))
  for _ in range(steps):
    d=near(eye+D[live]*t[live,None]);t[live]+=d*.92;live=live[(d>.0015*t[live]+.0005)&(t[live]<far)]
    if len(live)==0: break
  hit=np.where(t<far)[0];col=np.zeros((len(D),3))+V(*fog)
  if sky is not None: col=sky(D,x.reshape(-1),y.reshape(-1))
  q=eye+D[hit]*t[hit,None];_,w=near(q,True);e=.004*np.maximum(1,t[hit])
  n=norm(np.stack([near(q+V(*[(1 if i==k else 0) for k in range(3)])*e[:,None])-near(q-V(*[(1 if i==k else 0) for k in range(3)])*e[:,None]) for i in range(3)],-1))
  if bump: g=lambda o:fbm((q+V(*o))*7,3);b=g((0,0,0));n=norm(n-bump*np.stack([g((.03,0,0))-b,g((0,.03,0))-b,g((0,0,.03))-b],-1)*8)
  base=np.zeros_like(q);shine=np.zeros(len(q));em=np.zeros(len(q),bool)
  for k,s in enumerate(shapes):
    m=w==k
    if m.any(): base[m]=s[1](q[m]);shine[m]=s[2] if len(s)>2 else 0;em[m]=getattr(s[1],'glow',False)
  ao=np.ones(len(q))
  for h in(.12,.35,.8): ao*=np.clip(.35+.65*near(q+n*h)/h,0,1)
  L=V(*amb)*(ao*(.7+.3*n[:,1]))[:,None]*2;S=np.zeros_like(q)
  for pos,c,reach in lights:
    v=V(*pos)-q;dist=np.linalg.norm(v,axis=-1);l=v/dist[:,None];lam=np.clip((n*l).sum(-1),0,1);sh=np.ones(len(q));s=np.full(len(q),.05)
    for _ in range(26): d=near(q+n*.02+l*s[:,None]);sh=np.where(s<dist-.15,np.minimum(sh,np.clip(9*d/s,0,1)),sh);s+=np.clip(d,.03,1.5)
    a=reach**2/(reach**2*.25+dist**2);hv=norm(l-D[hit]);sp=np.clip((n*hv).sum(-1),0,1)**28
    L+=(lam*sh*a)[:,None]*V(*c)*(.45+.55*ao)[:,None];S+=(sp*sh*a*shine)[:,None]*V(*c)
  c=base*L+S;c[em]=base[em];z=np.exp(-dens*t[hit])[:,None];col[hit]=c*z+V(*fog)*(1-z)
  rgb=np.clip(col,0,None);rgb=rgb/(1+rgb*.35)*1.35
  im=Image.fromarray((np.clip(rgb,0,1)**(1/2.0)*255).astype(np.uint8).reshape(H,W,3));im.depth=t.reshape(H,W);return im
def man(name,pose,h,flip=False,dark=1,tint=(1,1,1),coat=None):     # a soldier from the sheets, h pixels tall
  boss=name=='boss';w0,h0=(256,384) if boss else (160,320);s=Image.open(HERE+'art/%s.png'%name).convert('RGBA');x,y=pose%5*w0,pose//5*h0
  c=s.crop((x,y,x+w0,y+h0)).resize((round(h*w0/h0),h),Image.LANCZOS)
  if flip: c=c.transpose(Image.FLIP_LEFT_RIGHT)
  a=np.asarray(c).astype(float)
  if coat: g=(np.ptp(a[...,:3],axis=-1)<26)&(a[...,:3].mean(-1)>50);a[g,:3]=a[g,:1]*np.array(coat)      # grey cloth of another colour
  a[...,:3]=np.clip(a[...,:3]*np.array(tint)*dark,0,255);return Image.fromarray(a.astype(np.uint8),'RGBA')
def put(im,s,x,y,shadow=True):                           # feet at x,y
  if shadow: m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse((x-s.size[0]*.42,y-7,x+s.size[0]*.42,y+7),fill=150);im.paste((0,0,0),(0,0),m.filter(ImageFilter.GaussianBlur(4)))
  im.paste(s,(round(x-s.size[0]/2),round(y-s.size[1])),s);return im
def light(im,x,y,r,c,k=1.):                              # a halo
  a=np.asarray(im).astype(float);X,Y=np.meshgrid(np.arange(W),np.arange(H));g=k*np.exp(-((X-x)**2+(Y-y)**2)/(r*r))
  return Image.fromarray(np.clip(a+g[...,None]*np.array(c),0,255).astype(np.uint8))
def flakes(im,n,seed=3):
  d=ImageDraw.Draw(im);r=np.random.default_rng(seed)
  for x,y in zip(r.integers(0,W//2,n)*2,r.integers(0,H//2,n)*2): d.rectangle((x,y,x+1,y+1),fill=(255,255,255))
  return im
SCENES={};HINT={}                                        # colours to start from, where the computer chooses badly
def scene(f): SCENES[f.__name__]=f;return f
exec(open(HERE+'scenes.py').read())
if __name__=='__main__':
  os.makedirs(OUT,exist_ok=True)
  for n in sys.argv[1:] or SCENES:
    im=SCENES[n]()
    if os.environ.get('RAW'): im.convert('RGB').save(os.environ['RAW']+n+'.png')
    picture.convert(im,OUT+n+'.png',**HINT.get(n,{}));print(n,flush=True)
