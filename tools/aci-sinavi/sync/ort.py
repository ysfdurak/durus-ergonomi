import json,re,collections,numpy as np
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix
from scipy.spatial.transform import Rotation as Ro
B=json.load(open('dizin.json'))['N'];I=np.fromfile('N.i32',np.int32).reshape(-1,2)
N=np.memmap('N.f32',np.float32,'r').reshape(-1,22,3);W=np.memmap('W.f32',np.float32,'r').reshape(-1,22,3)
bas=np.searchsorted(I[:,0],np.arange(len(B)+1))
KAM=['c1','c2','c3','c4','c5']
D=collections.defaultdict(dict)
for i,b in enumerate(B):D[b[1],b[0]].setdefault(b[3],[b[2],b[4],[]])[2].append(i)
SUB=sorted({b[1] for b in B if b[1]!='s1'},key=lambda s:int(s[1:]))
sayi=lambda f:int(re.match(r'G\w(\d+)',f)[1])%10000
MD={}
for _b in open('/home/claude/veri/SyncMMH/data/metadata.txt').read().split('\n\n'):
    _l=[x for x in _b.strip().split('\n') if x]
    if _l:MD[_l[0].split('_',1)[1]]=np.array([[int(z) for z in x.split('/')] for x in _l[1:]])
def md(s,k,f,t):return MD.get(f'{k}-{s}-{t}-{f}')
def esles(s,siniflar=(5,)):
    """aynı kaydın beş kameradaki dosyaları: aynı görev ve metadata'daki deneme başlangıçları en yakın olan"""
    o=[];kul=set()
    for r in('c3','c2','c4','c1','c5'):
        for f,(t,c,bl) in D.get((s,r),{}).items():
            if c not in siniflar or (r,f) in kul:continue
            a=md(s,r,f,t);e={r:f};kul.add((r,f))
            if a is None:continue
            for k in KAM:
                if k==r:continue
                en=None
                for g,(t2,c2,b2) in D.get((s,k),{}).items():
                    if t2!=t or c2!=c or (k,g) in kul:continue
                    b=md(s,k,g,t)
                    if b is None:continue
                    q=np.median([np.abs(b[:,0]-x).min() for x in a[:,0]])+np.median([np.abs(b[:,1]-x).min() for x in a[:,1]])
                    if en is None or q<en[0]:en=(q,g)
                if en and en[0]<(40 if len(a)>4 else 120):e[k]=en[1];kul.add((k,en[1]))
            o.append((t,c,e))
    return o
def saglam(p):
    """p (...,22,2) piksel: takip çöpünü eler (rafın arkasında kalan kişide iskelet başka yere oturuyor)"""
    om=p[...,:2,1].mean(-1);ka=p[...,12:14,1].mean(-1);di=p[...,14:16,1].mean(-1);bi=p[...,16:18,1].mean(-1);pa=p[...,18:22,1].mean(-1)
    alt=bi-ka;g=np.linalg.norm(p[...,:2,:].mean(-2)-p[...,12:14,:].mean(-2),axis=-1);bd=np.linalg.norm(p[...,14:16,:]-p[...,16:18,:],axis=-1).mean(-1);ud=np.linalg.norm(p[...,14:16,:]-p[...,12:14,:],axis=-1).mean(-1)
    return (pa>bi-8)&(bi>di+20)&(bi-om>90)&(alt>40)&(bd>45)&(bi>-20)&(np.abs(p[...,18:22,1]-bi[...,None]).max(-1)<70)&(om<ka+60)&(g>40)&(ud<220)
def kare(s,k,f):
    """dosyanın bütün kareleri: {kare: satır}"""
    r={}
    for i in D[s,k][f][2]:
        for j in range(bas[i],bas[i+1]):r[int(I[j,1])]=j
    return r
PX=np.array([1920,1080.])
px=lambda j:(np.asarray(N[j][...,:2],float)-.5)*PX
def izdus(Y,f,k):
    q=np.hypot(Y[...,0],Y[...,1])+1e-9;t=np.arctan2(q,Y[...,2]);r=f*t*(1+k*t*t);return Y[...,:2]*(r/q)[...,None]
def isin(p,f,k):
    r=np.hypot(p[...,0],p[...,1])+1e-9;t=r/f
    for _ in range(6):t=r/f/(1+k*t*t)
    return np.concatenate([p*(np.sin(t)/r)[...,None],np.cos(t)[...,None]],-1)
F0=715.;K0=-.65
def ucgen(P,R,T,f,k,w=None,it=6,sig=12.):
    """P (n,c,22,2) nan'lı -> X (n,22,3) kamera1 düzleminde, artık (n,c,22) piksel. Gürbüz ışın kesişimi."""
    d=isin(np.nan_to_num(P),f,k);d=np.einsum('cji,ncpj->ncpi',R,d);C=-np.einsum('cji,cj->ci',R,T)
    var=~np.isnan(P[...,0]);w=var.astype(float) if w is None else w*var;w0=w
    M=np.eye(3)-d[...,None]*d[...,None,:];X=None
    for _ in range(it):
        A=np.einsum('ncp,ncpij->npij',w,M)+1e-9*np.eye(3);b=np.einsum('ncp,ncpij,cj->npi',w,M,C);X=np.linalg.solve(A,b[...,None])[...,0]
        Y=np.einsum('cij,npj->ncpi',R,X)+T[None,:,None];e=np.linalg.norm(izdus(Y,f,k)-np.nan_to_num(P),axis=-1);e=np.where(var,e,np.nan);dz=np.maximum(Y[...,2],.3)
        w=w0*np.nan_to_num(1/(1+(e/sig)**2)/dz**2)
    return X,e
