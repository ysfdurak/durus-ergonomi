import fs from 'fs';import{prog,yeni,dogru,fark,med,AC}from'./hesap.mjs';
const ks=process.argv[2]||'kare.json',K=JSON.parse(fs.readFileSync(ks)),O=JSON.parse(fs.readFileSync('olcum1_'+ks));
const st=x=>{if(!x.length)return'-'.padEnd(13);const m=x.map(Math.abs);return `${med(m).toFixed(0).padStart(3)}/${(m.reduce((a,b)=>a+b,0)/m.length).toFixed(1).padStart(5)}/%${String(Math.round(100*m.filter(v=>v>20).length/m.length)).padStart(2)}`;};
const say=(ad,sec)=>{for(const[n,f]of[['eski',prog],['yeni',yeni]]){const E={};let c=0;for(const k of K){if(!sec(k))continue;const r=f(O[k.ad]?.A);if(!r)continue;c++;const g=dogru(k,r.right);for(const x of AC)if(r.a[x]!=null&&g[x]!=null)(E[x]??=[]).push(fark(r.a[x],g[x]));}console.log((ad+' '+n).padEnd(26),'n'+c,AC.map(x=>st(E[x]||[])).join(' | '));}};
console.log(AC.join(' | '));say('hepsi',()=>true);for(const az of[...new Set(K.map(k=>k.az))])say('az'+az,k=>k.az===az);
for(const p of[...new Set(K.map(k=>k.kisi))])say(p.slice(0,18),k=>k.kisi===p);
for(const x of['trunk','ua','neck']){const G=[[],[],[]];let kr=[0,0];for(const k of K){const o=O[k.ad],a=yeni(o?.A);if(!a)continue;const b=yeni(o.B,960,720,a.right);const e=Math.abs(fark(a.a[x],dogru(k,a.right)[x]));if(isNaN(e))continue;const y=b?Math.abs(fark(a.a[x],b.a[x]??a.a[x])):99;G[y<10?0:y<20?1:2].push(e);if(a.k){kr[0]++;if(e>20)kr[1]++;}}
 console.log('ayna ayrışması',x,G.map((g,i)=>['<10','10-20','>20 ya da yok'][i]+` n${g.length} ort ${med(g)}° 20üstü %${Math.round(100*g.filter(e=>e>20).length/g.length)}`).join(' | '),'kararsiz bayrağı',kr);}
