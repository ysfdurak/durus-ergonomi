import fs from 'fs';import{prog,yeni,dogru,med}from'./hesap.mjs';
const h=fs.readFileSync(new URL('../../index.html',import.meta.url).pathname,'utf8'),bl=(a,b)=>h.slice(h.indexOf(a),h.indexOf(b));
const{calcREBA,calcRULA,ADJ0}=new Function('const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));\n'+bl('const ANG=[','function owasCodes')+'\nreturn{calcREBA,calcRULA,ADJ0};')();
const oku=(j,o)=>{const K=JSON.parse(fs.readFileSync(j)),O=JSON.parse(fs.readFileSync(o)),S=[];for(const k of K){const m=O[k.ad]?.A,r=yeni(m);if(!r?.a3)continue;const L=m.L,x=i=>L[i][0]*960,y=i=>L[i][1]*720,d=180/Math.PI;
 const cz=(a,b)=>Math.atan2(y(a)-y(b),x(a)-x(b))*d;let kay=cz(11,12)-cz(23,24);while(kay>90)kay-=180;while(kay<-90)kay+=180;S.push({k,r,kay,g:dogru(k,r.right),p:k.kisi+JSON.stringify(k.durus)});}return S;};
const A=oku('kare.json','olcum1_kare.json'),B=oku('yeni.json','olcum1_yeni.json');
const on=s=>s.k.az===0||s.k.az===20;
for(const[ad,S]of[['seçim',A],['sınama',B]])for(const[g,f]of[['hepsi',()=>true],['gövde okuması <30',s=>Math.abs(s.r.a.trunk)<30]]){const L=S.filter(s=>on(s)&&f(s)),G=s=>Math.abs(s.k.durus.side)===18,a=L.filter(G),b=L.filter(s=>!G(s));
 console.log(ad,g,'eğik',a.length,'düz',b.length,[6,8,10,12,14].map(e=>`${e}°: ${Math.round(100*a.filter(s=>Math.abs(s.kay)>=e).length/a.length)}/${Math.round(100*b.filter(s=>Math.abs(s.kay)>=e).length/b.length)}`).join('  '),'| 3B≥15:',Math.round(100*a.filter(s=>Math.abs(s.r.a3.side)>=15).length/a.length)+'/'+Math.round(100*b.filter(s=>Math.abs(s.r.a3.side)>=15).length/b.length));}
// Puan: gerçek açı + gerçek ekler esas; yük 0
const gA=s=>({...ADJ0,trunkSide:Math.abs(s.k.durus.side)===18,uaAbd:s.g.abd>=30,trunkTwist:Math.abs(s.k.durus.twist)===28}), boş={...ADJ0};
for(const[ad,S]of[['seçim',A],['sınama',B]]){const P={};for(const s of S)(P[s.p]??={})[s.k.az]=s;const E={};
 const ek=(n,d)=>(E[n]??=[]).push(d);
 for(const q of Object.values(P)){const y=q[90],o=q[0];if(!y||!o)continue;for(const[m,c]of[['REBA',calcREBA],['RULA',calcRULA]]){const t=c(y.g,gA(y)).v,f=(a,j)=>c(a,{...boş,...j}).v-t;
  const tw={trunkTwist:gA(y).trunkTwist};
  ek(m+' yalnız yandan',f(y.r.a,tw));ek(m+' yalnız önden',f(o.r.a,tw));
  if(q[45])ek(m+' yalnız çapraz',f(q[45].r.a,tw));
  ek(m+' yandan + bugünkü öneri',f(y.r.a,{...tw,trunkSide:Math.abs(y.r.a3.side)>=15,uaAbd:y.r.a3.abd>=30}));
  ek(m+' yandan + önden',f(y.r.a,{...tw,trunkSide:Math.abs(o.kay)>=8&&Math.abs(y.r.a.trunk)<45,uaAbd:o.r.a3.abd>=30}));}}
 for(const n in E){const v=E[n];console.log(ad,n.padEnd(30),'n'+v.length,'ort.fark',(v.reduce((a,b)=>a+Math.abs(b),0)/v.length).toFixed(2),'yan',(v.reduce((a,b)=>a+b,0)/v.length).toFixed(2),'aynı %'+Math.round(100*v.filter(x=>!x).length/v.length),'≤1 %'+Math.round(100*v.filter(x=>Math.abs(x)<=1).length/v.length));}}
