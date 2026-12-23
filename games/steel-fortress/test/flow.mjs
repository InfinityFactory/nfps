// Checks that need no aiming: idle player, random buttons, doors and exits, screens between levels, death, codes, ending
// usage: node games/steel-fortress/test/flow.mjs idle|random <frames>, or doors|boss|screens|codes|map|ammo|circle|sides
// Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
import {nes,g,put,btn,snap,vblank,LETTERS,A,B,SELECT,START,UP,LEFT,RIGHT} from './console.mjs';
const MODE=process.argv[2],MAX=+process.argv[3],log=[];let F=0,bad=false,gs=-1,ld=0,lf=0,hist={};
const fail=t=>{bad=true;log.push('WRONG: '+t)},see=(ok,t)=>ok?log.push(t):fail(t);
function run(n){for(;n--;F++){nes.frame();
 const c=g('drawn')+256*g('drawn',1),s=g('gstate');                 // new images, while the 3D view is on
 if(c!=ld||s==0){if(s&&gs>0)hist[F-lf]=(hist[F-lf]||0)+1;ld=c;lf=F}if(g('nobg'))lf=F;if(F-lf>30&&s){fail('frozen at '+F);lf=F}
 if(s!=gs){gs=s;if(MODE=='idle'||MODE=='random')log.push(F+': state '+s)}
 if(F>30&&(g('hp')>100||g('ammo')>99))fail('bad value at '+F)}}
const tap=b=>{btn(b,1);run(4);btn(b,0);run(8)};
const until=(f,b,n=900)=>{for(;n>0&&!f();n-=12)if(b!==undefined)tap(b);else run(12);return f()};       // press b until f
const playing=()=>g('gstate')==1;
const place=(x,y,dir)=>{put('pxh',x);put('pxl',128);put('pyh',y);put('pyl',128);put('angh',dir);put('angl',0)};
const calm=()=>{for(let i=0;i<g('nmen');i++){put('est',6,i);put('etim',0,i)}};
const room=()=>{for(let i=0;i<256;i++){const x=i&15,y=i>>4;put('map',x>2&&x<13&&y>2&&y<13?0:1,i)}calm()};            // an empty room
const enter=k=>{run(60);tap(SELECT);run(30);LETTERS(k).forEach((c,i)=>put('code',c,i));tap(A);return until(playing,START)};   // start from level k
const DX=[1,0,-1,0],DY=[0,1,0,-1];
const beside=k=>{for(let c=0;c<256;c++)if(g('map',c)==k)for(let d=0;d<4;d++){const x=c%16-DX[d],y=(c>>4)-DY[d];if(x>=0&&x<16&&y>=0&&y<16&&!g('map',x+y*16))return[x,y,d]}};
if(MODE=='idle'){until(playing,START);while(F<MAX)if(playing())run(20);else tap(A)}
if(MODE=='random'){let s=1;const rnd=()=>(s=(s*1103515245+12345)&0x7fffffff)/0x7fffffff;while(F<MAX){for(const b of[0,1,4,5,6,7,3])if(F%7==0)btn(b,rnd()<(b==4?.6:.3));run(1)}}
if(MODE=='doors'){                                                  // level 1: exit without key, with key. Level 10: boss
 run(60);see(until(playing,START)&&g('level')==0,'new game: level 1');calm();
 put('map',0,8*16+12);place(12,8,3);btn(UP,1);run(30);see(playing()&&g('mtype')==2&&g('mtim'),'no key: find the key');
 put('key',1);run(60);btn(UP,0);see(g('gstate')==3,'with the key: level clear');
 see(until(()=>g('level')==1&&playing(),START),'level 2');see(g('key')==0,'the key is gone');
 let a;while(a=beside(5)){calm();place(...a);btn(UP,1);run(40);btn(UP,0);const c=a[0]+DX[a[2]]+16*(a[1]+DY[a[2]]);see(g('map',c)==0,'door open '+c);if(bad)break}
 a=beside(6);calm();place(...a);btn(UP,1);run(20);see(g('secrets')==0,'a secret door does not open at once');run(40);btn(UP,0);see(g('secrets')==1,'secret door open')}
if(MODE=='map'){                                                    // it grows, stops the game, and closes; it stays after death, not in the next level
 run(60);see(until(playing,START),'level 1');run(60);const n=()=>{let c=0;for(let i=0;i<256;i++)c+=!!g('known',i);return c},a=n();
 see(a>4&&a<60,'only the first cells are known: '+a);let t=[g('tsec'),g('tframe'),g('hp'),g('ammo')].join();
 tap(START);run(30);snap('map');see(g('nobg')==1,'Start: the map');t=[g('tsec'),g('tframe'),g('hp'),g('ammo')].join();run(200);
 see(t==[g('tsec'),g('tframe'),g('hp'),g('ammo')].join(),'the game waits');tap(A);run(10);see(g('nobg')==0&&g('ammo')==25,'fire closes it without a shot');
 calm();for(let i=0;i<256;i++)if(!g('map',i)&&i%5==0)for(let d=0;d<4;d++){put('hp',90);calm();place(i&15,i>>4,d);run(6)}
 const b=n();see(b>a+60,'more cells after a walk: '+b);tap(START);run(30);snap('map2');tap(START);run(30);
 calm();put('hp',0);put('gstate',2);put('dtim',1);run(10);tap(A);run(30);see(playing()&&n()>=b,'after death it is still there');
 calm();put('gstate',3);put('dtim',1);run(200);see(until(()=>g('level')==1&&playing(),A)&&n()<60,'level 2: nothing is known yet: '+n())}
