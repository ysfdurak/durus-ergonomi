import subprocess,shutil,time,json,os,random,base64,sys
from playwright.sync_api import sync_playwright
CALISMA=os.getcwd();shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)),'render.html'),CALISMA)
s=subprocess.Popen(['python3','-m','http.server','8171','-d',CALISMA],stdout=-3,stderr=-3);time.sleep(1)
dene=len(sys.argv)>1
R=random.Random(20261228);out='kare';os.makedirs(out,exist_ok=True);K=[]
def durus(i):
    t=[0,8,20,35,50,70,88,-10][i%8]+R.uniform(-4,4);u=R.choice([0,20,45,70,90,125])+R.uniform(-6,6)
    if t>60:u=R.choice([45,70,90])+R.uniform(-6,6)
    esit=R.random()<.65;l=R.choice([5,30,60,90,110])+R.uniform(-5,5);k=R.choice([3,3,8,25,60,95]) if t<60 else R.choice([3,8,25])
    return dict(trunk=t,side=R.choice([0,0,0,18,-18]),twist=R.choice([0,0,0,28,-28]),neck=R.choice([0,12,25,40])+R.uniform(-4,4),uaR=u,uaL=u if esit else R.choice([0,40,90]),laR=l,laL=l if esit else R.choice([10,60,100]),wr=R.choice([0,0,20,-20]),abd=R.choice([4,4,4,35,60]) if t<60 else 6,knL=k,knR=k if R.random()<.7 else 3,adim=R.choice([0,0,12,20]))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--ignore-gpu-blocklist','--enable-unsafe-swiftshader']);pg=b.new_page(viewport={'width':960,'height':720});pg.on('console',lambda m:print('js',m.text[:200]) if m.type=='error' else None);pg.on('pageerror',lambda e:print('hata',e))
    pg.goto('http://localhost:8171/render.html');pg.wait_for_function('window.hazir')
    for a in sorted(os.listdir('av')):
        i=pg.evaluate('([a,d])=>kur(a,d)',[a,[f for f in sorted(os.listdir('av/'+a)) if f.endswith('.png')]])
        if dene:print(a,json.dumps(i)[:900])
        for d in range(2 if dene else 12):
            P=durus(d*3+1 if dene else d);t=time.time()
            for az in ([90,45,0] if dene else [90,65,45,20,0,115]):
                c=dict(az=az+(0 if dene else R.uniform(-6,6)),h=R.choice([1.3,1.5,1.5,2.4]),uz=R.uniform(3.0,3.9),tohum=R.randint(1,99999),masa=R.random()<.25)
                if R.random()<.5 and not dene and az in(90,65,115):c['az']=-c['az']
                g=pg.evaluate('([p,c])=>poz(p,c)',[P,c]);n=f'{a}_{d:02d}_{az:03d}';pg.screenshot(path=f'{out}/{n}.jpg',type='jpeg',quality=88);K.append(dict(ad=n,kisi=a,durus=P,cam=c,W=g['W'],P2=g['P2'],az=az))
        print(a,len(K),flush=True)
    b.close()
json.dump(K,open('kare.json','w'));s.kill()
