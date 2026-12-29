// Gerçek akış: kullanıcı resimde noktayı taşır (piksel). Yeni: noktanın 3B yeri piksel kayması kadar (yer) ya da resimdeki yerine göre (tam) düzeltilir, derinlik kalır.
import fs from 'fs';import{yeni,dogru,angles3,fark}from'./veri.mjs';import{RS,LS,autoAngles}from'/home/claude/deneme/hesap.mjs';const D='/home/claude/deneme/',j=f=>JSON.parse(fs.readFileSync(D+f));
const K=[...j('yeni.json'),...[...j('cokb0.json'),...j('cokb1.json')].filter(k=>/_1[345]$/.test(k.kisi))],O={...j('olcum1_yeni.json'),...j('ocb_cokb0.json'),...j('ocb_cokb1.json')},S={};const Q=['trunk','neck','ua','la','kn'],BAG={ear:['neck'],sh:['trunk','neck','ua','la'],el:['ua','la'],wr:['la'],hip:['trunk','neck','ua','kn'],kn:['kn'],an:['kn']};
let sd=3;const rn=()=>{sd=(sd*16807)%2147483647;return sd/2147483647},g1=()=>Math.sqrt(-2*Math.log(rn()))*Math.cos(6.283*rn());
const ek=(z,ad,a,t,F)=>{for(const q of Q)if(F.has(q)&&a?.[q]!=null&&t[q]!=null)((S[z]??={})[ad]??={},(S[z][ad][q]??=[]).push(Math.abs(fark(a[q],t[q]))));};
const N=[7,8,11,12,13,14,15,16,23,24,25,26,27,28];
// px = c + s*metre : en küçük kareler (x ve y ortak ölçek)
function oturt(A,B,w){let n=0,ma=[0,0],mb=[0,0];A.forEach((a,i)=>{n+=w[i];ma[0]+=w[i]*a.x;ma[1]+=w[i]*a.y;mb[0]+=w[i]*B[i].x;mb[1]+=w[i]*B[i].y});ma=ma.map(v=>v/n);mb=mb.map(v=>v/n);let u=0,v=0;A.forEach((a,i)=>{u+=w[i]*((a.x-ma[0])*(B[i].x-mb[0])+(a.y-ma[1])*(B[i].y-mb[1]));v+=w[i]*((a.x-ma[0])**2+(a.y-ma[1])**2)});const s=u/v;return p=>({x:mb[0]+s*(p.x-ma[0]),y:mb[1]+s*(p.y-ma[1]),s});}
for(const k of K){const o=O[k.ad]?.A;if(!o)continue;const r=yeni(o,960,720);if(!r?.a3)continue;const I=r.right?RS:LS,t=dogru(k,r.right),z=r.oran<.35?'1 yandan':r.oran<.7?'2 çapraz':'3 önden';
 const a=-k.cam.az*Math.PI/180,h=['x','y','z'].map(e=>(k.W[23][e]+k.W[24][e])/2),T=i=>{const p=k.W[i],x=p.x-h[0],Z=p.z-h[2];return{x:x*Math.cos(a)+Z*Math.sin(a),y:p.y-h[1]}};
 const px=i=>({x:o.L[i][0]*960,y:o.L[i][1]*720}),nn=N.filter(i=>k.W[i]),gor=nn.map(i=>o.L[i][2]>.5?1:.05);const TP=oturt(nn.map(T),nn.map(px),gor),true_=i=>{const p=TP(T(i)),n=TP({x:0,y:0}).s*.01;return{x:p.x+g1()*n,y:p.y+g1()*n}};
 const W=o.W.map((p,i)=>({x:p[0],y:p[1],z:p[2],visibility:o.L[i][2]}));const WP=oturt(N.map(i=>W[i]),N.map(px),N.map(i=>o.L[i][2]>.5?1:.05)),s=WP({x:0,y:0}).s,c0=WP({x:0,y:0});
 const yer=['ear','sh','el','wr','hip','kn','an'].filter(n=>k.W[I[n]]&&o.L[I[n]][2]>=.5);const G=Object.fromEntries(yer.map(n=>[n,true_(I[n])]));const sirali=[...yer].sort((x,y)=>{const f=n=>Math.hypot(px(I[n]).x-G[n].x,px(I[n]).y-G[n].y);return f(y)-f(x)});
 for(const[ad,tas]of[['1 nokta',sirali.slice(0,1)],['3 nokta',sirali.slice(0,3)],['hepsi',yer]]){const F=new Set(tas.flatMap(n=>BAG[n]));const pt=Object.fromEntries(yer.map(n=>[n,tas.includes(n)?G[n]:px(I[n])]));
  const c=autoAngles(pt,r.facing),bug={...r.a};for(const q of F)bug[q]=c[q];
  const A=W.map(p=>({...p})),B=W.map(p=>({...p}));for(const n of tas){const i=I[n],p=px(i);A[i].x+=(G[n].x-p.x)/s;A[i].y+=(G[n].y-p.y)/s;B[i].x=(G[n].x-c0.x)/s;B[i].y=(G[n].y-c0.y)/s;}
  const e=angles3(A,r.right),b=angles3(B,r.right),bir=x=>{if(!x)return x;const m={};for(const q of Q){const u=c[q],v=x[q];m[q]=u==null?v:v==null?u:Math.abs(fark(u,v))>60?v:r.oran<.35?u+fark(v,u)/2:r.oran<.7?u+fark(v,u)*.75:v;}return m;};
  const y=z+' '+ad.padEnd(8);ek(y,'0 dokunulmadan',r.a,t,F);ek(y,'1 düzeltince bugün',bug,t,F);ek(y,'2 yeni: kayma kadar',e,t,F);ek(y,'3 yeni: resimdeki yeri',b,t,F);ek(y,'4 kayma + çizim karışımı',bir(e),t,F);ek(y,'5 yer + çizim karışımı',bir(b),t,F);}}
for(const z of Object.keys(S).sort())for(const a of Object.keys(S[z]).sort())console.log(z,a.padEnd(26),Q.map(q=>S[z][a][q]?`${q} ${(S[z][a][q].reduce((x,y)=>x+y)/S[z][a][q].length).toFixed(1)}`:'').join(' | '),S[z][a].trunk?.length);
