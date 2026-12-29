import numpy as np
D=dict(np.load('/home/claude/sy/fzk.npz'));wr=lambda a:(a+180)%360-180
P,Y=D['P'],D['y'][:,[0,3,5,6]];rng=np.random.RandomState(0);S={}
def ek(ad,e):S.setdefault(ad,[]).append(e)
for r in np.unique(D['rec']):
    for yan in(0,1):
        i=np.where((D['rec']==r)&(D['yan']==yan))[0]
        if len(i)<120:continue
        kr=D['kr'][i];o=np.argsort(kr);i=i[o];kr=kr[o];hed=np.arange(kr[0]+rng.randint(0,120),kr[-1],120);j=np.searchsorted(kr,hed).clip(0,len(kr)-1);j=np.unique(j[np.abs(kr[j]-hed)<=12])
        if len(j)<8:continue
        for q,a in((0,'gövde'),(1,'üst kol')):
            p=P[i,q];y=Y[i,q];t=y[j].max();b=j[p[j].argmax()];ek(a+' | bugün: tek kare en büyük | en kötü değer',p[b]-t);ek(a+' | bugün: tek kare en büyük | seçilen karenin hatası',wr(p[b]-y[b]))
            for ad,W in(('±0,2 sn 3 kare',(-12,0,12)),('±0,2 sn 5 kare',(-12,-6,0,6,12)),('±0,3 sn 7 kare',(-18,-12,-6,0,6,12,18))):
                def orta(k):
                    v=[p[m] for d in W for m in[np.searchsorted(kr,kr[k]+d).clip(0,len(kr)-1)] if abs(kr[m]-kr[k]-d)<=2];return np.median(v),len(v)
                K=sorted(j,key=lambda k:-p[k])[:6];R=[(orta(k)[0],k) for k in K];v,k=max(R);ek(a+f' | {ad}, ilk 6 aday | en kötü değer',v-t);ek(a+f' | {ad}, ilk 6 aday | seçilen karenin hatası',wr(v-y[k]))
for a,e in S.items():e=np.array(e);print(f'{a:66} n{len(e)} ort {np.abs(e).mean():5.1f} sapma {np.median(e):+5.1f} >20°: %{100*(np.abs(e)>20).mean():.0f}')
