import fs from 'fs';import{prog,yeni,angles3,fark,med}from'./hesap.mjs';
const K=JSON.parse(fs.readFileSync('g.json')),O={...JSON.parse(fs.readFileSync('og0.json')),...JSON.parse(fs.readFileSync('og1.json'))};const AC=['trunk','ua','la','kn'];
const T={};function trc(p){if(T[p])return T[p];const L=fs.readFileSync(p,'utf8').split('\n'),h=L[3].trim().split('\t').filter(x=>x.trim()).slice(2).map(s=>s.trim());const R=L.slice(5).filter(x=>x.trim()).map(l=>l.trimEnd().split('\t').map(Number));return T[p]={h,R};}
// Program tanımıyla gerçek açılar: OpenCap'in çok kameralı 3B eklemleri (y yukarı)
function ger(p,i,right){const{h,R}=trc(p),r=R[i];if(!r)return null;const g=n=>{const j=h.indexOf(n)*3+2;return[r[j],r[j+1],r[j+2]];};const s=x=>({x:x[0],y:-x[1],z:-x[2],visibility:1});const W=[];for(let q=0;q<33;q++)W[q]={x:0,y:0,z:0,visibility:0};
 const M={11:'LShoulder',12:'RShoulder',13:'LElbow',14:'RElbow',15:'LWrist',16:'RWrist',23:'LHJC_study',24:'RHJC_study',25:'LKnee',26:'RKnee',27:'LAnkle',28:'RAnkle'};for(const q in M)W[q]=s(g(M[q]));
 // yön: ayak uçları öne bakar; burun ve kulak yerine boyun + ileri vektör
 const n=g('Neck'),t=g('RBigToe'),e=g('RHeel'),f=[t[0]-e[0],0,t[2]-e[2]],m=Math.hypot(...f)||1;W[7]=W[8]=s([n[0],n[1]+.15,n[2]]);W[0]=s([n[0]+f[0]/m*.1,n[1]+.15,n[2]+f[2]/m*.1]);const a=angles3(W,right);delete a.neck;return a;}
const G={};for(const k of K)(G[k.set+'|'+k.cam]??=[]).push(k);
// Zaman kayması: gerçek diz bükülmesi ile okunan diz arasındaki farkı en küçük yapan kare sayısı (yalnız eşleme için)
const R=[];for(const q in G){const l=G[q],w=l.map(k=>({k,r:yeni(O[k.ad]?.A,k.W,k.H)})).filter(x=>x.r?.a.kn!=null&&x.r.a3);let en=[1e9,0];for(let s=-90;s<=90;s++){const d=[];for(const{k,r}of w){const g=ger(k.trc,k.f+s,r.right);if(g)d.push([r.a.kn,g.kn]);}if(d.length<w.length*.6)continue;const mx=med(d.map(x=>x[0])),my=med(d.map(x=>x[1])),e=d.reduce((p,x)=>p+Math.abs(x[0]-mx-(x[1]-my)),0)/d.length;if(e<en[0])en=[e,s];}
 for(const k of l){const e=prog(O[k.ad]?.A,k.W,k.H),y=yeni(O[k.ad]?.A,k.W,k.H);const g=e&&ger(k.trc,k.f+en[1],e.right);if(e&&!g)continue;const b=e&&yeni(O[k.ad]?.B,k.W,k.H,e.right);R.push({q,k,e,y,g,b,s:en[1]});}console.log(q,'kayma',en[1],'kare, artık',en[0].toFixed(1),'oran',med(w.map(x=>x.r.oran)).toFixed(2),'bulunamadı',l.length-w.length);}
const st=x=>x.length?`${med(x).toFixed(0).padStart(3)}/${(x.reduce((a,b)=>a+b,0)/x.length).toFixed(1).padStart(5)}/%${String(Math.round(100*x.filter(e=>e>20).length/x.length)).padStart(2)}`:'-';
const y=(ad,sec)=>{for(const[n,f]of[['eski','e'],['yeni','y']]){const s=R.filter(r=>r.e&&sec(r));console.log((ad+' '+n).padEnd(34),'n'+s.length,AC.map(a=>a+' '+st(s.filter(r=>r[f].a[a]!=null&&r.g[a]!=null).map(r=>Math.abs(fark(r[f].a[a],r.g[a]))))).join(' | '),' sapma',AC.map(a=>med(s.filter(r=>r[f].a[a]!=null).map(r=>fark(r[f].a[a],r.g[a]))).toFixed(0)).join(','));}};
y('hepsi',()=>true);for(const q in G)y(q,r=>r.q===q);
const U=[[],[]];for(const r of R){if(!r.e)continue;const d=r.b?Math.abs(fark(r.y.a.trunk,r.b.a.trunk)):99;U[d>=10?1:0].push(Math.abs(fark(r.y.a.trunk,r.g.trunk)));}console.log('gövde uyarısız',st(U[0]),U[0].length,'uyarılı',st(U[1]),U[1].length);
console.log('--- yön özeti');const yk=r=>r.k.set[0]==='S'?({0:'yan',4:'yan',1:'çapraz',3:'çapraz',2:'ön'})[r.k.cam]:'ön';for(const z of['yan','çapraz','ön'])y(z,r=>yk(r)===z);
