# son ağlar: EK_AG3 (yana, dönme; 48 giriş) ve DZ_AG (gövde, dirsek, diz düzeltmesi; 51 giriş) -> JSON
import json,subprocess,sys
R=lambda q,n=3:np.round(q,n).tolist()
if sys.argv[1]=='a':
    exec(open('/home/claude/sy/k1.py').read().split("if __name__=='__main__'")[0])
    C,m=cv(16,.5);P,mu,sd=m
    olc('taslak',top([.5,.5],E0,E2));olc('üçünün ortası',top([1/3]*3,E0,E2,C))
    for q in(10,11):olc(f'üçünün ortası dönme eşiği {q}',top([1/3]*3,E0,E2,C),ed=q)
    j=dict(o=R(mu),s=R(sd,4),w=R(P[0].T),b=R(P[1]),v=R(P[2].T),c=R(P[3]));json.dump(j,open('/home/claude/sy/ag3.json','w'))
else:
    exec(open('/home/claude/sy/k3.py').read().split("if __name__=='__main__'")[0])
    P,mu,sd=kur(np.ones(len(xs),bool),.3,24,0);j=dict(o=R(mu),s=R(sd,4),w=R(P[0].T),b=R(P[1]),v=R(P[2].T),c=R(P[3]));json.dump(j,open('/home/claude/sy/dz.json','w'))
    d=np.clip(hz((P,mu,sd),Fe(eg[0],eg[1],eg[3]))/2,-15,15);y=eg[2][:,U];p=eg[1][:,U]
    print('GC sınırla',[(round(float(np.nanmean(np.abs(wr(p-y))[:,i])),1),round(float(np.nanmean(np.abs(wr(p+d-y))[:,i])),1)) for i in range(3)],'95. yüzdelik düzeltme',np.percentile(np.abs(d),95,axis=0).round(1))
print(len(json.dumps(j)))
