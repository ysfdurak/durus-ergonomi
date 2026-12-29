exec(open('egit3.py').read().split("rap('şimdi',T,P(T))")[0])
a=F('ag.json');o,s=np.array(a['o']),np.array(a['s']);w=[np.array(x) for x in a['w']];b=[np.array(x) for x in a['b']]
f=lambda S:orta(S,(np.maximum(0,(X(S)-o)/s@w[0].T+b[0])@w[1].T+b[1])*15)
y=Y(T)[:,2];p=P(T)[:,2];q=f(T)[:,2];A=np.array([x['g']=='A' for x in T])&~np.isnan(p);kis=np.array([x['kisi'] for x in T])
r=lambda v:np.where(v<-5,4,np.where(v<=10,1,np.where(v<=20,2,3)));e=lambda v:np.where((v>20)|(v<-5),2,1)
for ad,v in(('şimdi',p),('ağ',q),('ortası',(p+q)/2)):
    print(ad,'hata %.1f'%np.abs(v-y)[A].mean(),'sapma',[f'{lo}..{hi}: {np.mean((v-y)[A&(y>=lo)&(y<hi)]):+.0f}' for lo,hi in((-30,-5),(-5,10),(10,20),(20,35),(35,60))],'RULA basamağı aynı %%%.0f'%(100*(r(v)==r(y))[A].mean()),'REBA %%%.0f'%(100*(e(v)==e(y))[A].mean()),'nötrde fazla puan %%%.0f'%(100*(v>10)[A&(y>-5)&(y<=10)].mean()),'eğikte kaçan %%%.0f'%(100*(v<=20)[A&(y>25)].mean()))
t=np.array([x['y'][0] for x in T])
# kişiye özgü sıfır: aynı kişinin dik ve boynu düz karesindeki okuma çıkarılır
for ad,v in(('şimdi',p),('ağ',q)):
    d0,d1=[],[]
    for k in set(kis):
        n=A&(kis==k)&(np.abs(y)<5)&(np.abs(t)<12);
        if n.sum()<1:continue
        for i in np.where(n)[0][:6]:
            m=A&(kis==k);m[i]=False;c=v[i];d0+=list(np.abs(v-y)[m]);d1+=list(np.abs(v-c-y)[m])
    print('kişisel sıfır',ad,'önce %.1f sonra %.1f'%(np.mean(d0),np.mean(d1)),len(d0))
g=f(G)[:,2];gp=P(G)[:,2];gA=np.array([x['g']=='A' for x in G]);dk=np.array([abs(x['y'][0])<5 and x['y'][8]<12 for x in G])
for k in 'AS':
    m=gA&dk&np.array([x['kisi']==k for x in G]);print('gerçek dik',k,m.sum(),'>10°: şimdi %%%.0f ağ %%%.0f'%(100*(gp>10)[m].mean(),100*(g>10)[m].mean()),'yayılım şimdi %.1f ağ %.1f'%(np.std(gp[m]),np.std(g[m])))
print('--- açma')
AE=np.array([x['g']=='A' for x in EG]);qe=f(EG)[:,2];yb=Y(EG)[:,2];ke=AE&~np.isnan(yb)
d,c=np.polyfit(yb[ke],qe[ke],1);print('eğim %.2f sabit %.1f'%(d,c))
def cik(ad,v,vg):
    print(ad,'hata %.1f'%np.abs(v-y)[A].mean(),'sapma',[f'{np.mean((v-y)[A&(y>=lo)&(y<hi)]):+.0f}' for lo,hi in((-30,-5),(-5,10),(10,20),(20,35),(35,60))],'RULA %%%.0f'%(100*(r(v)==r(y))[A].mean()),'REBA %%%.0f'%(100*(e(v)==e(y))[A].mean()),'nötrde fazla %%%.0f'%(100*(v>10)[A&(y>-5)&(y<=10)].mean()),'nötrde>20 %%%.0f'%(100*(v>20)[A&(y>-5)&(y<=10)].mean()),'eğikte kaçan %%%.0f'%(100*(v<=20)[A&(y>25)].mean()),'| gerçek dik >10: A %%%.0f S %%%.0f'%tuple(100*(vg>10)[gA&dk&np.array([x['kisi']==k for x in G])].mean() for k in 'AS'))
cik('şimdi',p,gp);cik('ağ',q,g)
for u in(d,(1+d)/2):
    m=yb[ke].mean();F2=lambda v:m+(v-m-(d*m+c-m))/u;cik(f'açık {u:.2f}',F2(q),F2(g))
o_=oran(T)
for lo,hi in((0,.35),(.35,.7),(.7,9)):
    k=A&(o_>=lo)&(o_<hi);F2=lambda v:m+(v-(d*m+c))/d;print('görünüm',lo,'RULA şimdi %%%.0f ağ %%%.0f açık %%%.0f'%tuple(100*(r(v)==r(y))[k].mean() for v in(p,q,F2(q))),'REBA şimdi %%%.0f ağ %%%.0f açık %%%.0f'%tuple(100*(e(v)==e(y))[k].mean() for v in(p,q,F2(q))))
print('KATSAYI',1/((1+d)/2),m-(d*m+c)/((1+d)/2))
