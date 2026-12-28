import cv2,json,sys,time,math,numpy as np,mediapipe as mp
mc=int(sys.argv[1]);liste=sys.argv[2] if len(sys.argv)>2 else 'kare.json'
par,npar=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,1)
es=lambda i:i if i==0 else i+3 if i<=3 else i-3 if i<=6 else i+1 if i%2 else i-1
PO=mp.solutions.pose.Pose(static_image_mode=False,model_complexity=mc,smooth_landmarks=False,min_detection_confidence=.3)
def oyn(A,B,en):
    o=lambda L,a,b:((L[a].x+L[b].x)/2*en,(L[a].y+L[b].y)/2);u=lambda p,q:math.hypot(p[0]-q[0],p[1]-q[1]);g=u(o(B,11,12),o(B,23,24))
    return max(u(o(A,11,12),o(B,11,12)),u(o(A,23,24),o(B,23,24)))/g if g>0 else 1
def bir(im,k,ay):
    x,y,w,h=k;H,W=im.shape[:2];s=max(640,min(1280,max(W*w,H*h)))/max(W*w,H*h);cw,ch=round(W*w*s),round(H*h*s)
    M=np.float32([[s,0,-x*W*s],[0,s,-y*H*s]]);c=cv2.warpAffine(im,M,(cw,ch),flags=cv2.INTER_LINEAR if s>=1 else cv2.INTER_AREA,borderValue=(136,136,136)) if k!=(0,0,1,1) or s!=1 else im
    if ay:c=cv2.flip(c,1)
    PO.reset();r=None;kr=True;n=0;t=time.time()
    while n<5 and kr:
        q=PO.process(c);n+=1
        if not q.pose_landmarks:
            if r is None:return None
            break
        if r is not None:kr=oyn(r.pose_landmarks.landmark,q.pose_landmarks.landmark,cw/ch)>.05
        r=q
    L=r.pose_landmarks.landmark;Q=r.pose_world_landmarks.landmark;e=es if ay else (lambda i:i);R=lambda v:round(float(v),4)
    return dict(k=kr,n=n,ms=round((time.time()-t)*1000),L=[[R(x+(1-L[e(i)].x if ay else L[e(i)].x)*w),R(y+L[e(i)].y*h),R(L[e(i)].visibility)] for i in range(33)],W=[[R(-Q[e(i)].x if ay else Q[e(i)].x),R(Q[e(i)].y),R(Q[e(i)].z)] for i in range(33)])
def olc(im):
    T=(0,0,1,1);A=bir(im,T,0);o=dict(A=A,B=bir(im,T,1));t=A or o['B']
    if t:
        g=[p for p in t['L'] if p[2]>.4]
        if len(g)>5:
            H,W=im.shape[:2];xs=[p[0] for p in g];ys=[p[1] for p in g];b=max((max(xs)-min(xs))*W,(max(ys)-min(ys))*H)*1.35;cx=(max(xs)+min(xs))/2;cy=(max(ys)+min(ys))/2-.01;k=(cx-b/2/W,cy-b/2/H,b/W,b/H);o['C']=bir(im,k,0);o['D']=bir(im,k,1)
    return o
if __name__=='__main__':
    K=json.load(open(liste))[par::npar];O={};t=time.time()
    for i,k in enumerate(K):
        O[k['ad']]=olc(cv2.cvtColor(cv2.imread(k.get('yol','kare/'+k['ad']+'.jpg')),cv2.COLOR_BGR2RGB))
        if i in(4,50):print(i,time.time()-t,flush=True)
    json.dump(O,open(f'olcum{mc}_{liste}','w'));print('bitti',time.time()-t)
