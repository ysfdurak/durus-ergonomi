import sys,os;os.chdir('/home/claude/iy');sys.path[:0]=['/home/claude/iy']
import numpy as np,warnings;warnings.filterwarnings('ignore')
from egit4 import EG,T,GC,X,AC,nn
D=dict(np.load('/home/claude/sy/fz.npz'));wr=lambda a:(a+180)%360-180;A4=['trunk','ua','la','kn'];ii=[AC.index(a) for a in A4]
r=np.random.RandomState(0);ix=np.concatenate([r.permutation(np.where(D['s']==s)[0])[:3000] for s in np.unique(D['s'])]);D={k:v[ix] for k,v in D.items()}
xs=D['x'].reshape(-1,16,3).copy();xs[...,0]*=-1;xs=xs.reshape(-1,48);cl=lambda o:np.clip(o,0,1.5)[:,None]
def av(S):
    x=X(S)[:,15:63];y=np.array([[nn(s['y'][i]) for i in ii] for s in S],float);p=np.array([[nn(s['p'][i]) for i in ii] for s in S],float);return x,p,y,np.array([s['oran'] for s in S],float)
Fe=lambda x,p,o:np.c_[x,np.nan_to_num(p)/45,cl(o)]
ea,et,eg=av(EG),av(T),av(GC);ps,ys,os_=D['P'],D['y'][:,[0,3,5,6]],D['kd'][:,2];ss=D['s']
CL=np.array([35,45,45,45])
def rs(p,y):d=wr(y-p);return np.where(np.abs(d)>100,np.nan,np.clip(d,-CL,CL))
def egit(X,Y,W,h=24,al=1e-3,ep=30,tohum=0):
    r=np.random.RandomState(tohum);mu,sd=X.mean(0),np.maximum(X.std(0),.03);x=(X-mu)/sd;K=(~np.isnan(Y)).astype(float)*W[:,None];y=np.nan_to_num(Y)/15;n,d=x.shape;c=Y.shape[1]
    P=[r.randn(d,h)*np.sqrt(2/d),np.zeros(h),r.randn(h,c)*.1,np.zeros(c)];M=[0*p for p in P];V=[0*p for p in P];t=0;top=ep*(n//256+1)
    for e_ in range(ep):
        o=r.permutation(n)
        for a in range(0,n,256):
            q=o[a:a+256];xx=x[q];z=xx@P[0]+P[1];u=np.maximum(0,z);g=np.clip(u@P[2]+P[3]-y[q],-1,1)*K[q]/max(K[q].sum(),1e-6)*c;b=(g@P[2].T)*(z>0);G=[xx.T@b,b.sum(0),u.T@g,g.sum(0)];t+=1;lr=4e-3*.5*(1+np.cos(np.pi*t/top))
            for k in range(4):M[k]=.9*M[k]+.1*G[k];V[k]=.999*V[k]+.001*G[k]**2;P[k]=P[k]-lr*(M[k]/(1-.9**t)/(np.sqrt(V[k]/(1-.999**t))+1e-8)+(al*10*P[k] if k%2==0 else 0))
    return P,mu,sd
hz=lambda m,x:(np.maximum(0,(x-m[1])/m[2]@m[0][0]+m[0][1])@m[0][2]+m[0][3])*15
ks=np.unique(ss);np.random.RandomState(1).shuffle(ks)
def rap(ad,ds):
    print('##',ad);z=np.array([s['z'] for s in GC])
    for t,(p,y,d) in ds.items():
        G=[('hepsi',np.ones(len(p),bool))]
        if t=='sync':G=[('ön',(os_>=.5)&~D['arka']),('arka',(os_>=.5)&D['arka']),('yan',os_<.5)]
        if t=='GC':G=[(q,z==q) for q in('yan','çapraz','ön')]
        for g,m in G:print(f'   {t:7}{g:7}',' '.join(f'{a} {np.nanmean(np.abs(wr(p-y))[m,i]):.1f}→½ {np.nanmean(np.abs(wr(p+d/2-y))[m,i]):.1f} tam {np.nanmean(np.abs(wr(p+d-y))[m,i]):.1f} |' for i,a in enumerate(A4)))
for ad,ws,wa in(('yalnız Sync',1,0),('avatar+Sync',1,1),('avatar+Sync×.3',.3,1),('yalnız avatar',0,1)):
    d=np.zeros_like(ps);yr=rs(ps,ys);Xs=Fe(xs,ps,os_);Xa=Fe(ea[0],ea[1],ea[3]);ya=rs(ea[1],ea[2])
    def kur(b):
        L=[(Xs[b],yr[b],ws)]*(ws>0)+[(Xa,ya,wa)]*(wa>0);return egit(np.vstack([l[0] for l in L]),np.vstack([l[1] for l in L]),np.concatenate([np.full(len(l[0]),float(l[2])) for l in L]))
    if ws:
        for i in range(5):te=np.isin(ss,ks[i::5]);d[te]=hz(kur(~te),Xs[te])
    m=kur(np.ones(len(xs),bool))
    if not ws:d=hz(m,Xs)
    rap(ad,{'sync':(ps,ys,d),'avatar':(et[1],et[2],hz(m,Fe(et[0],et[1],et[3]))),'GC':(eg[1],eg[2],hz(m,Fe(eg[0],eg[1],eg[3])))})
