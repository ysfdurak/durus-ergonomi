import fs from 'fs';import{yeni,dogru,angles3,fark}from'/home/claude/deneme/hesap.mjs';export{yeni,dogru,angles3,fark};
const j=f=>JSON.parse(fs.readFileSync(f)),D='/home/claude/deneme/',G='/home/claude/gercek/';
export const gor=(m,W,H,s=.015)=>({w:W,h:H,W:m.W.map(p=>({x:p[0],y:p[1],z:p[2]})),N:m.L.map(p=>p[2]>=.3?{x:p[0]*W,y:p[1]*H,s:s/Math.max(.3,Math.min(1,p[2]))}:null)});
// üretilmiş: aynı duruş, farklı yön
export function avatar(){const K=[...j(D+'yeni.json'),...[...j(D+'cokb0.json'),...j(D+'cokb1.json')].filter(k=>/_1[345]$/.test(k.kisi))],O={...j(D+'olcum1_yeni.json'),...j(D+'ocb_cokb0.json'),...j(D+'ocb_cokb1.json')},g={};
 for(const k of K){const m=O[k.ad]?.A;if(m)(g[k.ad.replace(/_[^_]+$/,'')]??=[]).push({k,m,az:k.cam.az});}return g;}
const gs=fs.readFileSync(G+'gercek2.mjs','utf8').split('\n');const T=1;
const ger=new Function('fs','angles3',gs.find(l=>l.startsWith('const T={};function trc'))+'\n'+gs.slice(gs.findIndex(l=>l.startsWith('function ger(')),gs.findIndex(l=>l.startsWith('const G={};'))).join('\n')+'\nreturn ger;')(fs,angles3);
export function opencap(){const K=j('/home/claude/hs/g.json'),O={...j('/home/claude/hs/oc0.json'),...j('/home/claude/hs/oc1.json')},g={};for(const k of K){const m=O[k.ad]?.A;if(m)(g[k.set+'|'+k.t]??=[]).push({m,mB:O[k.ad].B,cam:k.cam,q:{k,e:{right:undefined}},ger:r=>ger(k.trc,k.t,r)});}return g;}
