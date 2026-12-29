import json,numpy as np,warnings,sys;warnings.filterwarnings('ignore')
from sklearn.preprocessing import StandardScaler;from sklearn.neural_network import MLPRegressor;from sklearn.metrics import roc_auc_score
F=lambda n:json.load(open(n));AC=['trunk','side','twist','neck','ua','abd','la','wr','kn']
D=F('x_cok.json')+F('x_cokb.json')+F('x_kare.json');T0=F('x_yeni.json');G=F('x_gercek.json')
dis={f'{c}_Adult_{n}' for c in('Male','Female') for n in('13','14','15')};EG=[s for s in D if s['kisi'] not in dis];T=[s for s in D if s['kisi'] in dis]+T0
H=['side','twist','neck'];Y=lambda S:np.array([[s['y'][AC.index(a)] if s['y'][AC.index(a)] is not None else np.nan for a in H] for s in S],float);P=lambda S:np.array([[s['p'][AC.index(a)] if s['p'][AC.index(a)] is not None else np.nan for a in H] for s in S],float)
X=lambda S:np.array([s['x'][:63] for s in S])
print('eğitim',len(EG),len({s['kisi'] for s in EG}),'kişi · sınama',len(T),len({s['kisi'] for s in T}),'kişi')
sc=StandardScaler().fit(X(EG));sc.scale_=np.round(np.maximum(sc.scale_,.03),4);sc.mean_=np.round(sc.mean_,4);xe=sc.transform(X(EG));ye=Y(EG)/15
def orta(S,p):
    g={}
    for s,v in zip(S,p):g.setdefault(s['ad'],[]).append(v)
    return np.array([np.mean(g[s['ad']],0) for s in S])
def oran(S):return np.array([s['oran'] for s in S])
def rap(ad,S,p):
    y=Y(S);A=np.array([s['g']=='A' for s in S]);o=oran(S)
    for i,a in enumerate(H):
        k=A&~np.isnan(y[:,i])&~np.isnan(p[:,i]);d=np.abs(p[:,i]-y[:,i])
        if S is G and a=='neck':
            gk=np.array([abs(s['y'][0])<5 and s['y'][8]<12 for s in G]);t=''
            for q in 'AS':
                for z in('yan','çapraz','ön'):
                    m=A&gk&np.array([s['kisi']==q and s['z']==z for s in G]);
                    if m.sum()>4:t+=f' {q} {z} {np.median(p[m,i]):.0f}'
            print(f'  {ad:10}{a:6} dik:{t}');continue
        t=f'  {ad:10}{a:6} hata {d[k].mean():.1f} (yan {d[k&(o<.35)].mean():.1f} ara {d[k&(o>=.35)&(o<.7)].mean():.1f} ön {d[k&(o>=.7)].mean():.1f}) ilişki {np.corrcoef(p[k,i],y[k,i])[0,1]:.2f}'
        if a!='neck':
            es={'side':10,'twist':15}[a];g1=np.abs(y[:,i])>=es;g0=np.abs(y[:,i])<es/2
            if S is not G:t+=f' AUC {roc_auc_score(g1[k&(g1|g0)],np.abs(p[k&(g1|g0),i])):.2f}'
            for e in((4,5,6,8) if a=='side' else (8,10,12,15)):
                v=np.abs(p[:,i])>=e;t+=f' ≥{e}:{100*v[k&g1].mean():.0f}/{100*v[k&g0].mean():.0f}'
        print(t)
rap('şimdi',T,P(T));rap('ş-gerçek',G,P(G))
for hl,al in(((32,),3),((64,),3),((64,),30),((48,24),10)):
    m=MLPRegressor(hidden_layer_sizes=hl,alpha=al,early_stopping=True,max_iter=800,n_iter_no_change=25,random_state=2).fit(xe,ye)
    f=lambda S:orta(S,m.predict(sc.transform(X(S)))*15);print(hl,al,'ağırlık',sum(w.size for w in m.coefs_));rap('ağ',T,f(T));rap('gerçek',G,f(G))
    if len(sys.argv)>1 and str(hl)+str(al)==sys.argv[1]:json.dump(dict(o=[round(float(v),4) for v in sc.mean_],s=[round(float(v),4) for v in sc.scale_],w=[np.round(w.T,3).tolist() for w in m.coefs_],b=[np.round(b,3).tolist() for b in m.intercepts_]),open('ag.json','w'))
