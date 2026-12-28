import cv2,json,os,glob
os.makedirs('k',exist_ok=True);K=[]
B='otd/Data/labvalidation-fixtures/subject2_session0_5-cameras/';C='otd/Data/sync_2-cameras/'
L=[('S2_squat',B+'MarkerData/squats1.trc',{c:f'{B}Videos/Cam{c}/InputMedia/squats1/squats1.mov' for c in range(5)},8)]
for t in('squats','squats-with-arm-raise','walk'):L.append(('A_'+t,C+f'OutputReference/{t}.trc',{c:f'{C}Videos/Cam{c}/InputMedia/{t}/{t}.mov' for c in(0,1)},8))
for ad,trc,V,st in L:
    for c,v in V.items():
        q=cv2.VideoCapture(v);i=0
        while True:
            ok,f=q.read()
            if not ok:break
            if i%st==0:
                n=f'{ad}_c{c}_{i:04d}';f=cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE) if ad[0]=='A' else f;cv2.imwrite(f'k/{n}.jpg',f,[1,90]);K.append(dict(ad=n,yol=f'k/{n}.jpg',set=ad,cam=c,f=i,trc=trc,H=f.shape[0],W=f.shape[1]))
            i+=1
json.dump(K,open('g.json','w'));print(len(K))
