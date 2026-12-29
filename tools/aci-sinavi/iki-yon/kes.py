import cv2,json
B='/home/claude/gercek/otd/Data/labvalidation-fixtures/subject2_session0_5-cameras/';C='/home/claude/gercek/otd/Data/sync_2-cameras/'
S={'S2_squat':[-8,-1,-55,-19,-3],'A_squats':[-6,-1],'A_squats-with-arm-raise':[1,0],'A_walk':[-54,23]};K=[]
for ad,ss in S.items():
    t=ad[2:];trc,ver=(B+'MarkerData/squats1.trc',lambda c:f'{B}Videos/Cam{c}/InputMedia/squats1/squats1.mov') if ad[0]=='S' else (C+f'OutputReference/{t}.trc',lambda c:f'{C}Videos/Cam{c}/InputMedia/{t}/{t}.mov')
    for c,s in enumerate(ss):
        q=cv2.VideoCapture(ver(c));i=0;print(ad,c,q.get(5),q.get(7))
        while True:
            ok,f=q.read()
            if not ok:break
            g=i+s
            if g>=0 and g%14==0:
                n=f'{ad}_c{c}_t{g:04d}';f=cv2.rotate(f,cv2.ROTATE_90_CLOCKWISE) if ad[0]=='A' else f;cv2.imwrite(f'k/{n}.jpg',f,[1,92]);K.append(dict(ad=n,yol=f'k/{n}.jpg',set=ad,cam=c,t=g,trc=trc,H=f.shape[0],W=f.shape[1]))
            i+=1
json.dump(K,open('g.json','w'));print(len(K))
