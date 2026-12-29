import fs from 'fs';import{oz}from'./oz1.mjs';import{yeni}from'/home/claude/deneme/hesap.mjs';import{S}from'./veri.mjs';
const oku=f=>JSON.parse(fs.readFileSync(f)),K=Object.fromEntries(oku('l.json').map(k=>[k.ad,k])),O=oku('oc0.json');const X=[];
for(const s of S)for(const g of['A','B']){const k=K[s.ad],m=O[s.ad][g],r=yeni(m,k.w,k.h,s.right);if(!r?.a3)continue;const yn=s.right?1:-1;X.push({ad:s.ad,v:s.v,g,yon:s.yon,oran:s.oran,arka:s.arka,h:s.h,x:oz(m,{...r,right:s.right},k.w,k.h).slice(0,63),y:{...s.t,side:s.t.side*yn,twist:s.t.twist*yn},f:{...s.f,side:s.f.side*yn,twist:s.f.twist*yn}});}
fs.writeFileSync('x_iy.json',JSON.stringify(X));console.log('golf',X.length);
// 81 kare: yalnız sınama
const T=[];for(const[l,o]of[['l.json','oc_a.json'],['l2.json','oc_b.json']]){const Y='/home/claude/yt/',KK=oku(Y+l),OO=oku(Y+o);for(const k of KK){const a=OO[k.ad];if(!a?.A||!a.B)continue;const r=yeni(a.A,k.w,k.h),rb=r&&yeni(a.B,k.w,k.h,r.right);if(!r?.a3||!rb?.a3)continue;const yn=r.right?1:-1,Q=a.A.L;for(const g of['A','B'])T.push({ad:k.ad,v:k.v,g,oran:r.oran,arka:r.oran>=.5&&Q[11][0]<Q[12][0],don:k.don,yan:k.yan,boy:k.boy,x:oz(a[g],r,k.w,k.h).slice(0,63),f:{twist:(r.a3.twist+rb.a3.twist)/2*yn,side:(r.a3.side+rb.a3.side)/2*yn,neck:(r.a3.neck+rb.a3.neck)/2}});}}
fs.writeFileSync('x_yt.json',JSON.stringify(T));console.log('81 kare',T.length);
