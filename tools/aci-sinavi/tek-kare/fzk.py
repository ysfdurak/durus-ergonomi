# SyncMMH örneklerinde programın bugünkü (2B+3B birleşik) açıları -> fzk.npz ; oz.py ile aynı seçim sırası
import re
src=open('/home/claude/sy/oz.py').read()
src=src.replace("Q=dict(x=[]","Q=dict(kr=[],P=[],kd=[],x=[]")
src=src.replace("        Q['x'].append(","""        # program: 2B
        q=lambda i:pp[:,i]
        fc=np.sign(q(21)[:,0]-q(19)[:,0]);fc[fc==0]=1
        sg=lambda r,v:dg(np.arctan2(r[...,0]*v[...,1]-r[...,1]*v[...,0],(r*v).sum(-1)))
        U=np.zeros((len(pp),2));U[:,1]=-1
        tr2=sg(U,q(1)-q(13))*fc;ua2=-sg(q(13)-q(1),q(3)-q(1))*fc;la2=ic(1,3,5);kn2=ic(13,15,17)
        d2=np.linalg.norm(pp[:,0]-pp[:,1],axis=1)/np.linalg.norm(gv,axis=1);d3=np.linalg.norm(ww[:,0]-ww[:,1],axis=1)/np.linalg.norm((ww[:,0]+ww[:,1]-ww[:,12]-ww[:,13])/2,axis=1);o_=d2/d3
        fk_=lambda b,a:(b-a+180)%360-180
        orr=lambda a,b,w=.5:np.where(np.abs(fk_(b,a))>60,b,a+fk_(b,a)*w)
        T_=np.where(o_<.35,tr2,orr(tr2,f['trunk'],2/3+np.clip((np.abs(f['trunk'])-15)/20,0,1)/3));A_=np.where(o_<.25,ua2,np.where(o_<.5,orr(ua2,f['ua']),f['ua']));L_=np.where(o_<.5,la2,orr(la2,f['la']));N_=np.where((o_>=.7)&(f['kn']>kn2),f['kn'],kn2)
        la_=ww[:,12]-ww[:,13];la_=la_*[1,0,-1];la_=la_/np.linalg.norm(la_,axis=1,keepdims=True)
        Q['kr'].append(g['kr'][iyi]);Q['P'].append(np.stack([T_,A_,L_,N_],1)[iyi]);Q['kd'].append(np.c_[la_[:,0],la_[:,2],o_][iyi])
        Q['x'].append(""").replace("oz.npz","fzk.npz").split("y,f=D['y']")[0]
exec(src)
wr=lambda a:(a+180)%360-180;AD4=['trunk','ua','la','kn'];iy_=[0,3,5,6];o=D['kd'][:,2];ark=D['arka']
for ad,m in(('ön',(o>=.5)&~ark),('arka',(o>=.5)&ark),('ara .35-.5',(o<.5)&(o>=.35)),('yan',o<.35)):
    print(ad,m.sum(),{a:(round(float(np.abs(wr(D['P'][m,i]-D['y'][m,iy_[i]])).mean()),1),round(float(np.median(wr(D['P'][m,i]-D['y'][m,iy_[i]]))),1),'3B',round(float(np.abs(wr(D['f'][m,iy_[i]]-D['y'][m,iy_[i]])).mean()),1)) for i,a in enumerate(AD4)})
