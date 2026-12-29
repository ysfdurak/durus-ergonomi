import json,numpy as np;from scipy.optimize import least_squares
import uc;J,ix,KEM,AD,SIG=uc.J,uc.ix,uc.KEM,uc.AD,uc.SIG
K=json.load(open('ld.json'));O=json.load(open('oc_d.json'))
def coz(v):
    F=[k for k in K if k['v']==v and O[k['ad']].get('A') and O[k['ad']].get('B')];U=[uc.pan(O[k['ad']],k['w'],k['h']) for k in F];n=len(F);nj=len(J)
    b=np.median([np.hypot(*((p[ix[11]]+p[ix[12]]-p[ix[23]]-p[ix[24]])/2)) for p,_,_ in U]);PX=np.array([p for p,_,_ in U])/b;w=np.array([np.clip(g,.1,1)**2/np.hypot(.04,d/b) for _,g,d in U])
    en=None
    for yon in(1,-1):
        th0=yon*np.linspace(0,2*np.pi,n) if v!='SVl' and v!='Lai' and v!='tHM' else yon*np.array([k['n'] for k in F])/19*2*np.pi
        P0=np.zeros((nj,3));c0=np.array([p[[ix[23],ix[24]]].mean(0) for p in PX]);P0[:,1]=np.median(PX[:,:,1]-c0[:,None,1],0)
        A=np.c_[np.cos(th0),np.sin(th0)];R=np.linalg.lstsq(A,PX[:,:,0]-c0[:,None,0],rcond=None)[0];P0[:,0]=R[0];P0[:,2]=R[1]
        x0=np.r_[P0.ravel(),th0,c0.ravel(),0]
        def f(x):
            P=x[:nj*3].reshape(nj,3);th=x[nj*3:nj*3+n];c=x[nj*3+n:nj*3+3*n].reshape(n,2);pit=x[-1]
            X=P[:,0]*np.cos(th)[:,None]+P[:,2]*np.sin(th)[:,None];Z=-P[:,0]*np.sin(th)[:,None]+P[:,2]*np.cos(th)[:,None]
            L={a:[] for a in AD}
            for (e,g),t in KEM:L[t].append(np.linalg.norm(P[ix[e]]-P[ix[g]]))
            sim=[(l[0]/l[1]-1)/.06 for l in L.values() if len(l)==2]
            return np.r_[((X+c[:,None,0]-PX[...,0])*w).ravel(),((P[:,1]+pit*Z+c[:,None,1]-PX[...,1])*w).ravel(),sim,(th-th0)/.4]
        r=least_squares(f,x0,loss='soft_l1',f_scale=1.5,max_nfev=300)
        if en is None or r.cost<en[0]:en=(r.cost,yon,r.x)
    x=en[2];P=x[:nj*3].reshape(nj,3);return F,P,x[nj*3:nj*3+n],en,x[-1]
G={}
for KIP in('AB','A','B'):
    uc.KIP=KIP
    for v in dict.fromkeys(k['v'] for k in K):
        F,P,th,en,pit=coz(v)
        # işaret denetimi: z kameradan uzağa artı; ön kare yüzü kameraya (burun z < kulak z) olmalı
        z=P[:,2];ters=z[ix[0]]>z[[ix[7],ix[8]]].mean()
        if ters:P=P*[1,1,-1]
        for k in F:G.setdefault(k['ad'],{})[KIP]={str(j):[float(P[i,0]),float(P[i,1]),float(P[i,2])] for j,i in ix.items()}
        print(KIP,v,len(F),'maliyet %.0f'%en[0],'yön',en[1],'eğim %.2f'%pit,'TERS' if ters else '','kalça %.2f omuz %.2f'%(np.linalg.norm(P[ix[23]]-P[ix[24]]),np.linalg.norm(P[ix[11]]-P[ix[12]])))
json.dump(G,open('gercek_d.json','w'))
