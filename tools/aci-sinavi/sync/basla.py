import collections
# blok dizini: (cam,sub,task,file,class,first,last,n,offset)
import json
def dizin(p):
    B=[];off=0
    with open(p,'rb') as f:
        cur=None
        for l in f:
            if l[:1]==b'c':
                h,c=l.decode().strip().split(';');q=h[:-4].split('-')
                cur=[q[0],q[1],'-'.join(q[2:-1]),q[-1],int(c),None,None,0,off];B.append(cur)
            elif l.strip():
                k=int(l[:l.index(b';')])
                if cur[5] is None:cur[5]=k
                cur[6]=k;cur[7]+=1
            off+=len(l)
    return B
from multiprocessing import Pool
with Pool(2) as p: N,W=p.map(dizin,['/home/claude/veri/ham/raw_poses_3d_normalized.txt','/home/claude/veri/ham/raw_poses_3d_world.txt'])
json.dump({'N':N,'W':W},open('dizin.json','w'))
print(len(N),len(W),all(a[:8]==b[:8] for a,b in zip(N,W)))
for s in ['s2','s10']:
  for c in ['c1','c2','c3','c4','c5']:
    L=[b for b in N if b[0]==c and b[1]==s]
    print(s,c,len(L),collections.Counter(b[4] for b in L))
    for b in L[:3]+[x for x in L if x[4]==5][:4]: print('  ',b[2:8])
