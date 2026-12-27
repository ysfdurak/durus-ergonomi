// REBA (Hignett & McAtamney 2000) ve RULA (McAtamney & Corlett 1993) çalışma kâğıdı kuralları.
// Tabloların doğruluğunu tablo-karsilastir.mjs denetler (yayımlanmış tabloyla hücre hücre); buradaki iş puanın KURALLARIDIR.
const RA={1:[[1,2,3,4],[2,3,4,5],[2,4,5,6],[3,5,6,7],[4,6,7,8]],2:[[1,2,3,4],[3,4,5,6],[4,5,6,7],[5,6,7,8],[6,7,8,9]],3:[[3,3,5,6],[4,5,6,7],[5,6,7,8],[6,7,8,9],[7,8,9,9]]};
const RB={1:[[1,2,2],[1,2,3],[3,4,5],[4,5,5],[6,7,8],[7,8,8]],2:[[1,2,3],[2,3,4],[4,5,5],[5,6,7],[7,8,8],[8,9,9]]};
const RC=[[1,1,1,2,3,3,4,5,6,7,7,7],[1,2,2,3,4,4,5,6,6,7,7,8],[2,3,3,3,4,5,6,7,7,8,8,8],[3,4,4,4,5,6,7,8,8,9,9,9],[4,4,4,5,6,7,8,8,9,9,9,9],[6,6,6,7,8,8,9,9,10,10,10,10],[7,7,7,8,9,9,9,10,10,11,11,11],[8,8,8,9,10,10,10,10,10,11,11,11],[9,9,9,10,10,10,11,11,11,12,12,12],[10,10,10,11,11,11,11,12,12,12,12,12],[11,11,11,11,12,12,12,12,12,12,12,12],[12,12,12,12,12,12,12,12,12,12,12,12]];
const UA_A={1:[[[1,2],[2,2],[2,3],[3,3]],[[2,2],[2,2],[3,3],[3,3]],[[2,3],[3,3],[3,3],[4,4]]],2:[[[2,3],[3,3],[3,4],[4,4]],[[3,3],[3,3],[3,4],[4,4]],[[3,4],[4,4],[4,4],[5,5]]],3:[[[3,3],[4,4],[4,4],[5,5]],[[3,4],[4,4],[4,4],[5,5]],[[4,4],[4,4],[4,5],[5,5]]],4:[[[4,4],[4,4],[4,5],[5,5]],[[4,4],[4,4],[4,5],[5,5]],[[4,4],[4,5],[5,5],[6,6]]],5:[[[5,5],[5,5],[5,6],[6,7]],[[5,6],[6,6],[6,7],[7,7]],[[6,6],[6,7],[7,7],[7,8]]],6:[[[7,7],[7,7],[7,8],[8,9]],[[8,8],[8,8],[8,9],[9,9]],[[9,9],[9,9],[9,9],[9,9]]]};
const UB={1:[[1,3],[2,3],[3,4],[5,5],[6,6],[7,7]],2:[[2,3],[2,3],[4,5],[5,5],[6,7],[7,7]],3:[[3,3],[3,4],[4,5],[5,6],[6,7],[7,7]],4:[[5,5],[5,6],[6,7],[7,7],[7,7],[8,8]],5:[[7,7],[7,7],[7,8],[8,8],[8,8],[8,8]],6:[[8,8],[8,8],[8,8],[8,9],[9,9],[9,9]]};
const UC=[[1,2,3,3,4,5,5],[2,2,3,4,4,5,5],[3,3,3,4,4,5,6],[3,3,3,4,5,6,6],[4,4,4,5,6,7,7],[4,4,5,6,6,7,7],[5,5,6,6,7,7,7],[5,5,6,7,7,7,7]];
export const TABLO={rulaA:[1,2,3,4,5,6].map(k=>UA_A[k]),rulaB:[1,2,3,4,5,6].map(k=>UB[k]),rulaC:UC,rebaA:[1,2,3].map(k=>RA[k]),rebaB:[1,2].map(k=>RB[k]),rebaC:RC};
const c=(v,a,b)=>Math.max(a,Math.min(b,v));
const ua=v=>v>=-20&&v<=20?1:(v<-20||v<=45)?2:v<=90?3:4;
export function reba(a,j){
  let t=Math.abs(a.trunk)<=5?1:a.trunk>0?(a.trunk<=20?2:a.trunk<=60?3:4):(-a.trunk<=20?2:3); if(j.trunkTwist||j.trunkSide)t++;   // REBA: dönme ya da yana eğilme, birlikte de tek +1
  let n=(a.neck>=-5&&a.neck<=20)?1:2; if(j.neckTwist||j.neckSide)n++;
  let l=['stand1','kneel'].includes(j.legMode)?2:1; if(!['sit','sit2'].includes(j.legMode))l+=a.kn>60?2:a.kn>=30?1:0;   // NTP 601: diz eklemesi oturana uygulanmaz
  let u=ua(a.ua); if(j.uaAbd)u++; if(j.uaRaised)u++; if(j.uaSupported)u--;
  const la=(a.la>=60&&a.la<=100)?1:2, w=(Math.abs(a.wr)<=15?1:2)+(j.wristDev?1:0);   // bilek: 0–15° fleksiyon YA DA ekstansiyon 1, 15° üstü (iki yönde) 2
  const kg=j.loadKg, load=(kg<5?0:kg<=10?1:2)+(j.shock?1:0);
  const A=c(RA[c(n,1,3)][c(t,1,5)-1][c(l,1,4)-1]+load,1,12), B=c(RB[la][c(u,1,6)-1][c(w,1,3)-1]+j.coupling,1,12);
  return RC[A-1][B-1]+(j.actStatic?1:0)+(j.actRepeat?1:0)+(j.actRapid?1:0);
}
export function rula(a,j){
  let u=ua(a.ua); if(j.uaAbd)u++; if(j.uaRaised)u++; if(j.uaSupported)u--; u=c(u,1,6);
  const la=((a.la>=60&&a.la<=100)?1:2)+(j.laMidline?1:0), w=c((Math.abs(a.wr)<=5?1:Math.abs(a.wr)<=15?2:3)+(j.wristDev?1:0),1,4);   // bilek: nötr 1, 0–15° iki yönde 2, 15° üstü iki yönde 3
  const sr=j.actStatic||j.actRepeat, mu=sr?1:0, kg=j.loadKg, fo=j.shock?3:kg<2?0:kg<=10?(sr?2:1):(sr?3:2);
  const D=UA_A[u][la-1][w-1][j.wristTwistEnd?1:0]+mu+fo;
  let n=a.neck<-5?4:a.neck<=10?1:a.neck<=20?2:3; if(j.neckTwist)n++; if(j.neckSide)n++;   // RULA: dönme ve yana eğilme ayrı ayrı +1
  let t=Math.abs(a.trunk)<=5?1:a.trunk<0?2:a.trunk<=20?2:a.trunk<=60?3:4; if(j.trunkTwist)t++; if(j.trunkSide)t++;
  const l=['stand1','kneel','sit2'].includes(j.legMode)?2:1, E=UB[c(n,1,6)][c(t,1,6)-1][l-1]+mu+fo;
  return UC[c(D,1,8)-1][c(E,1,7)-1];
}