def kalibre(px_,W_,nf,ilk=None,cap=0):
    """px_ (n,c,22,2) nan'lı, W_ (n,c,22,3)"""
    n,c=px_.shape[:2];var=~np.isnan(px_[...,0,0])
    if ilk is None:
        R=[None]*c;T=[None]*c;R[cap]=np.eye(3);T[cap]=np.zeros(3)
        def kok(j):
            p=px_[:,j];q=W_[:,j];s=np.sqrt(np.nanvar(p,1).sum(-1)/np.nanvar(q[...,:2],1).sum(-1));h=p[:,12:14].mean(1);return isin(h,F0,K0)*(F0/s)[:,None]
        h1=kok(cap)
        for j in range(c):
            if j==cap:continue
            m=var[:,cap]&var[:,j];a=W_[m,cap].reshape(-1,3);b=W_[m,j].reshape(-1,3);w=np.ones(len(a))
            for _ in range(8):
                u,_,v=np.linalg.svd((a*w[:,None]).T@b);S=np.diag([1,1,np.linalg.det(v.T@u.T)]);Rj=v.T@S@u.T;w=1/(1+(np.linalg.norm(a@Rj.T-b,axis=1)/.1)**2)
            R[j]=Rj;T[j]=np.nanmedian(kok(j)[m]-h1[m]@Rj.T,0)
        R=np.array(R);T=np.array(T);f,k=F0,K0
    else:R,T,f,k=ilk
    sig=25.
    for tur in range(2):
        X,e=ucgen(px_,R,T,f,k,sig=40. if tur==0 else 15.)
        idx=np.argwhere(var[:,:,None]&np.ones(22,bool));ni,ci,pi=idx.T;obs=px_[ni,ci,pi];nP=n*66
        x0=np.r_[X.ravel(),np.c_[Ro.from_matrix(R).as_rotvec(),T].ravel(),np.log(f/F0),k]
        def ff(x):
            X=x[:nP].reshape(n,22,3);q=x[nP:nP+6*c].reshape(c,6);RR=Ro.from_rotvec(q[:,:3]).as_matrix();Y=np.einsum('mij,mj->mi',RR[ci],X[ni,pi])+q[ci,3:]
            r=(izdus(Y,F0*np.exp(x[-2]),x[-1])-obs)/12.;g=np.linalg.norm(X[:,:2].mean(1)-X[:,12:14].mean(1),axis=1).mean()
            return np.r_[r.ravel(),x[nP+6*cap:nP+6*cap+6]*100,(g-.5)*100,x[-2]*1e5,(x[-1]-K0)*1e5]
        m=len(idx);row=np.arange(m)
        rr=[];cc=[]
        for a in range(2):
            for b in range(3):rr.append(2*row+a);cc.append((ni*22+pi)*3+b)
            for b in range(6):rr.append(2*row+a);cc.append(nP+ci*6+b)
            for b in range(2):rr.append(2*row+a);cc.append(np.full(m,nP+6*c+b))
        for b in range(6):rr.append([2*m+b]);cc.append([nP+6*cap+b])
        g_=np.array([f_*66+p*3+b for f_ in range(n) for p in(0,1,12,13) for b in range(3)]);rr.append(np.full(len(g_),2*m+6));cc.append(g_);rr.append([2*m+7,2*m+8]);cc.append([len(x0)-2,len(x0)-1])
        rr=np.concatenate(rr);cc=np.concatenate(cc);sp=coo_matrix((np.ones(len(rr)),(rr,cc)),shape=(2*m+9,len(x0)))
        s=least_squares(ff,x0,jac_sparsity=sp,loss='soft_l1',f_scale=1.,x_scale='jac',max_nfev=40)
        x=s.x;q=x[nP:nP+6*c].reshape(c,6);R=Ro.from_rotvec(q[:,:3]).as_matrix();T=q[:,3:].copy();f=F0*np.exp(x[-2]);k=x[-1]
    return R,T,f,k,s.cost
def topla(s,e,kr,lag=None):
    lag=lag or {}
    P=np.full((len(kr),5,22,2),np.nan);Q=np.full((len(kr),5,22,3),np.nan);S=np.full((len(kr),5),-1)
    for ci,k in enumerate(KAM):
        if k not in e:continue
        K=kare(s,k,e[k])
        for i,a in enumerate(kr):
            j=K.get(a+lag.get(k,0))
            if j is not None:
                q=px(j)
                if saglam(q):P[i,ci]=q;Q[i,ci]=W[j];S[i,ci]=j
    return P,Q,S
