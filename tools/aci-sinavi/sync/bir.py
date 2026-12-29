import sys,os;os.chdir('/home/claude/iy');sys.path[:0]=['/home/claude/iy','/home/claude/sy']
import numpy as np,json,egit4 as e
from egit4 import EG,IY,DN,YT,T,X,Ya,Yi,fm,fa,A,AD_
import e1
D=e1.D;S48=lambda S:X(S)[:,15:63]
xs=D['x'].copy().reshape(-1,16,3);xs[...,0]*=-1;xs=xs.reshape(-1,48)
def form(x):  # öznitelikten formül: side, twist (sol +la)
    P=x.reshape(-1,16,3);sh=(P[:,0]+P[:,1])/2;hp=(P[:,8]+P[:,9])/2;t=sh-hp;n=np.linalg.norm(t,axis=1);tu=t/n[:,None];side=np.degrees(np.arcsin(tu[:,0]))
    dik=lambda a:(lambda q:q/np.linalg.norm(q,axis=1,keepdims=True))(a-(a*tu).sum(1)[:,None]*tu);k=dik(P[:,9]-P[:,8]);o=dik(P[:,1]-P[:,0]);return np.c_[side,np.degrees(np.arctan2((np.cross(k,o)*tu).sum(1),(k*o).sum(1)))]
cc=lambda a,b:[round(float(np.corrcoef(a[~np.isnan(b[:,i])][:,i],b[~np.isnan(b[:,i])][:,i])[0,1]),2) for i in(0,1)]
if __name__=='__main__':
    for ad,x,y in(('avatar',S48(EG),Ya(EG)[:,:2]),('golf',S48(IY),Yi(IY)[:,:2]),('sync',xs,D['y'][:,1:3])):print(ad,x.shape,'formül-gerçek ilişkisi',cc(form(x),y),'öznitelik ort',x.reshape(-1,16,3).mean(0)[[0,1,2,8,14]].round(2).tolist())
