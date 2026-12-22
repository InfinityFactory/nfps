// Plays from one level to another and measures the frame rate. Saves snapshots to build/steel-fortress/shot_*.ppm
// usage: node games/steel-fortress/test/bot.mjs <first level> <last level> <frame to start at> [frames for each level] [all]
// With "all" it also looks for the secret doors, picks up everything and hunts every soldier.
// Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
import {nes,g,put,btn,snap,vblank,LETTERS,A,SELECT,START,UP,LEFT,RIGHT} from './console.mjs';
const FROM=+(process.argv[2]||1),TO=+(process.argv[3]||FROM),SEED=+(process.argv[4]||30),MAX=+(process.argv[5]||9000),ALL=process.argv[6]=='all';
const DOWN_=5,P=()=>[g('pxh')+g('pxl')/256,g('pyh')+g('pyl')/256],E=i=>[g('exh',i)+g('exl',i)/256,g('eyh',i)+g('eyl',i)/256];
let F=0;
const cell=c=>g('map',c),key=()=>g('key')>=g('linfo',6),bossUp=()=>g('linfo',5)&&g('est',g('linfo',5)-1)<DOWN_;
const open=c=>{const k=cell(c);return k==0||k==5||k==4&&key()||k>5&&ALL};
// distance of every cell from the player, and how to get there
function search(){const[px,py]=P(),s=(px|0)+(py|0)*16,from={[s]:s},q=[s],dist={[s]:0};
 while(q.length){const c=q.shift();for(const d of[1,-1,16,-16]){const n=c+d;if(!(n in from)&&(open(n)||cell(n)==3)){from[n]=c;dist[n]=dist[c]+1;if(open(n))q.push(n)}}}
 return{s,dist,step(t){while(from[t]!=s&&t!=s)t=from[t];return t}}}
const want=()=>{const o=g('wown'),a=g('ammo');return o&2&&a>6?1:o&4&&a?2:o&2&&a?1:0};
function goal(r){                    // the cell to go to
 const items=[];for(let i=g('nmen');i<g('nent');i++)if(!g('est',i)){const e=E(i).map(Math.floor),c=e[0]+e[1]*16;if(c in r.dist)items.push({t:g('enty',i),c,d:r.dist[c]})}
 const near=f=>items.filter(f).sort((a,b)=>a.d-b.d)[0],hp=g('hp'),am=g('ammo');
 let t=hp<55&&near(i=>i.t==1)||am<30&&near(i=>i.t==2)||near(i=>i.t>3||i.t==3&&!g('key'))||ALL&&near(i=>i.t==1?hp<100:i.t==2?am<99:true);if(t)return t.c;
 const men=[];for(let i=0;i<g('nmen');i++)if(g('est',i)<DOWN_&&(ALL||i==g('linfo',5)-1)){const e=E(i).map(Math.floor),c=e[0]+e[1]*16;if(c in r.dist)men.push({c,d:r.dist[c]})}
 men.sort((a,b)=>a.d-b.d);if(men[0]&&men[0].d)return men[0].c;
 if(ALL)for(let c=0;c<256;c++)if(cell(c)>5&&c in r.dist)return c;
 for(let c=0;c<256;c++)if(cell(c)==3&&c in r.dist)return c;return r.s}
