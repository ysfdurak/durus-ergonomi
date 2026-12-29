exec(open('/home/claude/sy/k2.py').read().split("for ad,ws,wa in")[0])
U=[0,2,3];AD3=['trunk','la','kn']
kdA=lambda S:np.array([s['x'][63] for s in S])
print('Sync arka işareti: arkadan la0',D['kd'][D['arka'],0].mean().round(2),'önden',D['kd'][~D['arka'],0].mean().round(2))
arka={'sync':(os_>=.5)&(D['kd'][:,0]<0),'avatar':(et[3]>=.5)&(kdA(T)<0),'GC':(eg[3]>=.5)&(kdA(GC)<0)};ora={'sync':os_,'avatar':et[3],'GC':eg[3]}
yr=rs(ps,ys)[:,U];Xs=Fe(xs,ps,os_);Xa=Fe(ea[0],ea[1],ea[3]);ya=rs(ea[1],ea[2])[:,U]
BA=[(-5,5,20,60),(60,100),(30,60)]
ban=lambda v,b:np.digitize(v,b)
def kur(b,ws,h,t):return egit(np.vstack([Xs[b],Xa]),np.vstack([yr[b],ya]),np.r_[np.full(b.sum(),ws),np.ones(len(Xa))],h=h,tohum=t)
def son(ws,h,t,yaz=False):
    d=np.zeros((len(ps),3))
    for i in range(5):te=np.isin(ss,ks[i::5]);d[te]=hz(kur(~te,ws,h,t),Xs[te])
    m=kur(np.ones(len(xs),bool),ws,h,t);return d,m
if __name__=='__main__':
  for ws,h in((.3,16),(.3,24),(1,16)):
    d,m=son(ws,h,0);DS={'sync':(ps,ys,d),'avatar':(et[1],et[2],hz(m,Fe(et[0],et[1],et[3]))),'GC':(eg[1],eg[2],hz(m,Fe(eg[0],eg[1],eg[3])))}
    print('##',ws,h)
    for t,(p,y,dd) in DS.items():
        for g,mk in(('arka',arka[t]),('ön',(ora[t]>=.5)&~arka[t]),('yan',ora[t]<.5)):
            if mk.sum()<20:continue
            o=[]
            for j,i in enumerate(U):
                k=mk&~np.isnan(y[:,i])&~np.isnan(p[:,i]);a,b,c=p[k,i],p[k,i]+dd[k,j]/2,y[k,i]
                o.append(f'{AD3[j]} {np.abs(wr(a-c)).mean():.1f}→{np.abs(wr(b-c)).mean():.1f} bant %{100*(ban(a,BA[j])==ban(c,BA[j])).mean():.0f}→{100*(ban(b,BA[j])==ban(c,BA[j])).mean():.0f}')
            print(f'  {t:7}{g:5}{mk.sum():6}',' | '.join(o))
