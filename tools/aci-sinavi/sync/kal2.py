from ort import *
import time,sys,pickle,warnings;warnings.filterwarnings('ignore')
SAB=[z for z in pickle.load(open('kal.pkl','rb')) if z['s'] in('s4',)]
def is_(s):
    try:
        t=time.time();E=[x for x in esles(s) if len(x[2])>=3];Ps=[];Qs=[]
        for t_,c,e in E:
            kr=sorted(set().union(*[kare(s,k,f) for k,f in e.items()]));P,Q,S=topla(s,e,kr[::max(1,len(kr)//400)]);v=S>=0;m=v.sum(1)>=min(4,len(e));P,Q=P[m],Q[m];h=max(1,-(-len(P)//24))
            if len(P):Ps.append(P[::h]);Qs.append(Q[::h])
        P=np.concatenate(Ps);Q=np.concatenate(Qs);v=~np.isnan(P[...,0,0]);sec=np.where(v.sum(0)>=12)[0];P=P[:,sec];Q=Q[:,sec];v=v[:,sec];m=v.sum(1)>=3;P,Q,v=P[m],Q[m],v[m]
        r=np.random.RandomState(0).permutation(len(P))[:80];P,Q,v=P[r],Q[r],v[r]
        cap=int(np.argmin([-min((v[:,a]&v[:,b]).sum() for b in range(len(sec)) if b!=a) for a in range(len(sec))]))
        en=None
        for ad,ilk in [('w',None)]+[(z['s'],z) for z in SAB]:
            if ilk is not None:
                Rs=np.array([ilk['R'][list(ilk['sec']).index(q)] for q in sec]);Ts=np.array([ilk['T'][list(ilk['sec']).index(q)] for q in sec]);R0,T0=Rs[cap],Ts[cap]
                Ts=Ts-np.einsum('cij,jk,k->ci',Rs,R0.T,T0);Rs=Rs@R0.T;ilk=(Rs,Ts,F0,K0)
            z=kalibre(P,Q,0,ilk,cap=cap)
            if en is None or z[4]<en[1][4]:en=(ad,z)
        R,T,f,k,_=en[1];X,e=ucgen(P,R,T,f,k);C=-np.einsum('cji,cj->ci',R,T)
        # düşey: ayak bileği→omuz (dik karelerin ortancası) ve kamera merkezlerinin düzlemi
        g=X[:,:2].mean(1)-X[:,16:18].mean(1);b=np.linalg.norm(g,axis=1);u1=np.median(g[b>np.percentile(b,60)]/b[b>np.percentile(b,60)][:,None],0);u1/=np.linalg.norm(u1)
        u2=np.linalg.svd(C-C.mean(0))[2][2];u2*=np.sign(u2@u1)
        o=dict(s=s,E=E,sec=sec,R=R,T=T,f=f,k=k,u1=u1,u2=u2,e=np.nanmedian(e,axis=(0,2)))
        print(s,en[0],'n',len(P),'kam',sec.tolist(),'f %.0f k %.2f'%(f,k),'artık',o['e'].round(1),'uzaklık',np.linalg.norm(C-np.median(X[:,12:14].mean(1),0),axis=1).round(2),'düşey farkı %.1f°'%np.degrees(np.arccos(u1@u2)),round(time.time()-t),'sn','maliyet %.0f'%(_/P[...,0].size*1e3),flush=True);return o
    except Exception as x:print(s,'olmadı',repr(x)[:200],flush=True)
from multiprocessing import Pool
if __name__=='__main__':
    with Pool(2) as p:pickle.dump([x for x in p.imap_unordered(is_,SUB,1) if x],open('kal2.pkl','wb'))
