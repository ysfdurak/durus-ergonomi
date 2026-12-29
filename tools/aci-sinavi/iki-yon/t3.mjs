// bugünkü program (tek kare, ağlarla) — iki yön — üç yön — ortalamalar
import{cokYon}from'./iki.mjs';import{oku}from'./oku1.mjs';import{avatar,opencap,gor,yeni,dogru,angles3,fark}from'./veri.mjs';
const AC=['trunk','side','twist','neck','ua','abd','la','wr','kn'],S={};const ek=(a,d,k)=>{for(const q of AC)if(d[q]!=null&&k[q]!=null)((S[a]??={})[q]??=[]).push(Math.abs(fark(d[q],k[q])));};
const prog=(m,W,H,rs)=>{const r=oku(m,W,H,rs);if(!r)return null;const y=yeni(m,W,H,r.right);return{...r,a:{...r.son,neck:r.e.neck,side:r.e.side,twist:r.e.twist,abd:y.a3.abd}}};
const ort=(a,b,w=.5)=>{const o={};for(const q of AC)if(a[q]!=null&&b[q]!=null)o[q]=a[q]+fark(b[q],a[q])*w;return o;};
// ayna ortalaması: noktalar ve W
const orta=(m,mB)=>mB?{L:m.L.map((p,i)=>[(p[0]+mB.L[i][0])/2,(p[1]+mB.L[i][1])/2,Math.min(p[2],mB.L[i][2])]),W:m.W.map((p,i)=>p.map((v,e)=>(v+mB.W[i][e])/2))}:m;
function dene(ad,v,WH,ger,yonAl){const n=v.length;for(let a=0;a<n;a++){const A=v[a],[W,H]=WH(A),r=prog(A.m,W,H);if(!r)continue;const t=ger(A,r);if(!t)continue;
  for(let b=0;b<n;b++){if(a===b)continue;const B=v[b],[W2,H2]=WH(B);const c=cokYon([gor(A.m,W,H),gor(B.m,W2,H2)]);if(!c)continue;const y=Math.abs(c.yon[0]);if(y<45)continue;const e=angles3(c.P,r.right);if(!e)continue;const rb=prog(B.m,W2,H2,r.right);const yan=!rb||r.oran<=rb.oran?r.a:rb.a;
   const z=ad+' ';ek(z+'1 tek kare (yandan olanı)',yan,t);ek(z+'2 iki yön',e,t);ek(z+'3 iki yön + program ortası',ort(e,yan),t);if(rb)ek(z+'4 ağların iki kare ortası',ort(r.a,rb.a),t);if(A.mB&&B.mB){const d=cokYon([gor(orta(A.m,A.mB),W,H),gor(orta(B.m,B.mB),W2,H2)]);if(d)ek(z+'5 iki yön, aynalı ölçümle ortalanmış',angles3(d.P,r.right)??{},t);}
   if(b>a)for(let k=b+1;k<n;k++){const C=v[k],[W3,H3]=WH(C),d=cokYon([gor(A.m,W,H),gor(B.m,W2,H2),gor(C.m,W3,H3)]);if(d&&Math.abs(d.yon[1])>45)ek(z+'6 üç yön',angles3(d.P,r.right)??{},t);}}}}
const O=opencap();for(const g in O)if(g[0]==='S')dene('OC',O[g],x=>[x.q.k.W,x.q.k.H],(A,r)=>A.ger(r.right));
const G=avatar();for(const g in G)dene('avatar',G[g],()=>[960,720],(A,r)=>dogru(A.k,r.right));
for(const a of Object.keys(S).sort())console.log(a.padEnd(46),AC.map(q=>S[a][q]?`${q} ${(S[a][q].reduce((x,y)=>x+y)/S[a][q].length).toFixed(1)}`:'').join(' | '),S[a].trunk.length);
