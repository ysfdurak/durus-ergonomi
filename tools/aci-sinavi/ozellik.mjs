import fs from 'fs';import{yeni,dogru,angles3}from'./hesap.mjs';
const oku=f=>JSON.parse(fs.readFileSync(f));
// Yerel çerçeve: ölçülen taraf hep "sağ" (sol ise aynalanır); y yukarı, öne = göğüs yönü, kalça ortası başlangıç, gövde boyu 1
const es=i=>!i?i:i<=3?i+3:i<=6?i-3:i%2?i+1:i-1;
export function oz(m,r,W0,H0){const right=r.right,ix=i=>right?i:es(i),w=[...Array(33).keys()].map(i=>{const p=m.W[ix(i)];return[right?p[0]:-p[0],-p[1],-p[2]];}),L=[...Array(33).keys()].map(i=>{const p=m.L[ix(i)];return[(right?p[0]:1-p[0])*W0/H0,-p[1],p[2]];});
 const s=(a,b)=>a.map((x,i)=>x-b[i]),md=(a,b)=>a.map((x,i)=>(x+b[i])/2),d=(a,b)=>a.reduce((t,x,i)=>t+x*b[i],0),n=a=>Math.hypot(...a)||1;
 const hp=md(w[23],w[24]),sh=md(w[11],w[12]),t=n(s(sh,hp));let la=s(w[23],w[24]);la[1]=0;la=la.map(x=>x/n(la));const Y=[0,1,0];
 const cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];let fw=cr(la,Y);const bas=s(w[0],md(w[7],w[8]));
 if(d(cr(la,s(sh,hp)),bas)<0){la=la.map(x=>-x);fw=fw.map(x=>-x);}
 const f=[];for(const i of[0,2,5,7,8,11,12,13,14,15,16,19,20,23,24,25,26,27,28,31,32]){const v=s(w[i],hp);f.push(d(v,la)/t,d(v,Y)/t,d(v,fw)/t);}
 f.push(la[0],la[2],fw[0],fw[2]); // kamera yönü
 const h2=md(L[23],L[24]),s2=md(L[11],L[12]),t2=n([s2[0]-h2[0],s2[1]-h2[1]]);for(const i of[0,2,5,7,8,11,12,13,14,15,16,23,24,25,26,27,28,31,32])f.push((L[i][0]-h2[0])/t2,(L[i][1]-h2[1])/t2);
 for(const i of[7,8,11,13,14,15,16,23,25,26])f.push(L[i][2]);return f;}
const AC=['trunk','side','twist','neck','ua','abd','la','wr','kn'];
const yaz=(ad,S)=>{fs.writeFileSync(ad,JSON.stringify(S));console.log(ad,S.length);};
const bir=(K,O,ad)=>{const S=[];for(const k of K)for(const g of['A','B']){const m=O[k.ad]?.[g];if(!m)continue;const r=yeni(m,960,720);if(!r?.a3)continue;const d=dogru(k,r.right);const yn=r.right?1:-1;
 S.push({ad:k.ad,kisi:k.kisi,az:k.az,g,x:oz(m,r,960,720),y:AC.map(a=>a==='side'||a==='twist'?d[a]*yn:d[a]??null),p:AC.map(a=>{const v=r.a[a]??r.a3[a];return v==null?null:(a==='side'||a==='twist')?v*yn:v;}),oran:r.oran});}yaz(ad,S);};
if(fs.existsSync('oc0.json'))bir(oku('cok.json'),{...oku('oc0.json'),...oku('oc1.json')},'x_cok.json');
if(fs.existsSync('ocb_cokb1.json'))bir([...oku('cokb0.json'),...oku('cokb1.json')],{...oku('ocb_cokb0.json'),...oku('ocb_cokb1.json')},'x_cokb.json');
bir(oku('kare.json'),oku('olcum1_kare.json'),'x_kare.json');bir(oku('yeni.json'),oku('olcum1_yeni.json'),'x_yeni.json');
{const G='/home/claude/gercek/',R=oku(G+'R2.json'),O={...oku(G+'og0.json'),...oku(G+'og1.json')},S=[];for(const q of R)for(const g of['A','B']){const m=O[q.k.ad]?.[g];if(!m||!q.g)continue;const r=yeni(m,q.k.W,q.k.H,q.e.right);if(!r?.a3)continue;const yn=r.right?1:-1;
 const c=q.k.cam,z=q.k.set[0]==='S'?({0:'yan',4:'yan',1:'çapraz',3:'çapraz',2:'ön'})[c]:'ön';S.push({ad:q.k.ad,kisi:q.k.set[0],z,set:q.k.set,g,x:oz(m,r,q.k.W,q.k.H),y:AC.map(a=>a==='side'||a==='twist'?q.g[a]*yn:q.g[a]??null),p:AC.map(a=>{const v=r.a[a]??r.a3[a];return v==null?null:(a==='side'||a==='twist')?v*yn:v;}),oran:r.oran});}yaz('x_gercek.json',S);}
