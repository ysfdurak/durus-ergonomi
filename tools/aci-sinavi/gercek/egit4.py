import json,numpy as np,warnings,sys;warnings.filterwarnings('ignore')
from sklearn.metrics import roc_auc_score
F=lambda n:json.load(open(n));D='/home/claude/deneme/';AC=['trunk','side','twist','neck','ua','abd','la','wr','kn'];H=['side','twist','neck']
AV=F(D+'x_cok.json')+F(D+'x_cokb.json')+F(D+'x_kare.json');T0=F(D+'x_yeni.json');GC=F(D+'x_gercek.json');IY=F('x_iy.json');YT=F('x_yt.json');DN=F('x_d.json');OFS=15.
dis={f'{c}_Adult_{n}' for c in('Male','Female') for n in('13','14','15')};EG=[s for s in AV if s['kisi'] not in dis];T=[s for s in AV if s['kisi'] in dis]+T0
nn=lambda v:np.nan if v is None else v
X=lambda S:np.array([s['x'][:63] for s in S],float);Ya=lambda S:np.array([[nn(s['y'][AC.index(a)]) for a in H] for s in S],float)
ES=dict(side=6,twist=8,neck=8)
def Yi(S):
    y=np.array([[nn(s['y'].get(a)) if s['h'][a] is not None and s['h'][a]<=ES[a] else np.nan for a in H] for s in S],float);y[:,2]-=OFS;return y
