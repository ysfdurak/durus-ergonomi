import fs from 'fs';
const src=fs.readFileSync(new URL('../i18n/source.html',import.meta.url),'utf8'),L=src.split('\n');
const al=(b,s)=>{const i=L.findIndex(x=>x.startsWith(b));const j=L.findIndex((x,k)=>k>=i&&x===s);return L.slice(i,j+1).join('\n');};
const F=new Function('clamp',`${L.find(x=>x.startsWith('const sub='))}\n${L.find(x=>x.startsWith('const sang='))}\n${L.find(x=>x.startsWith('const inter='))}\n${al('function autoAngles','}')}\n${al('function angles3','}')}\nreturn{autoAngles,angles3}`)((v,a,b)=>Math.min(b,Math.max(a,v)));
export const RS={ear:8,sh:12,el:14,wr:16,pk:18,ix:20,hip:24,kn:26,an:28},LS={ear:7,sh:11,el:13,wr:15,pk:17,ix:19,hip:23,kn:25,an:27};
export const {autoAngles,angles3}=F;export const AC=['trunk','neck','ua','la','wr','kn'];
// m: {L,W} ham ölçüm → programın verdiği açılar
export function prog(m,W=960,H=720,zorSag){if(!m)return null;const L=m.L.map(p=>({x:p[0],y:p[1],visibility:p[2]})),w=m.W.map((p,i)=>({x:p[0],y:p[1],z:p[2],visibility:m.L[i][2]}));const v=i=>L[i].visibility;
 const sum=o=>Object.values(o).reduce((a,i)=>a+v(i),0),right=zorSag??sum(RS)>=sum(LS),I=right?RS:LS,ok=i=>v(i)>=.5&&L[i].x>=0&&L[i].x<=1&&L[i].y>=0&&L[i].y<=1,P=i=>({x:L[i].x*W,y:L[i].y*H}),pts={};
 for(const k of['ear','sh','el','wr','hip','kn','an'])if(ok(I[k]))pts[k]=P(I[k]);if(ok(I.ix)||ok(I.pk)){const a=P(I.ix),c=P(I.pk);pts.hd={x:(a.x+c.x)/2,y:(a.y+c.y)/2};}
 const ft=right?[30,32]:[29,31],facing=(v(ft[0])>=.5&&v(ft[1])>=.5&&Math.abs(L[ft[1]].x-L[ft[0]].x)*W>4)?(L[ft[1]].x>=L[ft[0]].x?1:-1):(L[0].x>=L[I.ear].x?1:-1);
 const a3=angles3(w,right);const d2=(a,b)=>Math.hypot((L[a].x-L[b].x)*W,(L[a].y-L[b].y)*H),d3=(a,b)=>Math.hypot(w[a].x-w[b].x,w[a].y-w[b].y,w[a].z-w[b].z);
 const t2=Math.hypot(((L[11].x+L[12].x)-(L[23].x+L[24].x))/2*W,((L[11].y+L[12].y)-(L[23].y+L[24].y))/2*H),t3=Math.hypot(((w[11].x+w[12].x)-(w[23].x+w[24].x))/2,((w[11].y+w[12].y)-(w[23].y+w[24].y))/2,((w[11].z+w[12].z)-(w[23].z+w[24].z))/2);
 const oran=(d2(11,12)/t2)/(d3(11,12)/t3),yan=oran<.5,a2=autoAngles(pts,facing);const son={...a2};if(!yan&&a3)for(const x in a2)if(a3[x]!=null)son[x]=a3[x];if(!yan&&a3)for(const x in a3)son[x]??=a3[x];return{a:son,a2,a3,yan,oran,right,facing,k:m.k};}
export function dogru(k,right){const W=[];for(const i in k.W)W[i]={...k.W[i],visibility:1};return angles3(W,right);}
export const fark=(a,b)=>{let d=a-b;while(d>180)d-=360;while(d<-180)d+=360;return d;};
export const med=x=>{const s=[...x].sort((a,b)=>a-b),n=s.length;return n?(n%2?s[n>>1]:(s[n/2-1]+s[n/2])/2):NaN;};
const or=(a,b,w=.5)=>a==null?b:b==null?a:Math.abs(fark(b,a))>60?b:a+fark(b,a)*w;
// Yeni kural: her açı en az şaşan okumadan
export function yeni(m,W,H,rs){const r=prog(m,W,H,rs);if(!r||!r.a3)return r;const o=r.oran,A=r.a2,B=r.a3,a={};
 a.trunk=o<.35?A.trunk??B.trunk:or(A.trunk,B.trunk,2/3+Math.max(0,Math.min(1,(Math.abs(B.trunk)-15)/20))/3);a.neck=B.neck??A.neck;a.ua=o<.5?A.ua??B.ua:B.ua??A.ua;a.la=o<.5?A.la??B.la:or(A.la,B.la);a.wr=o<.5?A.wr??B.wr:or(A.wr,B.wr);a.kn=A.kn??B.kn;if(o>=.7&&B.kn!=null&&B.kn>a.kn)a.kn=B.kn;return{...r,a};}
