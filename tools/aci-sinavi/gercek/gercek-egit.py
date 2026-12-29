# Yana eğilme ve dönme için ikinci ağ (EK_AG2): eğitim, ayrılmış kişilerde sınama ve eşik seçimi. Sıra ../OKU.md'de.
import egit4 as e,numpy as np,json
from egit4 import *
kis=np.array([s['v'] for s in IY]);ks=sorted(set(kis));np.random.RandomState(1).shuffle(ks);kat=[ks[i::5] for i in range(5)]
sec=lambda Y:Y[:,:2]
Xa,Y0,Xg,Yg,Xd,Yd=X(EG),sec(Ya(EG)),X(IY),sec(Yi(IY)),X(DN),sec(Yi(DN))
B=lambda tr,wt,wd,h,t,al=1e-3:egit(np.vstack([Xa,Xg[tr],Xd]),np.vstack([Y0,Yg[tr],Yd]),np.r_[np.ones(len(Xa)),np.full(tr.sum(),float(wt)),np.full(len(Xd),float(wd))],h=h,tohum=t,al=al)
hepsi=np.ones(len(IY),bool);t1=lambda S:A(S)
Yv=lambda S:~np.isin([s['v'] for s in S],AD_)
def say(ad,fg,ff):  # fg: golf (n) tahmini, ff(S)->tahmin; kural karşılaştır
    y=Yi(IY)[:,1];ys=Yi(IY)[:,0];a=A(IY)
    sat=[]
    for S,t,s_,f,ark,adk in((IY,fg[:,1],fg[:,0],fm(IY),None,'golf'),(T,None,None,None,None,'avatar'),(YT,None,None,None,None,'video')):
        if S is IY:Yt,Ys=y,ys;n_t,n_s=t,s_;ft=f[:,1];fs=f[:,0]
        elif S is T:q=ff(T);n_t,n_s=q[:,1],q[:,0];Yt,Ys=Ya(T)[:,1],Ya(T)[:,0];ft,fs=fa(T)[:,1],fa(T)[:,0]
        else:q=ff(YT);n_t,n_s=q[:,1],q[:,0];Yt=np.array([np.nan if s['don'] is None else 30*s['don'] for s in S],float);Ys=np.array([np.nan if s['yan'] is None else 30*s['yan'] for s in S],float);ft,fs=fm(YT)[:,1],fm(YT)[:,0]
        a=A(S)&(Yv(S) if S is YT else True);k=a&~np.isnan(Yt)&~np.isnan(ft);g1=k&(np.abs(Yt)>=15);g0=k&(np.abs(Yt)<7.5)
        R={'formül≥20':np.abs(ft)>=20,'ağ≥11':np.abs(n_t)>=11,'ağ≥13':np.abs(n_t)>=13,'orta≥14':np.abs(ft+1.5*n_t)/2>=14,'orta≥16':np.abs(ft+1.5*n_t)/2>=16,'orta1≥13':np.abs(ft+n_t)/2>=13,'(f+2n)/3≥12':np.abs(ft+2*n_t)/3>=12}
        sat.append(f'   {adk:7}'+' '.join(f'{r} {100*v[g1].mean():.0f}/{100*v[g0].mean():.0f}' for r,v in R.items())+f'  (n {g1.sum()}/{g0.sum()})')
        ks_=a&~np.isnan(Ys);h1=ks_&(np.abs(Ys)>=10);h0=ks_&(np.abs(Ys)<5);sat.append('       yana '+' '.join(f'≥{c}: {100*(np.abs(n_s)>=c)[h1].mean():.0f}/{100*(np.abs(n_s)>=c)[h0].mean():.0f}' for c in(4,5,6,7,8))+f' formül≥10: {100*(np.abs(fs)>=10)[h1].mean():.0f}/{100*(np.abs(fs)>=10)[h0].mean():.0f} (n {h1.sum()}/{h0.sum()})')
    print('##',ad);print('\n'.join(sat))
