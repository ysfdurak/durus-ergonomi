import numpy as np
D=dict(np.load('/home/claude/sy/oz.npz'));AD=['trunk','side','twist','ua','abd','la','kn'];r=np.random.RandomState(0)
# kişi başına en çok 4000 örnek
ix=np.concatenate([r.permutation(np.where(D['s']==s)[0])[:4000] for s in np.unique(D['s'])]);D={k:v[ix] for k,v in D.items()}
x,y,f,s=D['x'],D['y'],D['f'],D['s'];wr=lambda a:(a+180)%360-180
Y=y.copy()
for i in(0,3,4,5,6):Y[:,i]=wr(y[:,i]-f[:,i])
Y[:,3]=np.clip(Y[:,3],-60,60)
def egit(X,Y,h=32,al=1e-3,ep=30,tohum=0,W=None,lr0=4e-3):
    r=np.random.RandomState(tohum);mu,sd=X.mean(0),np.maximum(X.std(0),.03);x=(X-mu)/sd;y=Y/15;n,d=x.shape;c=y.shape[1];K=np.ones(n) if W is None else W
    P=[r.randn(d,h)*np.sqrt(2/d),np.zeros(h),r.randn(h,c)*np.sqrt(1/h),np.zeros(c)];M=[0*p for p in P];V=[0*p for p in P];t=0;top=ep*(n//256+1)
    for e in range(ep):
        o=r.permutation(n)
        for a in range(0,n,256):
            q=o[a:a+256];xx=x[q];z=xx@P[0]+P[1];u=np.maximum(0,z);g=np.clip(u@P[2]+P[3]-y[q],-1,1)*K[q][:,None]/K[q].sum()
            b=(g@P[2].T)*(z>0);G=[xx.T@b,b.sum(0),u.T@g,g.sum(0)];t+=1;lr=lr0*.5*(1+np.cos(np.pi*t/top))
            for k in range(4):M[k]=.9*M[k]+.1*G[k];V[k]=.999*V[k]+.001*G[k]**2;P[k]=P[k]-lr*(M[k]/(1-.9**t)/(np.sqrt(V[k]/(1-.999**t))+1e-8)+(al*10*P[k] if k%2==0 else 0))
    return P,mu,sd
def tah(m,X):P,mu,sd=m;return (np.maximum(0,(X-mu)/sd@P[0]+P[1])@P[2]+P[3])*15
if __name__=='__main__':
    ks=np.unique(s);r.shuffle(ks);p=np.zeros_like(Y)
    for i in range(5):
        te=np.isin(s,ks[i::5]);p[te]=tah(egit(x[~te],Y[~te]),x[te])
    for i in(0,3,4,5,6):p[:,i]=p[:,i]+f[:,i]
    o=D['oran'];er=lambda a,i:np.abs(wr(a[:,i]-y[:,i]))
    for ad,m in(('ön',(o>=.5)&~D['arka']),('arka',(o>=.5)&D['arka']),('ara',(o<.5)&(o>=.25)),('yan',o<.25)):
        print(ad,m.sum(),{a:(round(float(er(f,i)[m].mean()),1),'->',round(float(er(p,i)[m].mean()),1),'sıfır',round(float(np.abs(y[m,i]-np.median(y[m,i])).mean()),1),'r',round(float(np.corrcoef(p[m,i],y[m,i])[0,1]),2)) for i,a in enumerate(AD)})
    b=np.abs(y[:,2])>=15;print('dönme≥15 yakalama/boşuna (ağ≥12):',(np.abs(p[b,2])>=12).mean().round(2),(np.abs(p[np.abs(y[:,2])<7.5,2])>=12).mean().round(3),'formül≥20:',(np.abs(f[b,2])>=20).mean().round(2),(np.abs(f[np.abs(y[:,2])<7.5,2])>=20).mean().round(3))
