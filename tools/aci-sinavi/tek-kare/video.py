# Video taraması: aynı kayıtta kişi dönüyor. En kötü açı bütün karelerden mi, yandan görünen karelerden mi alınsın?
import numpy as np
D=dict(np.load('/home/claude/sy/fz.npz'));wr=lambda a:(a+180)%360-180
P,Y,o=D['P'],D['y'][:,[0,3,5,6]],D['kd'][:,2];AD=['trunk','ua','la','kn'];rng=np.random.RandomState(0)
S={}
def ek(k,ad,e):S.setdefault(k,{}).setdefault(ad,[]).append(e)
n=0;pay=[]
for r in np.unique(D['rec']):
    for yan in(0,1):
        i=np.where((D['rec']==r)&(D['yan']==yan))[0]
        if len(i)<120:continue
        i=i[rng.randint(0,20)::20] # yaklaşık 2 sn'de bir
        if len(i)<8:continue
        z=o[i]<.5;pay.append(z.mean());k=('dönen' if .15<z.mean()<.85 else 'hep yandan' if z.mean()>=.85 else 'hep önden/arkadan');n+=1
        for q,a in((0,'trunk'),(1,'ua')):
            t=Y[i,q].max();p=P[i,q]
            ek(k,a+' en büyük: bütün kareler',p.max()-t)
            if z.sum()>=3:
                ek(k,a+' en büyük: yandan kareler',p[z].max()-t);ek(k,a+'   (gerçek, yalnız yandan kareler)',Y[i,q][z].max()-t)
            j=p.argmax();ek(k,a+' seçilen karenin kendi hatası, bütün',wr(p[j]-Y[i[j],q]))
            if z.sum()>=3:
                j=np.where(z)[0][p[z].argmax()];ek(k,a+' seçilen karenin kendi hatası, yandan',wr(p[j]-Y[i[j],q]))
print(n,'kayıt; yandan kare payı',np.percentile(pay,[10,50,90]).round(2))
for k in S:
    print('##',k)
    for a,e in S[k].items():e=np.array(e);print(f'   {a:52} n{len(e):4} ort hata {np.abs(e).mean():5.1f} sapma {np.median(e):+5.1f}')
