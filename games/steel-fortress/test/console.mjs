// The console, the names of the variables of the game and the buttons, for all tests
// Copyright (c) 2026 Infinity Factory. SPDX-License-Identifier: GPL-3.0-only. More in LICENSING.md
import fs from 'fs';import {createRequire} from 'module';
const {NES}=createRequire(import.meta.url)('../../../web/vendor/jsnes.min.js');
let fb;export const nes=new NES({onFrame:b=>fb=b,emulateSound:false});
nes.loadROM(fs.readFileSync('dist/steel-fortress.nes').toString('latin1'));
{const t=nes.ppu.palTable;t.curTable[16]=0xbcbcbc;t.makeTables();t.currentEmph=-1;t.setEmphasis(0);nes.ppu.updatePalettes()}   // as in web/template.html: light grey is neutral
export const sym=Object.fromEntries(fs.readFileSync('build/steel-fortress/game.lbl','utf8').trim().split('\n').map(l=>{const a=l.split(' ');return[a[2].slice(1),parseInt(a[1],16)]}));
const m=nes.cpu.mem;
export const g=(k,i=0)=>m[sym[k]+i];
export const put=(k,v,i=0)=>{const a=sym[k]+i;if(a>=0x6000)nes.mmap.prgRam[a-0x6000]=v;m[a]=v};   // from $6000 it is RAM on the cartridge
const held={};export const btn=(b,on)=>{on=!!on;if(!!held[b]!=on){on?nes.buttonDown(1,b):nes.buttonUp(1,b);held[b]=on}};
export const A=0,B=1,SELECT=2,START=3,UP=4,DOWN=5,LEFT=6,RIGHT=7;
export const LETTERS=k=>[...eval(fs.readFileSync('games/steel-fortress/story.py','utf8').match(/^CODES=(\[.*?\])/m)[1])[k-1]].map(c=>c.charCodeAt(0)-32);   // code of level k
// writes to the video memory while the screen is being drawn spoil the picture: they are counted here
export const vblank={late:0,last:0};{const p=nes.ppu,o=p.vramWrite.bind(p);p.vramWrite=v=>{const l=p.scanline;if(p.f_bgVisibility){if(l>20&&l<261)vblank.late++;else if(l<21)vblank.last=Math.max(vblank.last,l)}return o(v)}}
export const snap=n=>{const b=Buffer.alloc(184320);for(let i=0;i<61440;i++){b[i*3]=fb[i]&255;b[i*3+1]=fb[i]>>8&255;b[i*3+2]=fb[i]>>16&255}fs.writeFileSync('build/steel-fortress/shot_'+n+'.ppm',Buffer.concat([Buffer.from('P6 256 240 255\n'),b]))};
