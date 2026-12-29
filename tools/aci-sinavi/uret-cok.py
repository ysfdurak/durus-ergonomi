import subprocess,time,json,os,random,sys
from playwright.sync_api import sync_playwright
par=int(sys.argv[1]);po=8300+par
s=subprocess.Popen(['python3','-m','http.server',str(po),'-d','/home/claude/deneme'],stdout=-3,stderr=-3);time.sleep(1)
A=[a for a in sorted(os.listdir('av')) if '_Adult_' in a][par::2];R=random.Random(900+par);os.makedirs('cok',exist_ok=True);K=[]
U=R.uniform
def durus():
    t=R.choice([U(-8,8),U(0,30),U(20,60),U(50,95)]);u=R.choice([U(-10,25),U(20,70),U(60,140)]) if t<60 else U(30,95)
    esit=R.random()<.6;l=U(0,115);k=R.choice([3,U(3,25),U(20,100)]) if t<60 else U(3,30)
    return dict(trunk=t,side=R.choice([0,0,U(-28,28)]),twist=R.choice([0,0,U(-45,45),U(-45,45)]),neck=R.choice([0,U(-20,45),U(0,45)]),uaR=u,uaL=u+U(-8,8) if esit else U(-10,110),laR=l,laL=l+U(-8,8) if esit else U(0,110),wr=U(-25,25),abd=R.choice([4,U(0,20),U(15,75)]) if t<60 else U(0,20),knL=k,knR=k if R.random()<.7 else 3,adim=R.choice([0,0,U(0,25)]))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':960,'height':720});pg.on('pageerror',lambda e:print('hata',e))
    pg.goto(f'http://localhost:{po}/render.html');pg.wait_for_function('window.hazir')
    for a in A:
        try:pg.evaluate('([a,d])=>kur(a,d)',[a,[f for f in sorted(os.listdir('av/'+a)) if f.endswith('.png')]])
        except Exception as e:print(a,str(e)[:200]);continue
        for d in range(16):
            P=durus()
            for q in range(4):
                az=U(-15,15) if q==0 else U(-125,125);c=dict(az=az,h=R.choice([1.2,1.5,1.5,2.0,2.6]),uz=U(2.8,4.2),tohum=R.randint(1,99999),masa=R.random()<.25)
                g=pg.evaluate('([p,c])=>poz(p,c)',[P,c]);n=f'{a}_{d:02d}_{q}';pg.screenshot(path=f'cok/{n}.jpg',type='jpeg',quality=88);K.append(dict(ad=n,yol='cok/'+n+'.jpg',kisi=a,durus=P,cam=c,W=g['W'],az=az))
        print(a,len(K),flush=True);json.dump(K,open(f'cok{par}.json','w'))
    b.close()
s.kill();print('uretim bitti')
