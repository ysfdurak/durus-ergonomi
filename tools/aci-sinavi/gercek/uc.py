# iki yön → 3B gerçek duruş. Çıktı: gercek.json {v_kr:{on:'L'|'R', P:{i:[x,y,z]}, r:hata}}
import json,sys,numpy as np
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
J=[0,7,8,11,12,13,14,15,16,23,24,25,26,27,28];ix={j:i for i,j in enumerate(J)}
KEM=[((11,12),'omuz'),((23,24),'kalca'),((7,8),'kulak'),((0,7),'yuz'),((0,8),'yuz'),((11,23),'govde'),((12,24),'govde'),((11,13),'ust'),((12,14),'ust'),((13,15),'on'),((14,16),'on'),((23,25),'uyluk'),((24,26),'uyluk'),((25,27),'baldir'),((26,28),'baldir')]
AD=sorted({k for _,k in KEM});SIG=dict(omuz=.10,kalca=.05,kulak=.06,yuz=.06,govde=.05,ust=.05,on=.05,uyluk=.05,baldir=.05)
KIP='AB'
def pan(m,w,h):
    # A ile aynalı B'nin ortası, görünürlük ağırlığıyla
    A=np.array(m['A']['L']);B=np.array(m['B']['L']) if m.get('B') else A
    if KIP=='A':B=A
    if KIP=='B':A=B
    p=(A[:,:2]+B[:,:2])/2*[w,h];d=np.hypot(*((A[:,:2]-B[:,:2])*[w,h]).T);return p[J],((A[:,2]+B[:,2])/2)[J],d[J]
