import numpy as np
D=dict(np.load('/home/claude/sy/fzk.npz'));wr=lambda a:(a+180)%360-180
P,Y,o=D['P'],D['y'][:,[0,3,5,6]],D['kd'][:,2];rng=np.random.RandomState(0);S={}
for r in np.unique(D['rec']):
    for yan in(0,1):
        i=np.where((D['rec']==r)&(D['yan']==yan))[0]
        if len(i)<120:continue
        kr=D['kr'][i];s=np.argsort(kr);i=i[s];kr=kr[s];hed=np.arange(kr[0]+rng.randint(0,120),kr[-1],120);j=np.searchsorted(kr,hed).clip(0,len(kr)-1);j=np.unique(j[np.abs(kr[j]-hed)<=12])
        if len(j)<8:continue
        for q,a in((0,'gövde'),(1,'üst kol')):
            p=P[i,q];y=Y[i,q];t=y[j].max()
            for ad,l in(('bugün',0),('önden -5',5),('önden -10',10),('önden -20',20),('önden -30',30)):
                k=j[(p[j]-l*(o[i[j]]>=.5)).argmax()];S.setdefault((a,ad),[]).append((abs(wr(p[k]-y[k])),t-y[k],abs(p[k]-t)))
for k,e in S.items():print(k,'seçilen karenin hatası %.1f | gerçek en kötüden uzaklık %.1f | bildirilen en kötü değerin hatası %.1f'%tuple(np.mean(e,0)))
