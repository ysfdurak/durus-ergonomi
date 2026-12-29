import{avatar,opencap,yeni,dogru,fark}from'./veri.mjs';const S={};
const ek=(ad,r,t)=>{const z=r.oran<.25?'0 yan':r.oran<.5?'1 yana yakın':r.oran<.75?'2 çapraz':'3 ön/arka';for(const q of['trunk','la','kn','wr']){const a=r.a2?.[q],b=r.a3?.[q];if(a==null||b==null||t?.[q]==null)continue;const k=q+' '+z+' '+ad;const o=S[k]??={n:0};o.n++;for(const w of[0,.25,.5,.75,1])o[w]=(o[w]||0)+Math.abs(fark(a+fark(b,a)*w,t[q]));}};
const O=opencap();for(const g in O)for(const v of O[g]){const r=yeni(v.m,v.q.k.W,v.q.k.H);if(r?.a3)ek('OC',r,v.ger(r.right));}
const G=avatar();for(const g in G)for(const v of G[g]){const r=yeni(v.m,960,720);if(r?.a3)ek('avatar',r,dogru(v.k,r.right));}
for(const k of Object.keys(S).sort())console.log(k.padEnd(28),String(S[k].n).padEnd(5),[0,.25,.5,.75,1].map(w=>(S[k][w]/S[k].n).toFixed(1)).join('  '));
