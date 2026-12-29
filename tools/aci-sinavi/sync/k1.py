exec(open('/home/claude/sy/bir.py').read().split("if __name__")[0])
import warnings;warnings.filterwarnings('ignore')
ys=D['y'][:,1:3];ss=D['s'];arS=D['arka'];orS=D['oran']
Xa,Ya_,Xg,Yg,Xd,Yd=S48(EG),Ya(EG)[:,:2],S48(IY),Yi(IY)[:,:2],S48(DN),Yi(DN)[:,:2]
def egit(X,Y,W,h=16,al=1e-3,ep=40,tohum=0):
    r=np.random.RandomState(tohum);mu,sd=Xa.mean(0),np.maximum(Xa.std(0),.03);x=(X-mu)/sd;K=(~np.isnan(Y)).astype(float)*W[:,None];y=np.nan_to_num(Y)/15;n,d=x.shape;c=Y.shape[1]
    P=[r.randn(d,h)*np.sqrt(2/d),np.zeros(h),r.randn(h,c)*np.sqrt(1/h),np.zeros(c)];M=[0*p for p in P];V=[0*p for p in P];t=0;top=ep*(n//256+1)
    for e_ in range(ep):
        o=r.permutation(n)
        for a in range(0,n,256):
            q=o[a:a+256];xx=x[q];z=xx@P[0]+P[1];u=np.maximum(0,z);g=np.clip(u@P[2]+P[3]-y[q],-1,1)*K[q]/max(K[q].sum(),1e-6)*c;b=(g@P[2].T)*(z>0);G=[xx.T@b,b.sum(0),u.T@g,g.sum(0)];t+=1;lr=4e-3*.5*(1+np.cos(np.pi*t/top))
            for k in range(4):M[k]=.9*M[k]+.1*G[k];V[k]=.999*V[k]+.001*G[k]**2;P[k]=P[k]-lr*(M[k]/(1-.9**t)/(np.sqrt(V[k]/(1-.999**t))+1e-8)+(al*10*P[k] if k%2==0 else 0))
    return P,mu,sd
hz=lambda m,x:(np.maximum(0,(x-m[1])/m[2]@m[0][0]+m[0][1])@m[0][2]+m[0][3])*15
def ort(S,v):
    g={}
    for q,a in zip(S,v):g.setdefault(q['ad'],[]).append(a)
    return np.array([np.mean(g[q['ad']],0) for q in S])
def yd(d,x63):
    o,s=np.array(d['o']),np.array(d['s']);w=[np.array(q) for q in(d['w'] if len(d['w'])==2 else [d['w'],d['v']])];b=[np.array(q) for q in(d['b'] if len(d['b'])==2 else [d['b'],d['c']])];return ((np.maximum(0,(x63-o)/s@w[0].T+b[0])@w[1].T+b[1])*15)[:,:2]
AG=json.load(open('/home/claude/deneme/ag.json'));AG2=json.load(open('ag2.json'))
# Sync'te yüz yok: yüz öznitelikleri öteki 48'den doğrusal kestirilir (yalnız eski ağları orada kabaca ölçmek için)
H=np.vstack([X(IY),X(EG)[::4],X(DN)]);LR=np.linalg.lstsq(np.c_[H[:,15:],np.ones(len(H))].T@np.c_[H[:,15:],np.ones(len(H))]+1e-2*np.eye(49),np.c_[H[:,15:],np.ones(len(H))].T@H[:,:15],rcond=None)[0]
xs63=np.c_[np.c_[xs,np.ones(len(xs))]@LR,xs]
kisg=np.array([s['v'] for s in IY]);kg=sorted(set(kisg));np.random.RandomState(1).shuffle(kg);ks=np.unique(ss);np.random.RandomState(1).shuffle(ks)
# taslak ağ2 golf oyuncularını eğitimde gördü: golf için kat dışı ikinci ağı yeniden eğit
def ag2k(tr):
    m=e.egit(np.vstack([X(EG),X(IY)[tr],X(DN)]),np.vstack([Ya_,Yg[tr],Yd]),np.r_[np.ones(len(EG)),np.full(tr.sum(),5.),np.full(len(DN),5.)],h=16,tohum=0);return m
P2g=np.zeros((len(IY),2))
for f_ in [kg[i::5] for i in range(5)]:
    te=np.isin(kisg,f_);P2g[te]=e.tah([ag2k(~te)],[s for s,t in zip(IY,te) if t])
esk={'golf':(ort(IY,yd(AG,X(IY))),P2g),'avatar':(ort(T,yd(AG,X(T))),ort(T,yd(AG2,X(T)))),'video':(ort(YT,yd(AG,X(YT))),ort(YT,yd(AG2,X(YT)))),'döner':(ort(DN,yd(AG,X(DN))),ort(DN,yd(AG2,X(DN)))),'sync':(yd(AG,xs63),yd(AG2,xs63))}
arI=np.array([s['arka'] for s in IY]);arY=np.array([s['arka'] for s in YT]);arD=np.array([s['arka'] for s in DN]);onI=np.array([s['yon']=='on_ad' for s in IY])
tv=lambda S,k:np.array([np.nan if s[k] is None else 30.*s[k] for s in S])
TST={'golf':(Yg,A(IY),arI),'avatar':(Ya(T)[:,:2],A(T),np.zeros(len(T),bool)),'video':(np.c_[tv(YT,'yan'),tv(YT,'don')],A(YT),arY),'sync':(ys,np.ones(len(ys),bool),arS&(orS>=.5))}
def olc(ad,Q,ed=12,ea=20,ey=6):
    o=[]
    for t,(y,a,ar) in TST.items():
        q=Q[t];es=np.where(ar,ea,ed);v=np.abs(q[:,1])>=es;g1=a&(np.abs(y[:,1])>=15);g0=a&(np.abs(y[:,1])<7.5);z=np.abs(q[:,0])>=ey;h1=a&(np.abs(y[:,0])>=10);h0=a&(np.abs(y[:,0])<5)
        s=f'{t}: dön {v[g1].sum()}/{g1.sum()} boş {v[g0].sum()}/{g0.sum()} yan {z[h1].sum()}/{h1.sum()} boş {z[h0].sum()}/{h0.sum()}' if t in('avatar','video') else f'{t}: dön %{100*v[g1].mean():.0f}/{100*v[g0].mean():.1f} yan %{100*z[h1].mean():.0f}/{100*z[h0].mean():.1f}'
        if t in('golf','sync'):
            on=onI if t=='golf' else (orS>=.5);er=np.abs(q-y);s+=' hata yan/dön ön '+'/'.join(f'{np.nanmean(er[a&on,i]):.1f}' for i in(0,1))+' öteki '+'/'.join(f'{np.nanmean(er[a&~on,i]):.1f}' for i in(0,1))
        o.append(s)
    print('##',ad,'\n   '+'\n   '.join(o),flush=True)
def cv(h,ws,wg=5,wd=5,wa=1,ks_n=1500,tohum=0):
    r=np.random.RandomState(tohum);pg=np.zeros((len(IY),2));ps=np.zeros((len(xs),2));al=np.concatenate([r.permutation(np.where(ss==s)[0])[:ks_n] for s in ks])
    def kur(tg,tsn):
        b=al[~np.isin(ss[al],tsn)];return egit(np.vstack([Xa,Xg[tg],Xd,xs[b]]),np.vstack([Ya_,Yg[tg],Yd,ys[b]]),np.r_[np.full(len(Xa),wa),np.full(tg.sum(),float(wg)),np.full(len(Xd),float(wd)),np.full(len(b),float(ws))],h=h,tohum=tohum)
    for i in range(5):
        te=np.isin(kisg,kg[i::5]);ts=np.isin(ss,ks[i::5]);m=kur(~te,ks[i::5]);pg[te]=hz(m,Xg[te]);ps[ts]=hz(m,xs[ts])
    m=kur(np.ones(len(IY),bool),[]);return dict(golf=ort(IY,pg),sync=ps,avatar=ort(T,hz(m,S48(T))),video=ort(YT,hz(m,S48(YT))),**{'döner':ort(DN,hz(m,Xd))}),m
top=lambda w,*q:{t:sum(a*b[t] for a,b in zip(w,q)) for t in q[0]}
E0={t:v[0] for t,v in esk.items()};E2={t:v[1] for t,v in esk.items()}
if __name__=='__main__':
    olc('taslak (AG+AG2)/2',top([.5,.5],E0,E2))
    for h,ws in((16,.5),(16,2),(32,1)):
        C,_=cv(h,ws);olc(f'C h{h} ws{ws} yalnız',C);olc(f'  üçünün ortası',top([1/3]*3,E0,E2,C));olc(f'  AG .25 AG2 .25 C .5',top([.25,.25,.5],E0,E2,C))
