// uygulamanın kendi koduyla: Python ağıyla aynı mı, GC/avatar hatası
import fs from 'fs';const L=fs.readFileSync('/home/claude/durus-ergonomi/tools/i18n/source.html','utf8').split('\n');
const al=b=>{const i=L.findIndex(x=>x.startsWith(b));if(i<0)throw b;const j=L.findIndex((x,k)=>k>=i&&x==='}');return L.slice(i,j+1).join('\n')},sa=b=>{const r=L.find(x=>x.startsWith(b));if(!r)throw b;return r};
const F=new Function('clamp',[...['const sub=','const sang=','const inter=','const EK_NOK','const EK_AG=','const EK_AG2','const EK_AG3','const DZ_AG','const aynaEs','const DZ_PAY','const GOVDE_PAY','const AYRIK'].map(sa),...['function autoAngles','function angles3','function ekAcilar','function aciBirlestir'].map(al)].join('\n')+'\nreturn{autoAngles,angles3,ekAcilar,aciBirlestir,DZ_PAY,DZ_SINIR}')((v,a,b)=>Math.min(b,Math.max(a,v)));
import{prog,dogru,fark}from'/home/claude/deneme/hesap.mjs';
export function oku(m,W,H,rs){const r=prog(m,W,H,rs);if(!r?.a3)return null;const w=m.W.map(p=>({x:p[0],y:p[1],z:p[2]})),e=F.ekAcilar(w,r.right),a={...r.a2},a3={...r.a3,neck:e.neck};F.aciBirlestir(a,a3,r.oran);const once={...a},z=e.dz(a,r.oran);for(const k in z)z[k]=Math.max(-15,Math.min(15,z[k]*F.DZ_PAY));const son={...r.a2};F.aciBirlestir(son,{...a3,dz:z},r.oran);return{once,son,e,right:r.right,oran:r.oran,arka:r.oran>=.5&&m.L[11][0]<m.L[12][0]};}
export{F};const j=f=>JSON.parse(fs.readFileSync(f)),G='/home/claude/gercek/',D='/home/claude/deneme/';
function rapor(ad,S){const o=[];for(const k of['trunk','la','kn','ua','neck']){let a=0,b=0,n=0;for(const s of S){if(s.g[k]==null||s.r.once[k]==null)continue;a+=Math.abs(fark(s.r.once[k],s.g[k]));b+=Math.abs(fark(s.r.son[k],s.g[k]));n++;}o.push(`${k} ${(a/n).toFixed(1)}→${(b/n).toFixed(1)}`);}console.log(ad,S.length,o.join(' | '));}