if(MODE=='ammo'){                                                   // every shot costs one; with none left, only a strike from near
 run(60);see(until(playing,START),'level 1');run(60);const shoot=()=>{tap(A);run(40)};
 for(const w of[0,1,2]){put('wown',7);put('wpn',w);put('ammo',9);run(30);const a=g('ammo');shoot();see(g('ammo')<a,'weapon '+w+' uses ammunition: '+a+' > '+g('ammo'))}
 const [x,y]=[g('pxh'),g('pyh')],enemy=d=>{calm();place(x,y,0);put('hp',100);put('wpn',0);put('ammo',0);put('est',0,0);put('ehp',9,0);put('exh',x+d,0);put('exl',128,0);put('eyh',y,0);put('eyl',128,0);run(12);shoot();return 9-g('ehp',0)};
 const far=enemy(2),near=enemy(1);see(far==0&&g('ammo')==0,'no ammunition, soldier far: nothing');see(near>0,'near: a strike, '+near)}
if(MODE=='circle'){                                                 // B + up + left or right: around the soldier ahead, who stays in the middle
 run(60);see(until(playing,START),'level 1');run(60);
 const P=()=>[g('pxh')+g('pxl')/256,g('pyh')+g('pyl')/256],ang=()=>g('angh')*256+g('angl'),turn=(a,b)=>((b-a)%1024+1536)%1024-512;
 const all=(...b)=>{for(const k of[B,UP,LEFT,RIGHT])btn(k,b.includes(k))};
 const start=(x,y,d,xl=128)=>{all();run(4);room();put('hp',100);place(x,y,d);put('pxl',xl);run(4)};
 const soldier=(x,y)=>{put('est',0,0);put('ehp',9,0);put('hp',100);[['exh',x|0],['exl',x%1*256],['eyh',y|0],['eyl',y%1*256]].forEach(([k,v])=>put(k,v,0))};
 for(const [name,b,s] of[['right',RIGHT,-1],['left',LEFT,1]])for(const R of[1.6,2.2]){
  start(8,8,0);const sx=8.5+R,sy=8.5;let a=ang(),sum=0,off=0,lo=9,hi=0,seen=0,n=0;all(B,UP,b);
  while(Math.abs(sum)<1024&&n<400){soldier(sx,sy);run(1);n++;const[x,y]=P(),c=ang();sum+=turn(a,c);a=c;
   off=Math.max(off,Math.abs(turn(c,Math.atan2(sy-y,sx-x)*512/Math.PI)));const d=Math.hypot(sx-x,sy-y);lo=Math.min(lo,d);hi=Math.max(hi,d);if(g('eaim')==1)seen++;if(n==128)snap('circle_'+name+R)}
  const t=`${name}, soldier at ${R}: a full circle in ${n} frames, off centre ${(off*360/1024).toFixed(1)} degrees at most, distance ${lo.toFixed(2)}-${hi.toFixed(2)}, in the crosshair ${Math.round(seen*100/n)}%`;
  see(sum*s>=1024&&(R>1.6||off<20&&seen>n*.9),t)}
 for(const [name,b,s] of[['right',RIGHT,1],['left',LEFT,-1]]){
  start(8,8,0);all(B,b);run(40);let p=P();see(ang()==0&&(p[1]-8.5)*s>1&&p[0]==8.5,'B + '+name+': straight sideways');
  start(8,8,0);all(UP,b);run(40);p=P();see(turn(0,ang())*s>50&&p[0]>9,'up + '+name+': a curve');
  start(8,8,0);all(B,UP);run(40);p=P();see(ang()==0&&p[0]>9&&p[1]==8.5,'B + up: straight ahead');
  start(8,8,0);all(B,UP,b);run(60);const c=ang();all(UP,b);run(8);see(Math.abs(turn(c,ang()))<=16,'B released: the turn starts slowly, '+turn(c,ang()));
  start(8,s>0?12:3,0);put('pyl',s>0?192:64);run(4);p=P();all(B,UP,b);run(60);see(ang()==0&&P().join()==p.join(),name+', side against a wall: the player and the view stop');
  start(8,s>0?12:3,0);put('angl',s>0?200:56);put('angh',s>0?0:3);run(4);p=P();all(B,UP,b);run(240);const q=P();
  see(q.every(v=>v>3.2&&v<12.8)&&Math.hypot(q[0]-p[0],q[1]-p[1])>.3,name+', at an angle to a wall: it slides, turned '+turn(s>0?200:824,ang()))}
 all()}
