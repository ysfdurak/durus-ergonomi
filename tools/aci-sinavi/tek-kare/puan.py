import http.server,threading,functools,json
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/durus-ergonomi'));threading.Thread(target=s.serve_forever,daemon=True).start()
K=json.load(open('/home/claude/hs/puan.json'))
JS='''([K,is])=>{const D=window.__durus,S={},cl=x=>JSON.parse(JSON.stringify(x)),BG={ear:['neck'],sh:['trunk','neck','ua','la'],el:['ua','la','wr'],wr:['la','wr'],hd:['wr'],hip:['trunk','neck','ua','kn'],kn:['kn'],an:['kn']};let sd=5;const rn=()=>{sd=sd*16807%2147483647;return sd/2147483647};
const fk=(a,b)=>{let d=Math.abs(a-b)%360;return d>180?360-d:d};
for(const k of K){const res={poseLandmarks:k.L.map(p=>({x:p[0],y:p[1],z:0,visibility:p[2]})),poseWorldLandmarks:k.W.map((p,i)=>({x:p[0],y:p[1],z:p[2],visibility:k.L[i][2]}))};const d=D._poz.pozOku(res,{width:960,height:720},k.right?'sag':'sol');if(!d.a3||!d.pts.sh||!d.pts.hip)continue;
 const r0={type:'posture',ov:{},adj:{...D.ADJ0,work:is},facing:d.facing,points:d.pts,a3:d.a3,w3:d.w3,oran:d.oran,yan:d.yan,auto:true};const pc=r=>D.postureCompute(r),b=pc(r0),m=b.m;const ov={};for(const q of['trunk','neck','ua','la','wr','kn'])ov[q]=k.t[q]??b.a[q];ov.wr=b.a.wr;const g=pc({...r0,ov})[m];
 const G=Object.keys(k.G).filter(x=>d.pts[x]);const duz=(ks,eski)=>{const r=cl(r0);if(eski)delete r.w3;for(const x of ks){r.points[x]=k.G[x];BG[x].forEach(z=>delete r.a3[z]);if(r.w3)r.w3.t=[...(r.w3.t||[]),x];}return pc(r)[m]};
 const kr=(D.kritikNokta(r0)||[]).map(x=>x.k).filter(x=>G.includes(x)),ra=[...G].sort(()=>rn()-.5).slice(0,kr.length);
 const e=(ad,x)=>{for(const z of[k.z,'hepsi']){const q=((S[z]??={})[ad]??=[0,0,0]);q[0]++;q[1]+=Math.abs(+x.txt-+g.txt);q[2]+=x.lv===g.lv}};
 e('0 dokunulmadan',b[m]);e('1 bütün noktalar, eski yöntem',duz(G,1));e('2 bütün noktalar, yeni yöntem',duz(G));e('3 yalnız gösterilen noktalar, yeni',duz(kr));e('4 aynı sayıda rastgele nokta, yeni',duz(ra));
 for(const z of[k.z,'hepsi'])((S[z].sayi??=[]).push(kr.length));}
 return S;}'''
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(bypass_csp=True);pg=c.new_page();pg.on('pageerror',lambda e:print('HATA',e));pg.goto(f'http://127.0.0.1:{s.server_port}/');pg.wait_for_timeout(500)
    for i in('lift','fixed'):
        S=pg.evaluate(JS,[K,i]);print('##',i)
        for z in sorted(S):
            n=S[z].pop('sayi');print(z,'gösterilen nokta ort %.1f, hiç yok %%%d'%(sum(n)/len(n),100*sum(x==0 for x in n)/len(n)))
            for a in sorted(S[z]):q=S[z][a];print('   ',a.ljust(38),q[0],'puan farkı %.2f'%(q[1]/q[0]),'düzey doğru %%%.0f'%(100*q[2]/q[0]))
