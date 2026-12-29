import{ikiYon}from'./iki.mjs';import{avatar,opencap,gor,yeni,dogru,angles3,fark}from'./veri.mjs';
const AC=['trunk','side','twist','neck','ua','abd','la','kn'];const ek=(S,a,d,k)=>{for(const q of AC)if(d[q]!=null&&k[q]!=null)((S[a]??={})[q]??=[]).push(Math.abs(fark(d[q],k[q])));};
const yaz=S=>{for(const a in S)console.log(a.padEnd(34),AC.map(q=>S[a][q]?`${q} ${(S[a][q].reduce((x,y)=>x+y)/S[a][q].length).toFixed(1)}`:'').join(' | '),S[a].trunk.length);};
const opt=JSON.parse(process.argv[2]||'{}');
const S={},t0=Date.now();let nn=0;const G=avatar();const dy=[];
for(const g in G){const v=G[g];for(let a=0;a<v.length;a++)for(let b=0;b<v.length;b++){if(a===b)continue;let d=Math.abs(v[a].az-v[b].az)%360;if(d>180)d=360-d;if(d<60||d>120)continue;const A=v[a],B=v[b];const r=yeni(A.m,960,720);if(!r?.a3||r.oran>=.5)continue;const c=ikiYon(gor(A.m,960,720),gor(B.m,960,720),opt);if(!c)continue;nn++;
  const t=dogru(A.k,r.right),e=angles3(c.P,r.right);if(!e)continue;ek(S,'avatar tek kare (yandan)',r.a,t);ek(S,'avatar tek kare (yandan)',{side:r.a3.side,twist:r.a3.twist,abd:r.a3.abd},t);ek(S,'avatar iki yön, otomatik nokta',e,t);const z=Math.abs(Math.abs(c.yon[0])-d);dy.push(z);ek(S,'   '+(c.art<1?'art<1':c.art<1.4?'art 1-1.4':'art>1.4'),e,t);}}
dy.sort((a,b)=>a-b);console.log('yön farkı hatası ortanca',dy[dy.length>>1].toFixed(1),'%90',dy[Math.floor(dy.length*.9)].toFixed(1),'ms/çözüm',((Date.now()-t0)/nn).toFixed(0));
const O=opencap();for(const g in O){const v=O[g];for(const A of v)for(const B of v){if(A===B)continue;const r=yeni(A.m,A.q.k.W,A.q.k.H,A.q.e.right);if(!r?.a3)continue;const c=ikiYon(gor(A.m,A.q.k.W,A.q.k.H),gor(B.m,B.q.k.W,B.q.k.H),opt);if(!c)continue;const y=Math.abs(c.yon[0]);const e=angles3(c.P,r.right);if(!e)continue;const t=A.ger(r.right);if(!t)continue;const k=A.q.k.set[0]==='S'?'S ':'M ';const z=k+(y<30?'<30':y<60?'30-60':y<=120?'60-120':'>120');ek(S,'OC tek '+z,{...r.a,side:r.a3.side,twist:r.a3.twist,abd:r.a3.abd},t);ek(S,'OC iki '+z,e,t);}}
yaz(S);