if(MODE=='sides'){                                                  // more than 8 sprites on a line: the first in the list win, so the order must change from an image to the next
 run(60);see(until(playing,START),'level 1');run(60);
 const FIRST=88,soldiers=l=>{room();for(let i=0;i<g('nmen');i++)put('est',7,i);place(4,8,0);put('hp',100);put('mtim',0);l.forEach(([d,side],i)=>{put('est',0,i);put('etim',0,i);put('ehp',9,i);[['exh',4.5+d],['eyh',8.5+side]].forEach(([k,v])=>{put(k,v|0,i);put(k.replace('h','l'),v%1*256,i)})})};
 const images=l=>{soldiers(l);run(12);const r=[];for(let n=0;n<8;n++){const c=g('drawn');for(let i=0;i<9&&g('drawn')==c;i++){soldiers(l);run(1)}
  const o=[];for(let i=FIRST;i<256;i+=4){const[y,t,,x]=nes.ppu.spriteMem.slice(i,i+4);if(y<239)o.push({y,x,who:t>>6|(t&1)<<2})}r.push(o)}return r};   // who: 0 is the nearest
 const feet=(o,w)=>{const e=o.filter(s=>s.who==w),y=Math.max(...e.map(s=>s.y));return e.filter(s=>s.y==y).map(s=>s.x).join(' ')};
 const way=(o,w)=>{const f=feet(o,w).split(' ');return Math.sign(f[f.length-1]-f[0])};   // 1: from the left, -1: from the right
 const turned=(r,w)=>r.every((o,i)=>way(o,w)&&(!i||way(o,w)==-way(r[i-1],w)));
 const show=(r,w)=>feet(r[0],w)+' / '+feet(r[1],w);
 let r=images([[1.7,0]]);snap('sides1');see(turned(r,0),'a soldier alone, feet: '+show(r,0));
 r=images([[1.7,-.6],[2.2,.8]]);snap('sides2');see(turned(r,0)&&turned(r,1),'two apart, feet: '+show(r,0)+', '+show(r,1));
 see(r.every((o,i)=>!i||o[0].who!=r[i-1][0].who),'two apart: each comes first in turn');
 r=images([[3,.2],[1.7,0]]);snap('sides3');see(turned(r,0)&&turned(r,1),'one behind the other, feet: '+show(r,0)+', '+show(r,1));
 see(r.every(o=>o.every((s,i)=>!i||s.who>=o[i-1].who)),'one behind the other: the nearer is always in front')}
if(MODE=='boss'){enter(10);see(g('level')==9&&g('wown')==7,'level 10 by code, with all weapons');
 calm();const b=g('linfo',5)-1;put('est',1,b);put('key',1);put('hp',100);const a=beside(3);place(...a);btn(UP,1);run(30);see(playing()&&g('mtype')==3&&g('mtim'),'boss alive: exit shut');
 put('est',6,b);run(60);btn(UP,0);see(g('gstate')==3,'boss down: won');
 run(200);snap('end');see(g('gstate')==0,'the ending');run(200);see(g('gstate')==0&&g('level')==9,'it waits');
 see(until(()=>g('level')==0,START),'then the title');run(120);snap('title');see(until(playing,START)&&g('hp')==100&&g('ammo')==25&&g('wown')==1,'and a new game')}
if(MODE=='screens'){                                                // no button skips a page by itself; carry over; death
 run(100);snap('title');tap(START);run(400);snap('intro');see(g('gstate')==0,'the introduction waits');tap(A);run(200);see(g('gstate')==0,'fire: next page');
 tap(START);run(60);see(g('gstate')==0&&g('level')==0,'start: skip to the level');run(200);snap('briefing');see(until(playing,A),'level 1');
 put('hp',42);put('ammo',33);put('wown',3);put('score',7,1);put('bells',2);calm();put('gstate',3);put('dtim',1);run(400);snap('results');
 see(until(()=>g('level')==1&&playing(),A),'level 2');see(g('hp')==42&&g('ammo')==33&&g('wown')==3&&g('score',1)==7&&g('bells')==2,'health, ammunition, weapons and score are kept');
 run(30);put('wown',7);put('score',9,1);calm();put('hp',0);put('gstate',2);put('dtim',90);tap(A);run(30);see(g('gstate')==2,'dead');run(100);snap('dead');see(g('gstate')==2,'it waits');
 tap(A);run(20);see(playing()&&g('level')==1&&g('hp')==60&&g('ammo')==33&&g('wown')==3&&g('score',1)==7,'fire: the same level, as it began but with 60 of health')}
if(MODE=='codes'){for(let k=2;k<=5;k++){enter(k);see(g('level')==k-1,'code of level '+k);nes.cpu.requestIrq(nes.cpu.IRQ_RESET);run(10)}
 run(60);tap(SELECT);run(30);tap(UP);tap(RIGHT);snap('code');see(g('code')==34&&g('cpos')==1,'arrows change the letters');tap(A);run(60);see(g('gstate')==0,'wrong code: back to the title')}
if(vblank.late)fail(vblank.late+' writes outside the vblank');if(bad)process.exitCode=1;
console.log(MODE+(bad?' FAILED ':' ok ')+JSON.stringify(hist)+'\n  '+log.slice(0,40).join('\n  '));
