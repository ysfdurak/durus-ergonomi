# 3B gerçek duruş: her kare, her kamera için ÖTEKİ kameralardan hesaplanan noktalar
from ort import *
import pickle,sys,warnings;warnings.filterwarnings('ignore')
GV=[0,1,12,13]
def dusey(z):return z['u1'] # ayak->omuz ortancası; aşağıda dik ayak düzlemiyle denetlenir
def is_(z):
    s=z['s'];sec=list(z['sec']);R,T,f,k=z['R'],z['T'],z['f'],z['k'];out=[];rap=[]
    for t,c,e in z['E']:
        KD={kk:kare(s,kk,e[kk]) for kk in e if KAM.index(kk) in sec}
        if len(KD)<3:continue
        kr=sorted(set().union(*KD.values()));lag={}
        def al(kr,lag):
            P,_,S=topla(s,e,kr,lag);return P[:,sec],S[:,sec]
        ince=kr[::max(1,len(kr)//250)];acik=set(range(len(sec)));son={}
        for tur in range(3):
            for ci,j in enumerate(sec):
                if KAM[j] not in e:acik.discard(ci);continue
                P,S=al(ince,lag);o=[q for q in range(len(sec)) if q!=ci and (q in acik)]
                m=(S[:,o]>=0).sum(1)>=2
                if m.sum()<15:son[ci]=(99,0,0);continue
                X,_=ucgen(P[m][:,o],R[o],T[o],f,k);kk=np.array(ince)[m];en=None
                Y=izdus(np.einsum('ij,npj->npi',R[ci],X)+T[ci],f,k)
                for L in (range(-30,31,3) if tur==0 else range(lag.get(KAM[j],0)-4,lag.get(KAM[j],0)+5)):
                    q=[KD[KAM[j]].get(a+L) for a in kk];g=[i for i,a in enumerate(q) if a is not None]
                    if len(g)<10:continue
                    pp=np.array([px(q[i]) for i in g]);sg=saglam(pp)
                    if sg.sum()<10:continue
                    r=np.median(np.linalg.norm(pp[sg]-Y[np.array(g)[sg]],axis=-1))
                    if en is None or r<en[0]-.02:en=(r,L,int(sg.sum()))
                if en:son[ci]=en;lag[KAM[j]]=en[1]
            if tur==1:acik={q for q in acik if son.get(q,(99,))[0]<14}
        if len(acik)<3:rap.append((t,'atıldı',{KAM[sec[q]]:(round(float(v[0]),1),v[1]) for q,v in son.items()}));continue
        rap.append((t,{KAM[sec[q]]:(round(float(v[0]),1),v[1]) for q,v in son.items()}))
        kr=kr[::6];P,S=al(kr,lag);ks=[q for q in range(len(sec)) if q not in acik];P[:,ks]=np.nan;S[:,ks]=-1
        m=(S>=0).sum(1)>=3;P,S,kk=P[m],S[m],np.array(kr)[m]
        if not len(P):continue
        XT,eT=ucgen(P,R,T,f,k,sig=10.)
        for ci in range(len(sec)):
            v=S[:,ci]>=0;v&=(S>=0).sum(1)>=4  # ötekilerden en az 3
            if v.sum()==0:continue
            o=[q for q in range(len(sec)) if q!=ci];Xo,eo=ucgen(P[v][:,o],R[o],T[o],f,k,sig=10.)
            out.append(dict(s=s,t=t,c=sec[ci],kr=kk[v],j=S[v,ci],X=Xo.astype(np.float32),XT=XT[v].astype(np.float32),e=np.nanmean(eo,1).astype(np.float32),own=eT[v,ci].astype(np.float32),nk=(S[v]>=0).sum(1)))
    print(s,sum(len(o['kr']) for o in out),rap,flush=True);return out
if __name__=='__main__':
    K=pickle.load(open('kal2.pkl','rb'))
    if len(sys.argv)>1:K=[z for z in K if z['s'] in sys.argv[1:]]
    from multiprocessing import Pool
    with Pool(2) as p:o=sum(p.imap_unordered(is_,K,1),[])
    pickle.dump(o,open('ger.pkl','wb'))