def olc(ad,fg,ff,kural,yk):
    o=[]
    for S,adk in((IY,'golf'),(T,'avatar'),(YT,'video')):
        q=fg if S is IY else ff(S)
        if S is IY:Yt,Ys=Yi(IY)[:,1],Yi(IY)[:,0];ft=fm(IY)[:,1]
        elif S is T:Yt,Ys=Ya(T)[:,1],Ya(T)[:,0];ft=fa(T)[:,1]
        else:Yt=np.array([np.nan if s['don'] is None else 30*s['don'] for s in S],float);Ys=np.array([np.nan if s['yan'] is None else 30*s['yan'] for s in S],float);ft=fm(YT)[:,1]
        a=A(S)&(Yv(S) if S is YT else True);k=a&~np.isnan(Yt)&~np.isnan(ft);g1=k&(np.abs(Yt)>=15);g0=k&(np.abs(Yt)<7.5);v=kural(ft,q[:,1]);h=a&~np.isnan(Ys);h1=h&(np.abs(Ys)>=10);h0=h&(np.abs(Ys)<5);z=np.abs(q[:,0])>=yk
        o.append(f'{adk} dönme {100*v[g1].mean():3.0f}/{100*v[g0].mean():2.0f} yana {100*z[h1].mean():3.0f}/{100*z[h0].mean():2.0f}')
    print(f'{ad:34}',' | '.join(o))
def dn(ad,ff,kural):
    q=ff(DN);a=A(DN);ar=np.array([s['arka'] for s in DN]);v=kural(fm(DN)[:,1],q[:,1]);print('      döner (hiç görmediği) boşuna',ad,f'{v[a&ar].sum()}/{(a&ar).sum()} arkadan, {v[a&~ar].sum()}/{(a&~ar).sum()} öteki')
orta=lambda c:(lambda f,n:np.abs(f+1.5*n)/2>=c);ag_=lambda c:(lambda f,n:np.abs(n)>=c)
E1=lambda S:eski(S)[:,:2]
pg=np.zeros((len(IY),2));p0=np.zeros((len(IY),2))
for f_ in kat:
    te=np.isin(kis,f_);pg[te]=tah([B(~te,5,5,16,0)],IY)[te]
m=B(hepsi,5,5,16,0);m0=B(hepsi,5,0,16,0)
R=lambda q:np.round(q,3).tolist()
ag2=dict(o=R(mu),s=np.round(sd,4).tolist(),w=[R(m[0].T),R(m[2].T)],b=[R(m[1]),R(m[3])]);json.dump(ag2,open('ag2.json','w'))
m=[np.array(ag2['w'][0]).T,np.array(ag2['b'][0]),np.array(ag2['w'][1]).T,np.array(ag2['b'][1])]
import egit4;egit4.mu=np.array(ag2['o']);egit4.sd=np.array(ag2['s']);KG=(pg+E1(IY))/2;K=lambda S:(tah([m],S)+E1(S))/2
print('boyut',len(json.dumps(ag2)))
for q in(5,5.5,6):olc(f'ortası 12 / {q}',KG,K,ag_(12),q)
y=Yi(IY);a=A(IY);on=np.array([s['yon']=='on_ad' for s in IY]);O_=E1(IY);F_=fm(IY)
for i,q in enumerate(('yana','dönme')):
    for z,k in(('ön',on),('yan/arka',~on)):print(q,z,'n',int((a&k&~np.isnan(y[:,i])).sum()),*(f'{ad} {np.nanmean(np.abs(p[:,i]-y[:,i])[a&k]):.1f}' for ad,p in(('formül',F_),('taslak',O_),('ortası',KG))))
K0=lambda S:(tah([m0],S)+E1(S))/2;ar=np.array([s['arka'] for s in DN]);v=np.abs(K0(DN)[:,1]);v2=np.abs(K(DN)[:,1]);aa=A(DN)
Tar=np.array([s.get('oran',0)>=.5 for s in T])
gar=np.array([s['arka'] for s in IY]);yt=y[:,1];g=np.abs(KG[:,1])
YA=np.array([s['arka'] for s in YT])&A(YT);dn_=np.array([-1 if s['don'] is None else s['don'] for s in YT]);vy=np.abs(K(YT)[:,1]);ad=np.isin([s['v'] for s in YT],AD_)
for c in(12,14,16,18,20,22):print('arkadan eşik',c,'döner görmeden',(v[aa&ar]>=c).sum(),'görünce',(v2[aa&ar]>=c).sum(),'/',(aa&ar).sum(),'golf dönük',(g[a&gar&(np.abs(yt)>=15)]>=c).sum(),(a&gar&(np.abs(yt)>=15)).sum(),'düz',(g[a&gar&(np.abs(yt)<7.5)]>=c).sum(),(a&gar&(np.abs(yt)<7.5)).sum(),'video başka kişi dönük',(vy[YA&(dn_==1)]>=c).sum(),(YA&(dn_==1)).sum(),'düz',(vy[YA&(dn_==0)&~ad]>=c).sum(),(YA&(dn_==0)&~ad).sum(),'aynı kişi düz',(vy[YA&(dn_==0)&ad]>=c).sum(),(YA&(dn_==0)&ad).sum())
