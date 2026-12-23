# Steel Fortress - how it looks: walls, door, status panel, soldiers, boss, items and weapons.
# Run it with the name of a PNG to save a preview of soldiers, items and weapons.
# Code: GPL-3.0-only. Contents (what it draws, says or plays): CC BY-NC-ND 4.0. See LICENSING.md
import math,random,sys;sys.path.insert(0,'tools')
from sprites import *
from canvas import *
# ---- walls: palettes (backdrop, then 3 colours) of wall kinds 1 and 2; the door uses the second
BG[0]=(0x0F,0x00,0x07,0x17);BG[1]=(0x0F,0x00,0x00,0x10)
# Light: 0 black, .5 the dark colour, 1 the light colour, with dithering in between
DIT=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def shade(l,x,y):
  l=min(max(l,0),1)*2;i=min(int(l),1);d=(l-i-.5)*2+.5
  return (0,2,3)[i+(d>(DIT[y%4][x%4]+.5)/16)]
def far(q): return .66+.34*min(1,max(0,(q-6)/42))**.8      # walls get darker with distance
def corner(v): return 1-.32*max(0,1-v/.22)-.36*max(0,1-(1-v)/.15)   # and near ceiling and floor
SIDE=.64                                                   # and on the sides facing away from the light
# art/wall.png: 6 courses of 2 stones, greyscale. Each course uses one of its stones, shrunk to every distance
WALL=Image.open(ART+'wall.png');PICK=[0,1,1,0,1,0]           # which stone of each course
JOINT=[.5,.547]                                            # where the two stones meet, even and odd courses
def stones():
  w,h=WALL.size;im=Image.new('L',(w//2,h))
  for i in range(6):
    j=JOINT[i%2]*w;x=(0,j) if PICK[i]==0 else (j,w)
    im.paste(WALL.crop((round(x[0]),i*h//6,round(x[1]),(i+1)*h//6)).resize((w//2,h//6),Image.LANCZOS),(0,i*h//6))
  return im
STONES=stones();sized={}
def stone(q):                                              # one stone q pixels long, all courses, light 0-1
  if q not in sized:
    im=STONES.resize((q,2*q),Image.LANCZOS)
    sized[q]=[[min(1,max(0,(im.getpixel((x,y))-22)/175)) for x in range(q)] for y in range(2*q)]
  return sized[q]
NEAR=48                                                    # from this height on, stones are drawn in eight pieces
def varied(sh,q): return q>=NEAR
# Colour (0-3) of pixel x,y in a 128-pixel column, for a wall q pixels tall from the middle.
# sh = shaded side; combo = 0, or where the vertical joint falls: 1-8, or another piece of the stone: 9-15
# slope = how much taller the wall is at the right end of the 8 pixels: the courses run towards the horizon
def tex(sh,q,combo,x,y,slope=0):
  k=min(2*q-1,max(0,int((y-63.5)*q/(q+slope*(x-3.5)/8)+q))); i=min(5,k*3//q); row=stone(q)[k]
  if 0<combo<9:
    par,pos=divmod(combo-1,4); p=x-int(pos*2)-1+(0 if i%2==par else q//2)
    l=row[p%q]
  elif q>=NEAR:
    # A piece has no joint in it, so it starts from n/8 of a stone to 8 pixels before the next joint: take the middle.
    # It may be drawn twice in a row: keep clear of the edges of the stone, which would look like more joints
    n=max(0,combo-8);h=n//4*q/2;a=n%4*q/8;c=(a+max(a,min(a+q/8,q/2-8)))/2+3.5
    e=q*.09+1;m=max(0,min(7,(q-72)//6));z=min(1,(80/q)**3);l=0
    for o in range(-m,m+1): l+=row[int(min(q-1-e,max(e,(h+(q//2 if i%2 else 0)+c+(x-3.5)*z+o)%q)))]/(2*m+1)
    if q>76: l=l*.3+.7*sum(row[int(e):q-int(e)])/(q-2*int(e))    # very near a piece fills several strips: less contrast between them
  else: l=sum(row[q//5:q-q//5])/(q-q//5*2)                 # too far to tell: the average
  return shade(min(1.1,(l*(1.35 if q>=NEAR else 1.75))**.8)*far(q)*corner((k+.5)/(2*q))*(SIDE if sh else 1),x,y)
# ---- floor and ceiling, in grey (colour 1, the same for all walls) with some of the darker colour 2.
# The picture is 64 pixels wide and repeats. k = pixels from the edge of the view: smaller and darker towards the horizon
rng=random.Random(7)
SLABS=[]                                                   # floor: irregular paving stones: centre, half size, light
for k0,k1,n in((-9,13,2),(13,27,3),(27,37,4),(37,45,6),(45,51,8),(51,56,11)):
  o=rng.random()*64
  for i in range(n): SLABS.append(((o+(i+rng.uniform(-.2,.2))*64/n)%64,(k0+k1)/2+rng.uniform(-.14,.14)*(k1-k0),32/n,(k1-k0)/2,rng.random()))
BEAMS=[(-3,12,0),(20,9,5),(36,6,9),(47,4,3),(54,2,0)]         # first pixel, thickness, first gap
def wrap(d): return (d+32)%64-32
ROCK=[[rng.random() for _ in range(16)] for _ in range(16)]
def rock(x,y,p):                                           # smooth noise, repeating every p cells
  i,j=int(x//1),int(y//1);u,v=x-i,y-j;u,v=u*u*(3-2*u),v*v*(3-2*v)
  g=lambda a,b:ROCK[b%16][a%p]
  return (g(i,j)*(1-u)+g(i+1,j)*u)*(1-v)+(g(i,j+1)*(1-u)+g(i+1,j+1)*u)*v
def light(bot,x,k):                                        # 0-1, or None in a joint
  fade=max(0,1-k/58)
  if not bot:                                              # ceiling: a beam, then planks in its shadow, and so on
    n=max(i for i in range(len(BEAMS)) if BEAMS[i][0]<=k);k0,b,e=BEAMS[n]
    grain=rock(x/8+n*3,k*1.1,8)*.6+rock(x/3.2,k*1.7+n*5,16)*.4-.5
    if k<k0+b:                                             # the beam: its lit edge, its underside, then its dark side
      v=(k-k0)/b
      return None if v>.88 else ((1.25 if v>.88-1.6/b else .72)+grain*.65)*fade**.4
    if b>3 and abs(wrap(x-e))%(64/(n+2))<1: return None    # a gap between two planks
    return (.17+grain*.42)*fade**.5
  a=[]
  for cx,cy,w,h,l in SLABS:
    dx=wrap(x-cx);dy=cy-k                                  # dy>0: towards the viewer
    a.append((math.hypot(dx/w,dy/h),dx/w,dy/h,h,l))
  a.sort();d,dx,dy,h,l=a[0];gap=(a[1][0]-d)*h
  if gap<(1.7 if h>6 else 1): return None
  q=.5+.3*l+.34*(rock(x/4,k/2.2,16)-.5)-.13*dx-.2*dy
  if gap<3.4 and h>4: q+=.22 if dy+dx<0 else -.2           # worn edges
  return q*fade**.62
def ground(bot,x,k):
  l=light(bot,x+.5,k+.5)
  if l is None: return 0
  d=(DIT[k%4][x%4]+.5)/16
  if not bot: return 1 if l>.78+d*.3 and k<32 else 2 if l>.1+d*.5 else 0
  return 1 if l>.2+d*.45 else 2 if l>.1+d*.2 else 0
amount={}
def fringe(bot,band,x,y):                                  # next to a slanted wall: the same amount of colour, no drawing
  if (bot,band) not in amount: amount[bot,band]=sum(ground(bot,i,band*32+j)==2-bot for i in range(64) for j in range(32))/2048
  return 2-bot if (DIT[y%4][x%4]+.5)/16<amount[bot,band] else 0
# The same wall where it meets ceiling or floor on a slant: k pixels from its edge, band 0 (near) or 1 (far)
def edge(sh,bot,band,k,x,y):
  if k<1: return 0
  q=(48,18)[band]; v=k/(2*q)
  return shade(far(q)*corner(1-v if bot else v)*(SIDE if sh else 1)*.95,x,y)
DOOR=Image.open(ART+'door.png');dsized={}
def door(q,x,y):                  # art/door.png in strips one rivet wide, with a warning band
  if q not in dsized:
    w,h=DOOR.size;dsized[q]=DOOR.crop((round(w*.34),0,round(w*.50),h)).resize((8,2*q),Image.LANCZOS)
  k=min(2*q-1,max(0,y-64+q));v=(k+.5)/(2*q)
  if .43<v<.58 and q>=10: return 3 if ((x+y)&7)<4 else 0
  l=dsized[q].getpixel((x,k))/255
  return shade((l*1.5)**.8*far(q)*corner(v),x,y)
# ---- the map of the level: 16 x 16 pixels for each kind of cell. Colours 0-3 of the palette in MAPPAL
# floor, walls 1 and 2, exit, locked door, door; then the player, looking right, and at 45 degrees
MAPPAL=[(0x00,0x10,0x20),(0x00,0x10,0x20),(0x07,0x27,0x38),(0x16,0x26,0x30)]   # the first two take the colours of the walls
MAPKIND=[0,1,2,3,4,5,1,2]                                  # icon of each kind of cell of the map: secret doors look like walls
MAPOF=[0,0,1,2,2,2,3]                                      # palette of each icon, the last for the player
def mapicon(k,x,y):
  if k==0: return 1 if x%8==3 and y%8==3 else 0
  if k in(1,2):                                            # two courses of stones
    r=y//8;u=(x+(4 if r else 0))%8;v=y%8
    if v==7 or u==7: return 0
    return 3 if v==0 or u==0 else 2 if (x*7+y*5)%11 else 1
  e=min(x,y,15-x,15-y)
  if e==0: return 0
  if k==3: return 3 if e==1 else 2 if (x+y)%6<3 else 0        # exit: warning stripes
  if k==4:                                                 # locked: a keyhole
    if (x-7.5)**2+(y-6)**2<5 or (7<=x<=8 and 6<=y<12): return 0
    return 3 if e==1 else 2
  return 3 if e==1 else 0 if x in(5,10) else 1
def maparrow(d,x,y):                                       # d = eighths of a turn
  a=d*math.pi/4;dx=x-7.5;dy=y-7.5;u=dx*math.cos(a)+dy*math.sin(a);v=abs(dy*math.cos(a)-dx*math.sin(a))
  f=lambda g:-6-g<u and u<7+g and v<(7-u)*.46+g and not u<-2-g and True or (-6-g<u<=-2-g and v<(7-u)*.46+g and v>(-2-u)*1.3-g)
  return 3 if f(0) else 1 if f(1.1) else 0
# ---- status panel: the whole background of the screen
def panel():
  face=Image.open(ART+'face.png')
  for y in range(H):
    for x in range(W):
      X,Y=x%16,y%16
      c=2 if X==0 or Y==0 else 0 if X==15 or Y==15 else 1
      if X in(3,12) and Y in(3,12): c=3
      elif (X-1 in(3,12) and Y in(3,12,4,13)) or (Y-1 in(3,12) and X in (3,12)): c=0
      bg[y][x]=c
  def plate(x0,y0,x1,y1):
    box(x0,y0,x1,y1,2);box(x0+1,y0+1,x1,y1,0);box(x0+1,y0+1,x1-1,y1-1,1);box(x0+3,y0+3,x1-3,y1-3,0)
  box(20,12,236,148,0);box(21,13,236,148,3);box(21,13,235,147,2);box(23,15,233,145,0)
  for x0,x1 in((16,88),(88,136),(136,184),(184,240)): plate(x0,160,x1,216)
  text(28,168,"HEALTH",2);text(144,168,"AMMO",2);text(192,168,"SCORE",2)
  for y in range(32):
    for x in range(32): bg[176+y][96+x]=face.getpixel((x,y))
LABELS={'KEY':'KEY'}       # words that come and go on the panel: level.py finds their tiles in labels
# ---- sprites
# Sheets of cells four times the largest size in the game, made by cut_sheet.py.
# Soldiers and boss: 0-3 walk, 4 aim, 5 fire, 6 hit, 7-8 dying, 9 dead. items.png: medkit, ammo, key, shotgun, machine gun.
def touch(t,pose,im):
  """After a soldier was made smaller: nose and mouth of the rifleman, drawn again pixel by pixel, or they become stains"""
  if t or pose>3: return
  w,h=im.size;f=h/320;cx=round((86,84,82,84)[pose]*f-.5)
  skin=lambda x,y:(q:=im.getpixel((x,y)))[3] and q[0]>140 and q[0]>q[1]+8
  row=lambda y:[x for x in range(max(0,round(cx-22*f)),round(cx+22*f)+1) if skin(x,y)]
  for y in range(round(64*f),round(92*f)):                    # a clean face below the eyes
    if len(r:=row(y))>2:
      for x in range(r[0],r[-1]+1): im.putpixel((x,y),C['SK']+(255,))
  ys=[]
  for y in range(round(40*f),round(92*f)):
    if sum(skin(x,y) for x in range(cx-1,cx+2))>1:
      if ys and y-ys[-1]>1: ys=[]
      ys.append(y)
  n=len(ys)
  if n<4: return                                              # too far to see them
  chin=ys[-1];r=row(chin-(2 if n>4 else 1));k=len(r)
  if not k: return
  def bar(y,l):
    a=round((r[0]+r[-1]-l+1)/2+.01)
    for x in range(a,a+l): im.putpixel((x,y),C['BK']+(255,))
  if n>5: m=chin-1-(n>7);bar(m,(3 if k%2 else 4) if k>6 else 3 if k%2 else 2);bar(m-2-(n>9),2)
  else: bar(chin-1,2 if k%2==0 else 1 if k<5 else 3)
BIG=5                 # the type that is a boss: larger sizes and twice the sprites
TYPES=['rifleman','officer','heavy','commando','trooper','boss','trooper','officer']
def dye(im,light,mid,dark,flash):
  """Other colours for the greys of a uniform: this makes a new kind of soldier. flash: keep the white of the shot"""
  px=im.load();fire=[(x,y) for y in range(im.size[1]) for x in range(im.size[0]) if px[x,y][3] and px[x,y][0]-px[x,y][2]>150] if flash else []
  X=[x for x,_ in fire];Y=[y for _,y in fire]
  for y in range(im.size[1]):
    for x in range(im.size[0]):
      r,g,b,a=px[x,y];v=(r+g+b)//3
      if a and max(r,g,b)-min(r,g,b)<24 and v>50 and not(fire and min(X)<x<max(X) and min(Y)<y<max(Y)): px[x,y]=C[light if v>205 else mid if v>135 else dark]+(a,)
  return im
def soldier(t,pose):
  im=cell(sheet(TYPES[t]),pose,5,*((256,384) if t==5 else (160,320)))
  return dye(im,'OR','OR','RD',pose==5) if t==6 else dye(im,'SK','RD','DR',pose==5) if t==7 else im       # stoker, red guard
def bell():
  v=Cv(20,40);bz=((5.5,37),(4,37),(6.3,31),(7,25),(8.4,22.4),(11.6,22.4),(13,25),(13.7,31),(16,37))
  v.E('BK',8,19.4,12,23.6);v.E('OR',8.9,20.2,11.1,22.6);v.E('BK',8,34.6,12,40);v.E('OR',8.8,35.4,11.2,39.3)
  v.P('BK',(2.8,37.8),(5.4,31),(6,25),(8,21.8),(12,21.8),(14,25),(14.6,31),(17.2,37.8))
  v.P('RD',*bz);v.P('OR',(5.2,36.6),(7.2,31),(7.8,25.4),(8.8,23.2),(11,23.2),(11.8,25.4),(12,31),(13.4,36.6));v.P('WH',(7.3,35),(8.4,31),(8.8,25.6),(9.8,25.6),(9.6,31),(9.1,35))
  v.R('RD',5.4,33.4,14.6,34.2);return v.im
def item(k): return cell(sheet('items'),k,5) if k<5 else bell()
R1={'DR':'BK','DG':'BK','G':'LG'}
IRULE=[({'BK':'RD','GY':'RD','DR':'RD','SK':'WH','DG':'RD'},(2,),{('LG',2):(2,0)}),      # colours of each item: as RULE
 ({'BK':'DR','DG':'DR','G':'DR','GY':'DR'},(2,3),{('OR',3):(2,12000),('DR',2):(0,3000)}),
 ({'BK':'RD','DR':'RD','SK':'OR','GY':'RD','DG':'RD'},(2,),{}),
 (R1,(1,),{('GY',1):(0,0)}),(R1,(1,),{('GY',1):(0,0)}),({},(2,),{('BK',2):(0,0)})]
def gun(dy,pump,tilt=0):
  v=Cv(48,48);t=lambda x,y:(x+tilt*(48-y)/48,y+dy);P=lambda c,*p:v.P(c,*[t(*q) for q in p])
  P('BK',(20.2,4),(27.8,4),(31.4,32),(16.6,32));P('GY',(21,5),(27,5),(30.4,32),(17.6,32));P('LG',(21.8,5),(23.4,5),(22,32),(19.4,32));P('BK',(26,5),(27,5),(30.4,32),(28.4,32))
  a,b=t(24,4.6);v.E('BK',a-3.6,b-2.8,a+3.6,b+2.2);v.E('GY',a-2.4,b-2,a+2.4,b+1.2);v.E('BK',a-1.5,b-1.3,a+1.5,b+.8);v.R('LG',a-.6,b-4,a+.6,b-2.2)
  # stock and receiver
  P('BK',(15,30),(33,30),(36,52),(12,52));P('GY',(16.4,31),(31.6,31),(34,52),(14,52));P('LG',(17.6,31),(20.4,31),(18.4,52),(15,52));P('BK',(26,35),(30.6,35),(32,45),(26.4,45));P('GY',(27,36),(29.6,36),(30.4,40),(27.2,40))
  # wooden pump and fingers
  p=pump
  P('DR',(16.6,15+p),(31.4,15+p),(32,28+p),(16,28+p));P('RD',(18,16+p),(29,16+p),(29.4,27+p),(17.4,27+p))
  for k in range(4): P('DR',(17,17.6+p+k*2.6),(31,17.6+p+k*2.6),(31,18.6+p+k*2.6),(17,18.6+p+k*2.6))
  for k in range(4):
    a,b=t(16.2,16.6+p+k*2.8);v.E('DR',a-.4,b-.2,a+5.8,b+3.2);v.E('SK',a,b,a+5,b+2.6)
  # right hand and sleeve
  P('DR',(30,38),(38,37),(42,52),(30,52));P('SK',(31,39),(37,38),(40.6,52),(31,52))
  for k in range(3): P('DR',(30.4,41+k*3),(36,40.4+k*3),(36,41.2+k*3),(30.4,41.8+k*3))
  P('DG',(38,42),(47,45),(48,52),(38,52));P('G',(39,43.6),(45,46),(46,52),(39,52))
  return v.im
def hands(v,t,x,y):                # right hand on a grip, with the sleeve
  P=lambda c,*p:v.P(c,*[t(*q) for q in p])
  P('DR',(x-1,y),(x+9,y-1),(x+13,y+16),(x-1,y+16));P('SK',(x,y+1),(x+8,y),(x+11.6,y+16),(x,y+16))
  for k in range(3): P('DR',(x-.6,y+3+k*3),(x+6,y+2.4+k*3),(x+6,y+3.2+k*3),(x-.6,y+3.8+k*3))
def pistol(dy,act,tilt=0):
  v=Cv(48,48);t=lambda x,y:(x+tilt*(48-y)/48,y+dy+8);P=lambda c,*p:v.P(c,*[t(*q) for q in p]);k=act*.7
  P('BK',(19.6,10+k),(28.4,10+k),(30.4,27+k),(17.6,27+k));P('LG',(20.8,11+k),(27.2,11+k),(29,26+k),(19,26+k));P('WH',(21.6,11+k),(23.4,11+k),(22.4,26+k),(20,26+k))
  for j in range(3): P('BK',(19.6,20+k+j*2),(28.8,20+k+j*2),(28.8,20.8+k+j*2),(19.6,20.8+k+j*2))
  a,b=t(24,10+k);v.E('BK',a-2,b-1.6,a+2,b+1.2);v.R('BK',a-1,b-3.4,a+1,b-1)
  P('BK',(18.6,27),(29.4,27),(31,44),(17,44));P('LG',(20,27.6),(28,27.6),(29,34),(19.4,34))
  P('DR',(12,29),(20,27),(22,44),(10,44));P('SK',(13,30),(19.6,28),(21,44),(11.4,44))
  for j in range(3): P('DR',(13,32+j*3),(20.6,31+j*3),(20.6,31.8+j*3),(13,32.8+j*3))
  hands(v,t,24,28);P('DG',(31,37),(40,37),(44,52),(30,52));P('G',(32,38.4),(38.6,38.4),(42,52),(31.6,52))
  P('DG',(8,37),(17,37),(18,52),(4,52));P('G',(9.4,38.4),(16,38.4),(16.4,52),(6,52));return v.im
def machinegun(dy,act,tilt=0):
  v=Cv(48,48);t=lambda x,y:(x+tilt*(48-y)/48,y+dy);P=lambda c,*p:v.P(c,*[t(*q) for q in p])
  P('BK',(20.4,3),(27.6,3),(30,26),(18,26));P('LG',(21.6,4),(26.4,4),(28.6,26),(19.4,26));P('WH',(22.2,4),(23.4,4),(22,26),(20.2,26))
  for j in range(5): P('BK',(20.4,7+j*3.6),(28.4,7+j*3.6),(28.4,8.6+j*3.6),(20.4,8.6+j*3.6))
  a,b=t(24,3.6);v.E('BK',a-3,b-2.4,a+3,b+1.8);v.R('BK',a-.8,b-4,a+.8,b-2)
  P('BK',(14,25),(33,25),(36,52),(11,52));P('LG',(15.6,26),(31.4,26),(34,52),(13,52));P('WH',(17,26),(20,26),(18,52),(14.4,52));P('BK',(23,29+act),(30,29+act),(30.6,34+act),(23,34+act))
  a,b=t(12.5,32+act*.5);v.E('BK',a-8.5,b-8.5,a+8.5,b+8.5);v.E('LG',a-7,b-7,a+7,b+7);v.E('BK',a-3,b-3,a+3,b+3);v.E('WH',a-5.4,b-5.6,a-2.4,b-2.6)
  hands(v,t,30,36);P('DG',(38,42),(47,45),(48,52),(38,52));P('G',(39,43.6),(45,46),(46,52),(39,52));return v.im
WEAPONS=['pistol','shotgun','machinegun']
def weapon(w,f):
  """Frame f of weapon w: 0-2 at rest, 3-4 recoil, 5-6 action. A sheet art/<name>.png (3 cells) replaces the drawing"""
  if os.path.exists(ART+WEAPONS[w]+'.png'):
    im=cell(sheet(WEAPONS[w]),(0,0,0,1,1,2,2)[f],3,192,192);o=Image.new('RGBA',im.size,(0,0,0,0))
    for y in range(116 if w==1 else 0,192):   # only the pump of the shotgun is red: on hands and wrists it would look like blood
      for x in range(192):
        r,g,b,a=im.getpixel((x,y))
        if a and r>120 and g<95 and b<80: im.putpixel((x,y),C['DR']+(255,))
    o.paste(im,(0,(0,1,2,0,2,0,2)[f]*4));return o
  dy,act,tilt=GF[f]
  return (pistol,gun,machinegun)[w](dy,act,tilt)
GF=[(0,0,0),(1,0,0),(2,0,0),(9,0,1.5),(5,0,1),(2,6,0),(3,8,0)]
# but skin, cloth and flames must keep their hue. (colour, palette): (replacement, weight)
# Rules for each soldier (see piece in tools/sprites.py): colours swapped before anything else, palettes allowed, changed weights
RULE=[({'DG':'G','GY':'BK','DR':'BK'},(0,),{('RD',0):(2,3000)},.2),
 ({'GY':'LG','DG':'BK','G':'LG'},(1,2,3),{('SK',1):(2,5000),('LG',3):(0,12000),('WH',3):(2,6000),('BK',3):(0,200),('OR',1):(2,60000),('LG',2):(0,26000),('BK',2):(0,9000)},.2),
 ({'GY':'SK','LG':'SK','BK':'DR','G':'DR','DG':'DR'},(2,3),{('OR',3):(2,3000),('DR',2):(0,12000),('SK',2):(2,12000)}),
 ({'GY':'SK','LG':'SK','BK':'DR','G':'DR','DG':'DR'},(2,3),{('OR',3):(1,12000),('WH',3):(2,30000),('DR',2):(0,3000),('SK',2):(2,6500)}),
 ({'DR':'BK','DG':'BK','G':'LG'},(1,2),{('SK',1):(1,2000),('GY',1):(1,0),('OR',1):(2,60000),('RD',1):(0,60000),('LG',2):(2,3000),('GY',2):(0,9000),('SK',2):(2,5000),('BK',2):(0,9000)}),
 ({'G':'LG','DG':'BK','SK':'WH'},(1,2,3),{('GY',1):(1,600),('OR',1):(2,60000),('RD',1):(0,60000),('LG',2):(2,3000),('GY',2):(0,9000),('BK',2):(0,7000),('GY',3):(0,1200),('BK',3):(0,300),('LG',3):(2,12000),('WH',3):(2,11000)}),
 ({},(2,3),{('OR',3):(1,9000),('BK',2):(0,2500),('SK',2):(2,3000)}),
 ({},(1,2,3),{('RD',1):(0,60000),('OR',1):(2,60000),('DR',1):(0,9000),('SK',1):(2,60000),('BK',3):(0,200),('WH',3):(2,500),('LG',3):(2,9000),('DR',2):(0,6000)})]
if __name__=='__main__':
  o=Image.new('RGB',(1300,1540),(60,60,90))
  for t in range(len(TYPES)):
    for p in range(10) if t!=5 else (): show(shrink(soldier(t,p),40,80),o,p*84,t*150-10,2,None,RULE[t]);show(shrink(soldier(t,p),20,40),o,850+p*44,t*150+60,2,None,RULE[t])
  for p in range(10): show(shrink(soldier(5,p),64,96),o,p*130,1220,2,None,RULE[5])
  for p in range(6): show(shrink(item(p),40,80),o,p*80+850,720,2,None,IRULE[p])
  for w in range(3):
    for n,p in enumerate((0,3,6)): showcut(shrink(weapon(w,p),48,48),o,w*320+n*100,1420,2)
  o.save(sys.argv[1])
