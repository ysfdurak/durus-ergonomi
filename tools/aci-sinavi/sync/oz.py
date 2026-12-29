# her örnek: 48 öznitelik (yüzsüz 16 nokta) + gerçek açılar + formülün açıları + 2B
import pickle,json,numpy as np
from ort import W,px
K={z['s']:z for z in pickle.load(open('kal2.pkl','rb'))};G=pickle.load(open('ger.pkl','rb'))
un=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9);dt=lambda a,b:(a*b).sum(-1);dg=np.degrees
# SyncMMH sırası -> 11,12,13,14,15,16,19,20,23,24,25,26,27,28,31,32
SEC=[0,1,2,3,4,5,8,9,12,13,14,15,16,17,20,21]
def acilar(P,up,sag=True):
    """P (n,22,3), up (3) ya da (n,3). sağ kol ve bacak ölçülür; işaretler sağ kişiye göre"""
    up=np.broadcast_to(up,(len(P),3));sh=(P[:,0]+P[:,1])/2;hp=(P[:,12]+P[:,13])/2;t=sh-hp;tu=un(t);lat=P[:,13]-P[:,12];ham=lat;lat=un(lat-dt(lat,up)[:,None]*up)
    fwd=un(np.cross(up,lat));ant=un(np.cross(tu,lat));o={}
    o['trunk']=dg(np.arctan2(dt(t,fwd),dt(t,up)));o['side']=dg(np.arcsin(np.clip(dt(tu,lat),-1,1)))
    dik=lambda a:un(a-dt(a,tu)[:,None]*tu);kl=dik(ham);om=dik(P[:,1]-P[:,0]);o['twist']=dg(np.arctan2(dt(np.cross(kl,om),tu),dt(kl,om)))
    u=P[:,3]-P[:,1];o['ua']=dg(np.arctan2(dt(u,ant),-dt(u,tu)));dis=un(P[:,1]-P[:,0]);o['abd']=dg(np.arcsin(np.clip(dt(un(u),dis),-1,1)))
    ic=lambda a,b,c:180-dg(np.arccos(np.clip(dt(un(P[:,a]-P[:,b]),un(P[:,c]-P[:,b])),-1,1)));o['la']=ic(1,3,5);o['kn']=ic(13,15,17)
    return o
AYNA=[1,0,3,2,5,4,7,6,9,8,11,10,13,12,15,14,17,16,19,18,21,20]
def ozn(P,up,ek=None):
    up=np.broadcast_to(up,(len(P),3));hp=(P[:,12]+P[:,13])/2;g=(P[:,0]+P[:,1])/2-hp;t=np.linalg.norm(g,axis=1);la=P[:,13]-P[:,12];la=un(la-dt(la,up)[:,None]*up);fw=np.cross(up,la)
    v=(P[:,SEC]-hp[:,None])/t[:,None,None];return np.stack([(v*la[:,None]).sum(-1),(v*up[:,None]).sum(-1),(v*fw[:,None]).sum(-1)],-1).reshape(len(P),48)
Q=dict(x=[],y=[],f=[],s=[],c=[],arka=[],oran=[],h=[],e=[],kis=[],yan=[],y2=[],b=[],rec=[]);AD=['trunk','side','twist','ua','abd','la','kn']
for r,g in enumerate(G):
    z=K[g['s']];X=g['X'].astype(float);XT=g['XT'].astype(float);ci=list(z['sec']).index(g['c']);up=z['u1']
    if np.degrees(np.arccos(np.clip(z['u1']@z['u2'],-1,1)))<6:up=un(z['u1']+z['u2'])
    g['e']=np.nanmean(g['e'][:,[0,1,2,3,12,13,14,15]],1)
    w=np.asarray(W[g['j']],float);p=px(g['j'])
    # kaliteli mi: ötekilerin çözümü ile hepsininki yakın mı, iki yan boylar tutarlı mı
    gb=np.linalg.norm((X[:,0]+X[:,1]-X[:,12]-X[:,13])/2,axis=1);om=np.linalg.norm(X[:,0]-X[:,1],axis=1);ka=np.linalg.norm(X[:,12]-X[:,13],axis=1)
    med=lambda a:np.abs(a/np.median(a)-1)
    y=acilar(X,up);yT=acilar(XT,up);fk=np.maximum(np.abs(y['twist']-yT['twist']),np.abs(y['side']-yT['side']))
    iyi=(med(gb)<.15)&(med(om)<.2)&(med(ka)<.3)&(g['e']<14)&(fk<8)&(np.abs(y['twist'])<70)&(np.abs(y['side'])<60)
    oran=np.abs(p[:,0,0]-p[:,1,0])/np.linalg.norm(p[:,:2].mean(1)-p[:,12:14].mean(1),axis=1);ark=p[:,0,0]<p[:,1,0]
    for ayna in(0,1):
        if ayna:
            m=np.array([-1,1,1.]);n=np.array([1,1,1.]);ww=w[:,AYNA]*m;XX=X[:,AYNA]*m;uu=up*m
        else:ww,XX,uu=w,X,up
        a=acilar(XX,uu);f=acilar(ww,np.array([0,-1,0.]));
        pp=p[:,AYNA]*[-1,1] if ayna else p
        # 2B açılar (sağ yan): işaretsiz karşılaştırma için
        def ic(a_,b_,c_):
            q=lambda i:pp[:,i];return 180-dg(np.arccos(np.clip(dt(un(q(a_)-q(b_)),un(q(c_)-q(b_))),-1,1)))
        gv=pp[:,:2].mean(1)-pp[:,12:14].mean(1);b=np.stack([dg(np.arctan2(np.abs(gv[:,0]),-gv[:,1])),ic(1,3,5),ic(13,15,17),180-ic(3,1,13)],1)
        Q['x'].append(ozn(ww,np.array([0,-1,0.]))[iyi]);Q['y'].append(np.stack([a[k] for k in AD],1)[iyi]);Q['f'].append(np.stack([f[k] for k in AD],1)[iyi]);Q['b'].append(b[iyi])
        k=iyi.sum();Q['s'].append(np.full(k,int(g['s'][1:])));Q['c'].append(np.full(k,g['c']));Q['arka'].append(ark[iyi]);Q['oran'].append(oran[iyi]);Q['e'].append(g['e'][iyi]);Q['yan'].append(np.full(k,ayna));Q['rec'].append(np.full(k,r))
        Q['h'].append(fk[iyi])
D={k:np.concatenate(v) for k,v in Q.items() if v};np.savez('oz.npz',**D)
print(D['x'].shape,{int(s):int((D['s']==s).sum()) for s in np.unique(D['s'])})
y,f=D['y'],D['f'];tr=D['yan']==0
print('dağılım',{a:np.percentile(y[:,i],[2,10,50,90,98]).round(0).tolist() for i,a in enumerate(AD)})
o=D['oran']
for ad,m in(('ön',(o>=.5)&~D['arka']),('arka',(o>=.5)&D['arka']),('ara .25-.5',(o<.5)&(o>=.25)),('yan',o<.25)):
    print(ad,m.sum(),{a:(round(float(np.abs(f[m,i]-y[m,i]).mean()),1),round(float(np.median(f[m,i]-y[m,i])),1),round(float(np.corrcoef(f[m,i],y[m,i])[0,1]),2)) for i,a in enumerate(AD)})