mu=X(EG).mean(0);sd=np.maximum(X(EG).std(0),.03)
def egit(Xt,Yt,W,h=32,al=1e-3,ep=60,tohum=0,gur=0.0):
    r=np.random.RandomState(tohum);x=(Xt-mu)/sd;K=(~np.isnan(Yt)).astype(float)*W[:,None];y=np.nan_to_num(Yt)/15;c=Yt.shape[1]
    P=[r.randn(63,h)*np.sqrt(2/63),np.zeros(h),r.randn(h,c)*np.sqrt(1/h),np.zeros(c)];M=[0*p for p in P];V=[0*p for p in P];n=len(x);t=0;top=ep*(n//256+1)
    for e in range(ep):
        o=r.permutation(n)
        for a in range(0,n,256):
            q=o[a:a+256];xx=x[q]+(gur*r.randn(len(q),63) if gur else 0);z=xx@P[0]+P[1];u=np.maximum(0,z);d=u@P[2]+P[3]-y[q];g=np.clip(d,-1,1)*K[q]/max(K[q].sum(),1e-6)*c
            b=(g@P[2].T)*(z>0);G=[xx.T@b,b.sum(0),u.T@g,g.sum(0)];t+=1;lr=4e-3*.5*(1+np.cos(np.pi*t/top))
            for k in range(4):
                M[k]=.9*M[k]+.1*G[k];V[k]=.999*V[k]+.001*G[k]**2;P[k]=P[k]-lr*(M[k]/(1-.9**t)/(np.sqrt(V[k]/(1-.999**t))+1e-8)+(al*10*P[k] if k%2==0 else 0))
    return P
def tah(ms,S):
    x=(X(S)-mu)/sd;p=np.mean([np.maximum(0,x@m[0]+m[1])@m[2]+m[3] for m in ms],0)*15
    g={}
    for s,v in zip(S,p):g.setdefault(s['ad'],[]).append(v)
    return np.array([np.mean(g[s['ad']],0) for s in S])
ag=F(D+'ag.json')
def eski(S):
    o,s=np.array(ag['o']),np.array(ag['s']);w=[np.array(q) for q in ag['w']];b=[np.array(q) for q in ag['b']];p=(np.maximum(0,(X(S)-o)/s@w[0].T+b[0])@w[1].T+b[1])*15;p[:,2]=p[:,2]*1.35-7.96
    g={}
    for q,v in zip(S,p):g.setdefault(q['ad'],[]).append(v)
    return np.array([np.mean(g[q['ad']],0) for q in S])
fm=lambda S:np.array([[nn(s['f'].get(a)) for a in H] for s in S],float)
fa=lambda S:np.array([[nn(s['p'][AC.index(a)]) for a in H] for s in S],float)
A=lambda S:np.array([s['g']=='A' for s in S])
AD_=('z5k','mTP','stool','sto2','sto3','sto4','Lai')
def rapg(ad,p,ince=True):
    y=Yi(IY);a=A(IY);yon=np.array([s['yon']=='on_ad' for s in IY]);t=f'  GOLF {ad:14}'
    for i,q in enumerate(H):
        k=a&~np.isnan(y[:,i])&~np.isnan(p[:,i]);d=np.abs(p[:,i]-y[:,i]);t+=f' | {q} ön {d[k&yon].mean():.1f} yan {d[k&~yon].mean():.1f} r {np.corrcoef(p[k,i],y[k,i])[0,1]:.2f}'
    i=1;k=a&~np.isnan(y[:,1]);v=np.abs(p[:,1]);g1=np.abs(y[:,1])>=15;g0=np.abs(y[:,1])<8;t+=f' | dönme AUC {roc_auc_score(g1[k&(g1|g0)],v[k&(g1|g0)]):.2f}';print(t)
def rapa(ad,p):
    y=Ya(T);a=A(T);t=f'  AVATAR {ad:12}'
    for i,q in enumerate(H):
        k=a&~np.isnan(y[:,i])&~np.isnan(p[:,i]);t+=f' | {q} {np.abs(p[:,i]-y[:,i])[k].mean():.1f}'
        if q!='neck':
            e={'side':10,'twist':15}[q];g1=np.abs(y[:,i])>=e;g0=np.abs(y[:,i])<e/2;m=k&(g1|g0);t+=f' AUC {roc_auc_score(g1[m],np.abs(p[m,i])):.2f}'
    print(t)
def rapy(ad,p):
    a=A(YT)&~np.isin([s['v'] for s in YT],AD_);dn=np.array([nn(s['don']) for s in YT],float);yn=np.array([nn(s['yan']) for s in YT],float);bo=np.array([nn(s['boy']) for s in YT],float);v=np.abs(p)
    t=f'  81KARE {ad:12} dönme AUC {roc_auc_score(dn[a&~np.isnan(dn)],v[a&~np.isnan(dn),1]):.2f} yana AUC {roc_auc_score(yn[a&~np.isnan(yn)],v[a&~np.isnan(yn),0]):.2f}'
    for e in(10,13,16,20):t+=f' ≥{e}:{int((v[:,1]>=e)[a&(dn==1)].sum())}/{int((a&(dn==1)).sum())} {int((v[:,1]>=e)[a&(dn==0)].sum())}/{int((a&(dn==0)).sum())}'
    t+=f' | dik boyun>10 {int((p[:,2]>10)[a&(bo==0)].sum())}/{int((a&(bo==0)).sum())} eğik>10 {int((p[:,2]>10)[a&(bo==1)].sum())}/{int((a&(bo==1)).sum())} ort {p[a&(bo==0),2].mean():.0f}/{p[a&(bo==1),2].mean():.0f}';print(t)
def rapd(ad,p):
    a=A(DN);y=Yi(DN);ar=np.array([s['arka'] for s in DN]);t=f'  DÖNER {ad:13}'
    for i,q in enumerate(H):
        k=a&~np.isnan(y[:,i]);d=np.abs(p[:,i]-y[:,i]);t+=f' | {q} hata {d[k].mean():.1f} arkada {d[k&ar].mean():.1f}'
    v=np.abs(p[:,1]);t+=' | boşuna dönük ≥13: %d/%d ≥16: %d/%d'%((v>=13)[a].sum(),a.sum(),(v>=16)[a].sum(),a.sum());print(t)
def rapk(ad,p):
    a=A(GC);gk=np.array([abs(s['y'][0])<5 and s['y'][8]<12 for s in GC]);print(f'  OPENCAP {ad:11} dik boyun>10: '+' '.join('%s %%%.0f'%(q,100*(p[:,2]>10)[a&gk&np.array([s['kisi']==q for s in GC])].mean()) for q in 'AS'))
def hep(ad,pg,ms=None,f=None):
    rapg(ad,pg);rapa(ad,f(T));rapy(ad,f(YT));rapk(ad,f(GC))
if __name__=='__main__':
    kis=np.array([s['v'] for s in IY]);ks=sorted(set(kis));rng=np.random.RandomState(1);rng.shuffle(ks);kat=[ks[i::5] for i in range(5)]
    print('golf kare',len(IY)//2,'oyuncu',len(ks),'güvenilir dönme',int((~np.isnan(Yi(IY)[:,1])&A(IY)).sum()))
    rapg('formül',fm(IY));rapg('yayımlanmamış ağ',eski(IY));rapa('formül',fa(T));rapa('taslak ağ',eski(T));rapy('formül',fm(YT));rapy('taslak ağ',eski(YT));rapk('taslak ağ',eski(GC));rapk('formül',fa(GC))
    rapd('formül',fm(DN));rapd('taslak ağ',eski(DN))
    Xa,Y0=X(EG),Ya(EG);Xg,Yg=X(IY),Yi(IY);Xd,Yd=X(DN),Yi(DN)
    for wt,wd,h in((0,0,32),(10,0,32),(10,10,32),(20,20,32),(10,10,48)):
        ms=[];pg=np.zeros((len(IY),3))
        for f_ in kat:
            tr=~np.isin(kis,f_);B=lambda t:egit(np.vstack([Xa,Xg[tr],Xd]),np.vstack([Y0,Yg[tr],Yd]),np.r_[np.ones(len(Xa)),np.full(tr.sum(),float(wt)),np.full(len(Xd),float(wd))],h=h,tohum=t)
            m=[B(0)];pg[~tr]=tah(m,IY)[~tr]
        W=np.r_[np.ones(len(Xa)),np.full(len(Xg),float(wt)),np.full(len(Xd),float(wd))];m=[egit(np.vstack([Xa,Xg,Xd]),np.vstack([Y0,Yg,Yd]),W,h=h)]
        print(f'== golf {wt} döner {wd} gizli {h}');hep('yeni',pg,f=lambda S:tah(m,S));rapd('yeni'+('' if wd==0 else ' (eğitimde)'),tah(m,DN))