const hist={},log=[],once={};let ld=0,lf=0,na=0,df0=0,shF=-99,crowd=0,lastP=[0,0],stuck=0,lev=-1,L0=0,deaths=0,hp0=0,am0=0,fell=[],wrong=0,done=false,bad=false;
const sn=n=>{if(!once[n]){once[n]=1;snap(n)}};
const say=t=>log.push(t),fail=t=>{bad=true;log.push('WRONG: '+t)};
let gsOld=-1,t0=0;
for(;;F++){
 const gs=g('gstate');
 if(gs!=gsOld){if(gsOld==1&&gs==2){deaths++;say(`died at ${P().map(v=>v|0)} after ${((F-L0)/60).toFixed(0)}s, killed ${g('kills')}${g('kills',1)}`)}
  if(gs==3)say(`LEVEL ${g('level')+1} CLEAR in ${((F-L0)/60).toFixed(0)}s, health ${hp0}>${g('hp')}, ammo ${am0}>${g('ammo')}, killed ${g('kills')}${g('kills',1)}/${g('nmen')}, secrets ${g('secrets')}/${g('linfo',7)}`);
  if(gs==1){if(gsOld!=2)t0=F;L0=F;hp0=g('hp');am0=g('ammo');fell=[];lev=g('level')}gsOld=gs}
 if(gs==0){const code=lev<0&&FROM>1?F-SEED:999;       // title: a new game, or the code of a level; then skip all pages
  btn(SELECT,code>=0&&code<5);if(code==100)LETTERS(FROM).forEach((c,i)=>put('code',c,i));btn(START,code>=100&&F>=SEED&&F%20<4);for(const b of[A,UP,LEFT,RIGHT])btn(b,0)}
 else if(gs==1){btn(START,0);
  const[px,py]=P();let tgt=null,sh=false,nv=0;
  for(let i=0;i<g('nmen');i++)if(g('evis',i)&&g('est',i)<DOWN_){nv++;const e=E(i),d=Math.hypot(e[0]-px,e[1]-py);if(!tgt||d<tgt.d)tgt={e,d}}
  if(nv>crowd){crowd=nv;snap('crowd')}
  let aim,walk=false,dir;
  if(tgt){aim=tgt.e;sh=g('eaim');if(sh)na=0;else if(++na>90){walk=true;df0=(F>>6&1)?230:-230;if(na>150)na=0}else df0=0}
  else{const r=search(),n=r.step(goal(r));aim=[n%16+.5,(n>>4)+.5];walk=true;if(n==r.s&&Math.hypot(aim[0]-px,aim[1]-py)<.2)walk=false}
  let df=((Math.atan2(aim[1]-py,aim[0]-px)*512/Math.PI-(g('angh')*256+g('angl')))%1024+1536)%1024-512;if(tgt&&na>90)df+=df0;
  if(stuck>60){walk=true;df=(F>>6&1)?200:-200;if(stuck>90)stuck=0}
  btn(RIGHT,df>10);btn(LEFT,df<-10);btn(UP,walk&&(Math.abs(df)<70||tgt&&na>90));if(sh)shF=F;btn(A,F-shF<5);btn(SELECT,g('wpn')!=want()&&F%16<6);
  if(walk&&Math.hypot(px-lastP[0],py-lastP[1])<.004)stuck++;else if(stuck<=60)stuck=0;else stuck++;lastP=[px,py];
  if(F-L0==100)snap('level'+(lev+1));if(F-t0>MAX){fail('level '+(lev+1)+' takes too long: at '+P().map(v=>v|0)+' key '+g('key'));break}
 }else{for(const b of[UP,LEFT,RIGHT,SELECT])btn(b,0);btn(A,F%30<5);if(gs==3&&g('level')+1>=TO){done=true;break}}
 nes.frame();
 const c=g('drawn')+256*g('drawn',1);if(g('gstate')!=1||gs!=1)lf=F;if(c!=ld){const k=F-lf;if(k)hist[k]=(hist[k]||0)+1;ld=c;lf=F}if(F-lf>30&&g('gstate')==1){fail('frozen');break}
 // three bodies on the floor at most: the last three to fall
 if(gs==1&&g('gstate')==1){let lie=0;for(let i=0;i<g('nmen');i++){const s=g('est',i);if(s>4&&!fell.includes(i))fell.push(i);if(s==5||s==6){lie++;if(!fell.slice(-4).includes(i))wrong++}}if(lie>3)wrong++}
 if(F>5&&(g('hp')>100||g('ammo')>99)){fail('bad value');break}
}
if(wrong)fail('bodies '+wrong);if(vblank.late)fail(vblank.late+' writes outside the vblank');if(!done)fail('not finished');
if(bad)process.exitCode=1;
console.log(`levels ${FROM}-${TO} seed ${SEED}: ${bad?'FAILED':'ok'}, deaths ${deaths}, frames per image ${JSON.stringify(hist)}, last vblank line ${vblank.last}, most soldiers in view ${crowd}\n  `+log.join('\n  '));
