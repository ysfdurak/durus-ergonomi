// İki yönden aynı duruş -> ölçekli 3B. A,B: {N:[{x,y,s}|null]*33 (piksel; s: standart sapma, m), W:[{x,y,z}]*33, w, h}
export const IK_NOK=[0,7,8,11,12,13,14,15,16,17,18,19,20,23,24,25,26,27,28];
const KEM=[[11,13,12,14],[13,15,14,16],[23,25,24,26],[25,27,26,28],[11,23,12,24]];
const rot=r=>{const t=Math.hypot(...r);if(t<1e-9)return[1,0,0,0,1,0,0,0,1];const[x,y,z]=r.map(v=>v/t),c=Math.cos(t),s=Math.sin(t),k=1-c;return[c+x*x*k,x*y*k-z*s,x*z*k+y*s,y*x*k+z*s,c+y*y*k,y*z*k-x*s,z*x*k-y*s,z*y*k+x*s,c+z*z*k];};
const carp=(a,b)=>[0,1,2].flatMap(i=>[0,1,2].map(j=>a[3*i]*b[j]+a[3*i+1]*b[3+j]+a[3*i+2]*b[6+j]));
const mv=(R,p)=>[R[0]*p[0]+R[1]*p[1]+R[2]*p[2],R[3]*p[0]+R[4]*p[1]+R[5]*p[2],R[6]*p[0]+R[7]*p[1]+R[8]*p[2]];
function coz(H,g){const n=g.length,A=H.map((r,i)=>[...r,g[i]]);for(let i=0;i<n;i++){let p=i;for(let j=i+1;j<n;j++)if(Math.abs(A[j][i])>Math.abs(A[p][i]))p=j;[A[i],A[p]]=[A[p],A[i]];const d=A[i][i]||1e-12;for(let j=i+1;j<n;j++){const f=A[j][i]/d;if(f)for(let k=i;k<=n;k++)A[j][k]-=f*A[i][k];}}const x=Array(n);for(let i=n-1;i>=0;i--){let s=A[i][n];for(let j=i+1;j<n;j++)s-=A[i][j]*x[j];x[i]=s/(A[i][i]||1e-12);}return x;}
export function ikiYon(A,B,o={}){return cokYon([A,B],o);}
export function cokYon(V,o={}){
  const {sr=.03,uz=.15,ky=.1,sz=.2,sv=.15,f0=.8,sf=.25,kem=.05,tekrar=30}=o;
  const nv=V.length,id=IK_NOK.filter(i=>V.some(v=>v.N[i])),n=id.length,ix=Object.fromEntries(id.map((i,k)=>[i,k]));
  if(![11,12,23,24].every(i=>V.every(v=>v.N[i])))return null;
  const hp=v=>['x','y','z'].map(k=>(v.W[23][k]+v.W[24][k])/2);const Q=V.map(v=>{const h=hp(v);return id.map(i=>[v.W[i].x-h[0],v.W[i].y-h[1],v.W[i].z-h[2]]);});
  const F0=V.map(v=>f0*Math.max(v.w,v.h));
  // uzaklık: resimdeki yayılma / W'deki yayılma
  const T0=V.map((v,q)=>{let a=0,b=0;const k=id.map((i,j)=>[i,j]).filter(([i])=>v.N[i]),m=['x','y'].map(e=>k.reduce((s,[i])=>s+v.N[i][e],0)/k.length),w=[0,1].map(e=>k.reduce((s,[,j])=>s+Q[q][j][e],0)/k.length);for(const[i,j]of k){a+=(v.N[i].x-m[0])**2+(v.N[i].y-m[1])**2;b+=(Q[q][j][0]-w[0])**2+(Q[q][j][1]-w[1])**2;}
    const Z=F0[q]*Math.sqrt(b/a),h=[(v.N[23].x+v.N[24].x)/2,(v.N[23].y+v.N[24].y)/2];return[(h[0]-v.w/2)*Z/F0[q],(h[1]-v.h/2)*Z/F0[q],Z];});
  const y0=V.map((_,q)=>{let s=0,c=0;for(let j=0;j<n;j++){s+=Q[0][j][2]*Q[q][j][0]-Q[0][j][0]*Q[q][j][2];c+=Q[0][j][0]*Q[q][j][0]+Q[0][j][2]*Q[q][j][2];}return q?Math.atan2(s,c):0;});
  // bilinmeyenler: P (düşey çerçeve, 1. görünümün yönünde), görünüm başına T(3), yön, eğim, yatıklık; ortak log f
  const nP=3*n,N=nP+6*nv+1,gi=q=>nP+6*q;
  const K0=KEM.map(k=>{const q=[];for(const v of V)for(const[a,b]of[[k[0],k[1]],[k[2],k[3]]])if(ix[a]!=null&&ix[b]!=null)q.push(Math.hypot(v.W[a].x-v.W[b].x,v.W[a].y-v.W[b].y,v.W[a].z-v.W[b].z));return q.reduce((a,b)=>a+b,0)/q.length;});
  const calc=(x,W)=>{const r=[],dw=[],k=Math.exp(x[N-1]);
    const H=[0,1,2].map(e=>(x[3*ix[23]+e]+x[3*ix[24]+e])/2);
    for(let q=0;q<nv;q++){const e=gi(q),T=[x[e],x[e+1],x[e+2]],M=carp(carp(rot([x[e+4],0,0]),rot([0,0,x[e+5]])),rot([0,x[e+3],0])),f=F0[q]*k;
      for(let j=0;j<n;j++){const p=[x[3*j]-H[0],x[3*j+1]-H[1],x[3*j+2]-H[2]],y=mv(M,p),z=Math.max(.3,y[2]+T[2]),m=V[q].N[id[j]];
        if(m){const w=f/z,sg=(m.s??.015);r.push(((y[0]+T[0])*w+V[q].w/2-m.x)/(w*sg),((y[1]+T[1])*w+V[q].h/2-m.y)/(w*sg));dw.push(1,1);}
        r.push((y[2]-Q[q][j][2])/(id[j]>=17&&id[j]<=20?sz*1.3:sz));dw.push(0);}}
    const u=(a,b)=>Math.hypot(x[3*a]-x[3*b],x[3*a+1]-x[3*b+1],x[3*a+2]-x[3*b+2]);
    for(const[t,[a,b,c_,d]]of KEM.entries())if([a,b,c_,d].every(i=>ix[i]!=null)){const p=u(ix[a],ix[b]),q=u(ix[c_],ix[d]);r.push(Math.log(p/q)/kem,Math.log(Math.sqrt(p*q)/K0[t])/ky);dw.push(0,0);}
    const g=Math.hypot(...[0,1,2].map(e=>(x[3*ix[11]+e]+x[3*ix[12]+e])/2-H[e]));r.push((g-.5)/.04);dw.push(0);for(let q=0;q<nv;q++){const e=gi(q);r.push(Math.log(Math.max(.2,x[e+2])/T0[q][2]/k)/uz,x[e+4]/sv,x[e+5]/sr);dw.push(0,0,0);}
    r.push(x[N-1]/sf,x[nP+3]*1e3);dw.push(0,0);for(let e=0;e<3;e++){r.push(H[e]*100);dw.push(0);}
    return[r,dw];};
  let en=null;for(const y of[y0]){let x=[...Q[0].flat(),...V.flatMap((_,q)=>[...T0[q],y[q],0,0]),0],lam=1e-3;const top=r=>{let t=0;const[a,d]=r;for(let i=0;i<a.length;i++)t+=d[i]?9*Math.log(1+a[i]*a[i]/9):a[i]*a[i];return t;};let R0=calc(x),c0=top(R0),J;
    for(let t=0;t<tekrar;t++){const[r,d]=R0,m=r.length,w=r.map((v,i)=>d[i]?1/(1+v*v/9):1);J=[];for(let j=0;j<N;j++){const e=1e-5,k=x[j];x[j]=k+e;const q=calc(x)[0];x[j]=k;J.push(q.map((v,i)=>(v-r[i])/e));}
      const H=J.map((a,i)=>J.map((b,j)=>{if(j<i)return 0;let s=0;for(let k=0;k<m;k++)s+=w[k]*a[k]*b[k];return s;}));for(let i=0;i<N;i++)for(let j=0;j<i;j++)H[i][j]=H[j][i];const g=J.map(a=>-a.reduce((s,v,k)=>s+w[k]*v*r[k],0));
      let ok=false;for(let d2=0;d2<6;d2++){const dx=coz(H.map((h,i)=>h.map((v,j)=>i===j?v*(1+lam)+1e-9:v)),g),x2=x.map((v,i)=>v+dx[i]),R1=calc(x2),c1=top(R1);if(c1<c0){const az=(c0-c1)/c0;x=x2;R0=R1;c0=c1;lam=Math.max(1e-7,lam/5);ok=az>1e-5;break;}lam*=6;}if(!ok)break;}
    if(!en||c0<en.c)en={c:c0,x,R0};}
  const x=en.x,P=[];id.forEach((i,j)=>{P[i]={x:x[3*j],y:x[3*j+1],z:x[3*j+2],visibility:1};});for(let i=0;i<33;i++)P[i]??={x:0,y:0,z:0,visibility:0};
  const D=en.R0[0].filter((_,i)=>en.R0[1][i]);const e2=D.reduce((s,v)=>s+Math.min(9,v*v),0)/D.length;
  const a=180/Math.PI;return{P,yon:V.map((_,q)=>x[gi(q)+3]*a).slice(1),egim:V.map((_,q)=>x[gi(q)+4]*a),yuv:V.map((_,q)=>x[gi(q)+5]*a),f:Math.exp(x[N-1]),art:Math.sqrt(e2),c:en.c};
}