def coz(v,K,O,ayr=False):
    fr={}
    for k in K:
        if k['v']==v and O.get(k['ad'],{}).get('A'):fr.setdefault(k['kr'],{})[k['pan']]=k
    fr={f:d for f,d in fr.items() if len(d)==2}
    # hangi panel önden: adres karelerinde omuz genişliği büyük olan
    or_=lambda k:(lambda p:abs(p[ix[23],0]-p[ix[24],0])/np.hypot(*((p[ix[11]]+p[ix[12]]-p[ix[23]]-p[ix[24]])/2)))(pan(O[k['ad']],k['w'],k['h'])[0])
    ilk=sorted(fr)[:3];on='L' if np.mean([or_(fr[f]['L']) for f in ilk])>np.mean([or_(fr[f]['R']) for f in ilk]) else 'R';ya='R' if on=='L' else 'L'
    F=sorted(fr);U=[pan(O[fr[f][on]['ad']],fr[f][on]['w'],fr[f][on]['h']) for f in F];S=[pan(O[fr[f][ya]['ad']],fr[f][ya]['w'],fr[f][ya]['h']) for f in F]
    gv=lambda p:np.hypot(*((p[ix[11]]+p[ix[12]]-p[ix[23]]-p[ix[24]])/2))
    # ölçek: boy (kulak→bilek) oranı
    boy=lambda p:p[[ix[27],ix[28]],1].mean()-p[[ix[7],ix[8]],1].mean()
    a0=np.median([boy(s[0])/boy(u[0]) for s,u in zip(S,U)]);b=np.median([boy(u[0]) for u in U])/2.9
    U=[(p/b,g,d/b) for p,g,d in U];S=[(p/b,g,d/b) for p,g,d in S]
    n=len(F);nj=len(J);yy=[np.array([24*0+ix[23],ix[24]])]*n
    sgn=1 # yandan +u = ön kameraya doğru (−z); ters çekimde işaret değişir
    def yuzon(s,p):return p[ix[0],0]-p[[ix[7],ix[8]],0].mean()
    sgn=1 if np.median([yuzon(None,s[0]) for s in S[:4]])>0 else -1
    nP=n*nj*3;x0=np.zeros(nP+n*4+3+len(AD))
    P0=np.zeros((n,nj,3))
    for i in range(n):
        u=U[i][0];s=S[i][0]/a0;P0[i,:,0]=u[:,0]-u[[ix[23],ix[24]],0].mean();P0[i,:,1]=u[:,1];z=-sgn*(s[:,0]-s[[ix[23],ix[24]],0].mean());P0[i,:,2]=z
        x0[nP+4*i:nP+4*i+4]=[u[[ix[23],ix[24]],0].mean(),0,s[[ix[23],ix[24]],0].mean()*a0,np.median(S[i][0][:,1]-a0*u[:,1])]
    x0[:nP]=P0.ravel();q=nP+4*n;x0[q:q+3]=[a0,0,0]
    for k,a in enumerate(AD):x0[q+3+k]=np.median([np.linalg.norm(P0[i,ix[e]]-P0[i,ix[g]]) for (e,g),t in KEM if t==a for i in range(n)])
    wu=np.array([np.clip(U[i][1],.1,1)**2/np.hypot(.03,U[i][2]) for i in range(n)]);ws=np.array([np.clip(S[i][1],.1,1)**2/np.hypot(.03,S[i][2]) for i in range(n)])
    UU=np.array([p for p,_,_ in U]);SS=np.array([p for p,_,_ in S]);KA=np.array([[ix[e],ix[g]] for (e,g),_ in KEM]);KL=np.array([AD.index(t) for _,t in KEM]);KS=np.array([SIG[t] for _,t in KEM])
    def f(x):
        P=x[:nP].reshape(n,nj,3);T=x[nP:q].reshape(n,4);a,psi,pit=x[q:q+3];L=x[q+3:]
        ru=(P[...,0]+T[:,None,0]-UU[...,0])*wu;rv=(P[...,1]+T[:,None,1]-UU[...,1])*wu
        yan=-sgn*P[...,2]*np.cos(psi)+P[...,0]*np.sin(psi);der=P[...,0]*np.cos(psi)
        r1=(a*yan+T[:,None,2]-SS[...,0])*ws;r2=(a*(P[...,1]+pit*der)+T[:,None,3]-SS[...,1])*ws
        d=np.linalg.norm(P[:,KA[:,0]]-P[:,KA[:,1]],axis=2);rk=(d/L[KL]-1)/KS
        return np.concatenate([np.concatenate([z.ravel() for z in(ru,rv,r1,r2)]),rk.ravel()*1.5,[psi/.12,pit/.08,(L[AD.index('omuz')]/.72-1)/.12,(L[AD.index('kalca')]/.42-1)/.15],T[:,1]*5])
    m=len(f(x0));sp=lil_matrix((m,len(x0)),dtype=int);r=np.arange(n*nj)
    for t in range(4):
        for c in range(3):sp[t*n*nj+r,r*3+c]=1
        for c in range(4):sp[t*n*nj+r,nP+4*(r//nj)+c]=1
        sp[t*n*nj:(t+1)*n*nj,q:q+3]=1
    o=4*n*nj
    for i in range(n):
        for k,(a,g) in enumerate(KA):
            for c in range(3):sp[o+i*len(KA)+k,(i*nj+a)*3+c]=1;sp[o+i*len(KA)+k,(i*nj+g)*3+c]=1
            sp[o+i*len(KA)+k,q+3+KL[k]]=1
    sp[o+n*len(KA):,q:]=1
    for i in range(n):sp[m-n+i,nP+4*i+1]=1
    R=least_squares(f,x0,jac_sparsity=sp,loss='soft_l1',f_scale=1.5,x_scale='jac',max_nfev=300);x=R.x;P=x[:nP].reshape(n,nj,3);rr=f(x)
    res=np.sqrt((rr[:4*n*nj].reshape(4,n,nj)/np.array([wu,wu,ws,ws]))**2).mean(axis=(0,2))
    return {f'{v}_{F[i]}':dict(on=on,on_ad=fr[F[i]][on]['ad'],yan_ad=fr[F[i]][ya]['ad'],r=float(res[i]),P={str(j):[float(t) for t in P[i,k]] for j,k in ix.items()}) for i in range(n)},dict(psi=np.degrees(x[q+1]),pit=x[q+2],a=x[q],n=n,sgn=sgn,**{a:round(float(x[q+3+k]),2) for k,a in enumerate(AD)})
if __name__=='__main__':
    K=json.load(open('l.json'));O=json.load(open('oc0.json'))
    for KIP,dos in(('AB','gercek.json'),('A','gercekA.json'),('B','gercekB.json')):
        G={}
        for v in dict.fromkeys(k['v'] for k in K):
            try:
                g,i=coz(v,K,O);G.update(g)
                if KIP=='AB':print(v,{a:round(float(b),2) for a,b in i.items() if a in('psi','pit','a','n','sgn','omuz','kalca')},'hata',round(float(np.mean([x['r'] for x in g.values()])),3),flush=True)
            except Exception as e:print(v,'olmadı',repr(e)[:150])
        json.dump(G,open(dos,'w'))
