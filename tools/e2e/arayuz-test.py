# Duruş arayüz testleri (gerçek Chromium, Playwright). Aralık 2026 kullanıcı gözüyle incelemede doğrulanan bulguların
# korumasıdır: önce–sonra aynı yöntem (C1, C44, C49), yeniden ölçümün güncel durum sayılması (C2, C50), İngilizce sayfada ve
# dışa aktarmalarda Türkçe kalmaması (C3–C6, C31), aralık dışı değerde görünür uyarı (C8, C11, C19, C21, C22, C39),
# odak kaybı (C7), Escape ve pencere adı (C37, C38), dil geçişinde aynı sayfa (C48), formların boş açılması ve
# “Örnek değerleri doldur” (C24), saha kaydından forma geçişte örnek değer karışmaması (C25), Fine-Kinney frekansının
# kaydın süresinden, şiddetin yöntemin en üst risk bandından önerilmesi ve şiddet 1/3 tanımlarının ayrışması (C14–C16),
# İngilizcede tarih biçimi (C46), raporda iç geliştirme notu kalmaması (C18), KIM-LHC duruş satırlarında yazılı kaynağın
# olmadığının ekranda yazması (C28), OCRA puanının tek ondalığa yuvarlanması (C36).
# Kullanıcı kararları (14 Aralık 2026): OCRA “Bu bölümde sorun yok (tümü 0)” ve “toplu seçildi” işareti (kayıt, PDF),
# KIM-LHC “Piktogramı resmî BAuA formunda gör” (yalnız BAuA adresine yeni sekme; dil, sayfa, gömme ve kaynak yükleme yok),
# “İşyeri kuralları” (Nordik az katılım ve Fine-Kinney F 10 eşiği; varsayılan etiketi, “İşyeri kuralı” metni, yedekle taşınma).
# Geri bildirim bölümü: iki dilde doğru adres, GitHub bağlantısı, açılırken dış istek yok (uzman geri bildirimi, 14 Aralık 2026).
#
# Çalıştırma (depo kökünde):
#   pip install playwright pypdf openpyxl && python -m playwright install chromium
#   python3 tools/e2e/arayuz-test.py            # kendi sunucusunu boş bir portta açar
import contextlib, functools, http.server, io, json, os, re, socket, sys, tempfile, threading, zipfile
from playwright.sync_api import sync_playwright

KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TR_HARF = re.compile(r'[çğıöşüÇĞİÖŞÜ]')
# İngilizce sayfada Türkçe harfi olmayan ama Türkçe olan, daha önce sızmış sözcükler
TR_SOZ = re.compile(r'\b(Eksik|Kaydet|tahmin\w*|yedek|gorev|kayit_id|sonra|Kapat|Başka|bölge)\b')
# Görünür metinde izinli Türkçe: uygulamanın adı ve dil düğmesi
IZINLI = ['Türkçe sürüm', 'Türkçe', 'Duruş']   # uzundan kısaya

hatalar = []
def denetle(kosul, ileti):
    print(('  ✓ ' if kosul else '  ✗ ') + ileti)
    if not kosul: hatalar.append(ileti)

def tr_kalan(metin):
    t = metin
    for w in IZINLI: t = t.replace(w, '')
    return sorted(set(re.findall(r'\S*[çğıöşüÇĞİÖŞÜ]\S*', t)) | set(TR_SOZ.findall(t)))

@contextlib.contextmanager
def sunucu():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    class Sessiz(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    h = functools.partial(Sessiz, directory=KOK)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', port), h)
    srv.handle_error = lambda *a: None   # sayfa kapanırken yarım kalan indirmeler (BrokenPipe) çıktıyı kirletmesin
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try: yield f'http://127.0.0.1:{port}/'
    finally: srv.shutdown()

def acilar(pg, d):
    for k, v in d.items():
        pg.fill(f'[data-ang="{k}"]', str(v))

def yeni_sayfa(b, url, w=1366, h=900, dil='en-GB'):
    ctx = b.new_context(viewport={'width': w, 'height': h}, accept_downloads=True, locale=dil, bypass_csp=True)
    pg = ctx.new_page(); pg._hatalar = []
    pg.on('pageerror', lambda e: pg._hatalar.append(str(e)))
    pg.goto(url); pg.wait_for_function('window.__durus&&window.__durus.S'); return pg

def yontem(pg, k):
    """Yöntem seç; kartlı formda yöntem listesi kapalıysa önce aç."""
    if pg.is_hidden('#ftabs'): pg.click('#fTabsT')
    pg.click(f'#ftabs [data-ftab="{k}"]')

def git(pg, v): pg.evaluate("v=>{location.hash===('#'+v)?dispatchEvent(new HashChangeEvent('hashchange')):location.hash=v}", v); pg.wait_for_timeout(60)

def rap(pg, yer, tur):
    """“Rapor oluştur” → PDF ya da Excel. yer: p (duruş), f (form), site (işyeri)."""
    if yer == 'site': git(pg, 'stations')
    if yer == 'f' and pg.is_hidden('#fRap'): pg.click('#fSteps li:last-child button')   # adımlı formda düğme sonuç adımında
    if yer in 'pf' and not pg.input_value('[data-yer]:visible'): pg.fill('[data-yer]:visible', 'Rampa')   # rapor önce kaydeder, yer gerekir
    pg.click(f'#{yer}Rap'); pg.click('#rapPdf' if tur == 'pdf' else '#rapXl')
    if yer == 'site': git(pg, 'report')

def yer(pg, ad, sayi=None, dugme='#fSave'):
    """“Nerede?” alanına istasyon adını yaz ve kaydet; istasyon kendiliğinden oluşur."""
    pg.fill('[data-yer]:visible', ad); pg.click(dugme); pg.wait_for_timeout(200)
    if sayi: pg.evaluate("([a,n])=>{const s=window.__durus.S.stations.find(x=>x.name===a); if(s)s.workers=n;}", [ad, str(sayi)])

def hepsi(pg):
    """Adımlı formun bütün adımlarını ve sonucu aynı anda göster (alan kurallarını tek tek adım gezmeden sınamak için)."""
    pg.add_style_tag(content='#fFields [data-ks][hidden],.fwrap>div[hidden]{display:block!important}details::details-content{content-visibility:visible;display:block}')

def adim(pg, n): pg.click(f'#psteps [data-pgo="{n}"]')

def elle_ac(pg, ac, is_turu='move'):
    """İş türü → açıları elle gir → sonuç adımı."""
    if pg.is_visible('#pWork'): pg.click(f'[data-work="{is_turu}"]')
    pg.click('#noImgBtn'); acilar(pg, ac); adim(pg, 5)

def duruş_kaydı(pg, ac, istasyon=None, is_turu='move'):
    """Görüntüsüz duruş analizi: açıları elle gir ve kaydet. istasyon verilirse yeni istasyon penceresi doldurulur."""
    git(pg, 'posture'); elle_ac(pg, ac, is_turu)
    # ilk kayıtta yer “Nerede?” alanına yazılır (C51); istasyon kaydederken oluşur
    if istasyon: yer(pg, istasyon, 6, '#saveBtn')
    else: pg.click('#saveBtn')
    pg.wait_for_function("document.querySelector('#saveBtn').textContent.length>0&&window.__durus.S.records.length>0")
    pg.wait_for_timeout(200)

def test_is_turu(b, base):
    print('İş türü → yöntem, adımlar ve risk tablosu (16 Aralık 2026)')
    AG = {'trunk': 73, 'neck': 0, 'ua': 53, 'la': 39, 'wr': 32, 'kn': 47}
    pg = yeni_sayfa(b, base + '#posture', dil='tr-TR')
    denetle(pg.is_visible('#pWork') and pg.is_hidden('#pSrc') and pg.is_disabled('#psteps [data-pgo="2"]'), 'iş türü seçilmeden kare adımına geçilmiyor')
    duruş_kaydı(pg, AG, istasyon='Rampa', is_turu='lift')
    son = "(()=>{const p=s=>s.hidden?'':s.innerText;return [...document.querySelectorAll('[data-pane]')].map(p).filter(Boolean).length})()"
    denetle(pg.evaluate(son) == 1 and pg.is_visible('#res_reba'), 'kaldırma işinde yalnız REBA sonucu görünüyor')
    ekran = re.search(r'= (\S+)', pg.inner_text('#pRisk')).group(1)
    git(pg, 'report'); tr = pg.inner_text('#riskTbl tbody tr')
    denetle('REBA' in tr and 'RULA' not in tr, 'risk tablosuna REBA girdi, RULA girmedi')
    denetle(ekran in re.split(r'\s+', tr), f'sonuç adımındaki risk ({ekran}) tabloyla aynı')
    with pg.expect_download() as d: rap(pg, 'site', 'xl')
    z = zipfile.ZipFile(d.value.path()); x = z.read('xl/sharedStrings.xml').decode('utf8')
    denetle('REBA skor' in x and 'RULA skor' not in x and 'Yük kaldırma / taşıma' in x, 'Excel yalnız kullanılan yöntemi ve iş türünü yazıyor')
    # oturarak iş: RULA, diz açısı ve kavrama sorulmaz; ayak desteği bacak puanını değiştirir
    git(pg, 'posture'); pg.click('#cancelBtn'); pg.click('[data-work="sit"]'); pg.click('#noImgBtn')
    denetle(pg.is_hidden('[data-ang="kn"]') and pg.is_visible('[data-ang="wr"]'), 'RULA’da diz açısı sorulmuyor')
    adim(pg, 3); denetle(pg.is_disabled('#psteps [data-pgo="5"]'), 'açı girilmeden sonuca geçilmiyor')
    acilar(pg, {'trunk': 10, 'neck': 15, 'ua': 30, 'la': 80, 'wr': 10}); adim(pg, 4)
    denetle(pg.input_value('[data-adj="legMode"]') == 'sit' and pg.is_hidden('[data-adj="coupling"]') and pg.is_visible('[data-adj="laMidline"]'), 'oturma durumu hazır, yalnız RULA gözlemleri görünüyor')
    bacak = "(m)=>{const D=window.__durus;return D.postureCompute({points:{},facing:1,ov:{trunk:10},adj:{...D.ADJ0,work:'sit',legMode:m}}).rula.p.legs}"
    denetle([pg.evaluate(bacak, m) for m in ('sit', 'sit2')] == [1, 2], 'ayaklar desteksizse RULA bacak puanı 2')
    # çok sayıda duruş: OWAS
    pg.click('#psteps [data-pgo="1"]'); pg.click('[data-work="many"]'); adim(pg, 5)
    denetle(pg.is_visible('#res_owas') and pg.is_hidden('#res_rula'), 'iş türü değişince yöntem OWAS’a döndü')
    pg.click('[data-scgo]'); denetle(pg.is_visible('[data-ang="trunk"]') and pg.is_visible('.scen'), 'senaryoda değerler ve karşılaştırma birlikte görünüyor')
    pg.click('[data-scx]'); denetle(pg.is_hidden('[data-ang="trunk"]'), 'senaryodan çıkınca adım görünümüne dönüldü')
    # iş türü olmayan eski kayıt: puan ve rapor verilmez, kartta iş türü sorulur; seçilince yalnız o yöntem çıkar
    pg.evaluate("""()=>{const S=window.__durus.S,r=JSON.parse(JSON.stringify(S.records[0]));r.id='eski1';delete r.adj.work;r.img=null;r.thumb='data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';S.records.push(r);}""")
    git(pg, 'home'); kart = pg.locator('#homeRecent .item', has=pg.locator('[data-open="eski1"]'))
    metin = kart.inner_text(); denetle(not re.search(r'(REBA|RULA|OWAS) ', metin) and 'İş türünü seç' in metin, 'iş türü olmayan kayıtta üç yöntemin puanı yan yana çıkmıyor')
    git(pg, 'report'); denetle(pg.is_visible('#riskTbl') and 'RULA' not in pg.inner_text('#riskTbl'), 'iş türü olmayan kayıt risk tablosuna yanlış yöntemle girmiyor')
    git(pg, 'home'); kart.locator('button', has_text='İş türünü seç').click()
    denetle(pg.is_visible('#pWork'), 'eski kayıt açılınca iş türü soruluyor')
    denetle(pg.evaluate("(()=>{const D=window.__durus,r=D.postureCompute(D.S.records.find(x=>x.id==='eski1'));return r.m})()") is None, 'eski kaydın yöntemi sessizce değiştirilmedi')
    pg.click('[data-work="lift"]'); adim(pg, 5); pg.click('#saveBtn'); pg.wait_for_timeout(200)
    denetle(pg.evaluate("(()=>{const r=window.__durus.S.records.find(x=>x.id==='eski1');return r.adj.work==='lift'&&(r.thumb||'').startsWith('data:image/gif')})()"), 'iş türü seçilip kaydedilince tam karesi olmayan kaydın küçük resmi korunuyor')
    # küçük resmi yalnız büyük depoda duran kayıt (belleğe henüz gelmemiş) kaydedilince depodaki yerinin bağı silinmez
    pg.wait_for_function("window.__durus.S.records.find(x=>x.id==='eski1').thDb===true", timeout=10000)
    pg.evaluate("window.__durus.S.records.find(x=>x.id==='eski1').thumb=null")
    git(pg, 'home'); pg.locator('[data-open="eski1"]').first.click(); adim(pg, 5); pg.click('#saveBtn'); pg.wait_for_timeout(400); pg.reload()
    pg.wait_for_function("window.__durus&&window.__durus.S.records.some(x=>x.id==='eski1')", timeout=10000); pg.wait_for_timeout(500)
    denetle(pg.evaluate("(window.__durus.S.records.find(x=>x.id==='eski1').thumb||'').startsWith('data:image/gif')"), 'küçük resmi depoda duran kayıt düzeltilip kaydedilince resim kaybolmuyor')
    git(pg, 'home'); pg.locator('[data-open="eski1"]').first.click()
    adim(pg, 1)
    # telefon: yatay taşma yok
    pg.set_viewport_size({'width': 360, 'height': 740}); pg.click('[data-work="move"]'); pg.wait_for_timeout(150)
    denetle(pg.evaluate('document.documentElement.scrollWidth') <= 360, '360 px genişlikte yatay taşma yok')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_is_turu_degisimi(b, base):
    print('İş türü değişince: “Oturarak”ın oturma bilgisi “Çok sayıda duruş”a taşınmaz; sonuç sayısı bölünmez')
    pg = yeni_sayfa(b, base + '#posture', 1200, 900, 'tr-TR')
    elle_ac(pg, {'trunk': 73, 'neck': 0, 'ua': 53, 'la': 39, 'wr': 0}, 'sit')
    adim(pg, 1); pg.click('[data-work="many"]'); adim(pg, 3); acilar(pg, {'kn': 47}); adim(pg, 4); pg.fill('[data-adj="loadKg"]', '12'); adim(pg, 5)
    denetle('2-1-4-2' in pg.locator('[data-view="posture"] .result:visible').first.text_content(), 'OWAS kodu 2-1-4-2: iki diz bükük, oturuyor değil')
    git(pg, 'tasks'); pg.click('#advT'); yontem(pg, 'noise'); pg.click('#fExample')
    denetle(pg.evaluate("(()=>{const n=document.querySelector('#fResult .num');return n.getBoundingClientRect().height<=parseFloat(getComputedStyle(n).fontSize)*1.3})()"), 'gürültü sonucu tek satırda')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_uzun_yer_adi(b, base):
    print('PDF form: yer adı uzun olsa da tek sayfa, fotoğraf ve çizimler yerinde')
    try: import pypdf
    except ImportError: print('  (pypdf yok, atlandı)'); return
    metin = {}
    for yer_adi in ('Rampa', 'Yükleme alanı 3 numaralı kapının önü, akşam vardiyası'):
        pg = yeni_sayfa(b, base + '#posture', 1200, 900, 'tr-TR'); pg.click('[data-work="lift"]'); pg.wait_for_timeout(200); pg.click('#sampleBtn')
        pg.wait_for_selector('#pWork', state='hidden'); pg.wait_for_timeout(600); pg.click('#autoBtn')
        pg.wait_for_function("!document.querySelector('#psteps [data-pgo=\"4\"]').disabled", timeout=60000)
        adim(pg, 4); pg.fill('[data-adj="loadKg"]', '12'); adim(pg, 5); pg.fill('[data-yer]:visible', yer_adi)
        with pg.expect_download(timeout=60000) as d: rap(pg, 'p', 'pdf')
        r = pypdf.PdfReader(d.value.path()); denetle(len(r.pages) == 1, f'“{yer_adi[:20]}”: tek sayfa ({len(r.pages)})')
        denetle(len(r.pages[0].images) == 1, 'çalışma duruşu fotoğrafı sayfada')
        x = []; r.pages[0].extract_text(visitor_text=lambda t, cm, tm, *_: x.append((t.strip(), cm[4] + tm[4] * cm[0])) if t.strip() else None)
        yerler = [round(k) for t, k in x if t.startswith(('Gövde 73', 'Boyun 0', 'Diz 47', 'Üst kol 53', 'Ön kol 39', 'Bilek 0'))]
        denetle(len(yerler) == 6 and all(abs(p - q) > 30 for i, p in enumerate(yerler) for q in yerler[:i]), f'altı açı çizimi yan yana, üst üste binmiyor {yerler}')
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_video_tarama(b, base):
    print('Videoyu tara: ilk kez gelen kullanıcı yer adını aynı yerde yazıp taramayı bitirebiliyor (gerçek video, gerçek model)')
    pg = yeni_sayfa(b, base + '#posture', 390, 844, 'tr-TR'); pg.click('[data-work="lift"]')
    pg.set_input_files('#fileIn', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kisa-video.webm')); pg.wait_for_selector('#player:not([hidden])')
    pg.wait_for_function("document.querySelector('#vid').videoWidth>0"); denetle(pg.is_visible('#scanBtn') and pg.locator('#scanBtn').bounding_box()['y'] < pg.locator('#vid').bounding_box()['y'], 'video açılınca tarama görünür ve oynatıcının üstünde')
    pg.click('details.scanayar summary'); pg.select_option('#scanStep', '1')
    pg.click('#scanBtn'); denetle(pg.locator('[data-yer].need:visible').count() == 1, 'yer yazılmadan taranınca görünen bir yer alanı işaretleniyor')
    pg.fill('[data-yer]:visible', 'Rampa'); pg.click('#scanBtn'); pg.wait_for_selector('#scanGo', timeout=180000)
    n = pg.evaluate("window.__durus.S.records.filter(r=>r.scan).length"); denetle(n >= 2, f'{n} kare kaydedildi')
    puanlar = pg.evaluate("window.__durus.S.records.filter(r=>r.scan).map(r=>{const m=window.__durus.primary(r).m; return [m.lv,m.v,r.time,r.id,r.kararsiz?0:1]})"); en = max(puanlar, key=lambda x: (x[4], x[0], x[1]))
    pg.click('#scanKotu'); pg.wait_for_function("window.__durus.cur&&window.__durus.cur.img")
    acik = pg.evaluate("[window.__durus.cur.id,window.__durus.primary(window.__durus.cur).m.v,window.__durus.cur.time]")
    denetle(acik[1] == en[1] and any(x[3] == acik[0] for x in puanlar), f'en kötü kare açıldı: {acik} (en yüksek {en[:3]})')
    denetle(pg.is_visible('#cv') and pg.is_visible('#pRap'), 'kare sonucuyla açık, rapor düğmesi yanında')
    kare = pg.evaluate("[document.querySelector('#vid').currentTime,window.__durus.cur.time]"); denetle(abs(kare[0] - kare[1]) < .1, f'görüntü o anın karesi {kare}')
    git(pg, 'stations'); pg.wait_for_timeout(200); denetle('Rampa' in pg.inner_text('#stList'), 'sonuçlar Rampa istasyonunda')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_model_sifirlama(b, base):
    print('Otomatik nokta: sonuç daha önce açılan fotoğrafa bağlı değil; geriye eğik gövdede yön uyarısı, güvenilmez karede uyarı')
    kok = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    def coz(pg, ad):
        pg.goto(base + '#posture'); pg.evaluate("document.querySelector('[data-work=lift]').click()"); pg.set_input_files('#fileIn', os.path.join(kok, 'ornek', ad)); pg.wait_for_timeout(700)
        pg.click('#autoBtn'); pg.wait_for_function("!document.querySelector('#autoBtn').disabled", timeout=90000)
        return pg.evaluate("Object.fromEntries(Object.entries(window.__durus.cur.points).map(([k,p])=>[k,[Math.round(p.x),Math.round(p.y)]]))")
    yalniz = yeni_sayfa(b, base + '#posture', 1200, 900, 'tr-TR'); tek = coz(yalniz, 'uzanma.jpg'); yalniz.context.close()
    pg = yeni_sayfa(b, base + '#posture', 1200, 900, 'tr-TR'); ilk = coz(pg, 'kaldirma.jpg'); pg.click('#cancelBtn', force=True) if pg.is_visible('#cancelBtn') else None
    pg.evaluate("location.hash='#stations'"); pg.evaluate("location.hash='#posture'")
    pg.evaluate("document.querySelector('[data-work=lift]').click()"); pg.set_input_files('#fileIn', os.path.join(kok, 'ornek', 'uzanma.jpg')); pg.wait_for_timeout(700)
    pg.click('#autoBtn'); pg.wait_for_function("!document.querySelector('#autoBtn').disabled", timeout=90000)
    ikinci = pg.evaluate("Object.fromEntries(Object.entries(window.__durus.cur.points).map(([k,p])=>[k,[Math.round(p.x),Math.round(p.y)]]))")
    fark = max([abs(a - c) for k in tek for a, c in zip(tek[k], ikinci.get(k, [9999, 9999]))] or [9999])
    denetle(len(ilk) >= 5 and len(tek) >= 5 and fark <= 3, f'ikinci açılan fotoğraf tek başına açılanla aynı çözülüyor (en büyük fark {fark} piksel)')
    denetle(not pg.evaluate("!!window.__durus.cur.kararsiz") and 'güvenilir bulunamadı' not in pg.inner_text('#pWarn'), 'düzgün karede "güvenilir bulunamadı" uyarısı yok')
    g0 = pg.evaluate("window.__durus.postureCompute(window.__durus.cur).a.trunk"); yon = pg.evaluate("window.__durus.cur.facing")
    pg.click(f'#facingSeg [data-f="{-yon}"]'); g1 = pg.evaluate("window.__durus.postureCompute(window.__durus.cur).a.trunk")
    denetle(abs(g0 + g1) < 1 and g0 > 15 and 'geriye' in pg.inner_text('#pWarn'), f'yön ters seçilince gövde {g0:.0f}° → {g1:.0f}° ve uyarı çıkıyor')
    pg.evaluate("(()=>{const c=window.__durus.cur; c.kararsiz=true;})()"); pg.click(f'#facingSeg [data-f="{yon}"]')
    denetle('güvenilir bulunamadı' in pg.inner_text('#pWarn') and 'geriye' not in pg.inner_text('#pWarn'), 'güvenilmez karede uyarı çıkıyor, yön düzelince geriye uyarısı kalkıyor')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_yontem_uyusmazligi(b, base):
    print('Yeniden ölçüm farklı yöntemle yapılırsa önleme bağlanmaz')
    pg = yeni_sayfa(b, base + '#posture', dil='tr-TR')
    duruş_kaydı(pg, {'trunk': 70, 'neck': 25, 'ua': 60, 'la': 50, 'wr': 20, 'kn': 40}, istasyon='Rampa')
    pg.click('#pTips [data-tipact="0"]'); pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(150)
    git(pg, 'actions'); pg.click('[data-arem]')
    denetle(pg.is_visible('#pSrc'), 'yeniden ölçüm önceki iş türüyle kare adımından başlıyor')
    adim(pg, 1); pg.click('[data-work="fixed"]'); elle_ac(pg, {'trunk': 10, 'neck': 5, 'ua': 20, 'la': 80, 'wr': 5}); pg.click('#saveBtn'); pg.wait_for_timeout(200)
    denetle(not pg.evaluate("window.__durus.S.actions[0].ver"), 'RULA kaydı REBA önlemine bağlanmadı')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_kartli_kim(b, base):
    print('Kartlı KIM akışı: duruş çifti, adımlar, zorunlu alan, canlı puan, kayıt (16 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#tasks', w=390, h=844, dil='tr-TR')
    yontem(pg, 'kim19'); pg.click('#fFwd')
    denetle(pg.locator('#fFields .ferr').count() == 3 and pg.is_visible('[data-ff="kg"]'), 'boş adımda ilerlenmiyor, 3 alan işaretli')
    pg.fill('[data-ff="n"]', '220'); pg.fill('[data-ff="kg"]', '12'); pg.click('[data-kv="hd"][data-v="0"]'); pg.click('#fFwd')
    # Varsayılan görünüm resmî form düzeni: sol blok 0–9, sağ blok 10–20, aynı sıra
    denetle(pg.evaluate("[...document.querySelectorAll('.pwb')].map(b=>[...b.querySelectorAll('[data-v]')].map(x=>x.dataset.v).join()).join('|')") == '0,3,5,7,9|10,13,15,18,20', 'duruş tablosu resmî formun blok ve satır sırasında')
    pg.click('.pwb [data-v="13"]'); denetle(pg.input_value('[data-ff="pw"]') == '13' and pg.get_attribute('.pwb [data-v="13"]', 'aria-pressed') == 'true', 'satıra dokununca puan seçiliyor')
    yanlis = [v for v in (0, 3, 5, 7, 9, 10, 13, 15, 18, 20) if not (pg.click(f'.pwb [data-v="{v}"]') or pg.input_value('[data-ff="pw"]') == str(v))]
    denetle(not yanlis, f'10 duruş satırının hepsi kendi puanını veriyor {yanlis}')
    pg.click('.pwb [data-v="7"]'); pg.click('#fSteps [data-fgo="3"]')
    denetle(pg.is_hidden('#fResult') and pg.is_visible('[data-kv="tw"][data-v="0"]'), 'eksik alanla sonuca gidilmiyor, eksik adım açılıyor')
    pg.click('[data-fzero^="tw"]'); pg.click('[data-kv="tw"][data-v="1"]'); pg.click('#fFwd'); pg.click('[data-kyok]'); pg.click('[data-kv="org"][data-v="2"]')
    denetle('77' in pg.inner_text('#fLive'), 'canlı puan 77: 3,5 × (12 + 0 + 8 + 0 + 2)')
    pg.click('#fFwd'); denetle(pg.inner_text('#fResult .num') == '77' and 'Fine-Kinney' in pg.inner_text('#fRisk'), 'sonuç adımında puan ve risk satırı')
    yer(pg, 'Rampa', 4, '#fSave')
    denetle(pg.locator('#fResult .iki > div').count() == 2 and '63' in pg.inner_text('#fResult .iki'), 'erkek (63) ve kadın (77) puanı yan yana')
    # çıktılar: form başlığı, bütün bölümler, seçili satırlar, iki puan; çalışan adı uygulamada tutulmaz
    with pg.expect_download() as d: rap(pg, 'f', 'xl')
    z = zipfile.ZipFile(d.value.path()); x = z.read('xl/sharedStrings.xml').decode('utf8')
    denetle(all(t in x for t in ('Çalışanın Adı/Sicili', 'Lokasyon: ', 'Değerlendirmeyi Yapanın Görevi', 'ZAMAN AĞIRLIĞI', 'YÜK AĞIRLIĞI', 'KONUM AĞIRLIĞI', 'UYGULAMA AĞIRLIĞI', 'RİSK SKORU = ', '● 7', '● İki elle, simetrik', '● Yok')), 'Excel formu basılı formun başlıkları ve bölümleriyle, seçilen satırlar işaretli')
    # her duruş hücresinde doğru çizim: ilk 4 resim açıklama satırı, kalan 20'nin sırası resmî tablodaki dik/hafif/derin/çömelme gruplarıyla aynı olmalı
    import hashlib
    rel = dict(re.findall(r'Id="(\w+)"[^>]*Target="\.\./media/([^"]+)"', z.read('xl/drawings/_rels/drawing1.xml.rels').decode()) or [(a, b) for b, a in re.findall(r'Target="\.\./media/([^"]+)"[^>]*Id="(\w+)"', z.read('xl/drawings/_rels/drawing1.xml.rels').decode())])
    sira = [hashlib.md5(z.read('xl/media/' + rel[e])).hexdigest() for e in re.findall(r'r:embed="(\w+)"', z.read('xl/drawings/drawing1.xml').decode())]
    bek = [0,1,2,3, 0,0,1,2, 0,1,1,3, 1,1,2,2, 0,2,2,3, 0,3,3,3]; es = {}
    denetle(len(sira) == 24 and all(es.setdefault(g, h) == h for g, h in zip(bek, sira)) and len(set(es.values())) == 4, f'Excel: 4 açıklama ve 20 duruş çizimi doğru hücrede ({len(sira)})')
    sh = z.read('xl/worksheets/sheet1.xml').decode('utf8'); denetle('<v>63</v>' in sh and '<v>77</v>' in sh, 'Excel: 63 ve 77 sayı olarak yazılı')
    try:
        import pypdf
        with pg.expect_download(timeout=30000) as d: rap(pg, 'f', 'pdf')
        rd = pypdf.PdfReader(d.value.path()); t = ' '.join(p_.extract_text() for p_ in rd.pages)
        denetle(len(rd.pages) == 1 and all(w in t for w in ('Çalışanın Adı/Sicili', 'KONUM AĞIRLIĞI', 'RİSK BÖLGESİ', '63', '77')), f'PDF formu tek sayfa, başlık ve puanlar var ({len(rd.pages)})')
    except ImportError: print('  - pypdf yok, PDF formu atlandı')
    r_ = re.search(r'= (\S+)', pg.inner_text('#fRisk')).group(1)
    git(pg, 'report'); denetle(r_ in re.split(r'\s+', pg.inner_text('#riskTbl tbody tr')), f'sonuçtaki risk ({r_}) tabloyla aynı')
    # kayıt açılınca sonuç adımı, duruş çifti geri gelir
    pg.evaluate("location.hash='home'"); pg.click('#homeRecent [data-open]'); denetle(pg.is_visible('#fResult'), 'kayıt sonuç adımında açılıyor')
    pg.click('#fSteps [data-fgo="1"]'); denetle(pg.get_attribute('.pwb [data-v="7"]', 'aria-pressed') == 'true', 'kayıttan duruş satırı işaretli geldi')
    # senaryo: bütün alanlar ve karşılaştırma birlikte
    pg.click('#fSteps [data-fgo="3"]'); pg.click('[data-scgo]'); denetle(pg.is_visible('[data-ff="kg"]') and pg.is_visible('.scen') and pg.is_hidden('#fNav'), 'senaryoda bütün adımlar ve karşılaştırma görünüyor')
    pg.click('[data-scx]'); denetle(pg.is_hidden('[data-ff="kg"]'), 'senaryodan çıkınca adım görünümü')
    # dipnotlar ve 3 kg sınırı
    f = "(x)=>{const F=window.__durus.FORMS.kim19,d=Object.fromEntries(F.fields.filter(f=>f.id).map(f=>[f.id,f.def]));const m=F.calc({...d,...x});return [m.tips.some(t=>/KIM-ABP/.test(t[1])),!!m.warn]}"
    denetle(pg.evaluate(f, {'pw': '9'})[0] and not pg.evaluate(f, {'pw': '7'})[0] and pg.evaluate(f, {'pw': '0', 'far': '3'})[0], 'KIM-ABP önerisi 9 puandan ve sık uzak yükte çıkıyor (dipnot 3)')
    denetle(pg.evaluate(f, {'kg': '2'})[1] and not pg.evaluate(f, {'kg': '3'})[1], '3 kg altında kapsam uyarısı')
    # itme-çekme
    pg.evaluate("location.hash='tasks'"); yontem(pg, 'kimpp'); pg.click('[data-kv="veh"][data-v="drw"]'); pg.fill('[data-ff="kg"]', '450'); pg.click('[data-kv="tm"][data-v="dist"]'); pg.fill('[data-ff="dist"]', '1200'); pg.click('#fFwd')
    pg.click('[data-kv="way"][data-v="1"]'); pg.click('[data-kv="slope"][data-v="0"]'); pg.click('#fFwd'); pg.click('[data-kl="stop|1"]'); pg.click('[data-kl="turn|1"]'); pg.click('[data-kl="turn|1"]'); pg.click('#fFwd')
    for k, v in (('pos', 5), ('org', 0)): pg.click(f'[data-kv="{k}"][data-v="{v}"]')
    pg.click('#fFwd'); denetle(all(x in pg.inner_text('#fResult') for x in ('33', '42,9')), 'itme-çekme erkek 33: 3 × (4 + 1 + 1 + 0 + 5 + 0), kadın 42,9: × 1,3')
    g = "(x)=>{const F=window.__durus.FORMS.kimpp,d=Object.fromEntries(F.fields.filter(f=>f.id).map(f=>[f.id,f.def]));return F.calc({...d,veh:'drw',kg:'450',tm:'dist',dist:'1200',way:'1',slope:'0',pos:'5',org:'0',...x}).v}"
    denetle(pg.evaluate(g, {'sex': 'm'}) == 30 and pg.evaluate(g, {'sex': 'f'}) == 39 and pg.evaluate(g, {}) == 39, 'cinsiyeti seçili eski itme-çekme kaydının puanı değişmedi')
    denetle(pg.evaluate('document.documentElement.scrollWidth') <= 390, 'telefonda yatay taşma yok')
    # duruş analizinden yük taşınır; eski yöntemler eski görünümde
    yontem(pg, 'kim19'); pg.click('#fSteps [data-fgo="3"]'); pg.click('#fNew')
    pg.evaluate("location.hash='posture'"); elle_ac(pg, {'trunk': 70, 'neck': 10, 'ua': 50, 'la': 50, 'wr': 10, 'kn': 20}, 'lift'); adim(pg, 4); pg.fill('[data-adj="loadKg"]', '14'); adim(pg, 5); pg.click('[data-pf="kim19"]')
    denetle(pg.is_visible('[data-ff="kg"]') and pg.input_value('[data-ff="kg"]') == '14', 'duruş analizindeki yük KIM formuna taşındı')
    yontem(pg, 'noise'); denetle(pg.is_visible('#fResult') and pg.is_hidden('#fFwd') and pg.is_visible('#fRap') and pg.is_hidden('#ftabs'), 'adımsız formda sonuç yanda, yöntem listesi kapalı')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_aci_kilavuzu(b, base):
    print('Açı kılavuzu çizimleri: bölgeler hesapla aynı, dokununca açı girilir')
    pg = yeni_sayfa(b, base + '#posture', 390, 900, 'tr-TR')
    pg.click('[data-work="move"]'); pg.click('#noImgBtn')
    denetle(pg.locator('#angTable svg').count() == 6, 'REBA: altı açının çizimi var')
    denetle(pg.evaluate('document.documentElement.scrollWidth') <= 390, 'telefonda yatay taşma yok')
    pg.locator('#angTable [data-az^="trunk|40"]').dispatch_event('click')
    denetle(pg.input_value('[data-ang="trunk"]') == '40', 'gövdede 20–60° bölgesine dokununca 40° girildi')
    fark = pg.evaluate("""()=>{const D=window.__durus, f=[], N={trunk:'trunk',neck:'neck',ua:'ua',la:'la',wr:'wr'};
      for(const M of ['reba','rula'])for(const k in N){const w=M==='reba'?'move':'fixed';
        for(let v=k==='la'?0:k==='wr'?0:-39;v<=(k==='wr'?49:k==='neck'?59:k==='trunk'?109:149);v++){
          const svg=new DOMParser().parseFromString(D.aciSvg(k,v,M,true),'text/html'), on=[...svg.querySelectorAll('[data-az]')].filter(p=>p.querySelector('[stroke-width="2.2"]')).map(p=>+p.dataset.b);
          const z=D.aciBolge(M,k), p=D.postureCompute({points:{},facing:1,ov:{[k]:v},adj:{...D.ADJ0,work:w}})[M].p[k==='la'?'la':N[k]];
          if(on.length!==1||+z[on[0]][2]!==p)f.push([M,k,v,on.map(i=>z[i][2]).join(),p].join(' '));}}
      return f;}""")
    denetle(not fark, f'renkli bölge her açıda hesaptaki puanla aynı ({len(fark)} fark) ' + '; '.join(fark[:8]))
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_sade_akis(b, base):
    print('Sade akış: Nerede?, yük sorusu, kopyalama, adımlı NIOSH/OCRA')
    pg = yeni_sayfa(b, base + '#posture', 390, 844, 'tr-TR')
    pg.click('[data-work="lift"]'); pg.click('#noImgBtn'); acilar(pg, {'trunk': 42, 'neck': 25, 'ua': 60, 'la': 80, 'wr': 10, 'kn': 10}); adim(pg, 4)
    pg.click('#gozYok'); denetle(pg.is_hidden('#saveBtn') and pg.is_visible('#fsYuk.need'), 'yük yanıtlanmadan sonuca geçilmiyor')
    denetle(pg.is_hidden('[data-adj="coupling"]'), 'yük yokken kavrama sorulmuyor')
    pg.fill('[data-adj="loadKg"]', '-5'); adim(pg, 5); denetle(pg.is_hidden('#saveBtn'), 'aralık dışı yükle adım değişmiyor')
    pg.fill('[data-adj="loadKg"]', '12'); denetle(pg.is_visible('[data-adj="coupling"]'), 'yük girilince kavrama soruluyor')
    pg.click('[data-g="trunkTwist"]'); denetle(pg.is_checked('[data-adj="trunkTwist"]'), 'resimli düğme gözlemi işaretliyor'); pg.click('#pFwd')
    alt = pg.evaluate("document.querySelector('#saveBtn').getBoundingClientRect().bottom"); denetle(alt < 844 - 60, f'Kaydet ilk ekranda ({alt:.0f} px)')
    pg.click('#saveBtn'); denetle(pg.evaluate("window.__durus.S.records.length") == 0 and pg.is_visible('[data-yer].need'), 'yer yazılmadan kayıt yok')
    pg.click('#pRap'); denetle(pg.is_hidden('#rapDlg') and pg.evaluate("window.__durus.S.records.length") == 0, 'yer yazılmadan rapor da alınmıyor')
    pg.fill('[data-yer]:visible', 'Hat 3 › Paletleme'); pg.click('#pRap'); denetle(pg.is_visible('#rapDlg') and pg.evaluate("window.__durus.S.records.length") == 1, '“Rapor oluştur” önce kaydediyor'); pg.click('#rapX')
    pg.click('#pRap'); denetle(pg.evaluate("window.__durus.S.records.length") == 1, 'ikinci kez rapor alınca kayıt çoğalmıyor'); pg.click('#rapX')
    yer(pg, 'Hat 3 › Paletleme', dugme='#saveBtn'); pg.click('#saveBtn')
    S = pg.evaluate("(()=>{const S=window.__durus.S; return [S.records.length,S.stations.map(x=>x.name),S.tasks.map(x=>x.name)];})()")
    denetle(S == [1, ['Hat 3'], ['Paletleme']], f'“İstasyon › görev” yazınca ikisi de bir kez oluştu {S}')
    puan = pg.inner_text('#res_reba .num'); pg.evaluate("location.hash='home'"); pg.click('#homeRecent [data-kopya]'); adim(pg, 5)
    denetle(pg.inner_text('#res_reba .num') == puan and pg.input_value('[data-yer]:visible') == 'Hat 3' or pg.input_value('[data-yer]:visible') == 'Hat 3 › Paletleme', 'Yeniden ölç: aynı puan ve yer geldi')
    with pg.expect_download(timeout=30000) as d: rap(pg, 'p', 'xl')
    x = zipfile.ZipFile(d.value.path()).read('xl/sharedStrings.xml').decode('utf8'); denetle('Gövde · önceki analizden 42°' in x, 'formda kopyalanan açı “önceki analizden” yazıyor')
    adim(pg, 3); pg.fill('[data-ang="trunk"]', '10'); adim(pg, 5); pg.click('#saveBtn'); pg.wait_for_timeout(200)
    denetle(pg.evaluate("window.__durus.S.records.length") == 2 and pg.evaluate("window.__durus.S.stations.length") == 1, 'yeniden ölçüm ayrı kayıt, aynı istasyon')
    pg.evaluate("location.hash='home'"); pg.click('#telAna [data-mf="niosh"]'); pg.fill('[data-ff="kg"]', '12'); pg.click('[data-kv="cp"][data-v="0"]'); pg.click('#fFwd')
    denetle(pg.locator('.fld.ciz svg:visible').count() == 4, 'NIOSH: dört ölçünün çizimi var')
    for k, v in (('H', '30'), ('V', '75'), ('D', '50'), ('A', '0')): pg.fill(f'[data-ff="{k}"]', v)
    pg.fill('[data-ff="A"]', '-9'); pg.click('#fSteps [data-fgo="3"]'); denetle(pg.is_visible('[data-ff="A"]'), 'aralık dışı açıyla sonuca atlanmıyor'); pg.fill('[data-ff="A"]', '0'); pg.click('#fFwd')
    pg.select_option('[data-ff="F"]', '1'); pg.click('[data-kv="dur"][data-v="1"]'); pg.click('#fFwd'); denetle(pg.inner_text('#fResult .num') == '0,78', 'NIOSH 0,78: adım adım aynı sonuç')
    yontem(pg, 'ocra'); pg.click('#fExample'); pg.click('#fSteps [data-fgo="4"]'); denetle(pg.inner_text('#fResult .num') == '3,8', 'OCRA 3 × 1,33 × 0,95 = 3,8: adımlı formda aynı sonuç')
    denetle(pg.evaluate('document.documentElement.scrollWidth') <= 390, 'yatay taşma yok'); denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_diger_yontemler(b, base):
    print('Diğer yöntemler: sade liste, dokunarak doldurma, çalışan anketi')
    pg = yeni_sayfa(b, base + '#home', 390, 844, 'tr-TR')
    pg.click('#telAna [data-mgo="tasks"]')
    denetle(pg.locator('#ftabs .telis button:visible').count() == 5 and pg.locator('#ftabs [data-ftab="noise"]').is_visible() and pg.locator('#ftabs [data-ftab="rsi"]').count() == 0 and pg.is_hidden('#fTabsT'), 'beş düğme ve ortam ölçümü var, uzman yöntemleri kapalı, açık form yokken “Forma dön” yok')
    pg.click('#ftabs [data-ftab="nmq"]'); pg.click('#fFwd')
    denetle(pg.is_visible('[data-gr="neck"]') and 'Zorunlu' in pg.inner_text('#fFields'), 'boş anketle ilerlenmiyor')
    pg.evaluate("document.querySelector('#fSave').click()")
    denetle(pg.evaluate("window.__durus.S.records.length") == 0, 'boş anket “şikâyet yok” diye kaydedilmiyor')
    pg.click('[data-gr="lb"]'); pg.click('[data-gf="lb.d7"]'); pg.click('#fFwd'); pg.click('#fFwd')
    denetle(pg.inner_text('#fResult .num') == '1 bölge' and 'Güncel şikâyet' in pg.inner_text('#fResult'), 'bel + son 7 gün: güncel şikâyet')
    denetle(pg.is_visible('#fNote'), 'çalışan kodu alanı açık geliyor'); pg.fill('#fNote', 'Ç-01'); yer(pg, 'Rampa', 4, '#fSave')
    denetle(pg.inner_text('#fNew') == 'Sıradaki çalışan', 'kayıttan sonra “Sıradaki çalışan” çıkıyor'); pg.click('#fNew')
    denetle(pg.is_visible('[data-gr="lb"]') and pg.locator('[data-gr].on').count() == 0 and pg.input_value('#fNote') == '', 'sıradaki çalışan için anket boş açılıyor')
    pg.click('[data-gr="sh"]'); pg.click('[data-gyok]'); denetle(pg.locator('[data-gr].on').count() == 0, '“Hiçbirinde yok” bölgeleri temizliyor')
    pg.click('#fFwd'); pg.click('#fFwd'); pg.click('#fSave'); pg.wait_for_timeout(150)
    r = pg.evaluate("window.__durus.S.records.map(r=>[r.type,r.task,JSON.stringify(r.data.g)])")
    denetle(len(r) == 2 and r[0][1] == r[1][1] and r[0][2] == '{"lb":{"y12":true,"d7":true}}' and r[1][2] == '{}', f'iki anket aynı yere kaydedildi {r}')
    pg.evaluate("(()=>{const r=window.__durus.S.records[1]; delete r.data.yok; r.id='eski';})()"); git(pg, 'home'); pg.click('#homeRecent [data-open="eski"]')
    denetle('Şikâyet bildirilmedi' in pg.inner_text('#fResult') and 'NaN' not in pg.inner_text('.stickyRes'), 'eski şikâyetsiz anket kaydı yine sonucuyla açılıyor')
    for k in ('qec', 'rosa', 'lmm'):
        git(pg, 'home'); pg.click('#telAna [data-mgo="tasks"]'); pg.click(f'#ftabs [data-ftab="{k}"]')
        denetle(pg.locator('#fFields select:visible').count() == sum(1 for e in pg.locator('#fFields select:visible').all() if 'ksel' in (e.get_attribute('class') or '')), f'{k}: açılır liste yok, dokunarak seçiliyor')
        denetle(pg.evaluate('document.documentElement.scrollWidth') <= 390, f'{k}: yatay taşma yok')
    git(pg, 'home'); pg.click('#telAna [data-mgo="tasks"]'); pg.click('#ftabs [data-ftab="qec"]')
    pg.click('[data-kv="mode"][data-v="static"]'); denetle(pg.is_visible('[data-kv="Bs"][data-v="1"]') and pg.locator('[data-kv="Bm"]').count() == 0, 'QEC: durağan iş seçilince sabit duruş sorusu geliyor')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_sayi_alani(b, base):
    print('Sayı alanları: tekerlek ve ok tuşu değeri değiştirmez; ölçeklerin her değerinde yazı; tek işyeri sade')
    pg = yeni_sayfa(b, base + '#tasks', 1280, 800, 'tr-TR'); pg.click('#ftabs [data-ftab="noise"]')
    L = lambda i, c: f'[data-rf="rows.{i}.{c}"]'
    pg.click(L(0, 'L')); pg.keyboard.type('88'); pg.mouse.wheel(0, 120); pg.wait_for_timeout(80)
    denetle(pg.input_value(L(0, 'L')) == '88', 'tekerlek ses düzeyini değiştirmiyor')
    pg.click('[data-radd]'); denetle(pg.evaluate("document.activeElement.dataset.rf") == 'rows.1.L', 'yeni satır eklenince ilk hücresine geçiyor')
    pg.keyboard.press('ArrowUp'); denetle(pg.evaluate("document.activeElement.dataset.rf") == 'rows.0.L' and pg.input_value(L(0, 'L')) == '88', 'yukarı ok üst satıra geçiyor, değer aynı')
    pg.fill(L(0, 'T'), '30'); denetle('0–24' in pg.inner_text('#fFields'), '30 saat işaretlendi')
    bos = pg.evaluate("(()=>{const o=[],F=window.__durus.FORMS; for(const k in F)F[k].fields.forEach(f=>[f,...(f.cols||[])].forEach(c=>{if(c.o&&c.id!=='F')c.o.forEach(([v,l])=>{if(/^[\\d,.]+$/.test(l))o.push(k+'.'+c.id+':'+l);});})); return o;})()")
    denetle(not bos, 'yazısız ölçek değeri yok ' + ', '.join(bos[:6]))
    git(pg, 'stations'); denetle(pg.is_hidden('#siteSel'), 'tek işyerinde seçici yok')
    pg.click('#siteEdit'); pg.click('#siteYeni'); pg.fill('#editBody [data-df="name"]', 'Şube'); pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(120)
    denetle(pg.is_visible('#siteSel'), 'ikinci işyeri eklenince seçici geliyor')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_yayimlanmis_yontemler(b, base):
    print('Yayımlanmış değerler: HAL eylem sınırı (ACGIH 2018), OWAS eylem sınıfları ve DUET örnekleri (28 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#tasks', 1280, 800, 'tr-TR')
    hal = lambda d: pg.evaluate("d=>{const F=window.__durus.FORMS.hal,x={};F.fields.forEach(f=>{if(f.id)x[f.id]=f.def});const r=F.calc({...x,...d});return [r.lv,r.bd]}", d)
    # ACGIH 2018: TLV = 5,6 − 0,56 × HAL · AL = 3,6 − 0,56 × HAL (Yung ve ark. 2019, denklem 1.2 ile aynı). Beklenen düzey sınırdan bağımsız hesaplanır.
    kotu = []
    for h in range(0, 11):
        tlv, al = 5.6 - .56 * h, max(0, 3.6 - .56 * h)
        for n in ('0', '1', '2', '3', '4', '5'):
            x = float(n); bek = 1 if x <= al + 1e-9 else 2 if x <= tlv + 1e-9 else 3 if tlv > 1e-9 and x / tlv <= 1.5 + 1e-9 else 4
            lv = hal({'src': 'rate', 'hal': str(h), 'npf': n})[0]
            if lv != bek: kotu.append(f'HAL {h}, NPF {n}: {lv}, beklenen {bek}')
    denetle(not kotu, 'HAL 0–10 ve NPF 0–5: düzeyler yayımlanan sınırlarla aynı ' + '; '.join(kotu[:4]))
    lv, bd = hal({'src': 'calc', 'freq': 60, 'duty': 50, 'npf': '2'})   # sıklık 1/sn, %50: tablo 1'de HAL 6
    denetle(lv == 2 and 'HAL 6 ' in bd and 'AL = TLV − 2 = 0,24' in bd, f'hesaplanan HAL tam sayıya yuvarlanıyor ({bd[:120]})')
    # OWAS: hrcak.srce.hr/file/343910, tablo 1 (21 duruş kodu ve eylem sınıfı)
    OW = {1111: 1, 1121: 1, 1131: 1, 1172: 1, 1211: 1, 1331: 1, 2111: 2, 2121: 2, 2131: 2, 2151: 3, 2152: 3, 2172: 3, 2211: 2, 2221: 2, 2231: 2, 2251: 3, 3132: 1, 3211: 2, 3232: 1, 4141: 4, 4151: 4}
    r = pg.evaluate("""K=>K.map(k=>{const [a,b,c,d]=k;const o=window.__durus.postureCompute({type:'posture',points:{},facing:1,ov:{trunk:10,ua:10,kn:0},adj:{...window.__durus.ADJ0,work:'many',owBack:a,owArms:b,owLegs:c,loadKg:d==='1'?5:d==='2'?15:25}}).owas;return [o.code,o.lv]})""", [str(k) for k in OW])
    fark = [f'{k}: {x}' for (k, v), x in zip(OW.items(), r) if x != [str(k), v]]
    denetle(not fark, f'OWAS: yayımlanan {len(OW)} kodun eylem sınıfı aynı ' + '; '.join(fark))
    # DUET: Gallagher ve ark. 2018; tek işte %26,5, dört işte toplam hasar 0,597 (makale %60,5 yazar, denklem %60,0 verir)
    duet = lambda R: pg.evaluate("R=>{const F=window.__durus.FORMS.duet,x={};F.fields.forEach(f=>{if(f.id)x[f.id]=f.def});return F.calc({...x,rows:R}).v}", [{'o': o, 'n': n} for o, n in R])
    x, y = duet([('2', 5400)]), duet([('2', 5184), ('4', 180), ('10', 60), ('2', 3752)])
    denetle(abs(x - 26.5) < .1 and abs(y - 60.5) < .6, f'DUET örnekleri: %{x} ve %{y}')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_makale_kareleri(b, base):
    print('Makale karşılaştırması: OWAS sarkan kol, yayımlanmış RULA puanları, gözlem önerisi, ikinci deneme (28 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#posture', 1280, 900, 'tr-TR')
    hes = lambda w, ov, adj={}: pg.evaluate("([w,ov,adj])=>{const r=window.__durus.postureCompute({type:'posture',points:{},facing:1,ov,adj:{...window.__durus.ADJ0,work:w,...adj}});return {kol:r.owas.codes.A,rula:r.rula.v}}", [w, ov, adj])
    denetle([hes('many', o)['kol'] for o in (dict(trunk=81, ua=91), dict(trunk=0, ua=95), dict(trunk=30, ua=100), dict(trunk=30, ua=125), dict(trunk=0, ua=80))] == [1, 2, 1, 2, 1], 'OWAS kol kodu düşeye göre: eğilmiş gövdede sarkan kol omuz altında')
    # Pratiwi ve Romadhoni 2025 (Eng. Proc. 84, 79): açılar makaleden, yayımlanan RULA 6, 5, 6
    P = [(dict(trunk=25.68, neck=18, ua=66.19, la=30.36, wr=16.82, kn=0), {}, 6), (dict(trunk=20.3, neck=24.18, ua=57.14, la=67.33, wr=0, kn=0), {}, 5), (dict(trunk=17.12, neck=24.23, ua=58.82, la=34.25, wr=54.46, kn=0), dict(wristDev=True, wristTwistEnd=True), 6)]
    x = [hes('fixed', o, dict(loadKg=5, legMode='sit', **e))['rula'] for o, e, _ in P]
    denetle(x == [6, 5, 6], f'yayımlanmış üç duruşun RULA puanı aynı ({x})')
    # İkinci deneme: örnek karede her yol (genişlet, yakınlaştır, aynala) ilk denemeyle aynı yeri bulmalı; sol-sağ karışmamalı
    fark = pg.evaluate("""async()=>{const Z=window.__durus._poz,img=new Image();await new Promise((r,j)=>{img.onload=r;img.onerror=j;img.src='/ornek/kaldirma.jpg'});
      const p=await Z.loadPose(),A=(await Z.pozBul(p,img)).res,T=[...Z.ZOR_DENEME],o=[];
      for(const t of T){Z.ZOR_DENEME.length=0;Z.ZOR_DENEME.push(t);const B=await Z.pozZorla(p,img);
        o.push(B?Math.max(...[11,12,23,24,25,26].map(i=>Math.hypot(A.poseLandmarks[i].x-B.res.poseLandmarks[i].x,A.poseLandmarks[i].y-B.res.poseLandmarks[i].y))):null);}
      Z.ZOR_DENEME.length=0;Z.ZOR_DENEME.push(...T);return o}""")
    bulunan = [f for f in fark if f is not None]
    denetle(len(bulunan) >= 3 and max(bulunan) < .08, f'ikinci deneme aynı yeri buluyor ({[f and round(f, 3) for f in fark]})')
    akla = pg.evaluate("()=>{const Z=window.__durus._poz,L=(b)=>({poseLandmarks:Array.from({length:33},(_,i)=>({x:.5,y:.5+b*i/33,visibility:1}))});return [Z.pozAkla(L(.1),1,1,1.5),Z.pozAkla(L(.6),1,1,1.5)]}")
    denetle(akla == [False, True], f'karede çok küçük "kişi" alınmıyor ({akla})')
    # Gözlem önerisi: sorulur, onaylanmadan puana girmez
    pg.click('[data-work="fixed"]'); pg.set_input_files('#fileIn', os.path.join(KOK, 'ornek', 'kaldirma.jpg')); pg.wait_for_timeout(1200); pg.click('#autoBtn')
    pg.wait_for_function("Object.keys(window.__durus.cur.points||{}).length>0", timeout=60000)
    pg.evaluate("()=>{const c=window.__durus.cur;Object.assign(c.a3,{twist:-32,side:3,abd:12,ag:1});c.kararsiz=false;c.zor=false;c.oneriYok={};const x=document.querySelector('[data-adj=shock]');x.dispatchEvent(new Event('change'))}")
    M = lambda: pg.evaluate("()=>[document.querySelector('#gozOneri').textContent,window.__durus.cur.adj.trunkTwist]")
    y, on = M(); denetle('Gövde dönük görünüyor' in y and 'yana' not in y and not on, f'yalnız dönme soruluyor, kutu işaretsiz ({y[:60]})')
    pg.evaluate("document.querySelector('[data-onevet=trunkTwist]').click()"); y, on = M(); denetle(y == '' and on is True, '"Evet" kutuyu işaretler, soru kapanır')
    pg.evaluate("()=>{const c=window.__durus.cur;c.adj.trunkTwist=false;document.querySelector('[data-adj=shock]').dispatchEvent(new Event('change'));document.querySelector('[data-onhayir=trunkTwist]').click()}")
    y, on = M(); denetle(y == '' and not on, '"Hayır" soruyu kapatır, puana girmez')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_oteki_kol(b, base):
    print('İşi yapan kol: taraf seçimi noktaları yeniden buldurur, öteki kol daha zorsa sorulur (30 Aralık 2026)')
    for dil, yol, soru in (('tr-TR', '', 'Öteki kol daha zor duruşta'), ('en-GB', 'en/', 'The other arm looks to be in a harder posture')):
        pg = yeni_sayfa(b, base + yol + '#posture', 1280, 1000, dil); pg.click('[data-work="fixed"]')
        o = pg.evaluate("()=>{const {otekiKol:f,kolUst:u}=window.__durus._poz;return [f(5,130),f(130,5),f(40,60),f(null,90),f(10,30),u(-151),u(-40),u(100)]}")
        denetle(o == [{'a': 5, 'b': 130}, None, None, None, None, 180, -40, 100], f'{dil}: yalnız belirgin ve daha yüksek puanlı kolda sorulur; -151° başın üstündeki kol sayılır ({o})')
        pg.set_input_files('#fileIn', os.path.join(KOK, 'ornek', 'kaldirma.jpg')); pg.wait_for_timeout(1200); pg.click('#autoBtn')
        pg.wait_for_function("window.__durus.cur.side&&!document.querySelector('#autoBtn').disabled", timeout=60000)
        D = lambda: pg.evaluate("()=>{const c=window.__durus.cur;return [c.side,JSON.stringify([c.points.sh,c.points.el])]}")
        t1, p1 = D(); t2 = 'sol' if t1 == 'sag' else 'sag'
        pg.evaluate("t=>{const e=document.querySelector('#pSide');e.value=t;e.dispatchEvent(new Event('change',{bubbles:true}))}", t2)
        pg.wait_for_function("p=>!document.querySelector('#autoBtn').disabled&&JSON.stringify([window.__durus.cur.points.sh,window.__durus.cur.points.el])!==p", arg=p1, timeout=60000)
        s2, p2 = D(); denetle(s2 == t2 and p2 != p1, f'{dil}: taraf değişince noktalar öteki kolda yeniden bulundu ({t1} → {s2})')
        kur = "()=>{const c=window.__durus.cur;delete c.tarafSec;c.oteki={a:5,b:130};document.querySelector('[data-adj=shock]').dispatchEvent(new Event('change'));return document.querySelector('#pWarn').innerText}"
        y = pg.evaluate(kur); denetle(soru in y and '130°' in y, f'{dil}: soru kendi dilinde görünüyor')
        pg.click('[data-taraf=kal]'); denetle(soru not in pg.inner_text('#pWarn') and D()[0] == t2, f'{dil}: "Bu kol doğru" soruyu kapatır, taraf değişmez')
        pg.evaluate(kur); pg.click('[data-taraf=gec]'); pg.wait_for_function("t=>window.__durus.cur.side===t&&!document.querySelector('#autoBtn').disabled", arg=t1, timeout=60000); pg.wait_for_timeout(200)
        denetle(soru not in pg.inner_text('#pWarn'), f'{dil}: "Öteki kola geç" tarafı değiştirir, soru yinelenmez')
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_acilis_istekleri(b, base):
    print('Açılış: ilk boyamayı bekleten ayrı dosya yok, gizli ekranın resimleri inmiyor (30 Aralık 2026)')
    for dil, yol in (('tr-TR', ''), ('en-GB', 'en/')):
        pg = yeni_sayfa(b, base + yol, 390, 700, dil); pg.wait_for_timeout(500)
        r = pg.evaluate("()=>({bekleten:performance.getEntriesByType('resource').filter(e=>e.renderBlockingStatus==='blocking').map(e=>e.name),resim:performance.getEntriesByType('resource').filter(e=>e.name.includes('/ornek/')).map(e=>e.name),yazi:[...document.fonts].length})")
        denetle(not r['bekleten'], f"{dil}: ilk boyamayı bekleten dosya yok {r['bekleten']}")
        denetle(not r['resim'], f"{dil}: ana sayfada örnek resim inmiyor {r['resim']}")
        denetle(r['yazi'] >= 10, f"{dil}: yazı tipleri tanımlı ({r['yazi']})")
        denetle(not pg._hatalar, f'{dil}: sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_kod_inmezse_ileti(b, base):
    print('Uygulama kodu inmezse sayfa sessizce ölü kalmaz; adres sayfayla aynı derlemeden (30 Aralık 2026)')
    import hashlib
    for yol, soz in (('', 'Uygulama yüklenemedi'), ('en/', 'The app could not load')):
        ctx = b.new_context(locale='tr-TR' if not yol else 'en-GB'); pg = ctx.new_page(); pg.route('**/uygulama.js*', lambda r: r.abort())
        pg.goto(base + yol); pg.wait_for_selector('#yuklenemedi', timeout=5000)
        denetle(soz in pg.inner_text('#yuklenemedi'), f'/{yol}: ileti kendi dilinde'); ctx.close()
        html, kod = (open(os.path.join(KOK, yol, f), encoding='utf8').read() for f in ('index.html', 'uygulama.js'))
        denetle(f"uygulama.js?v={hashlib.sha256(kod.encode()).hexdigest()[:10]}" in html, f'/{yol}: ?v= kodun özeti')
        denetle(len(html) < 200_000, f'/{yol}: sayfa kabuğu küçük ({len(html)//1000} KB)')

def test_cekim_bilgisi(b, base):
    print('Çekim bilgisi: fotoğraf seçilmeden önce örnek resimler; diz görünmüyorsa uyarı (29 Aralık 2026)')
    for dil, yol, bas in (('tr-TR', '', '✓ Yandan'), ('en-GB', 'en/', '✓ From the side')):
        pg = yeni_sayfa(b, base + yol + '#posture', 390, 700, dil); pg.click('[data-work="move"]'); pg.wait_for_timeout(500)
        r = pg.evaluate("()=>{const g=document.querySelector('#pSrc .cekim'),I=[...g.querySelectorAll('img')],k=document.querySelector('#camBtn').getBoundingClientRect(),p=document.querySelector('#pickBtn').getBoundingClientRect();return {n:I.filter(i=>i.complete&&i.naturalWidth>0&&i.alt).length,ust:g.getBoundingClientRect().bottom<=k.top,alt:p.bottom,yazi:g.innerText,tas:document.documentElement.scrollWidth-innerWidth}}")
        denetle(r['n'] == 3 and r['ust'] and bas in r['yazi'], f"{dil}: üç örnek resim düğmelerin üstünde, yazısı kendi dilinde")
        denetle(r['alt'] <= 700 and r['tas'] <= 0, f"{dil}: 390×700 telefonda iki çekim düğmesi de kaydırmadan görünüyor ({r['alt']:.0f})")
        git(pg, 'field'); denetle(pg.is_visible('[data-view=field] .cekim'), f'{dil}: saha kaydında da var')
        denetle(not pg._hatalar, f'{dil}: sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()
    pg = yeni_sayfa(b, base + '#posture', 1280, 900, 'tr-TR'); pg.click('[data-work="move"]'); pg.set_input_files('#fileIn', os.path.join(KOK, 'ornek', 'kaldirma.jpg')); pg.wait_for_timeout(1000); pg.click('#autoBtn')
    pg.wait_for_function("!document.querySelector('#autoBtn').disabled&&Object.keys(window.__durus.cur.points||{}).length>0", timeout=90000)
    U = lambda js: pg.evaluate("js=>{const c=window.__durus.cur;(new Function('c',js))(c);document.querySelector('[data-adj=shock]').dispatchEvent(new Event('change'));return document.querySelector('#pWarn').innerText.includes('Diz görünmüyor')}", js)
    denetle(not U(''), 'diz görünen karede uyarı yok')
    denetle(U("c._kn=c.points.kn;c._a=c.a3;delete c.points.kn;delete c.points.an;c.a3={...c.a3};delete c.a3.kn"), 'diz bulunamayınca uyarı var')
    denetle(not U("c.ov.kn=40"), 'diz açısı elle girilince uyarı kalkıyor')
    denetle(not U("delete c.ov.kn;c.adj.legMode='sit'"), 'oturan kişide sorulmuyor')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_ornek_yontemi_korur(b, base):
    print('Örnek kare seçilen iş türünü ve yöntemi değiştirmiyor (29 Aralık 2026)')
    for dil, yol in (('tr-TR', ''), ('en-GB', 'en/')):
        pg = yeni_sayfa(b, base + yol + '#posture', 1280, 900, dil)
        for w, m in (('many', 'OWAS'), ('fixed', 'RULA'), ('sit', 'RULA'), ('move', 'REBA'), ('lift', 'REBA')):
            if pg.evaluate('!!window.__durus.cur'): pg.evaluate("document.querySelector('#cancelBtn').click()"); pg.wait_for_timeout(100)
            pg.click(f'[data-work="{w}"]'); pg.click('#sampleBtn'); pg.wait_for_function('window.__durus.cur&&window.__durus.cur.sample'); pg.wait_for_timeout(300)
            r = pg.evaluate("[window.__durus.cur.adj.work,document.querySelector('#strip small').textContent]"); denetle(r == [w, m], f'{dil}: {w} → {m} ({r})')
        denetle(not pg._hatalar, f'{dil}: sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_ornek_adresten(b, base):
    print('Örnek, adresteki yöntemle açılıyor: #ornek-owas, #ornek-rula, #ornek-reba (29 Aralık 2026)')
    for dil, yol in (('tr-TR', ''), ('en-GB', 'en/')):
        for h, w, m in (('ornek-owas', 'many', 'OWAS'), ('ornek-rula', 'fixed', 'RULA'), ('ornek-reba', 'lift', 'REBA')):
            pg = yeni_sayfa(b, base + yol + '#' + h, 1280, 900, dil)
            pg.wait_for_function("window.__durus.cur&&window.__durus.cur.sample&&document.querySelector('#toast').textContent.match(/OWAS|RULA|REBA/)", timeout=60000)
            r = pg.evaluate("[window.__durus.cur.adj.work,document.querySelector('#strip small').textContent,Object.keys(window.__durus.cur.points).length>4,document.querySelector('#toast').textContent.includes('%s'),location.hash]" % m)
            denetle(r == [w, m, True, True, '#posture'], f'{dil} #{h}: {r}')
            denetle(not pg._hatalar, f'{dil} #{h}: sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_readme_baglantilari(b, base):
    print('README tablolarındaki her bağlantı kendi yöntemini açıyor (29 Aralık 2026)')
    for dosya, dil, yol in (('README.md', 'tr-TR', ''), ('README.en.md', 'en-GB', 'en/')):
        metin = open(os.path.join(KOK, dosya), encoding='utf-8').read()
        kl = re.findall(r'https://durus\.ysfdurak\.com/' + yol + r'#(yontem-\w+)', metin); denetle(len(kl) >= 17, f'{dosya}: {len(kl)} yöntem bağlantısı')
        for h in kl:
            k = h[7:]; pg = yeni_sayfa(b, base + yol + '#' + h, 1280, 900, dil); pg.wait_for_timeout(150)
            if k in ('reba', 'rula', 'owas'):
                w = {'reba': 'move', 'rula': 'fixed', 'owas': 'many'}[k]; r = pg.evaluate("w=>!document.querySelector('[data-view=posture]').hidden&&document.querySelector('[data-work='+w+']').offsetParent!==null&&document.querySelector('[data-work='+w+']').classList.contains('on')", w)
            else: r = pg.evaluate("k=>!document.querySelector('[data-view=tasks]').hidden&&window.__durus.S.ftab===k&&document.querySelector('#fFields').offsetParent!==null", k)
            denetle(r, f'{dosya} #{h}'); denetle(not pg._hatalar, f'#{h}: sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_acisi_bilinen_kareler(b, base):
    print('Açısı bilinen kareler: otomatik açı hatası, açı birleştirme kuralı, nokta taşıma, ikinci ölçüm uyarısı (28 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#posture', 1280, 900, 'tr-TR'); kl = os.path.join(KOK, 'tools', 'e2e', 'acili-kareler')
    K = json.load(open(os.path.join(kl, 'acilar.json'), encoding='utf-8')); hata = {'trunk': [], 'neck': [], 'kn': []}
    for k in K:
        if pg.evaluate('!!window.__durus.cur'): pg.evaluate("document.querySelector('#cancelBtn').click()")
        pg.evaluate("document.querySelector('[data-work=fixed]').click()"); pg.set_input_files('#fileIn', os.path.join(kl, k['kare'])); pg.wait_for_timeout(900)
        pg.click('#autoBtn'); pg.wait_for_function("!document.querySelector('#autoBtn').disabled", timeout=90000)
        r = pg.evaluate("()=>{const c=window.__durus.cur;return Object.keys(c.points||{}).length?{a:window.__durus.postureCompute(c).a,s:c.side,o:c.oran}:null}")
        if not r: continue
        for x in hata:
            if r['a'].get(x) is not None and k[r['s']].get(x) is not None: hata[x].append(abs((r['a'][x] - k[r['s']][x] + 540) % 360 - 180))
    ort = {x: sorted(v)[len(v) // 2] for x, v in hata.items()}; print('   ', {x: [round(e) for e in v] for x, v in hata.items()})
    denetle(len(hata['trunk']) >= 7, f"sekiz karenin en az yedisinde gövde okundu ({len(hata['trunk'])})")
    denetle(ort['trunk'] <= 10 and ort['neck'] <= 12 and ort['kn'] <= 25, f"ortanca hata sınırda: gövde {ort['trunk']:.0f}°, boyun {ort['neck']:.0f}°, diz {ort['kn']:.0f}°")
    # Kural: oranı olan kayıt yeni, olmayan eski kuralla açılır
    h = lambda yan, oran: pg.evaluate("([yan,oran])=>{const r=window.__durus.postureCompute({type:'posture',ov:{},adj:{...window.__durus.ADJ0,work:'fixed'},facing:1,yan,...(oran==null?{}:{oran}),a3:{trunk:40,neck:5,ua:50,la:60,wr:30,kn:40},points:{hip:{x:0,y:100},sh:{x:0,y:0},ear:{x:20,y:-34.64},kn:{x:0,y:200},an:{x:0,y:300}}});return [r.a.trunk,r.a.neck,r.a.kn].map(Math.round)}", [yan, oran])
    denetle([h(True, .1), h(False, .6), h(False, 1.0)] == [[0, 5, 0], [40, 5, 0], [40, 5, 40]], f'boyun hep 3B, eğik gövde çaprazda 3B, diz çizimden, önden bakışta büyük olan ({[h(True, .1), h(False, .6), h(False, 1.0)]})')
    denetle([h(True, None), h(False, None)] == [[0, 30, 0], [40, 5, 40]], f'eski kayıt eski kuralla ({[h(True, None), h(False, None)]})')
    y = pg.evaluate("()=>{const r=window.__durus.postureCompute({type:'posture',ov:{},adj:{...window.__durus.ADJ0,work:'fixed'},facing:1,oran:1,a3:{trunk:80},points:{hip:{x:0,y:100},sh:{x:0,y:0}}});return Math.round(r.a.trunk)}")
    denetle(y == 80, f'iki okuma 60 dereceden çok ayrılınca ortası alınmıyor ({y})')
    y = pg.evaluate("()=>{const r=window.__durus.postureCompute({type:'posture',ov:{},adj:{...window.__durus.ADJ0,work:'fixed'},facing:1,oran:1,a3:{trunk:12},points:{hip:{x:0,y:100},sh:{x:0,y:0}}});return Math.round(r.a.trunk)}")
    denetle(y == 8, f'dik duran kişide 3B gövde üçte iki pay alır ({y})')
    # Son düzeltme (a3.dz): açıya eklenir, sıfırın altına inmez; açının 3B değeri düşünce (nokta elle taşınınca) düzeltme de düşer; yön değişince gövdede işaret döner
    y = pg.evaluate("()=>{const f=(a3,fc=1)=>{const r=window.__durus.postureCompute({type:'posture',ov:{},adj:{...window.__durus.ADJ0,work:'fixed'},facing:fc,oran:.1,a3,points:{hip:{x:0,y:100},sh:{x:0,y:0},el:{x:0,y:50},wr:{x:50,y:50}}});return [r.a.trunk,r.a.la].map(Math.round)};const dz={trunk:-6,la:9};return [f({trunk:0,la:90}),f({trunk:0,la:90,dz}),f({la:90,dz}),f({trunk:0,la:90,dz:{la:-120}})]}")
    denetle(y == [[0, 90], [-6, 99], [0, 99], [0, 0]], f'son düzeltme yalnız otomatik okunan açıya ekleniyor ({y})')
    # Yandan görünen kare (4.jpg) yeniden açılır
    pg.evaluate("document.querySelector('#cancelBtn').click()"); pg.evaluate("document.querySelector('[data-work=fixed]').click()"); pg.set_input_files('#fileIn', os.path.join(kl, '4.jpg')); pg.wait_for_timeout(900)
    pg.click('#autoBtn'); pg.wait_for_function("!document.querySelector('#autoBtn').disabled", timeout=90000)
    y = pg.evaluate("()=>{const c=window.__durus.cur;return [c.a3?.dz,c.facing]}")
    denetle(y[0] and all(abs(v) <= 15 for v in y[0].values()) and 'trunk' in y[0] and 'ua' not in y[0], f'okunan karede düzeltme kayda yazılıyor, 15 dereceyi geçmiyor ({y})')
    pg.evaluate("()=>{const c=window.__durus.cur;c.a3.dz.trunk=4;document.querySelector(`#facingSeg button[data-f=\"${-c.facing}\"]`).click()}")
    denetle(pg.evaluate("window.__durus.cur.a3.dz.trunk") == -4, 'yön değişince gövde düzeltmesinin işareti de dönüyor')
    # Ayak noktası taşınınca yalnız diz çizimden okunur; boyun değişmez
    pg.evaluate("()=>{const c=window.__durus.cur;c.oran=.1;c.a3={...c.a3,neck:33,kn:77};c.sapan=[{k:'trunk',a:20,b:48}];document.querySelector('[data-adj=shock]').dispatchEvent(new Event('change'))}")
    denetle('Gövde açısı kesin değil' in pg.inner_text('#pWarn') and '20° ve 48°' in pg.inner_text('#pWarn'), 'iki ölçüm ayrılınca iki açı da yazıyor')
    kut = pg.evaluate("()=>{const e=document.querySelector('#cv');e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect(),p=window.__durus.cur.points.an;return p?[r.left+p.x*r.width/e.width,r.top+p.y*r.height/e.height]:null}")
    denetle(kut is not None, 'son karede ayak bileği noktası var')
    if kut:
        pg.mouse.move(*kut); pg.mouse.down(); pg.mouse.move(kut[0] + 14, kut[1] + 4, steps=3); pg.mouse.up(); pg.wait_for_timeout(200)
        z = pg.evaluate("()=>{const c=window.__durus.cur;return [c.a3.neck,c.a3.kn??null,Math.round(window.__durus.postureCompute(c).a.neck),c.sapan??null]}")
        denetle(z == [33, None, 33, None], f'ayak bileği taşınınca boyun aynı, diz çizimden, uyarı kalkıyor ({z})')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_nokta_duzeltme_derinlik(b, base):
    print('Önden karede nokta düzeltilince açı bozulmaz: derinlik korunur (29 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#posture', 1280, 900, 'tr-TR'); kl = os.path.join(KOK, 'tools', 'e2e', 'acili-kareler')
    ac = "()=>{const r=window.__durus.postureCompute(window.__durus.cur).a;return ['trunk','neck','ua','la','kn'].map(k=>r[k]==null?null:Math.round(r[k]))}"
    kay = lambda k, dx, dy: (lambda q: (pg.mouse.move(*q), pg.mouse.down(), pg.mouse.move(q[0] + dx, q[1] + dy, steps=3), pg.mouse.up(), pg.wait_for_timeout(150)))(pg.evaluate("k=>{const e=document.querySelector('#cv');e.scrollIntoView({block:'center'});const r=e.getBoundingClientRect(),p=window.__durus.cur.points[k];return [r.left+p.x*r.width/e.width,r.top+p.y*r.height/e.height]}", k))
    pg.evaluate("document.querySelector('[data-work=fixed]').click()"); pg.set_input_files('#fileIn', os.path.join(kl, 'onden-duzeltme.jpg')); pg.wait_for_timeout(900)
    pg.click('#autoBtn'); pg.wait_for_function("!document.querySelector('#autoBtn').disabled", timeout=90000)
    ilk = pg.evaluate(ac); yon = pg.evaluate("window.__durus.cur.oran"); denetle(yon >= .7, f'kare önden ({yon})')
    # Nokta birkaç piksel oynatılır: açı da birkaç derece oynamalı. Eskiden derinlik düşüyor, üst kol ve boyun onlarca derece sıçrıyordu.
    kay('sh', 3, 2); kay('el', 3, 0); son = pg.evaluate(ac)
    denetle(all(abs(x - y) <= e for x, y, e in zip(ilk, son, (12, 15, 15, 25))), f'gövde, boyun, üst kol, dirsek küçük düzeltmede sıçramıyor: {ilk} → {son} (gerçek 36, 40, 72, 84)')
    eski = pg.evaluate("()=>{const c=JSON.parse(JSON.stringify(window.__durus.cur));delete c.w3;const r=window.__durus.postureCompute(c).a;return ['trunk','neck','ua','la'].map(k=>r[k]==null?null:Math.round(r[k]))}")
    denetle(max(abs(x - y) for x, y in zip(ilk[:4], eski)) >= 25, f'aynı düzeltme eski kuralla açıyı bozuyordu; eski kayıt o kuralla açılır ({eski})')
    boy = pg.evaluate("JSON.stringify(window.__durus.cur.w3).length"); denetle(boy < 700, f'kayda eklenen yer küçük ({boy} karakter)')
    # Yön değişince gövde, boyun ve üst kolun işareti döner; iki kez değişince eskiye döner
    pg.evaluate("()=>document.querySelector(`#facingSeg button[data-f=\"${-window.__durus.cur.facing}\"]`).click()"); t = pg.evaluate(ac)
    denetle(abs(t[2] + son[2]) <= 3, f'yön değişince üst kolun işareti dönüyor ({son[2]} → {t[2]})')
    pg.evaluate("()=>document.querySelector(`#facingSeg button[data-f=\"${-window.__durus.cur.facing}\"]`).click()"); denetle(pg.evaluate(ac) == son, 'geri değişince aynı açı')
    # Bozuk yedekten gelen kayıt ekranı çökertmez
    z = pg.evaluate("()=>[{t:['sh'],w:'x',c:1},{t:'sh'},{t:['sh'],w:Array(21).fill(['a',1,2]),c:[1,2,3]},{t:['yok'],w:Array(21).fill([1,1,1]),c:[1,2,3]},7].map(w3=>{const c={...window.__durus.cur,w3};try{return Number.isFinite(window.__durus.postureCompute(c).a.trunk)}catch(e){return String(e)}})")
    denetle(z == [True] * 5, f'bozuk ek veri hesabı düşürmüyor ({z})')
    pg.click('#clearBtn', force=True) if pg.is_visible('#clearBtn') else pg.evaluate("document.querySelector('#clearBtn').click()"); denetle(pg.evaluate('window.__durus.cur.w3===undefined'), 'noktalar temizlenince ek veri de gidiyor')
    # Eski kayıt: a3.uo yoksa yana yakın çekimde üst kol eski kuralla okunur
    y = pg.evaluate("()=>[undefined,1].map(uo=>Math.round(window.__durus.postureCompute({type:'posture',ov:{},adj:{...window.__durus.ADJ0,work:'fixed'},facing:1,oran:.4,a3:{ua:40,uo},points:{hip:{x:0,y:100},sh:{x:0,y:0},el:{x:0,y:50}}}).a.ua))")
    denetle(y == [0, 20], f'üst kolun yeni kuralı eski kayda uygulanmıyor ({y})'); denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_yana_egilme_ocra_giysi(b, base):
    print('Önden karede yana eğilme sorusu ve yön uyarısı; OCRA güncel/klasik; ısı giysi düzeltmesi (29 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#posture', 1280, 900, 'tr-TR'); kl = os.path.join(KOK, 'tools', 'e2e', 'acili-kareler')
    for dosya, egik, donuk in (('yana-egik.jpg', True, None), ('yana-duz.jpg', False, None), ('donuk.jpg', None, True)):
        if pg.evaluate('!!window.__durus.cur'): pg.evaluate("document.querySelector('#cancelBtn').click()")
        pg.evaluate("document.querySelector('[data-work=fixed]').click()"); pg.set_input_files('#fileIn', os.path.join(kl, dosya)); pg.wait_for_timeout(900)
        pg.click('#autoBtn'); pg.wait_for_function("!document.querySelector('#autoBtn').disabled", timeout=90000)
        x = pg.evaluate("()=>[document.querySelector('#gozOneri').textContent,document.querySelector('#pWarn').textContent,window.__durus.cur.a3.side+'° / '+window.__durus.cur.a3.twist,!!window.__durus.cur.adj.trunkSide]")
        if donuk: denetle('Gövde dönük görünüyor' in x[0] and not pg.evaluate('!!window.__durus.cur.adj.trunkTwist'), f'{dosya}: dönme soruluyor, puana girmiyor ({x[2]}°)'); continue
        denetle(('yana eğik görünüyor' in x[0]) == egik and not x[3], f'{dosya}: yana eğilme {"soruluyor" if egik else "sorulmuyor"}, puana girmiyor (eğim {x[2]}°)')
        denetle('önden görünüyor' in x[1] and '16°' in x[1], 'önden karede kol açısının hatası yazıyor')
    # Arkadan görünen düz duran kişi dönük sanılıyordu: arkadan eşik 20°, ötekinde 11°; yana eğilme 6°
    d = lambda a: pg.evaluate("a=>{const c=window.__durus.cur;c.oneriYok={};c.kararsiz=false;c.zor=false;c.a3={trunk:5,side:0,twist:0,abd:0,ag:1,...a};document.querySelector('[data-adj=shock]').dispatchEvent(new Event('change'));return document.querySelector('#gozOneri').textContent}", a)
    denetle(d({'twist': 19, 'arka': 1}) == '' and 'dönük' in d({'twist': -20, 'arka': 1}) and 'dönük' in d({'twist': 11}) and d({'twist': 10, 'side': 5}) == '' and 'yana eğik' in d({'side': -6}), 'dönme ve yana eğilme eşikleri; arkadan görünende daha yüksek')
    # Ağdan önceki kayıtlarda (a3.ag yok) yana eğilme ve dönme sorulmaz
    y = pg.evaluate("()=>{const c=window.__durus.cur;c.oneriYok={};c.a3={trunk:5,side:25,twist:40,abd:0};document.querySelector('[data-adj=shock]').dispatchEvent(new Event('change'));return document.querySelector('#gozOneri').textContent}")
    denetle(y == '', 'eski okumayla yana eğilme ve dönme sorulmuyor'); denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()
    # Eski OCRA kaydı klasik kalır, puanı değişmez; yeni form güncel hesapla açılır
    eski = {'min': '420', 'hand': 'r', 'rec': '4', 'dyn': '3', 'sta': '0', 'fm': '0', 'fi': '0', 'fx': '0', 'sh': '0', 'ovh': '0', 'elb': '0', 'wri': '0', 'grp': '0', 'ste': '0', 'phy': '0', 'org': '0'}
    pg = yeni_sayfa(b, base + '#tasks', 1280, 900, 'tr-TR')
    pg.evaluate("d=>{const S=JSON.parse(localStorage.getItem('durus_v3')||'{}');S.records=[{id:'eskiocra1',type:'ocra',task:'Eski',note:'',created:'2026-12-01T09:00:00.000Z',data:d},{id:'eskiisi1',type:'heat',task:'Eski',note:'',created:'2026-12-01T09:00:00.000Z',data:{env:'in',tnw:'24',tg:'35',ta:'32',M:'300',acc:'1'}}];window.__yaz=JSON.stringify(S)}", eski)
    v = pg.evaluate("window.__yaz"); pg.context.add_init_script("if(!sessionStorage.getItem('k')){sessionStorage.setItem('k','1');localStorage.setItem('durus_v3',%s)}" % json.dumps(v)); pg.reload(); pg.wait_for_timeout(500)
    r = lambda i: pg.evaluate("i=>{const D=window.__durus,r=D.S.records.find(x=>x.id===i);return [r.data.ver??null,D.FORMS[r.type].calc(r.data).txt,D.FORMS[r.type].calc(r.data).bd]}", i)
    x = r('eskiocra1'); denetle(x[0] == 'k' and x[1] == '6,7' and 'Klasik hesap' in x[2], f'eski OCRA kaydı klasik, puanı aynı ({x[:2]})')
    x = r('eskiisi1'); denetle(x[1] == '27,3°' and 'Giysi' not in x[2], f'giysisi olmayan eski ısı kaydı aynı ({x[1]})')
    yontem(pg, 'ocra'); denetle(pg.input_value('[data-ff="ver"]') == 'c' and pg.locator('[data-ff="nh"]').count() == 1 and pg.locator('[data-ff="rec"]').count() == 0, 'yeni form güncel hesapla açılıyor, molasız saat soruluyor')
    pg.click('#fExample'); pg.click('[data-kv="ver"][data-v="k"]'); denetle(pg.locator('[data-ff="rec"]').count() == 1 and pg.locator('[data-ff="nh"]').count() == 0, 'klasik seçilince mola puanı soruluyor')
    yontem(pg, 'heat'); pg.click('#fExample'); a = pg.inner_text('#fResult .num'); pg.select_option('[data-ff="cav"]', '11'); c = pg.inner_text('#fResult .num')
    denetle(a == '27,3°' and c == '38,3°', f'buhar geçirmez başlıklı tulum 11 °C ekliyor ({a} → {c})')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_otomatik_okuma_farki(b, base):
    print('Düzeltilen noktalardan otomatik okumanın hatası (30 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#posture', 1280, 900, 'tr-TR')
    # Beş düzeltilmiş kare: gövde 10° okundu, düzeltince 20° (nokta yerinden hesaplanır); biri düzeltilmemiş, biri göz kararı
    y = pg.evaluate("""()=>{const D=window.__durus,R=Math.PI/180,k=(i,o,e)=>({id:'o'+i,type:'posture',auto:true,pointsEdited:e,oto:o,ov:{},adj:{...D.ADJ0,work:'fixed'},facing:1,points:{hip:{x:0,y:100},sh:{x:100*Math.sin(20*R),y:100-100*Math.cos(20*R)}}});
      const L=[1,2,3,4,5].map(i=>k(i,{trunk:10},true)).concat(k(6,{trunk:60},false),{...k(7,null,true)},k(8,{trunk:'<b>'},true)); return D.otoFark(L)}""")
    denetle(y['n'] == 6 and y['a'] == [{'k': 'trunk', 'n': y['a'][0]['n'], 'say': 5, 'ort': 10}], f'yalnız düzeltilen kare ve sayı olan açı sayılıyor ({y})')
    pg.click('[data-work="fixed"]'); pg.set_input_files('#fileIn', os.path.join(KOK, 'ornek', 'kaldirma.jpg')); pg.wait_for_timeout(900); pg.click('#autoBtn'); pg.wait_for_function("!document.querySelector('#autoBtn').disabled&&window.__durus.cur.oto", timeout=90000)
    denetle(pg.locator('#otoOz').is_hidden(), 'beş düzeltilmiş kare yokken özet görünmüyor')
    pg.evaluate("()=>{const D=window.__durus,c=D.cur;for(let i=0;i<5;i++)D.S.records.push({...JSON.parse(JSON.stringify(c)),id:'z'+i,img:null,pointsEdited:true,oto:{...c.oto,trunk:c.oto.trunk+12}});document.querySelector('[data-adj=shock]').dispatchEvent(new Event('change'))}")
    z = pg.text_content('#otoOz'); denetle(not pg.locator('#otoOz').is_hidden() and '5 karede' in z and '12°' in z, f'özet yazıyor ({z})')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_ondalik_virgul(b, base):
    print('Dökümlerde ondalık: Türkçede virgül, İngilizcede nokta (gürültü rehberindeki 83,9 dB(A) noktalı çıkmıştı)')
    for dil, url, bek, yanlis in (('tr', base, '83,9 dB(A)', '83.9'), ('en', base + 'en/', '83.9 dB(A)', '83,9')):
        pg = yeni_sayfa(b, url + '#tasks', 1280, 800, 'tr-TR' if dil == 'tr' else 'en-GB')
        bd = pg.evaluate("window.__durus.FORMS.noise.calc({rows:[{L:83.9,T:6},{L:99.7,T:0.25}],peak:'130.5'}).bd")
        denetle(bek in bd and yanlis not in bd and ('130,5' if dil == 'tr' else '130.5') in bd, f'{dil} gürültü dökümü: {bd[:90]}')
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_rehber(b, base):
    print('Rehber: her seçim doğru yöntemi öneriyor, Başlat doğru formu açıyor, telefonda taşma yok')
    pg = yeni_sayfa(b, base + '#guide', 390, 844, 'tr-TR')
    beklenen = {('mmh', 0): 'niosh', ('mmh', 1): 'cli', ('mmh', 2): 'kim19', ('tas', None): 'kim19', ('itc', 0): 'lmm', ('itc', 1): 'kimpp', ('rep', None): 'ocra', ('pos', 0): 'reba', ('pos', 1): 'rula',
                ('pos', 2): 'owas', ('off', None): 'rosa', ('env', 'noise'): 'noise', ('env', 'vib'): 'vib', ('env', 'heat'): 'heat', ('env', 'light'): 'light', ('cmp', None): 'nmq'}
    kotu = []
    for (alan, i), y in beklenen.items():
        git(pg, 'guide'); pg.click('#gReset'); pg.click(f'#gAreas [data-gans="{alan}"]')
        if isinstance(i, int): pg.click(f'#gSoru [data-gpick="{alan}"][data-i="{i}"]')
        elif i: pg.click(f'#gSoru [data-gans="env_{i}"]')
        on = pg.evaluate("[...document.querySelectorAll('#gPlan [data-start]')].map(b=>b.dataset.start)")
        if on != [y]: kotu.append(f'{alan}/{i}: {on} ≠ {y}'); continue
        pg.click('#gPlan [data-start]'); pg.wait_for_timeout(60)
        if y in ('reba', 'rula', 'owas'): ok = pg.is_visible('#pWork') and pg.locator({'reba': '[data-work="move"].on', 'rula': '[data-work="fixed"].on', 'owas': '[data-work="many"].on'}[y]).count() == 1
        else: ok = pg.evaluate("window.__durus.S.ftab") == y and pg.is_visible('#fFields')
        if not ok: kotu.append(f'{alan}/{i}: Başlat {y} formunu açmadı')
    denetle(not kotu, f'{len(beklenen)} yolun hepsi doğru yönteme gidiyor ' + '; '.join(kotu))
    git(pg, 'guide'); pg.click('#gReset'); denetle(pg.is_hidden('#gPlanK') and pg.locator('#gSoru .card').count() == 0, 'seçim yokken soru ve plan yok')
    for x in ('mmh', 'tas', 'itc', 'rep', 'pos', 'off', 'env', 'cmp'): pg.click(f'#gAreas [data-gans="{x}"]')
    for x in ('noise', 'vib', 'heat', 'light'): pg.click(f'#gSoru [data-gans="env_{x}"]')
    pg.click('#gSoru [data-gpick="mmh"][data-i="2"]'); pg.evaluate("document.querySelectorAll('[data-view=guide] details').forEach(d=>d.open=true)")
    denetle(pg.locator('#gPlan [data-start="kim19"]').count() == 1 and 'Yük kaldırma, Taşıma, tutma' in pg.inner_text('#gPlan'), 'iki alan aynı yönteme gidince tek satır')
    tas = pg.evaluate("[...document.querySelectorAll('[data-view=guide] *')].filter(e=>e.offsetParent&&(e.getBoundingClientRect().right>391||e.scrollWidth>e.clientWidth+2&&getComputedStyle(e).display!=='inline')).map(e=>e.tagName+':'+e.innerText.slice(0,30))")
    denetle(not tas, 'hiçbir yazı taşmıyor ya da kesilmiyor ' + '; '.join(tas[:4]))
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_tasma(b, base):
    print('Taşma taraması: 360 piksel telefonda bütün formların bütün adımları ve sayfalar, iki dilde')
    T = """()=>[...document.querySelectorAll('main *')].filter(e=>e.offsetParent&&!e.closest('svg')&&(e.getBoundingClientRect().right>innerWidth+1||(e.scrollWidth>e.clientWidth+2&&e.clientWidth>0&&!e.matches('input,select,.tblwrap,.mhead span')&&getComputedStyle(e).display!=='inline'))).map(e=>e.tagName+' '+e.scrollWidth+'/'+e.clientWidth+' '+e.innerText.slice(0,24)).slice(0,2)"""
    for dil, yol in (('tr-TR', ''), ('en-GB', 'en/')):
        pg = yeni_sayfa(b, base + yol + '#posture', 360, 780, dil); kotu = []
        def bak(ad):
            pg.evaluate("document.querySelectorAll('main details').forEach(d=>d.open=true)"); pg.wait_for_timeout(40)
            r = pg.evaluate(T)
            if r: kotu.append(f'{ad}: {r[-1]}')
        elle_ac(pg, {'trunk': 42, 'neck': 25, 'ua': 60, 'la': 40, 'wr': 20, 'kn': 45}, 'lift')
        for i in (1, 3, 4): adim(pg, i); bak(f'duruş {i}')
        git(pg, 'tasks'); pg.click('#advT')
        for k in pg.evaluate("Object.keys(window.__durus.FORMS)"):
            git(pg, 'tasks'); yontem(pg, 'niosh' if k == 'cli' else k)
            if k == 'cli': pg.click('#fSteps [data-fgo="0"]'); pg.click('#fMeta [data-mode="cli"]')
            if pg.is_visible('#fExample'): pg.click('#fExample')
            n = pg.locator('#fSteps button:visible').count()
            for i in range(max(n, 1)):
                if n: pg.click(f'#fSteps [data-fgo="{i}"]')
                bak(f'{k} {i + 1}')
        for v in ('home', 'guide', 'stations', 'actions', 'report', 'field', 'help'): git(pg, v); bak(v)
        denetle(not kotu, f'{yol or "tr"}: hiçbir ekranda yazı taşmıyor ' + '; '.join(kotu[:6]))
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_excel_sayi(b, base):
    print('Excel: sayılar metin olarak yazılmaz (gerçek Excel köşeye yeşil uyarı üçgeni koyuyordu)')
    pg = yeni_sayfa(b, base + '#tasks', 1200, 900, 'tr-TR'); kotu = []
    for k in ('niosh', 'cli', 'ocra', 'qec'):
        git(pg, 'tasks')
        if not pg.locator(f'#ftabs [data-ftab="{k}"]').count() and k != 'cli': pg.click('#advT')
        yontem(pg, 'niosh' if k == 'cli' else k)
        if k == 'cli': pg.click('#fSteps [data-fgo="0"]'); pg.click('#fMeta [data-mode="cli"]')
        pg.click('#fExample')
        with pg.expect_download() as d: rap(pg, 'f', 'xl')
        z = zipfile.ZipFile(d.value.path()); sh = z.read('xl/worksheets/sheet1.xml').decode('utf8')
        ss = [''.join(re.findall(r'<t[^>]*>([^<]*)</t>', x)) for x in re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode('utf8'), re.S)]
        kotu += [f'{k} {r}={ss[int(v)]}' for r, v in re.findall(r'<c r="(\w+)"[^>]*t="s"[^>]*><v>(\d+)</v>', sh) if re.fullmatch(r'[-+]?\d+(,\d+)?', ss[int(v)].strip())]
    denetle(not kotu, 'metin olarak yazılmış sayı yok ' + '; '.join(kotu[:6]))
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_cikti_uyarisi(b, base):
    print('Çıktı tek başına okunur: örnek değer ve eksik açı formun başlığında; sağ ve sol kol ayrı kayıt')
    def metin(pg, y):
        with pg.expect_download() as d: rap(pg, y, 'xl')
        return re.sub(r'<[^>]+>', ' ', zipfile.ZipFile(d.value.path()).read('xl/sharedStrings.xml').decode('utf8'))
    for dil, yol, ornek, eksik in (('tr-TR', '', 'ÖRNEK DEĞER', 'EKSİK AÇI'), ('en-GB', 'en/', 'EXAMPLE VALUES', 'MISSING ANGLES')):
        pg = yeni_sayfa(b, base + yol + '#tasks', 1280, 900, dil)
        yontem(pg, 'ocra'); pg.click('#fExample'); x = metin(pg, 'f')
        denetle(ornek in x, f'{dil}: örnek değerli OCRA formunda uyarı var')
        n = pg.evaluate('window.__durus.S.records.length')
        pg.evaluate("()=>{const e=document.querySelector('[data-ff=hand]'); e.value='l'; e.dispatchEvent(new Event('change',{bubbles:true}));}")
        pg.evaluate("document.querySelector('#fSave').click()"); pg.wait_for_timeout(150)
        denetle(pg.evaluate("window.__durus.S.records.map(r=>r.data.hand).sort().join('')") == 'lr' and n == 1, f'{dil}: sol kol, sağ kolun kaydını ezmiyor')
        pg.evaluate("document.querySelector('#fSave').click()"); pg.wait_for_timeout(150)
        denetle(pg.evaluate('window.__durus.S.records.length') == 2, f'{dil}: aynı kol yeniden kaydedilince kayıt çoğalmıyor')
        pg.evaluate("()=>{const r=window.__durus.S.records; r[0].data.hand='r';}")
        git(pg, 'posture'); elle_ac(pg, {'trunk': 40}, 'move'); x = metin(pg, 'p')
        denetle(eksik in x, f'{dil}: tek açıyla alınan REBA formunda eksik açı yazıyor')
        git(pg, 'posture'); acilar(pg, {'neck': 10, 'ua': 10, 'la': 80, 'wr': 5, 'kn': 0}) if pg.is_visible('[data-ang="neck"]') else (adim(pg, 3), acilar(pg, {'neck': 10, 'ua': 10, 'la': 80, 'wr': 5, 'kn': 0}), adim(pg, 5)); x = metin(pg, 'p')
        denetle(eksik not in x, f'{dil}: açılar tamamlanınca uyarı kalkıyor')
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_silinen_acik_kayit(b, base):
    print('Ekranda açıkken listeden silinen kayıt, yeniden kaydedince kaybolmuyor')
    n = lambda pg: pg.evaluate('window.__durus.S.records.length')
    def sil(pg):
        git(pg, 'stations')
        for d in pg.locator('[data-stog]').all():
            if '▸' in d.inner_text(): d.click()
        for _ in range(2): pg.locator('[data-del]').first.click()   # ilk dokunuş sorar, ikincisi siler
        pg.wait_for_timeout(100)
    pg = yeni_sayfa(b, base + '#tasks', 1300, 900, 'tr-TR'); pg.click('#advT'); yontem(pg, 'noise'); pg.click('#fExample')
    if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
    yer(pg, 'Pres', 4); bir = n(pg); sil(pg); denetle(bir == 1 and n(pg) == 0, 'form kaydı listeden silindi')
    git(pg, 'tasks'); yontem(pg, 'noise'); pg.click('#fSave'); pg.wait_for_timeout(150); denetle(n(pg) == 1, f'form yeniden kaydedildi ({n(pg)} kayıt)')
    duruş_kaydı(pg, {'trunk': 40, 'neck': 10, 'ua': 20, 'la': 80, 'wr': 5, 'kn': 10}); iki = n(pg); sil(pg); sil(pg); denetle(iki == 2 and n(pg) == 0, 'iki kayıt da silindi')
    git(pg, 'posture'); pg.click('#saveBtn'); pg.wait_for_timeout(150); denetle(n(pg) == 1, f'duruş analizi yeniden kaydedildi ({n(pg)} kayıt)')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_acilmayan_foto(b, base):
    print('Boş ya da bozuk fotoğraf sessizce yutulmuyor, uzun dosya adı telefonu taşırmıyor')
    pg = yeni_sayfa(b, base + '#posture', 390, 844, 'tr-TR')
    pg.locator('main button:has-text("Ayakta, sabit istasyon")').click()
    for ad, veri in (('bos.jpg', b''), ('yalan.jpg', b'MZ' * 900)):
        pg.set_input_files('#fileIn', {'name': ad, 'mimeType': 'image/jpeg', 'buffer': veri}); pg.wait_for_timeout(300)
        denetle('Bir fotoğraf açılamadı' in pg.inner_text('body'), f'{ad}: söylendi'); pg.wait_for_timeout(200)
    png = __import__('base64').b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
    pg.set_input_files('#fileIn', {'name': 'x' * 180 + '.png', 'mimeType': 'image/png', 'buffer': png}); pg.wait_for_timeout(800)
    denetle(pg.evaluate('document.documentElement.scrollWidth - innerWidth') <= 1 and pg.evaluate("document.querySelector('#workTime').getBoundingClientRect().right <= innerWidth"), 'uzun ad sığdı')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_telefon(b, base):
    print('Telefon görünümü: iki sekme, sade başlangıç, bilgisayara aktarım')
    pg = yeni_sayfa(b, base + '#home', 390, 844, 'tr-TR')
    denetle(pg.locator('#mnav button:visible').count() == 2 and pg.locator('#nav button:visible').count() == 0 and pg.is_hidden('a.langsw'), 'telefonda iki sekme var, dil düğmesi yalnız yardımda')
    denetle(pg.locator('#anaUyari button').count() == 0, 'bekleyen iş yokken uyarı görünmüyor')
    denetle(pg.evaluate("document.querySelector('header').offsetHeight") <= 72, 'başlık tek satır')
    pg.click('#yardimB'); denetle(pg.is_visible('#hToc') and pg.is_visible('a.langsw'), '“?” yardımı ve dil düğmesini açıyor')
    pg.click('#mnav [data-mgo="home"]'); pg.click('#telAna [data-mf="niosh"]'); denetle(pg.is_visible('[data-ff="kg"]') and pg.is_hidden('[data-ff="H"]'), 'NIOSH kartı formu açıyor')
    pg.click('#mnav [data-mgo="home"]'); pg.click('#telAna [data-mgo="posture"]'); pg.click('[data-work="lift"]'); denetle(pg.is_visible('#camBtn'), 'kare adımında “Fotoğraf çek” var')
    pg.click('#noImgBtn'); pg.locator('#angTable [data-az^="trunk|40"]').dispatch_event('click'); pg.fill('[data-ang="neck"]', '25'); adim(pg, 5)
    with pg.expect_download(timeout=30000) as d: rap(pg, 'p', 'xl')
    x = zipfile.ZipFile(d.value.path()).read('xl/sharedStrings.xml').decode('utf8')
    denetle('Gövde · göz kararı ~40°' in x and 'Boyun · elle girilen 25°' in x, 'formda açının kaynağı yazıyor: göz kararı / elle girilen')
    yer(pg, 'Rampa', 4, '#saveBtn')
    for v in ('home', 'stations', 'field', 'actions', 'guide', 'tasks'):
        pg.evaluate(f"location.hash='{v}'"); pg.wait_for_timeout(80)
        denetle(pg.evaluate('document.documentElement.scrollWidth') <= 390, f'{v}: yatay taşma yok')
    pg.evaluate("window.__durus.S.field.push({id:'sahaX',created:new Date().toISOString(),tags:[],recs:[],photos:[{id:'fotoX',th:'data:image/png;base64,AAAA',src:'data:image/png;base64,' + 'QUJD'.repeat(20)}]})")
    pg.click('#mnav [data-mgo="stations"]'); denetle(pg.locator('#riskTbl').is_hidden() and pg.locator('#stList .group').count() == 1, 'Kayıtlar yalın: risk tablosu Rapor sayfasında')
    denetle(pg.locator('#nav button:visible').all_inner_texts() == ['İstasyonlar', 'Önlemler'], 'telefonda Kayıtlar altında İstasyonlar ve Önlemler var')
    git(pg, 'field'); denetle(pg.is_visible('#sCamBtn') and pg.evaluate("$=>{const c=document.querySelector('#sCam'),s=document.querySelector('#sPhoto');return c.hasAttribute('capture')&&!c.multiple&&!s.hasAttribute('capture')&&s.multiple}"), 'saha kaydında çek kamerayı, seç galeriyi açıyor')
    for dgm, sec in (('#sCamBtn', 'environment'), ('#sPhotoBtn', None)):
        with pg.expect_file_chooser() as fc: pg.click(dgm)
        denetle(fc.value.element.get_attribute('capture') == sec, f'{dgm} doğru alanı açıyor')
    denetle(pg.locator('.wvNot:visible').count() == 0, 'normal tarayıcıda kamera notu yok'); git(pg, 'stations')
    pg.click('#stList ~ .tel [data-mgo="report"]'); denetle(pg.is_visible('#riskTbl') and pg.is_visible('#wipeBtn'), 'risk tablosu, yedek ve silme bağlantıyla açılıyor')
    pg.evaluate("(()=>{const S=window.__durus.S, s=S.stations[0].id; S.actions.push({id:'o1',st:s,title:'A',status:'plan',due:'2020-01-01',created:new Date().toISOString()},{id:'o2',st:s,title:'B',status:'prog',created:new Date().toISOString()},{id:'o3',st:s,title:'C',status:'done',due:'2020-01-01',created:new Date().toISOString()});})()")
    pg.click('#mnav [data-mgo="home"]'); denetle([x.replace('›', '').strip() for x in pg.locator('#anaUyari button').all_inner_texts()] == ['1 saha kaydı analiz bekliyor', '1 önlem gecikmiş'], 'başlangıçta bekleyen saha kaydı ve geciken önlem görünüyor')
    pg.click('#anaUyari [data-mgo="field"]'); denetle(pg.is_visible('#sList') and pg.is_visible('#mnav button.on[data-mgo="home"]'), 'uyarı saha listesini açıyor')
    pg.click('#mnav [data-mgo="stations"]'); denetle('2 açık önlem · 1 gecikmiş' in pg.inner_text('#onlemOzet'), 'Kayıtlar üstünde önlem özeti'); pg.click('#onlemOzet button'); denetle(pg.is_visible('#acList'), 'özet Önlemler sayfasını açıyor')
    pg.evaluate("window.__durus.S.actions.length=0"); pg.click('#mnav [data-mgo="stations"]'); denetle(pg.locator('#onlemOzet button').count() == 0, 'önlem yokken özet yok')
    pg.evaluate("navigator.canShare=()=>false")
    with pg.expect_download() as d: pg.click('#aktarBtn')
    dosya = open(d.value.path(), 'rb').read(); denetle(d.value.suggested_filename.endswith('.txt'), 'aktarım dosyası indi')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()
    pc = yeni_sayfa(b, base + '#posture', dil='tr-TR')
    duruş_kaydı(pc, {'trunk': 10, 'neck': 5, 'ua': 10, 'la': 80, 'wr': 5, 'kn': 10}, istasyon='Rampa')
    git(pc, 'stations'); denetle(pc.is_visible('#alBtn') and pc.is_hidden('#aktarBtn') and pc.locator('#mnav button:visible').all_inner_texts() == ['Analiz', 'Kayıtlar'], 'bilgisayarda “Telefondan al” ve iki ana sekme var')
    denetle(pc.locator('#nav button:visible').all_inner_texts() == ['İstasyonlar', 'Önlemler', 'Risk tablosu'], 'bilgisayarda Kayıtlar altında üç sekme'); git(pc, 'home'); denetle(pc.locator('#nav button:visible').count() == 0, 'Analiz altında sekme satırı yok'); git(pc, 'stations')
    for _ in range(2): pc.set_input_files('#jsonFile', {'name': 'durus-aktarim.txt', 'mimeType': 'text/plain', 'buffer': dosya}); pc.wait_for_timeout(300)
    r = pc.evaluate("(()=>{const S=window.__durus.S; return [S.records.length,S.sites.length,S.stations.length,S.records.every(r=>S.tasks.some(t=>t.id===r.taskId)),S.field.length];})()")
    denetle(r == [2, 1, 1, True, 1], f'iki kez alınsa da kayıt çoğalmıyor, aynı adlı istasyonda birleşiyor {r}')
    f = pc.evaluate("new Promise(ok=>{const q=indexedDB.open('durus_media',1); q.onsuccess=()=>{const g=q.result.transaction('m').objectStore('m').get('fotoX'); g.onsuccess=()=>ok((g.result||'').length);};})")
    denetle(f > 80, 'saha fotoğrafının tam boyu bilgisayara geçti')
    denetle(not pc._hatalar, 'sayfa hatası yok ' + '; '.join(pc._hatalar)); pc.context.close()

def test_formlar_basili(b, base):
    print('Bütün yöntemlerin çıktısı aynı basılı form düzeninde, tek sayfa')
    from pypdf import PdfReader
    def pdf(pg, dugme):
        with pg.expect_download(timeout=30000) as d: rap(pg, *dugme)
        r = PdfReader(d.value.path()); return len(r.pages), r.pages[0].extract_text()
    def excel(pg, dugme):
        with pg.expect_download(timeout=30000) as d: rap(pg, *dugme)
        return zipfile.ZipFile(d.value.path()).read('xl/sharedStrings.xml').decode('utf8')
    pg = yeni_sayfa(b, base + '#posture', dil='tr-TR')
    elle_ac(pg, {'trunk': 42, 'neck': 25, 'ua': 60, 'la': 40, 'wr': 20, 'kn': 35}, 'lift')
    n, t = pdf(pg, ('p', 'pdf')); x = excel(pg, ('p', 'xl'))
    denetle(n == 1 and all(w in t for w in ('REBA DEĞERLENDİRME FORMU', 'A GRUBU', 'TABLO C', 'ÇALIŞMA DURUŞU')), f'REBA PDF tek sayfa, basılı formun bölümleriyle ({n})')
    # gövde 3, boyun 2, bacak 2 → A 5; üst kol 3, alt kol 2, bilek 2 → B 5; C 6
    denetle(all(w in x for w in ('● 20–60° fleksiyon', 'A SKORU = Tablo A 5 + yük 0', 'B SKORU = Tablo B 5 + kavrama 0', 'REBA = Tablo C 6 + aktivite 0', '● 4–7')) and x.count('● 5<') == 1 and '● 6<' in x, 'REBA Excel: seçilen satırlar ve tablo hücreleri işaretli, puanlar tutuyor')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()
    for dil, yol in (('tr-TR', ''), ('en-GB', 'en/')):
        pg = yeni_sayfa(b, base + yol + '#tasks', dil=dil); hepsi(pg); pg.click('#advT'); kotu = []; turkce = []
        for k in ['niosh', 'ocra', 'qec', 'rosa', 'lmm', 'lifft', 'heat', 'rsi', 'noise', 'kim19', 'kimpp', 'nmq']:
            yontem(pg, k); pg.click('#fExample') if pg.is_visible('#fExample') else None
            if k == 'nmq': pg.click('[data-gyok]')
            n, t = pdf(pg, ('f', 'pdf'))
            if n != 1: kotu.append(f'{k}:{n}')
            if '→' in t or '\ufffd' in t: kotu.append(k + ': çizilmeyen işaret')
            if yol: turkce += [f'{k}:{w}' for w in re.findall(r'[A-Za-zçğıöşüÇĞİÖŞÜ]*[çğıöşÇĞİŞ][a-zçğıöşü]*|\bYok\b|\bHesap\b|HESAP|SONUC|\bdk\b', t) if w != 'Duruş']
        denetle(not kotu, f'{yol or "tr"}: 12 yöntemin PDF formu tek sayfa ' + ', '.join(kotu))
        if yol: denetle(not turkce, 'İngilizce formda Türkçe kalmadı ' + ', '.join(turkce[:8]))
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

def test_once_sonra(b, base):
    print('Önce–sonra aynı yöntem ve yeniden ölçüm (C1, C2, C44, C45, C49, C50, C51)')
    pg = yeni_sayfa(b, base + 'en/#posture')
    duruş_kaydı(pg, {'trunk': 70, 'neck': 25, 'ua': 60, 'la': 50, 'wr': 20, 'kn': 40}, istasyon='Dispatch dock')
    stn = pg.evaluate("window.__durus.S.stations.map(s=>s.name).join()")
    denetle(stn == 'Dispatch dock', stn + ': kayıt sessizce "Workstation 1"e alınmadı, istasyon penceresinde verilen ada kaydedildi')
    pg.click('#pTips [data-tipact="0"]')
    denetle('REBA' in pg.inner_text('#editBody p.about'), 'gövde önerisinden açılan önlemin kaynak sonucu REBA')
    pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(200)
    denetle('Action added ✓' in pg.inner_text('#pTips'), 'öneri önleme dönünce düğme "Action added ✓" oldu')
    git(pg, 'actions'); pg.click('[data-arem]'); pg.wait_for_timeout(200)
    ban = pg.inner_text('#remBanner')
    denetle(pg.is_visible('#remBanner') and 'Dispatch dock' in ban and 'before: REBA' in ban, 'yeniden ölçümde görev, önlem ve önceki sonuç şeritte')
    denetle(pg.is_hidden('#workCard'), 'yeniden ölçüm eski kaydı açık bırakmıyor (üzerine yazılmaz)')
    elle_ac(pg, {'trunk': 10, 'neck': 5, 'ua': 20, 'la': 80, 'wr': 5, 'kn': 10})
    pg.click('#saveBtn'); pg.wait_for_timeout(300)
    git(pg, 'actions'); pg.evaluate("document.querySelectorAll('details.chain').forEach(d=>d.open=true)")
    kart = pg.inner_text('#acList')
    m = re.search(r'REBA \d+\s*→\s*REBA \d+\s*improved', kart)
    denetle(bool(m), 'kartta aynı yöntem karşılaştırılıyor: ' + (m.group(0) if m else kart[:200]))
    denetle(not re.search(r'OWAS AC\d\s*→\s*RULA|RULA \d\s*OWAS AC\d\s*→', kart), 'farklı yöntem karşılaştırması ve bozuk zincir satırı yok')
    git(pg, 'stations')
    harita = pg.inner_text('#riskMap'); tablo = pg.inner_text('#riskTbl')
    denetle('re-measured' in harita and 'High' not in harita.split('\n')[1], 'risk haritası yeniden ölçümü güncel durum sayıyor')
    denetle('OWAS AC3' not in tablo and 'REBA 8' not in tablo, 'risk tablosu eski en kötü kareyi göstermiyor')
    denetle('Posture' in harita.split('\n')[0] and 'Duruş' not in harita, 'risk haritası sütunu "Posture" (C3)')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_ingilizce_disa_aktarma(b, base):
    print('İngilizce sayfa ve dışa aktarmalarda Türkçe yok (C3–C6, C17, C31, C33)')
    pg = yeni_sayfa(b, base + 'en/#posture')
    duruş_kaydı(pg, {'trunk': 70, 'neck': 25, 'ua': 60, 'la': 50, 'wr': 20, 'kn': 40}, istasyon='Dispatch dock')
    pg.evaluate("document.querySelectorAll('.ek').forEach(d=>d.open=true)"); pg.select_option('#pSide', 'sag'); pg.click('#saveBtn'); pg.wait_for_timeout(200)
    pg.click('#pTips [data-tipact="0"]'); pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(200)
    git(pg, 'actions'); pg.click('[data-arem]'); elle_ac(pg, {'trunk': 10, 'neck': 5, 'ua': 20, 'la': 80, 'wr': 5, 'kn': 10}); pg.click('#saveBtn'); pg.wait_for_timeout(300)
    # duruş adımları
    for n in (1, 3, 4, 5):
        git(pg, 'posture'); adim(pg, n); kalan = tr_kalan(pg.inner_text('main'))
        denetle(not kalan, f'duruş analizi {n}. adımda Türkçe yok ' + ' '.join(kalan[:8]))
    # Liberty Mutual yüzde yeri ve saha kartı
    git(pg, 'tasks'); pg.evaluate("window.__durus.S.adv=true")
    for sek in ['stations', 'actions', 'tasks', 'field', 'help', 'home', 'guide']:
        git(pg, sek); pg.wait_for_timeout(150)
        pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
        kalan = tr_kalan(pg.inner_text('main'))
        denetle(not kalan, f'"{sek}" sayfasında Türkçe yok ' + ' '.join(kalan[:8]))
    # ekran okuyucu adlarında Türkçe yok (ör. "Kapat")
    adlar = pg.evaluate("[...document.querySelectorAll('[aria-label],[title]')].map(e=>(e.getAttribute('aria-label')||'')+' '+(e.getAttribute('title')||'')).join(' | ')")
    denetle(not tr_kalan(adlar), 'aria-label/title içinde Türkçe yok ' + ' '.join(tr_kalan(adlar)[:6]))
    # yedek dosya adı
    git(pg, 'report')
    with pg.expect_download() as d: pg.click('#jsonDl')
    denetle(d.value.suggested_filename.startswith('durus-backup-'), 'yedek dosyası adı İngilizce: ' + d.value.suggested_filename)
    # Excel
    with pg.expect_download() as d: rap(pg, 'site', 'xl')
    yol = d.value.path(); z = zipfile.ZipFile(yol)
    xml = ' '.join(z.read(n).decode('utf8') for n in z.namelist() if n.startswith('xl/') and n.endswith('.xml'))
    metin = re.sub(r'<[^>]+>', ' ', xml).replace('Dispatch dock', '')
    denetle(not re.search(r'\bsag\b|Eksik|Duruş\b', metin), 'Excel raporunda "sag", "Eksik", "Duruş" yok')
    # PDF
    try:
        import pypdf
        with pg.expect_download(timeout=30000) as d: rap(pg, 'site', 'pdf')
        pdf = ' '.join(p.extract_text() for p in pypdf.PdfReader(d.value.path()).pages)
        denetle('Eksik' not in pdf and 'type and reviewed by the assessor' not in pdf, 'PDF: "Eksik" yok, düzeltilmemiş satırlar "gözden geçirildi" denmiyor (C17)')
        denetle('have not been reviewed' in pdf, 'PDF: satırların gözden geçirilmediği yazıyor')
        denetle(not re.search(r'OWAS AC\d\s*→\s*RULA', pdf), 'PDF önlem planında aynı yöntem karşılaştırılıyor')
    except ImportError:
        print('  - pypdf yok, PDF denetimi atlandı')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_aralik_ve_odak(b, base):
    print('Aralık dışı değerde görünür uyarı ve odak (C11, C21, C22, C23, C39, C40, C41)')
    pg = yeni_sayfa(b, base + 'en/#report')
    # Aralık 2026: rotasyon planı ile maliyet bölümü kaldırıldı; eski yedek hatasız açılır, rapora girmez.
    eski = json.dumps({'app': 'durus', 'v': 4, 'records': [], 'sites': [], 'stations': [], 'tasks': [], 'actions': [], 'rot': {'sel': ['t1', 't2']}, 'roi': {'x': {'cases': 4, 'cost': 2500, 'cur': '€'}}})
    pg.click('#importBtn'); pg.fill('#ioText', eski); pg.click('#ioLoad'); pg.wait_for_timeout(200)
    denetle(not pg._hatalar and pg.locator('#roiBox,#rotPlan').count() == 0 and 'payback' not in pg.inner_text('[data-view="report"]').lower(), 'eski yedekteki rotasyon ve maliyet alanları sorun çıkarmıyor')
    denetle(pg.evaluate("!('roi' in window.__durus.S) && !('rot' in window.__durus.S)"), 'eski alanlar kayda alınmıyor')
    hepsi(pg)
    # NIOSH eksi açı / eksi yükseklik / 500 kg
    git(pg, 'tasks'); yontem(pg, 'niosh'); pg.click('#fExample')
    pg.fill('[data-ff="A"]', '-90'); pg.press('[data-ff="A"]', 'Tab'); pg.wait_for_timeout(100)
    denetle(pg.input_value('[data-ff="A"]') == '-90' and 'Minimum: 0' in pg.inner_text('#fFields'), 'NIOSH A = −90 sessizce 0 yapılmadı, uyarı görünüyor (C21)')
    pg.click('#fSave'); pg.wait_for_timeout(100)
    denetle(pg.evaluate("window.__durus.S.records.length") == 0, 'aralık dışı alan varken form kaydedilmedi')
    pg.fill('[data-ff="A"]', '0'); pg.fill('[data-ff="V"]', '-20'); pg.press('[data-ff="V"]', 'Tab')
    denetle(pg.locator('[data-ff="V"].bad').count() == 1, 'NIOSH V = −20 işaretlendi (C22)')
    pg.fill('[data-ff="V"]', '75'); pg.fill('[data-ff="kg"]', '500'); pg.wait_for_timeout(100)
    denetle('unusual for one person' in pg.inner_text('#fResult'), '500 kg için akla yatkınlık uyarısı (C23)')
    # İstasyon penceresi
    git(pg, 'stations'); pg.click('#stAdd')
    pg.click('#editBody [data-dsave]')
    denetle(pg.evaluate("document.activeElement.dataset.df") == 'name' and 'Enter the workstation name' in pg.inner_text('#editBody'), 'boş ad: alanın altında uyarı ve odak (C41)')
    pg.fill('#editBody [data-df="name"]', 'Picking aisle'); pg.fill('#editBody [data-df="workers"]', '-3')
    pg.fill('#editBody [data-df="shiftH"]', '30'); pg.fill('#editBody [data-df="shifts"]', '0'); pg.click('#editBody [data-dsave]')
    denetle(pg.is_visible('#editDlg') and pg.locator('#editBody .ferr').count() == 3, f'[{pg.locator("#editBody .ferr").count()} uyarı, {pg.evaluate("window.__durus.S.stations.length")} istasyon] −3 çalışan, 30 saat, 0 vardiya kaydedilmedi; üç alanda uyarı (C39)')
    pg.fill('#editBody [data-df="workers"]', '3'); pg.fill('#editBody [data-df="shiftH"]', '8'); pg.fill('#editBody [data-df="shifts"]', '1')
    pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(100)
    pg.click('#stAdd'); pg.fill('#editBody [data-df="name"]', 'picking aisle'); pg.click('#editBody [data-dsave]')
    denetle(pg.is_visible('#editDlg') and 'already has a workstation' in pg.inner_text('#editBody'), 'aynı adlı ikinci istasyon engellendi (C40)')
    pg.keyboard.press('Escape')
    # Önlem maliyeti eksi
    git(pg, 'actions'); pg.click('#acAdd'); pg.fill('#editBody [data-df="title"]', 'Lift table')
    pg.select_option('#editBody [data-df="tk"]', index=1); pg.fill('#editBody [data-df="cost"]', '-300'); pg.click('#editBody [data-dsave]')
    denetle(pg.is_visible('#editDlg') and 'Minimum: 0' in pg.inner_text('#editBody'), 'eksi önlem maliyeti sessizce atılmadı, uyarı görünüyor (C11)')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_pencere_ve_dil(b, base):
    print('Escape, pencere adı ve dil geçişi (C37, C38, C47, C48)')
    pg = yeni_sayfa(b, base + 'en/#stations')
    pg.click('#stAdd'); pg.wait_for_timeout(120)
    ad = pg.evaluate("(()=>{const d=document.getElementById('editBody'), id=d.getAttribute('aria-labelledby'), h=id&&document.getElementById(id); return h?h.textContent:'';})()")
    denetle(ad == 'New workstation', 'pencerenin erişilebilir adı başlıktan geliyor (C38)')
    pg.keyboard.press('Escape')
    denetle(pg.is_hidden('#editDlg'), 'Escape pencereyi kapattı (C37)')
    pg.wait_for_timeout(50)
    denetle(pg.evaluate("document.activeElement.id") == 'stAdd', 'odak pencereyi açan düğmeye döndü')
    pg.click('a.langsw'); pg.wait_for_load_state()
    denetle(pg.url.endswith('/#stations'), 'Türkçeye geçince aynı sayfa (#stations) açık kaldı (C48): ' + pg.url)
    pg.context.close()
    pg = yeni_sayfa(b, base + 'en/', 390, 844)
    pg.evaluate("location.hash='stations'"); pg.wait_for_timeout(100)
    sag = pg.evaluate("Math.max(...[...document.querySelectorAll('#mnav button,#nav button')].map(b=>b.getBoundingClientRect().right))")
    denetle(sag <= 390, f'390 px telefonda bütün sekmeler ekranda (en sağ {sag:.0f}) (C47)')
    pg.context.close()

def test_bos_form(b, base):
    print('Formlar boş açılır, örnek değer yalnız düğmeyle gelir, boş zorunlu alanda kayıt yok (C24, C25)')
    pg = yeni_sayfa(b, base + 'en/#tasks')
    hepsi(pg)
    pg.click('#advT')   # uzman yöntemleri de görünsün
    def sec(k):   # NIOSH çok görevli, NIOSH formundaki geçiş düğmesiyle açılır
        if k == 'cli': yontem(pg, 'niosh'); pg.click('#fMeta [data-mode="cli"]')
        else: yontem(pg, k)
        pg.wait_for_timeout(60)
    # OCRA'nın hesap seçimi ölçüm değil ayardır; güncel hesap seçili açılır
    secimler = "[...document.querySelectorAll('#fFields select')].filter(e=>e.offsetParent&&e.dataset.ff!=='ver').map(e=>e.value)"
    sayilar = "[...document.querySelectorAll('#fFields input[type=number]')].filter(e=>e.offsetParent).map(e=>e.value)"
    for k in ['niosh', 'kim19', 'kimpp', 'lmm', 'ocra', 'cli', 'rsi', 'heat', 'noise', 'vib', 'lifft', 'duet', 'height', 'hal']:
        sec(k); v = pg.evaluate(sayilar); se = pg.evaluate(secimler)
        denetle((v or se) and all(x == '' for x in v + se), f'{k}: form boş açıldı ({len(v)} sayı, {len(se)} seçim alanı) ' + ','.join(x for x in v + se if x)[:60])
        denetle('Information missing' in pg.inner_text('#fResult'), f'{k}: boş formda uydurma puan yok, "Information missing"')
        denetle(pg.is_visible('#fExample') and pg.inner_text('#fExample') == 'Fill example values', f'{k}: "Fill example values" düğmesi görünüyor')
    denetle(pg.evaluate("['kim','si','office'].every(k=>!window.__durus.FORMS[k]) && Object.keys(window.__durus.FORMS).length") == 18, 'kaldırılan üç yöntem yok, 18 form var')
    # Her yöntemde “Örnek değerleri doldur” eski örnek sonucu aynen verir (hesap değişmedi)
    beklenen = pg.evaluate("""(()=>{const F=window.__durus.FORMS, o={}; Object.keys(F).forEach(k=>{
      const ex=Object.fromEntries(F[k].fields.filter(f=>f.id).map(f=>[f.id,JSON.parse(JSON.stringify(f.def??null))]));
      if(F[k].fields.some(f=>(f.t==='num'||f.t==='sel')&&f.def!==''&&f.def!=null||f.t==='rows'))o[k]=F[k].calc(ex).txt;}); return o;})()""")
    farkli = []
    for k, txt in beklenen.items():
        sec(k); pg.click('#fExample'); pg.wait_for_timeout(40)
        if pg.inner_text('#fResult .num') != txt: farkli.append(f'{k}: {pg.inner_text("#fResult .num")} ≠ {txt}')
        pg.evaluate("document.querySelector('#fNew').click()")   # kartlı formda düğme sonuç adımında
    denetle(len(beklenen) == 17 and not farkli, f'{len(beklenen)} yöntemde örnek değerlerle sonuç beklenenle aynı ' + '; '.join(farkli))
    # NIOSH: boşken kaydet → alan altı uyarılar, kayıt yok
    sec('niosh'); pg.click('#fSave'); pg.wait_for_timeout(100)
    uy = pg.locator('#fFields .ferr')
    denetle(uy.count() == 8 and 'Required field: enter a value.' in pg.inner_text('#fFields'), f'boş NIOSH kaydedilmedi; {uy.count()} alanın altında uyarı')
    denetle(pg.evaluate("window.__durus.S.records.length") == 0, 'boş zorunlu alanla kayıt oluşmadı')
    denetle(pg.evaluate("document.activeElement.dataset.ff") == 'kg', 'odak ilk boş alanda (Load)')
    pg.fill('[data-ff="kg"]', '10'); pg.wait_for_timeout(60)
    denetle(pg.locator('[data-ff="kg"].bad').count() == 0 and uy.count() == 7, 'değer girilen alanın uyarısı kalktı, diğerleri duruyor')
    # Örnek değerleri doldur: yalnız boş alanlar, girilen değer ezilmez
    pg.click('#fExample'); pg.wait_for_timeout(80)
    v = {k: pg.input_value(f'[data-ff="{k}"]') for k in ['kg', 'H', 'V', 'D', 'A']}
    denetle(v == {'kg': '10', 'H': '30', 'V': '75', 'D': '50', 'A': '0'}, f'örnek değerler boş alanlara geldi, girilen yük ezilmedi: {v}')
    denetle(pg.locator('#fFields .exv').count() == 7 and uy.count() == 0, 'örnek değerli alanlar sarı ve işaretli, uyarılar kalktı')
    denetle('Information missing' not in pg.inner_text('#fResult'), 'örnek değerlerle sonuç hesaplandı')
    yer(pg, 'Dock', 4)
    denetle(pg.evaluate("window.__durus.S.records.length") == 1, 'örnek değerler bilerek doldurulunca kayıt yapılabildi')
    # Yeni / temizle formu yine boşaltır; çok satırlı formda yeni satır boş gelir
    pg.click('#fNew'); denetle(all(x == '' for x in pg.evaluate(sayilar)), '"New / clear" formu boşalttı')
    sec('cli'); pg.click('[data-radd="rows"]')
    v = pg.evaluate(sayilar)
    se = pg.evaluate(secimler)
    denetle(len(v) == 18 and all(x == '' for x in v + se) and len(se) == 4, f'NIOSH çok görevli: 3 satırın {len(v)} sayı ve kavrama hücreleri boş (eklenen satır dahil)')
    pg.click('#fExample'); pg.wait_for_timeout(60)
    denetle(pg.evaluate(sayilar)[0] == '15', 'çok satırlı formda örnek satırlar yüklendi')
    # Saha kaydı → NIOSH: yük ve sıklık gelir, geometri boş kalır (C25)
    git(pg, 'field'); pg.click('#sTags [data-stag="lift"]')
    pg.fill('#sKg', '18'); pg.fill('#sN', '400'); pg.fill('#sMin', '300'); pg.click('#sSave'); pg.wait_for_timeout(150)
    pg.click('#sList [data-sfm$=".niosh"]'); pg.wait_for_timeout(200)
    v = {k: pg.input_value(f'[data-ff="{k}"]') for k in ['kg', 'H', 'V', 'D', 'A']}
    denetle(v == {'kg': '18', 'H': '', 'V': '', 'D': '', 'A': ''}, f'saha kaydından yük geldi, geometri boş (örnek karışmadı): {v}')
    denetle(pg.input_value('[data-ff="F"]') == '2' and pg.input_value('[data-ff="cp"]') == '', 'sıklık saha kaydından (400 ÷ 300 dk → 2/dk), kavrama boş')
    denetle(pg.locator('#fFields .ferr').count() == 5 and 'Not in the field record' in pg.inner_text('#fFields'), f'saha kaydından gelmeyen 5 alan işaretli ({pg.locator("#fFields .ferr").count()})')
    denetle('Information missing' in pg.inner_text('#fResult'), 'eksik alanlarla sonuç gösterilmiyor')
    n0 = pg.evaluate("window.__durus.S.records.length"); pg.click('#fSave'); pg.wait_for_timeout(100)
    denetle(pg.evaluate("window.__durus.S.records.length") == n0, 'saha kaydından gelen eksik form kaydedilmedi')
    # Ana sayfadaki "1 dakikada örnekle dene" çalışmaya devam ediyor
    git(pg, 'home'); pg.click('[data-demo]')
    ok = True
    try: pg.wait_for_function("!document.querySelector('#workCard').hidden&&[...document.querySelectorAll('[data-ang]')].filter(e=>e.placeholder&&e.placeholder!=='—').length>=4", timeout=30000)
    except Exception: ok = False
    denetle(ok, '"Try it with an example in 1 minute" duruş analizini noktaları yerleşmiş ve puanlanmış açtı')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_fine_kinney(b, base):
    print('Fine-Kinney: frekans kaydın süresinden, şiddet yöntemin en üst bandından, gerekçe görünür (C14, C15, C16)')
    pg = yeni_sayfa(b, base + 'en/#tasks')
    hepsi(pg)
    def satir():   # risk tablosunun ilk satırı: [..., O, F, Ş, Risk, ...] hücre metinleri
        git(pg, 'report'); pg.wait_for_timeout(150)
        return pg.evaluate("[...document.querySelectorAll('#riskTbl tbody tr:first-child td')].map(td=>td.innerText.trim())")
    def pencere():
        pg.click('#riskTbl [data-redit]'); pg.wait_for_timeout(120); t = pg.inner_text('#editBody p.about')
        sev = pg.evaluate("[...document.querySelectorAll('#editBody [data-df=S] option')].map(o=>o.textContent)")
        pg.keyboard.press('Escape'); return t, sev
    # 1) OCRA örnek değerleri: net tekrarlı süre 420 dk, puan düşük (yeşil)
    yontem(pg, 'ocra'); pg.click('#fExample')
    denetle(pg.input_value('[data-ff="min"]') == '420', 'OCRA net tekrarlı süre 420 dk')
    yer(pg, 'Dispatch dock', 6)
    h = satir()
    denetle(h[6:9] == ['0.5', '10', '7'], f'420 dk OCRA → F 10, düşük OCRA → Ş 7 (C14): O/F/Ş = {h[6:9]}')
    not_, sev = pencere()
    denetle('F 10: OCRA' in not_ and '420 minutes' in not_ and '120 min or more per shift' in not_, 'pencerede F 10 gerekçesi: OCRA süresi 420 dk ≥ 120 dk')
    denetle('S 7: OCRA' in not_ and 'not in the method’s top risk band' in not_, 'pencerede Ş 7 gerekçesi: en üst bantta değil')
    denetle('OHS specialist should confirm' in not_ and 'OHS specialist should confirm' in pg.inner_text('#riskTbl'), 'eşlemelerin öneri olduğu ve İSG uzmanınca onaylanacağı yazıyor (pencere ve tablo)')
    denetle(sev[0] == '1 · Negligible (no treatment needed)' and sev[1].startswith('3 · Minor (minor injury; first aid'), f'şiddet 1 ve 3 tanımları ayrışıyor (C16): {sev[:2]}')
    # 2) Yüksek OCRA (maksimuma yakın kuvvet), net süre 100 dk → Ş 15 gerekçeli, F 6
    git(pg, 'tasks'); yontem(pg, 'ocra'); pg.click('#fNew'); pg.click('#fExample')
    pg.select_option('[data-ff="fx"]', '32'); pg.fill('[data-ff="min"]', '100'); pg.wait_for_timeout(80)
    puan = pg.inner_text('#fResult .num')
    pg.click('#fSave'); pg.wait_for_timeout(200)
    h = satir()
    denetle(h[7] == '6' and h[8].split('\n')[0] == '15' and 'OCRA top band' in h[8],
            f'yüksek OCRA {puan} → Ş 15 ve tabloda "OCRA top band"; 100 dk → F 6 (C15): O/F/Ş = {h[6:9]}')
    not_, _ = pencere()
    denetle(f'S 15: OCRA {puan} is in the method’s top risk band (OCRA above 14 (red / purple zone))' in not_ and 'occupational disease' in not_,
            'pencerede Ş 15 gerekçesi: "OCRA … en üst bantta (OCRA 14’ün üstünde)"')
    denetle('F 6: OCRA · Net repetitive work time per shift: 100 minutes · less than 120 min' in not_, 'pencerede F 6 gerekçesi: 100 dk < 120 dk')
    # 3) Kullanıcı yine değiştirebilir: Ş 7 seçilince satır elle düzeltildi olur
    pg.click('#riskTbl [data-redit]'); pg.select_option('#editBody [data-df="S"]', '7'); pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(120)
    h = satir()
    denetle(h[8] == '7' and 'corrected by hand' in h[-1], f'uzman şiddeti 7’ye çekebiliyor, satır "corrected by hand": {h[8]!r}')
    # Kılavuz kuralı kodla aynı tablodan
    git(pg, 'help'); pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
    kl = pg.inner_text('main')
    denetle('120 min or more per shift → F 10 (continuous)' in kl and 'less than 120 min → F 6' in kl, 'Kılavuz frekans bantlarını koddaki tablodan yazıyor')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_tarih_kaynak_yuvarlama(b, base):
    print('Tarih biçimi, yöntem sınırlılıkları, KIM-LHC duruş kaynağı, OCRA yuvarlaması (C18, C28, C36, C46)')
    GGAA = re.compile(r'\b\d{2}/\d{2}/\d{4}\b')   # 01/12/2026: ABD okuru 12 Ocak anlar
    pg = yeni_sayfa(b, base + 'en/#tasks')
    hepsi(pg)
    pg.click('#advT')   # uzman yöntemleri (LiFFT) de görünsün
    # C36: OCRA puanı ekranda ve bantta aynı sayı (6,65 → 6,7)
    yontem(pg, 'ocra'); pg.click('#fExample'); pg.wait_for_timeout(60)
    ekran = pg.inner_text('#fResult .num')
    yer(pg, 'Dock', 6)
    # C28: KIM-LHC duruş satırları için yazılı kaynak olmadığı ekranda; sağ blokta KIM-ABP notu
    yontem(pg, 'kim19'); pg.click('#fExample'); pg.click('#fSteps [data-fgo="1"]'); pg.evaluate("document.querySelectorAll('.khelp').forEach(d=>d.open=true)"); pg.wait_for_timeout(60)
    alanlar = pg.inner_text('#fFields')
    denetle('No written source' in alanlar and 'pictograms are not copied' in alanlar, 'KIM-LHC duruş seçiminde yazılı kaynağın olmadığı ve piktogramların kopyalanmadığı yazıyor (C28)')
    pg.click('.pwb [data-v="13"]'); pg.click('#fSteps [data-fgo="3"]')
    denetle('KIM-ABP' in pg.inner_text('#fTips'), 'sağ blok duruşta BAuA notu: ayrıca KIM-ABP ile değerlendir')
    pg.click('#fSteps [data-fgo="1"]'); pg.click('.pwb [data-v="3"]'); pg.click('#fSteps [data-fgo="3"]')
    denetle('KIM-ABP' not in pg.inner_text('#fTips'), 'sol blok duruşta KIM-ABP notu yok')
    pg.click('#fSave'); pg.wait_for_timeout(150)
    for k in ['rosa', 'lifft']:
        yontem(pg, k); pg.click('#fExample'); pg.click('#fSave'); pg.wait_for_timeout(150)
    denetle(ekran == '3.8', f'OCRA puanı tek ondalıkla ({ekran}) (C36)')
    # C46: termin tarihi İngilizcede "1 Dec 2026"
    git(pg, 'actions'); pg.click('#acAdd'); pg.fill('#editBody [data-df="title"]', 'Lift table')
    pg.select_option('#editBody [data-df="tk"]', index=1); pg.fill('#editBody [data-df="due"]', '2026-12-01'); pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(150)
    ac = pg.inner_text('main')
    denetle('Due: 1 Dec 2026' in ac and not GGAA.search(ac), 'İngilizcede termin "1 Dec 2026", gg/aa/yyyy yok (C46): ' + ','.join(re.findall(r'Due: [^·\n]*', ac)))
    git(pg, 'report'); pg.wait_for_timeout(150)
    denetle(not GGAA.search(pg.inner_text('main')), 'İstasyonlar sayfasında gg/aa/yyyy yok')
    with pg.expect_download() as d: rap(pg, 'site', 'xl')
    z = zipfile.ZipFile(d.value.path()); stil = z.read('xl/styles.xml').decode('utf8')
    denetle('d mmm yyyy' in stil and 'dd/mm/yyyy' not in stil and 'dd.mm.yyyy' not in stil, 'Excel tarih hücreleri "d mmm yyyy"')
    try:
        import pypdf
        with pg.expect_download(timeout=30000) as d: rap(pg, 'site', 'pdf')
        pdf = ' '.join(p.extract_text() for p in pypdf.PdfReader(d.value.path()).pages)
        denetle(not GGAA.search(pdf) and re.search(r'Date: \d{1,2} [A-Z][a-z]{2,3} \d{4}', pdf), 'PDF tarihi "14 Dec 2026" biçiminde, gg/aa/yyyy yok')
        ic = re.findall(r'could not be verified|extrapolated|No fully worked example', pdf)
        denetle(not ic, 'PDF "Yöntemler ve onay" iç geliştirme notu içermiyor (C18) ' + ','.join(ic))
        denetle('ISO TR 12295) is not included' in re.sub(r'\s+', ' ', pdf), 'PDF OCRA sınırlılığı kullanıcıya dönük yazılmış')
    except ImportError:
        print('  - pypdf yok, PDF denetimi atlandı')
    pg.context.close()
    # Türkçe sürüm gg.aa.yyyy kalır
    pg = yeni_sayfa(b, base + '#posture', dil='tr-TR')   # İngilizce tarayıcı kök sayfadan en/ sürümüne yönlenir
    duruş_kaydı(pg, {'trunk': 70, 'neck': 25, 'ua': 60, 'la': 50, 'wr': 20, 'kn': 40}, istasyon='Rampa')
    git(pg, 'actions'); pg.click('#acAdd'); pg.fill('#editBody [data-df="title"]', 'Kaldırma masası'); pg.select_option('#editBody [data-df="tk"]', index=1)
    pg.fill('#editBody [data-df="due"]', '2026-12-01'); pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(150)
    tr = pg.inner_text('main')
    denetle('Termin: 01.12.2026' in tr, 'Türkçede termin "01.12.2026": ' + ','.join(re.findall(r'Termin[^·\n]*', tr)))
    pg.context.close()
    # İngilizce sayfanın tamamında iç geliştirme notu kalmadı (yardım ve form metinleri dahil)
    en = ''.join(open(os.path.join(KOK, 'en', f), encoding='utf8').read() for f in ('index.html', 'uygulama.js'))
    denetle(not re.search(r'could not be verified|extrapolated as 100', en), 'en/index.html içinde "could not be verified" / "extrapolated" yok (C18)')

BAUA_EN = 'https://www.baua.de/EN/Topics/Work-design/Risk-assessment/Key-indicator-method/pdf/KIM-LHC-Lifting-Holding-Carrying.pdf?__blob=publicationFile&v=1#page=2'
BAUA_DE = 'https://www.baua.de/DE/Themen/Arbeitsgestaltung/Gefaehrdungsbeurteilung/Leitmerkmalmethode/pdf/LMM-Heben-Halten-Tragen.pdf?__blob=publicationFile&v=1#page=2'

def test_ocra_toplu_sifir(b, base):
    print('OCRA: “Bu bölümde sorun yok (tümü 0)”, toplu seçildi işareti kayıtta ve PDF’te; form yine boş açılır (karar 1)')
    pg = yeni_sayfa(b, base + 'en/#tasks')
    hepsi(pg)
    yontem(pg, 'ocra'); pg.wait_for_timeout(60)
    bos = pg.evaluate("[...document.querySelectorAll('#fFields select,#fFields input[type=number]')].filter(e=>e.value==='').length")
    denetle(bos == 16, f'OCRA yine boş açılıyor (16 boş alan): {bos}')
    dug = pg.evaluate("[...document.querySelectorAll('#fFields [data-fzero]')].map(b=>b.closest('.fsec').innerText)")
    denetle(len(dug) == 3 and all('No issue in this section (all 0)' in x for x in dug) and [x.split('\n')[0] for x in dug] == ['FORCE (BORG CR-10)', 'POSTURE', 'ADDITIONAL FACTORS'],
            f'yalnız Kuvvet, Duruş ve Ek faktörler bölümlerinde düğme var (süre, kol, sıklıkta yok): {[x.split(chr(10))[0] for x in dug]}')
    pg.select_option('[data-ff="sh"]', '2')   # önce seçilen değer toplu işlemde ezilmemeli
    for i in range(3): pg.locator('#fFields [data-fzero]').nth(i).click(); pg.wait_for_timeout(40)
    toast = pg.inner_text('#toast')
    v = pg.evaluate("Object.fromEntries(['fm','fi','fx','sh','ovh','elb','wri','grp','ste','phy','org','hand','min','nh','dyn','sta'].map(k=>[k,document.querySelector('[data-ff='+k+']').value]))")
    denetle(all(v[k] == '0' for k in ['fm','fi','fx','ovh','elb','wri','grp','ste','phy','org']) and v['sh'] == '2', f'bölüm alanları 0, önceden seçilen omuz (2) korunuyor: {v}')
    denetle(all(v[k] == '' for k in ['hand','min','nh','dyn','sta']), 'süre, kol, toparlanma ve sıklık toplu doldurulmadı, boş kaldı')
    denetle(pg.locator('#fFields .bulkv').count() == 10 and pg.locator('#fFields .bulknote').count() == 10, f'10 alan “Set in bulk” işaretli ({pg.locator("#fFields .bulkv").count()})')
    denetle('Information missing' in pg.inner_text('#fResult'), 'süre ve sıklık boşken yine puan yok')
    pg.select_option('[data-ff="hand"]', 'r'); pg.fill('[data-ff="min"]', '300'); pg.fill('[data-ff="nh"]', '4'); pg.select_option('[data-ff="dyn"]', '3'); pg.select_option('[data-ff="sta"]', '0')
    pg.select_option('[data-ff="elb"]', '2'); pg.wait_for_timeout(60)
    denetle(pg.locator('#fFields .bulkv').count() == 9 and not pg.evaluate("document.querySelector('[data-ff=elb]').classList.contains('bulkv')"), 'tek tek değiştirilen alanın (dirsek) işareti kalktı')
    sonuc = pg.inner_text('#fResult')
    denetle('Set in bulk (“No issue in this section”, all 0): Force (Borg CR-10), Posture, Additional factors' in sonuc, 'hesap ayrıntısında toplu seçilen bölümler yazıyor')
    yer(pg, 'Packing', 6)
    b0 = pg.evaluate("window.__durus.S.records[0].data.bulk0")
    denetle(sorted(b0) == sorted(['fm','fi','fx','ovh','wri','grp','ste','phy','org']), f'işaret kayıtta saklandı (data.bulk0, dirsek ve omuz yok): {b0}')
    # Kayıt yeniden açılınca işaret görünür
    pg.click('#fNew'); denetle(pg.locator('#fFields .bulkv').count() == 0, '“New / clear” sonrası işaret yok, form boş')
    try:
        import pypdf
        with pg.expect_download(timeout=30000) as d: rap(pg, 'site', 'pdf')
        pdf = re.sub(r'\s+', ' ', ' '.join(p.extract_text() for p in pypdf.PdfReader(d.value.path()).pages))
        denetle('Set in bulk (“No issue in this section”, all 0): Force (Borg CR-10), Posture, Additional factors' in pdf, 'PDF istasyon ayrıntısında toplu seçilen bölümler yazıyor')
    except ImportError:
        print('  - pypdf yok, PDF denetimi atlandı')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_baua_baglanti(b, base):
    print('KIM-LHC: “Piktogramı resmî BAuA formunda gör” yalnız BAuA adresine, dile göre, duruş sayfasında, yeni sekmede (karar 2)')
    for url, dil, beklenen, ad in [(base + 'en/#tasks', 'en-GB', BAUA_EN, 'İngilizce'), (base + '#tasks', 'tr-TR', BAUA_DE, 'Türkçe')]:
        istekler = []
        pg = yeni_sayfa(b, url, dil=dil); pg.on('request', lambda r: istekler.append(r.url))
        yontem(pg, 'kim19'); pg.wait_for_timeout(80)
        a = pg.evaluate("(()=>{const a=document.querySelector('a[data-ext=pw]'); return a&&{href:a.getAttribute('href'),t:a.target,rel:a.rel,txt:a.innerText,fld:a.closest('.fld').querySelector('select').dataset.ff};})()")
        denetle(a and a['href'] == beklenen and a['t'] == '_blank' and 'noopener' in a['rel'] and a['fld'] == 'pw', f'{ad} arayüz: düğme duruş ağırlığı alanında, {beklenen.split("/pdf/")[1]} (yeni sekme, noopener)')
        if dil == 'en-GB': denetle(a and 'See the pictogram on the official BAuA form' in a['txt'], 'İngilizce düğme metni')
        else: denetle(a and 'Piktogramı resmî BAuA formunda gör' in a['txt'], 'Türkçe düğme metni')
        denetle(pg.locator('iframe, embed, object').count() == 0 and not any('baua' in u for u in istekler), 'sayfa BAuA’dan hiçbir şey yüklemiyor, gömme yok')
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
        pg.context.close()
    depo = [os.path.join(r, f) for r, _, fs in os.walk(KOK) if '.git' not in r and 'node_modules' not in r for f in fs]
    denetle(not any(re.search(r'(baua|kim-lhc|lmm-h)', os.path.basename(f), re.I) and f.lower().endswith(('.pdf', '.png', '.jpg', '.svg', '.webp')) for f in depo), 'depoda BAuA PDF’i ya da piktogram dosyası yok')
    for f in ['index.html', 'en/index.html']:
        csp = re.search(r'Content-Security-Policy" content="([^"]*)"', open(os.path.join(KOK, f), encoding='utf8').read()).group(1)
        denetle('baua' not in csp and 'navigate-to' not in csp and "frame-src" not in csp, f'{f}: CSP’de BAuA kaynağı yok, gezinmeyi engelleyen kural yok')

def test_isyeri_kurallari(b, base):
    print('İşyeri kuralları: Nordik az katılım ve Fine-Kinney F 10 eşiği; varsayılan etiketi, “Site rule” metni, rapor ve yedek (karar 3)')
    pg = yeni_sayfa(b, base + 'en/#tasks')
    hepsi(pg)
    yontem(pg, 'ocra'); pg.click('#fExample'); pg.fill('[data-ff="min"]', '300'); pg.wait_for_timeout(60)
    yer(pg, 'Packing', 6)
    # Tek kişilik Nordik anketi (şikâyetli), 6 çalışan: varsayılan kuralla az katılım
    pg.evaluate("""(()=>{const S=window.__durus.S, r=S.records[0]; S.records.push({id:'nq1',type:'nmq',task:r.task,taskId:r.taskId,note:'',created:new Date().toISOString(),data:{g:{low:{y12:true}}}});})()""")
    git(pg, 'report'); pg.wait_for_timeout(200)
    def satir(): return pg.evaluate("[...document.querySelectorAll('#riskTbl tbody tr:first-child td')].map(td=>td.innerText.trim())")
    tablo = pg.inner_text('#riskTbl'); git(pg, 'stations'); ana = pg.inner_text('main')
    denetle(satir()[7] == '10' and 'Fine-Kinney F 10 threshold 120 min per shift · app rule (not from the method)' in tablo and 'Site rule:' not in tablo,
            'varsayılan: 300 dk → F 10, tabloda “app rule (not from the method)”, “Site rule” yok')
    denetle('low participation: the share is not representative' in ana and 'low participation: respondents < 5 and participation < 50% · app rule (not from the method)' in ana,
            'varsayılan: 1/6 yanıt az katılım, haritada kural “app rule” etiketli')
    # Pencere: Ş 15 gerekçesi görünür, geçersiz değer reddedilir
    git(pg, 'stations'); pg.click('#siteEdit'); pg.click('#siteRules'); pg.wait_for_selector('#editDlg:not([hidden])')
    not_ = pg.inner_text('#editBody p.about')
    denetle('severity 15 (information, not a setting)' in not_ and 'occupational disease or permanent damage' in not_ and 'OHS specialist should confirm' in not_, 'pencerede Ş 15 eşlemesi gerekçesiyle yazıyor')
    denetle([pg.input_value(f'#editBody [data-df="{k}"]') for k in ['nmqN', 'nmqPct', 'fkMin']] == ['5', '50', '120'], 'pencere varsayılanlarla açılıyor (5, %50, 120 dk)')
    pg.fill('#editBody [data-df="nmqPct"]', '150'); pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(100)
    denetle(pg.is_visible('#editDlg') and pg.evaluate("!window.__durus.S.sites[0].rules"), '%150 kaydedilmedi, pencere açık')
    pg.fill('#editBody [data-df="nmqPct"]', '50'); pg.fill('#editBody [data-df="nmqN"]', '1'); pg.fill('#editBody [data-df="fkMin"]', '400')
    pg.click('#editBody [data-dsave]'); pg.wait_for_timeout(200)
    denetle(pg.evaluate("JSON.stringify(window.__durus.S.sites[0].rules)") == '{"nmqN":1,"fkMin":400}', 'yalnız varsayılandan farklı değerler işyeri kaydına yazıldı')
    tablo = pg.inner_text('#riskTbl'); git(pg, 'stations'); ana = pg.inner_text('main')
    denetle(satir()[7] == '6' and 'Site rule: Fine-Kinney F 10 threshold 400 min per shift (default 120 min)' in tablo, f'400 dk kuralıyla 300 dk → F 6, tabloda “Site rule: …”: F = {satir()[7]}')
    denetle('low participation: the share' not in ana and 'Site rule: low participation: respondents < 1 and participation < 50% (default 5 and 50%)' in ana, 'yanıtlayan eşiği 1: oran artık renkli, haritada “Site rule: …”')
    git(pg, 'report'); pg.click('#riskTbl [data-redit]'); pg.wait_for_timeout(120)
    denetle('Site rule: less than 400 min → F 6' in pg.inner_text('#editBody p.about'), 'satır penceresinde F gerekçesi “Site rule: less than 400 min → F 6”')
    pg.keyboard.press('Escape')
    with pg.expect_download() as d: rap(pg, 'site', 'xl')
    z = zipfile.ZipFile(d.value.path()); paylasilan = z.read('xl/sharedStrings.xml').decode('utf8')
    denetle('Site rule: Fine-Kinney F 10 threshold 400 min per shift (default 120 min)' in paylasilan, 'Excel risk sayfasında “Site rule: …”')
    try:
        import pypdf
        with pg.expect_download(timeout=30000) as d: rap(pg, 'site', 'pdf')
        pdf = re.sub(r'\s+', ' ', ' '.join(p.extract_text() for p in pypdf.PdfReader(d.value.path()).pages))
        denetle('Site rule: Fine-Kinney F 10 threshold 400 min per shift (default 120 min)' in pdf and 'Site rule: low participation: respondents < 1' in pdf, 'PDF’te “Site rule: …” (iki kural)')
        denetle('Site rule: 400 min or more per shift: F 10' in pdf, 'PDF risk tablosu notunda frekans bantları işyeri kuralıyla')
    except ImportError:
        print('  - pypdf yok, PDF denetimi atlandı')
    # Yedekte taşınır: başka tarayıcıya içe aktar
    with pg.expect_download() as d: pg.click('#jsonDl')
    yedek = open(d.value.path(), encoding='utf8').read()
    denetle('"rules":{"nmqN":1,"fkMin":400}' in yedek, 'JSON yedeğinde işyeri kuralları var')
    pg.context.close()
    pg = yeni_sayfa(b, base + 'en/#stations')
    git(pg, 'report'); pg.click('#importBtn'); pg.fill('#ioText', yedek); pg.click('#ioLoad'); pg.wait_for_timeout(250)
    denetle(pg.evaluate("JSON.stringify(window.__durus.S.sites.map(s=>s.rules||null))") == '[{"nmqN":1,"fkMin":400}]', 'içe aktarılan yedekle kurallar geldi')
    denetle('Site rule: Fine-Kinney F 10 threshold 400 min' in pg.inner_text('#riskTbl'), 'içe aktarma sonrası risk tablosu işyeri kuralını kullanıyor')
    # Varsayılanlara dön
    git(pg, 'stations'); pg.click('#siteEdit'); pg.click('#siteRules'); pg.wait_for_selector('#editDlg:not([hidden])'); pg.click('#editBody [data-ddel]'); pg.click('#editBody [data-ddel]'); pg.wait_for_timeout(150)
    denetle(pg.evaluate("!window.__durus.S.sites[0].rules") and 'Site rule:' not in pg.inner_text('#riskTbl'), '“Back to defaults” kuralları kaldırdı')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
    pg.context.close()

def test_geri_bildirim(b, base):
    print('Geri bildirim: ortak pencere (kayıt göndermez), iki dilde, kurum adresi')
    PEN = "document.querySelector('[data-geri-bildirim]').shadowRoot"
    for yol, adres, ad in (('?lang=tr', 'mailto:iletisim@ysfdurak.com', 'Geri bildirim ver'), ('en/', 'mailto:contact@ysfdurak.com', 'Give feedback')):
        d = "en" if yol == "en/" else "tr"
        pg = yeni_sayfa(b, base + yol)
        disari = []
        pg.on('request', lambda r: disari.append(r.url) if not r.url.startswith(base) else None)
        denetle(pg.inner_text('footer [data-gb-ac]') == ad, f'{d}: altta “{ad}” bağlantısı')
        pg.click('footer [data-gb-ac]')
        pg.wait_for_function(PEN + ".querySelector('.perde:not([hidden])') !== null")
        href = pg.evaluate(PEN + ".querySelector('[data-yol=eposta]').href")
        denetle(href.startswith(adres + '?subject=Duru%C5%9F'), f'{d}: e-posta {adres}')
        gh = pg.evaluate(PEN + ".querySelector('[data-yol=github]').href")
        denetle(gh.startswith('https://github.com/ysfdurak/durus-ergonomi/issues/new'), f'{d}: GitHub konu bağlantısı')
        denetle(pg.evaluate(PEN + ".querySelector('.dugme')") is None, f'{d}: köşe düğmesi yok (alttaki bağlantı kullanılıyor)')
        pg.keyboard.press('Escape')
        denetle(not disari, f'{d}: hiçbir dış adrese istek gitmedi {disari[:2]}')
        if d == 'en':
            kalan = tr_kalan(pg.evaluate(PEN + ".querySelector('.perde').innerText"))
            denetle(not kalan, f'en: pencerede Türkçe kalmadı {kalan}')
        pg.context.close()
    pg = yeni_sayfa(b, base + '?lang=tr')
    pg.evaluate("window.geriBildirim.ayarla({adres: 'isg@kurum.example'}); window.geriBildirim.ac()")
    href = pg.evaluate(PEN + ".querySelector('[data-yol=eposta]').href")
    denetle(href.startswith('mailto:isg@kurum.example?') and pg.evaluate(PEN + ".querySelector('[data-yol=github]')") is None,
            'kurum adresi (masaüstü geri-bildirim.json → ayarla) uygulanıyor, GitHub gizli')
    pg.context.close()

def test_rehber_baglantisi(b, base):
    print('Sonuç kutusu: “Nasıl hesaplanır?” dile göre rehbere gider; rehberi olmayan yöntemde görünmez')
    for url, dil, kok, formlar, durus, metin in [
        (base + '#tasks', 'tr-TR', 'https://ysfdurak.com/tr/rehber/', {'niosh': 'niosh-kaldirma-denklemi', 'heat': 'isi-stresi-wbgt', 'noise': 'gurultu-maruziyeti-hesaplama', 'rosa': 'ofis-ergonomisi-rosa', 'kim19': 'kim-yontemi-kaldirma-tasima', 'kimpp': 'kim-itme-cekme', 'vib': 'titresim-maruziyeti-hesaplama', 'light': 'aydinlatma-olcumu-nasil-yapilir', 'ocra': None}, {'reba': 'reba-nasil-hesaplanir', 'rula': 'rula-nedir-reba-farki', 'owas': 'owas-nedir'}, 'Nasıl hesaplanır?'),
        (base + 'en/#tasks', 'en-GB', 'https://ysfdurak.com/en/guides/', {'niosh': 'niosh-lifting-equation', 'heat': 'wbgt-heat-stress', 'noise': 'noise-exposure-calculation', 'rosa': 'rosa-office-ergonomics', 'kim19': 'kim-lifting-holding-carrying', 'kimpp': 'kim-pushing-pulling', 'vib': 'vibration-exposure-calculation', 'light': 'workplace-lighting-measurement', 'ocra': None}, {'reba': 'reba-assessment', 'rula': 'rula-assessment', 'owas': 'owas-method'}, 'How is it calculated?')]:
        pg = yeni_sayfa(b, url, dil=dil); pg.click('#advT')   # ısı, gürültü ve ROSA
        for k, slug in formlar.items():
            yontem(pg, k); pg.wait_for_timeout(60)
            a = pg.evaluate("(()=>{const a=document.querySelector('#fResult .gdlink a'); return a&&{h:a.href,t:a.target,r:a.rel,m:a.innerText};})()")
            denetle(a is None if slug is None else bool(a) and a['h'] == f'{kok}{slug}/?utm_source=durus' and a['t'] == '_blank' and 'noopener' in a['r'] and metin in a['m'], f'{dil} {k}: {slug or "bağlantı yok"}')
        git(pg, 'posture'); pg.click('[data-work="move"]'); pg.click('#noImgBtn'); pg.wait_for_timeout(200)   # görüntüsüz analiz: sonuç kutuları sayfada
        h = pg.evaluate("['reba','rula','owas'].map(k=>{const a=document.querySelector('#res_'+k+' .gdlink a'); return a?a.href:'';})")
        for (k, slug), x in zip(durus.items(), h): denetle(x == ('' if slug is None else f'{kok}{slug}/?utm_source=durus'), f'{dil} {k}: {slug or "bağlantı yok"}')
        denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar))
        pg.context.close()

def test_bozuk_yedek(b, base):
    print('Bozuk öğeli yedek: bozuk öğe alınmaz, ekranlar çökmez, "okunamadı" denirken yarısı kaydedilmez (ön test 18 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#report', 1300, 900, 'tr-TR')
    yedek = {'records': [
        {'id': 'iyi1', 'type': 'niosh', 'task': 'Rampa', 'created': '2026-12-01T08:00:00Z', 'data': {'kg': 12}},
        {'id': 'kotu1', 'type': 'posture', 'task': 'X', 'points': 'metin', 'adj': None}],
        'field': [{'id': 'f9', 'photos': 'x'}]}
    pg.click('#importBtn'); pg.fill('#ioText', json.dumps(yedek)); pg.click('#ioLoad'); pg.wait_for_timeout(300)
    t = pg.inner_text('#toast')
    denetle('1 kayıt içe aktarıldı' in t and 'Bozuk 2' in t, f'iyi kayıt alındı, iki bozuk öğe söylendi ({t})')
    ids = pg.evaluate('window.__durus.S.records.map(r=>r.id)'); denetle(ids == ['iyi1'], f'yalnız iyi kayıt eklendi ({ids})')
    for v in ('home', 'stations', 'actions', 'report', 'field', 'posture', 'tasks'): git(pg, v); pg.wait_for_timeout(80)
    pg.reload(); pg.wait_for_function('window.__durus&&window.__durus.S'); git(pg, 'field'); git(pg, 'stations'); pg.wait_for_timeout(150)
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar[:3])); pg.context.close()

def test_acilmayan_saha_videosu(b, base):
    print('Saha kaydında açılamayan video söylenir, boş oynatıcıda "Kare al" sessiz kalmaz (hata defteri 37, saha ekranı)')
    pg = yeni_sayfa(b, base + '#field', 390, 844, 'tr-TR')
    pg.set_input_files('#sVidIn', {'name': 'bozuk.mp4', 'mimeType': 'video/mp4', 'buffer': b'MZ' * 900}); pg.wait_for_timeout(1500)
    denetle('video olarak açılamadı' in pg.inner_text('#toast'), 'bozuk video söylendi')
    denetle(pg.is_hidden('#sVidBox'), 'boş oynatıcı kapandı'); denetle(not pg._hatalar, 'sayfa hatası yok'); pg.context.close()

def test_fiziksel_sinir(b, base):
    print('Fiziksel olarak olamayacak değer (%MVC > 100, günde 24 saatten uzun, döngü > %100) hesaba girmez, işaretlenir')
    pg = yeni_sayfa(b, base + '#tasks', 1300, 900, 'tr-TR')
    for k, alan, deger in (('rsi', 'mvc', '150'), ('rsi', 'H', '30'), ('ocra', 'min', '2000')):
        git(pg, 'tasks')
        if not pg.locator(f'#ftabs [data-ftab="{k}"]').count(): pg.click('#advT')
        yontem(pg, k); hepsi(pg); el = pg.locator(f'#fFields [data-ff="{alan}"]')
        el.fill(deger); el.dispatch_event('input')
        denetle('bad' in (el.get_attribute('class') or ''), f'{k}.{alan} = {deger} işaretlendi')
    denetle(not pg._hatalar, 'sayfa hatası yok'); pg.context.close()

def test_iki_sekme(b, base):
    print('İki sekme: ikinci sekmenin kaydı birincinin kaydını silmez (ön test 18 Aralık 2026)')
    ctx = b.new_context(viewport={'width': 1300, 'height': 900}, locale='tr-TR', bypass_csp=True); hata = []
    def ac():
        pg = ctx.new_page(); pg.on('pageerror', lambda e: hata.append(str(e)))
        pg.goto(base + '#tasks'); pg.wait_for_function('window.__durus&&window.__durus.S'); return pg
    def kaydet(pg, ad):
        git(pg, 'tasks'); yontem(pg, 'niosh'); pg.click('#fExample')
        if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
        yer(pg, ad)
    a, ikinci = ac(), ac()
    kaydet(a, 'Rampa A'); kaydet(ikinci, 'Rampa B')
    son = ac(); adlar = sorted(r.split(' › ')[0] for r in son.evaluate('window.__durus.S.records.map(r=>r.task)'))
    denetle(adlar == ['Rampa A', 'Rampa B'], f'iki sekmenin kaydı da duruyor ({adlar})')
    denetle(sorted(x.split(' › ')[0] for x in a.evaluate('window.__durus.S.records.map(r=>r.task)')) == ['Rampa A', 'Rampa B'], 'ilk sekme ikincinin kaydını gördü')
    denetle(not hata, 'sayfa hatası yok ' + '; '.join(hata[:3])); ctx.close()

def test_iki_sekme_ayni_kayit(b, base):
    print('İki sekme, aynı kayıt: yalnız bu sekmede değişen alan yazılır, aynı alan iki yerde değiştiyse sorulur (31 Aralık 2026)')
    for dil, yol, degisti in (('tr-TR', '', 'başka bir sekmede de değişti'), ('en-GB', 'en/', 'changed in another tab')):
        ctx = b.new_context(viewport={'width': 1300, 'height': 900}, locale=dil, bypass_csp=True); hata = []
        def ac(bolum='tasks'):
            pg = ctx.new_page(); pg.on('pageerror', lambda e: hata.append(str(e)))
            pg.goto(base + yol + '#' + bolum); pg.wait_for_function('window.__durus&&window.__durus.S'); pg.wait_for_timeout(200); return pg
        def kaydet(pg):
            if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
            pg.click('#fSave'); pg.wait_for_timeout(250)
        def kayit(pg, tur='niosh'): return pg.evaluate("t=>JSON.parse(localStorage.getItem('durus_v3')).records.find(r=>r.type===t)", tur)
        def ac_kayit(pg, tur='niosh'):
            git(pg, 'home'); pg.wait_for_timeout(250)
            pg.evaluate("t=>{const r=window.__durus.S.records.find(r=>r.type===t); [...document.querySelectorAll('[data-open]')].find(e=>e.dataset.open===r.id).click()}", tur); pg.wait_for_timeout(300)
        def yaz(pg, k, v): pg.evaluate("([k,v])=>{const e=document.querySelector(`#fFields [data-ff=\"${k}\"]`); e.value=v; ['input','change'].forEach(t=>e.dispatchEvent(new Event(t,{bubbles:true})))}", [k, v])
        deger = lambda pg, k: pg.evaluate("k=>document.querySelector(`#fFields [data-ff=\"${k}\"]`).value", k)
        A = ac(); yontem(A, 'niosh'); A.click('#fExample')
        if A.is_hidden('#fSave'): A.locator('#fSteps button:visible').last.click()
        yer(A, 'Rampa'); B = ac(); ac_kayit(B); C = ac(); ac_kayit(C)
        # farklı alanlar: ikisi de kalır; dokunulmamış alan öteki sekmenin formunda yenilenir
        yaz(B, 'H', '45'); yaz(A, 'kg', '20'); kaydet(A); B.wait_for_timeout(300)
        denetle(deger(B, 'kg') == '20' and deger(B, 'H') == '45', f'{dil}: açık formda yük yenilendi, yazılan H duruyor ({deger(B, "kg")}, {deger(B, "H")})')
        kaydet(B); r = kayit(B)
        denetle(str(r['data']['kg']) == '20' and str(r['data']['H']) == '45', f'{dil}: iki sekmenin değişikliği de kayıtta ({r["data"]["kg"]} kg, H {r["data"]["H"]})')
        # aynı alan: sessizce ezilmez, yazılan kaybolmaz, bilerek yeniden kaydedince yazılır
        yaz(C, 'kg', '25'); yaz(A, 'kg', '18'); kaydet(A); C.wait_for_timeout(300); denetle(deger(C, 'kg') == '25', f'{dil}: yazılan değer formda kaldı')
        kaydet(C); ileti = C.inner_text('#cakisma') if C.locator('#cakisma').count() else ''
        denetle(str(kayit(C)['data']['kg']) == '18' and degisti in ileti and '18' in ileti and '25' in ileti, f'{dil}: çakışan alan yazılmadı, iki değer söylendi ({ileti})')
        kaydet(C); denetle(str(kayit(C)['data']['kg']) == '25' and str(kayit(C)['data']['H']) == '45' and not C.locator('#cakisma').count(), f'{dil}: yeniden kaydedince buradaki yazıldı, öteki alan duruyor')
        n = len(C.evaluate('window.__durus.S.records')); denetle(n == 1, f'{dil}: tek kayıt ({n})')
        # not alanı
        A.wait_for_timeout(300); ac_kayit(A); ac_kayit(B); A.evaluate("document.querySelector('#fNote').value='A notu'"); kaydet(A); B.wait_for_timeout(300); yaz(B, 'V', '80'); kaydet(B)
        denetle(kayit(B)['note'] == 'A notu' and str(kayit(B)['data']['V']) == '80', f'{dil}: öteki sekmenin notu silinmedi')
        for pg in (B, C): pg.close()
        # duruş kaydı: yük bir sekmede, açı öbüründe
        duruş_kaydı(A, {'trunk': 40, 'neck': 10, 'ua': 30, 'la': 80, 'wr': 0, 'kn': 0}); B = ac(); ac_kayit(A, 'posture'); ac_kayit(B, 'posture')
        A.evaluate("()=>{const e=document.querySelector('[data-adj=loadKg]'); e.value='12'; ['input','change'].forEach(t=>e.dispatchEvent(new Event(t,{bubbles:true})))}"); A.evaluate("document.querySelector('#saveBtn').click()"); A.wait_for_timeout(400)
        B.evaluate("()=>{const e=document.querySelector('[data-ang=trunk]'); e.value='65'; e.dispatchEvent(new Event('input',{bubbles:true}))}"); B.evaluate("document.querySelector('#saveBtn').click()"); B.wait_for_timeout(300)
        r = kayit(B, 'posture'); denetle(+r['adj']['loadKg'] == 12 and r['ov']['trunk'] == 65 and r['ov']['neck'] == 10, f'{dil}: duruş kaydında yük ve açı birlikte duruyor ({r["adj"]["loadKg"]} kg, {r["ov"]})')
        A.wait_for_timeout(300); A.evaluate("()=>{const e=document.querySelector('[data-ang=neck]'); e.value='25'; e.dispatchEvent(new Event('input',{bubbles:true}))}"); B.evaluate("()=>{const e=document.querySelector('[data-ang=neck]'); e.value='35'; e.dispatchEvent(new Event('input',{bubbles:true}))}")
        A.evaluate("document.querySelector('#saveBtn').click()"); B.wait_for_timeout(400); B.evaluate("document.querySelector('#saveBtn').click()"); B.wait_for_timeout(300)
        denetle(kayit(B, 'posture')['ov']['neck'] == 25 and B.locator('#cakisma').count() == 1, f'{dil}: duruşta aynı açı iki yerde değişince kayıt durdu')
        B.evaluate("document.querySelector('#saveBtn').click()"); B.wait_for_timeout(300); denetle(kayit(B, 'posture')['ov']['neck'] == 35, f'{dil}: duruşta yeniden kaydedince yazıldı')
        # istasyon penceresi açıkken öteki sekme değiştirir
        for pg in (A, B): git(pg, 'stations'); pg.wait_for_timeout(200)
        pencere = "()=>{const s=window.__durus.S.stations[0]; const e=[...document.querySelectorAll('[data-sted]')].find(x=>Object.values(x.dataset).includes(s.id)); e.click(); return s.id}"
        A.evaluate(pencere); B.evaluate(pencere)
        A.fill('#editBody [data-df=dept]', 'Depo'); A.click('#editBody [data-dsave]'); B.wait_for_timeout(300)
        B.fill('#editBody [data-df=workers]', '7'); B.click('#editBody [data-dsave]'); B.wait_for_timeout(200)
        st = B.evaluate("JSON.parse(localStorage.getItem('durus_v3')).stations[0]"); denetle(st['dept'] == 'Depo' and str(st['workers']) == '7', f'{dil}: istasyon penceresi öteki alanı ezmedi ({st["dept"]!r}, {st["workers"]!r})')
        # saha kaydı
        git(A, 'field'); A.wait_for_timeout(150); A.fill('#sNote', 'ilk'); A.fill('#sKg', '5'); A.click('#sSave'); B.wait_for_timeout(300); git(B, 'field'); B.wait_for_timeout(200)
        for pg in (A, B): pg.evaluate("()=>document.querySelector('[data-sfed]').click()")
        A.fill('#sNote', 'A notu'); A.click('#sSave'); B.wait_for_timeout(300); B.fill('#sKg', '9'); B.click('#sSave'); B.wait_for_timeout(200)
        c = B.evaluate("JSON.parse(localStorage.getItem('durus_v3')).field"); denetle(len(c) == 1 and c[0]['note'] == 'A notu' and str(c[0]['kg']) == '9', f'{dil}: saha kaydında iki değişiklik de duruyor ({[(x["note"], x["kg"]) for x in c]})')
        denetle(not hata, f'{dil}: sayfa hatası yok ' + '; '.join(hata[:3])); ctx.close()

def test_dolu_depo(b, base):
    print('Dolu depo: saklanamayan kayıt "Kaydedildi" demez, tam kareler kaybolmaz (denetim DUR-01, DUR-02)')
    pg = yeni_sayfa(b, base + '#tasks', 1300, 900, 'tr-TR')
    git(pg, 'tasks'); yontem(pg, 'niosh'); pg.click('#fExample')
    if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
    yer(pg, 'Rampa')
    # 45 fotoğraflı kayıt: her kare ~140 bin harf, toplam 6,3 milyon (eski sınırın üstünde)
    pg.evaluate("""async()=>{const c=document.createElement('canvas');c.width=1280;c.height=720;const g=c.getContext('2d'),S=window.__durus.S;
      for(let i=0;i<45;i++){const im=g.createImageData(1280,720);for(let k=0;k<im.data.length;k+=4){const v=((k>>2)*(i+3)*7919>>5)&63;im.data[k]=im.data[k+1]=im.data[k+2]=96+v;im.data[k+3]=255;}g.putImageData(im,0,0);
        let q=.9,u=c.toDataURL('image/jpeg',q);while(u.length>150000&&q>.1){q-=.1;u=c.toDataURL('image/jpeg',q)}
        S.records.push({id:'foto'+i,type:'posture',task:'Rampa',taskId:S.tasks[0].id,note:'',side:'',created:new Date().toISOString(),time:i,src:'v',img:u,thumb:u.slice(0,2000),points:{},facing:1,ov:{},adj:{...(S.records[0].adj||{}),work:'move'}});
        document.querySelector('#fps').dispatchEvent(new Event('change'));await new Promise(r=>setTimeout(r,15));}}""")
    pg.wait_for_function("window.__durus.S.records.filter(r=>r.imgDb&&!r.img).length===45", timeout=20000); pg.wait_for_timeout(400)
    pg.reload(); pg.wait_for_function('window.__durus&&window.__durus.S')
    n = pg.evaluate("""async()=>{const db=await new Promise(r=>{const q=indexedDB.open('durus_media');q.onsuccess=()=>r(q.result)});const S=window.__durus.S;let n=0;
      for(const r of S.records.filter(r=>r.imgDb)){const v=await new Promise(o=>{const q=db.transaction('m').objectStore('m').get('r_'+r.id);q.onsuccess=()=>o(q.result)});if(v&&v.startsWith('data:image/jpeg'))n++}return n}""")
    denetle(n == 45, f'45 fotoğraflı kayıttan sonra tam karelerin hepsi duruyor ({n}/45)')
    denetle(pg.is_hidden('#depoUyari'), 'depo dolmadan uyarı yok')
    with pg.expect_download() as ind: pg.evaluate("document.querySelector('[data-backup]').click()")
    yedek = json.load(open(ind.value.path(), encoding='utf-8'))
    denetle(sum(1 for r in yedek['records'] if (r.get('img') or '').startswith('data:')) == 45 and not any('imgDb' in r for r in yedek['records']), 'yedekte tam kareler var')
    # Depoyu doldur, sonra ekrandan kaydet
    pg.evaluate("()=>{let k='x'.repeat(200000),i=0;while(k.length>20){try{localStorage.setItem('dolgu'+i++,k)}catch(e){k=k.slice(0,k.length>>1)}}}")
    once = pg.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/^durus_v/.test(k)&&localStorage.getItem(k).includes('records')))).records.length")
    git(pg, 'tasks'); yontem(pg, 'niosh'); pg.click('#fExample')
    if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
    pg.click('#fSave'); pg.wait_for_timeout(300)
    denetle(pg.is_visible('#depoUyari') and 'SAKLANMADI' in pg.inner_text('#depoUyari') and pg.is_hidden('#depoKapat'), 'kapanmayan uyarı çıktı')
    denetle(not pg.evaluate("(e=>e.classList.contains('on')&&/Kaydedildi/.test(e.textContent))(document.querySelector('#toast'))"), '"Kaydedildi" denmiyor')
    pg.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('dolgu')).forEach(k=>localStorage.removeItem(k))")
    pg.evaluate("document.querySelector('#fps').dispatchEvent(new Event('change'))"); pg.wait_for_timeout(200)
    son = pg.evaluate("JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/^durus_v/.test(k)&&localStorage.getItem(k).includes('records')))).records.length")
    denetle(pg.is_hidden('#depoUyari') and son == once + 1, f'yer açılınca kayıt yazıldı, uyarı kalktı ({once} → {son})')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar[:3])); pg.context.close()

def test_cok_fotografli(b, base):
    print('1.500 fotoğraflı kayıt: küçük resimler büyük depoda, kayıt alanı dolmaz (büyük veri denemesi, 24 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#tasks', 1300, 900, 'tr-TR')
    git(pg, 'tasks'); yontem(pg, 'niosh'); pg.click('#fExample')
    if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
    yer(pg, 'Rampa')
    KAYIT = "JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/^durus_v/.test(k)&&localStorage.getItem(k).includes('records')))).records"
    pg.evaluate("""async()=>{const {S,ADJ0}=window.__durus,c=document.createElement('canvas');c.width=320;c.height=180;const g=c.getContext('2d');
      for(let i=0;i<1500;i++){if(i%50===0){const im=g.createImageData(320,180);for(let k=0;k<im.data.length;k+=4){im.data[k]=im.data[k+1]=im.data[k+2]=((k>>2)*(i+3)*7919>>5)&127;im.data[k+3]=255;}g.putImageData(im,0,0);}
        g.fillStyle='hsl('+i*7%360+' 60% 50%)';g.fillRect(i%300,i%160,40,40);
        S.records.push({id:'cok'+i,type:'posture',task:'Rampa',taskId:S.tasks[0].id,note:'kayıt '+i,side:'',created:new Date(Date.now()-i*6e4).toISOString(),time:null,src:'foto',img:null,thumb:c.toDataURL('image/jpeg',.5),points:{},facing:1,ov:{},adj:{...ADJ0,work:'move'}});
        if(i%100===99){document.querySelector('#fps').dispatchEvent(new Event('change'));await new Promise(r=>setTimeout(r,250));}}}""")
    pg.wait_for_function("window.__durus.S.records.filter(r=>r.thDb).length===1500", timeout=30000); pg.wait_for_timeout(500)
    ham = pg.evaluate("window.__durus.S.records.reduce((n,r)=>n+(r.thumb||'').length,0)")
    denetle(ham > 5_300_000, f'küçük resimlerin toplamı eski sınırı aşıyor ({ham:,} harf)')
    yazili = pg.evaluate(f"(r=>[r.length,r.filter(x=>x.thumb).length,JSON.stringify(r).length])({KAYIT})")
    denetle(yazili[0] == 1501 and yazili[1] == 0 and yazili[2] < 2_500_000, f'1.501 kayıt yazıldı, küçük resim kayıt alanında yok ({yazili})')
    denetle(pg.is_hidden('#depoUyari'), 'depo uyarısı yok')
    pg.reload(); pg.wait_for_function("window.__durus&&window.__durus.S.records.filter(r=>r.thumb).length===1500", timeout=20000)
    git(pg, 'home'); pg.wait_for_timeout(300)
    denetle(pg.evaluate("[...document.querySelectorAll('#homeRecent img')].filter(i=>i.naturalWidth===320).length") >= 3, 'yenilemeden sonra kartlarda resimler görünüyor')
    ikinci = pg.context.new_page(); ikinci.goto(base + '#home'); ikinci.wait_for_function("window.__durus&&window.__durus.S.records.filter(r=>r.thumb).length===1500", timeout=20000)
    ikinci.evaluate("document.querySelector('#fps').dispatchEvent(new Event('change'))"); pg.wait_for_timeout(500)
    denetle(pg.evaluate("window.__durus.S.records.filter(r=>r.thumb).length") == 1500, 'başka sekme yazınca resimler kaybolmuyor'); ikinci.close()
    with pg.expect_download() as ind: pg.evaluate("document.querySelector('[data-backup]').click()")
    yedek = json.load(open(ind.value.path(), encoding='utf-8'))
    denetle(sum(1 for r in yedek['records'] if (r.get('thumb') or '').startswith('data:')) == 1500 and not any('thDb' in r for r in yedek['records']), 'yedekte küçük resimler var')
    yeni = yeni_sayfa(b, base + '#report', 1300, 900, 'tr-TR'); yeni.click('#importBtn'); yeni.evaluate("v=>{document.querySelector('#ioText').value=v}", json.dumps(yedek)); yeni.click('#ioLoad')
    yeni.wait_for_function("window.__durus.S.records.filter(r=>r.thDb).length===1500", timeout=30000)
    denetle(True, 'yedek başka tarayıcıda resimleriyle açıldı'); yeni.context.close()
    # Hiç ara vermeden eklenen 800 kayıt: büyük depoya yazma sırası birikirken de kayıt reddedilmez
    seri = yeni_sayfa(b, base + '#home', 1300, 900, 'tr-TR'); seri.wait_for_timeout(500)
    seri.evaluate("""()=>{const {S,ADJ0}=window.__durus; for(let i=0;i<800;i++){S.records.push({id:'seri'+i,type:'posture',task:'Rampa',taskId:S.tasks[0]&&S.tasks[0].id,note:'',side:'',created:new Date().toISOString(),time:null,src:'foto',img:null,thumb:'data:image/jpeg;base64,'+String(i).padStart(4,'0').repeat(2400),points:{},facing:1,ov:{},adj:{...ADJ0,work:'move'}});
      if(i%20===19)document.querySelector('#fps').dispatchEvent(new Event('change'));}}""")
    denetle(seri.is_hidden('#depoUyari') and seri.evaluate(f'{KAYIT}.length') == 800, 'ara vermeden eklenen 800 kaydın hepsi yazıldı')
    seri.wait_for_function("window.__durus.S.records.filter(r=>r.thDb).length===800", timeout=20000); seri.reload()
    seri.wait_for_function("window.__durus&&window.__durus.S.records.length===800", timeout=10000); seri.wait_for_timeout(1500)
    denetle(seri.evaluate("window.__durus.S.records.filter(r=>r.thumb).length") == 800, 'yenilemeden sonra 800 küçük resim de duruyor'); seri.context.close()
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar[:3])); pg.context.close()

def test_yardim_guncel(b, base):
    print('Yardım metni bugünkü ekranı anlatıyor (denetim DUR-05, DUR-06)')
    kaynak = open(os.path.join(KOK, 'tools', 'i18n', 'source.html'), encoding='utf-8').read()
    i = kaynak.index('const HELP=['); j = kaynak.index('];\n', i); yardim, ekran = kaynak[i:j], kaynak[:i] + kaynak[j:]
    # Yardımda “…” içinde geçen her ad ekranda da bulunmalı; düğme olmayan anlatım sözleri burada tek tek yazılır.
    anlatim = {'En uyumlu', 'H = 42 cm', 'istasyon ve görevi seç', 'meslek hastalığı / kalıcı hasar', 'şunu değiştirsem ne olur?'}
    adlar = {re.sub(r'<[^>]+>', '', x).strip().rstrip('.…') for x in re.findall('“([^”]{2,60})”', yardim)}
    yok = sorted(x for x in adlar if x not in ekran and x not in anlatim)
    denetle(len(adlar) > 40 and not yok, f'yardımda adı geçen {len(adlar)} düğme ve alan ekranda var (olmayan: {yok})')
    for ek, tam, kucuk in (('', 'tam yedektir', 'küçük resmi'), ('en/', 'is a full backup', 'thumbnail')):
        pg = yeni_sayfa(b, base + ek + '#report', 1300, 900, 'tr-TR' if not ek else 'en-GB')
        m = pg.evaluate("document.querySelector('#jsonDl').closest('.card,section,main').textContent")
        denetle(tam not in m and kucuk in m, f'{ek or "tr/"} yedek açıklaması saha fotoğrafının küçük resmini söylüyor'); pg.context.close()

def test_dolu_fotograf_deposu(b, base):
    print('Fotoğraf deposu işlem kapanırken dolarsa eklenen fotoğraf kaybolmaz (türdeş: video-zaman-etudu VZE-04)')
    pg = yeni_sayfa(b, base + '#field', 390, 844, 'tr-TR')
    pg.evaluate("""()=>{const p=IDBObjectStore.prototype.put; IDBObjectStore.prototype.put=function(...a){const r=p.apply(this,a),t=this.transaction; r.onsuccess=()=>t.abort(); return r;}}""")
    png = __import__('base64').b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
    once = pg.locator('#sThumbs img').count()
    pg.set_input_files('#sPhoto', {'name': 'a.png', 'mimeType': 'image/png', 'buffer': png}); pg.wait_for_timeout(1200)
    sonra = pg.locator('#sThumbs img').count()
    denetle(sonra > once, f'fotoğraf listede görünüyor ({once} → {sonra})'); pg.context.close()

def test_kotu_niyetli_yedek(b, base):
    print('Kötü niyetli yedek: sayı alanlarına ve önlemin önce/beklenen metnine yazılmış HTML ekranda çalışmaz (tur 2, 19 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#tasks', 1300, 900, 'tr-TR')
    git(pg, 'tasks'); yontem(pg, 'niosh'); pg.click('#fExample')
    if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
    yer(pg, 'Rampa')
    d = pg.evaluate('(S=>JSON.parse(JSON.stringify({app:"durus",v:4,records:S.records,sites:S.sites,stations:S.stations,tasks:S.tasks,actions:S.actions,riskOv:S.riskOv,field:S.field})))(window.__durus.S)')
    pg.context.close()
    YUK = '<b class="xss">X</b>'
    st, tk, rec = d['stations'][0], d['tasks'][0], d['records'][0]
    st['workers'] = '12' + YUK; st['shiftH'] = '8' + YUK; tk['min'] = '90' + YUK
    d['actions'] = [{'id': 'ak1', 'st': st['id'], 'tk': tk['id'], 'title': 'Masa', 'status': 'plan', 'due': '2026-12-30',
                     'before': {'n': 'NIOSH', 'txt': 'LI 1' + YUK, 'lv': 3, 'type': 'niosh', 'rid': rec['id']}, 'exp': {'n': 'NIOSH', 'txt': 'LI 0,5' + YUK, 'lv': 1}}]
    pg = yeni_sayfa(b, base + '#report', 1300, 900, 'tr-TR')
    pg.click('#importBtn'); pg.fill('#ioText', json.dumps(d)); pg.click('#ioLoad'); pg.wait_for_timeout(300)
    bulunan = {}
    for v in ('home', 'stations', 'actions', 'report', 'field', 'tasks'):
        git(pg, v); pg.wait_for_timeout(150)
        pg.evaluate("document.querySelectorAll('[data-stog]').forEach(b=>{if(b.textContent.trim().startsWith('▸'))b.click()})")
        n = pg.evaluate("document.querySelectorAll('b.xss').length")
        if n: bulunan[v] = n
    pg.evaluate(f"document.querySelector('[data-open=\"{rec['id']}\"]')?.click()"); pg.wait_for_timeout(200)
    n = pg.evaluate("document.querySelectorAll('b.xss').length")
    if n: bulunan['kayıt'] = n
    denetle(not bulunan, f'yedekteki HTML hiçbir ekranda öğe olmadı ({bulunan})')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar[:3])); pg.context.close()

def test_kararlar_19_aralik(b, base):
    print('Kullanıcı kararları 19 Aralık 2026: WBGT sınır yerine uyarı, titreşim notu, “Kurumunda kur” bağlantısı (TR/EN)')
    for url, dil, kur, uyari, eksen in ((base + '#tasks', 'tr-TR', 'Kurumunda kur', 'olağan dışı', 'güvenli yönde'),
                                        (base + 'en/#tasks', 'en-GB', 'Install in your organisation', 'unusual', 'on the safe side')):
        pg = yeni_sayfa(b, url, 1300, 900, dil)
        f = "(x)=>{const F=window.__durus.FORMS[x.k],d=Object.fromEntries(F.fields.filter(f=>f.id).map(f=>[f.id,f.def]));const m=F.calc({...d,...x.d});return [m.warn||'',m.v]}"
        w, v = pg.evaluate(f, {'k': 'heat', 'd': {'tg': '75'}})
        denetle(uyari in w and v == v, f'{dil}: WBGT glob 75 °C hesaplanıyor, “olağan dışı” uyarısı var ({w[:60]})')
        w, _ = pg.evaluate(f, {'k': 'heat', 'd': {}})
        denetle(not w, f'{dil}: olağan sıcaklıkta WBGT uyarısı yok')
        w, _ = pg.evaluate(f, {'k': 'vib', 'd': {'kind': 'wbv'}})
        denetle(eksen in w, f'{dil}: tüm vücut titreşiminde birden çok kaynakta eksen notu ({w[:60]})')
        w, _ = pg.evaluate(f, {'k': 'vib', 'd': {'kind': 'hav'}})
        denetle(not w, f'{dil}: el-kol titreşiminde eksen notu yok')
        mx = pg.evaluate("window.__durus.FORMS.heat.fields.filter(f=>f.t==='num').map(f=>f.max)")
        denetle(all(m is None for m in mx), f'{dil}: WBGT sıcaklık alanlarında üst sınır yok ({mx})')
        a = pg.locator('footer.disc a', has_text=kur)
        denetle(a.count() == 1 and 'KURULUM' in (a.get_attribute('href') or ''), f'{dil}: alt bilgide “{kur}” bağlantısı kurulum belgesine gidiyor')
        denetle(not pg._hatalar, f'{dil}: sayfa hatası yok'); pg.context.close()

def test_ice_aktarma_aralik(b, base):
    print('İçe aktarma: sayı olmayan ya da formdaki aralık dışındaki değer alınmaz, sayısı iletide söylenir (karar 19 Aralık 2026)')
    pg = yeni_sayfa(b, base + '#tasks', 1300, 900, 'tr-TR')
    git(pg, 'tasks'); yontem(pg, 'niosh'); pg.click('#fExample')
    if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
    yer(pg, 'Rampa')
    d = pg.evaluate('(S=>JSON.parse(JSON.stringify({app:"durus",v:4,records:S.records,sites:S.sites,stations:S.stations,tasks:S.tasks,actions:S.actions,riskOv:S.riskOv,field:S.field})))(window.__durus.S)')
    pg.context.close()
    pg = yeni_sayfa(b, base + '#report', 1300, 900, 'tr-TR')
    pg.click('#importBtn'); pg.fill('#ioText', json.dumps(d)); pg.click('#ioLoad'); pg.wait_for_timeout(300)
    ileti = pg.evaluate("document.querySelector('#toast')?.textContent||''"); pg.context.close()
    denetle('sayı alınmadı' not in ileti, f'uygulamanın kendi yedeğinde sayı atılmıyor ({ileti})')
    st, tk = d['stations'][0], d['tasks'][0]
    st['workers'] = '-5'; st['shiftH'] = '40'; st['shifts'] = 'abc'; tk['min'] = '1e308'
    d['riskOv'] = {st['id'] + '|lift': {'O': 999, 'S': 7, 'hazard': 'Kaldırma'}}
    pg = yeni_sayfa(b, base + '#report', 1300, 900, 'tr-TR')
    pg.click('#importBtn'); pg.fill('#ioText', json.dumps(d)); pg.click('#ioLoad'); pg.wait_for_timeout(300)
    S = pg.evaluate('window.__durus.S')
    s2 = next(x for x in S['stations'] if x['id'] == st['id']); t2 = next(x for x in S['tasks'] if x['id'] == tk['id'])
    ov = S['riskOv'].get(st['id'] + '|lift', {})
    denetle(s2['workers'] == '' and float(s2['shiftH']) == 8 and int(s2['shifts']) == 1, f'istasyonun aralık dışı sayıları alınmadı ({s2["workers"]!r}, {s2["shiftH"]!r}, {s2["shifts"]!r})')
    denetle(t2['min'] == '', f'görev süresi 1e308 alınmadı ({t2["min"]!r})')
    denetle('O' not in ov and ov.get('S') == 7 and ov.get('hazard') == 'Kaldırma', f'risk satırında olasılık 999 alınmadı, geçerli şiddet ve metin kaldı ({ov})')
    ileti = pg.evaluate("document.querySelector('#toast')?.textContent||''")
    denetle('5 sayı' in ileti and 'alınmadı' in ileti, f'iletide aralık dışı sayının adedi söyleniyor ({ileti})')
    denetle(not pg._hatalar, 'sayfa hatası yok ' + '; '.join(pg._hatalar[:3])); pg.context.close()

def test_yeniden_aktarma(b, base):
    print('Düzeltilen kayıt yeniden aktarılınca sessizce atlanmaz: sayısı söylenir, hangisinin kalacağı sorulur (ileri hoyrat, 1 Ocak 2027)')
    for dil, yol, guncel, kaldi, soru in (('tr-TR', '', 'dosyadaki hâliyle güncellendi', 'bu cihazdaki hâliyle kaldı', 'bu cihazdakinden farklı'), ('en-GB', 'en/', 'updated from the file', 'Kept this device', 'differ from this device')):
        ctx = b.new_context(viewport={'width': 1300, 'height': 900}, locale=dil, bypass_csp=True); hata, sorulan, cevap = [], [], [False]
        pg = ctx.new_page(); pg.on('pageerror', lambda e: hata.append(str(e))); pg.on('dialog', lambda d: (sorulan.append(d.message), d.accept() if cevap[0] else d.dismiss()))
        pg.goto(base + yol); pg.wait_for_function('window.__durus&&window.__durus.S')
        kayit = lambda id, kg, **k: dict({'id': id, 'type': 'niosh', 'taskId': 'g1', 'note': 'ilk', 'created': '2026-12-20T08:00:00.000Z', 'data': {'kg': kg, 'H': 40, 'V': 75, 'D': 25, 'A': 0, 'F': 1, 'dur': '8', 'cp': '0'}}, **k)
        durus = lambda yuk: {'id': 'd1', 'type': 'posture', 'taskId': 'g1', 'note': '', 'created': '2026-12-20T08:00:00.000Z', 'points': {}, 'facing': 1, 'ov': {'trunk': 40}, 'adj': {'loadKg': yuk}, 'side': '', 'thumb': 'data:image/png;base64,iVBORw0KGgo='}
        paket = lambda *r: {'name': 'aktarim.txt', 'mimeType': 'text/plain', 'buffer': json.dumps({'app': 'durus', 'v': 4, 'sites': [{'id': 'i1', 'name': 'Depo'}], 'stations': [{'id': 's1', 'site': 'i1', 'name': 'Rampa'}], 'tasks': [{'id': 'g1', 'st': 's1', 'name': 'Koli'}], 'actions': [], 'field': [], 'records': list(r)}).encode()}
        def al(*r): pg.set_input_files('#jsonFile', paket(*r)); pg.wait_for_timeout(350); return pg.inner_text('#toast')
        oku = lambda id: pg.evaluate("i=>JSON.parse(localStorage.getItem('durus_v3')).records.find(r=>r.id===i)", id)
        al(kayit('a', 12), kayit('b', 8), durus(5)); al(kayit('a', 12), kayit('b', 8), durus(5)); denetle(not sorulan, f'{dil}: aynı dosya ikinci kez alınınca soru yok ({sorulan})')
        t = al(kayit('a', 33, note='düzeltildi'), kayit('b', 8), durus(5)); denetle(len(sorulan) == 1 and soru in sorulan[0] and '1' in sorulan[0] and 'Koli' in sorulan[0] and kaldi in t and str(oku('a')['data']['kg']) == '12', f'{dil}: iptalde bu cihazdaki kaldı ve söylendi ({t})')
        cevap[0] = True; t = al(kayit('a', 33, note='düzeltildi'), kayit('b', 8), durus(15), kayit('c', 5)); r = oku('a')
        denetle(guncel in t and ' 2 ' in t and str(r['data']['kg']) == '33' and r['note'] == 'düzeltildi' and oku('d1')['adj']['loadKg'] == 15 and pg.evaluate("!!window.__durus.S.records.find(r=>r.id==='d1').thumb") and oku('c'), f'{dil}: tamamda dosyadaki alındı, küçük resim ve yeni kayıt duruyor ({t})')
        denetle(len(pg.evaluate("JSON.parse(localStorage.getItem('durus_v3')).records")) == 4, f'{dil}: kayıt çoğalmadı')
        # Görev bağı olmayan (ya da görevi dosyada bulunmayan) eski yedek aynen yeniden alınınca soru çıkmaz; gerçek fark yine sorulur, görev yeri bozulmaz
        bagsiz = lambda kg: [{k: v for k, v in kayit('e1', kg, task='Koli indirme').items() if k != 'taskId'}, {k: v for k, v in dict(durus(7), id='e2', task='Paketleme').items() if k not in ('taskId', 'facing', 'side')}, kayit('e3', 9, taskId='yok', task='Etiket')]
        sorulan.clear(); al(*bagsiz(12)); once = [oku(i)['taskId'] for i in ('e1', 'e2', 'e3')]; al(*bagsiz(12)); denetle(not sorulan and all(once), f'{dil}: görev bağı olmayan aynı yedekte soru yok ({sorulan})')
        al(*bagsiz(14)); denetle(len(sorulan) == 1 and ' 1 ' in sorulan[0] and str(oku('e1')['data']['kg']) == '14' and [oku(i)['taskId'] for i in ('e1', 'e2', 'e3')] == once, f'{dil}: bağsız yedekte gerçek fark alındı, görev yeri korundu ({sorulan})'); denetle(not hata, f'{dil}: sayfa hatası yok ' + '; '.join(hata[:3])); ctx.close()

def test_bos_satir_ve_yarim_santim(b, base):
    print('Süresi 0 olan satır numarayı kaydırmaz; yarım santimden küçük fark “Uygun” sayılır (ileri hoyrat, 1 Ocak 2027)')
    for dil, yol, maruz, kaynak, uygun in (('tr-TR', '', 'maruziyet 2', 'kaynak 2', 'Uygun'), ('en-GB', 'en/', 'exposure 2', 'source 2', 'OK')):
        pg = yeni_sayfa(b, base + yol, dil=dil); h = pg._hatalar
        F = lambda k, d: pg.evaluate("([k,d])=>{const r=window.__durus.FORMS[k].calc(d); return {txt:r.txt, ac:r.ac, lv:r.lv, tips:(r.tips||[]).map(t=>t[0]).join('|'), bd:r.bd}}", [k, d])
        r = F('noise', {'rows': [{'L': 80, 'T': 0}, {'L': 95, 'T': 8}], 'peak': ''}); denetle(maruz in r['tips'].lower(), f'{dil}: gürültüde katkı ikinci satırda ({r["tips"][:60]})')
        r = F('vib', {'kind': 'hav', 'rows': [{'a': 5, 'T': 0}, {'a': 6, 'T': 4}]}); denetle(kaynak in r['tips'].lower(), f'{dil}: titreşimde katkı ikinci satırda ({r["tips"][:60]})')
        for k in ('lifft', 'duet'):
            satir = {'lifft': [{'kg': 0, 'H': 40, 'n': 100}, {'kg': 15, 'H': 50, 'n': 900}], 'duet': [{'o': 5, 'n': 0}, {'o': 9, 'n': 9000}]}[k]
            r = F(k, {'hand': 'r', 'rows': satir}); m = re.findall(r'(?:kaldırma|uygulama|lift|task|application|exertion) (\d+)', r['tips']); denetle(m and m[0] == '2', f'{dil}: {k} katkısı ikinci satırda ({r["tips"][:60]})')
        H = lambda cur: F('height', {'pos': 'stand', 'src': 'elbow', 'work': 'light', 'elbow': 108, 'cur': cur})
        o = H('')['txt'].split('–'); lo, hi = float(o[0]), float(o[1])
        for c in (hi + .4, lo - .4, hi, lo): r = H(c); denetle(r['lv'] == 1 and '0 cm' not in r['txt'] and '0 cm' not in r['ac'] and '(0 cm)' not in r['tips'], f'{dil}: {c} cm uygun ({r["txt"]}, {r["tips"][:40]})')
        for c, e in ((hi + .6, '+1 cm'), (lo - 2, '−2 cm')): denetle(H(c)['txt'] == e, f'{dil}: {c} cm {e} ({H(c)["txt"]})')
        denetle(not h, f'{dil}: sayfa hatası yok ' + '; '.join(map(str, h[:2]))); pg.context.close()

def test_yazarken_harf_dusmez(b, base):
    print('Öteki sekme kaydedince bu sekmede yazılan alan odağını ve harfleri kaybetmez (ileri hoyrat, 1 Ocak 2027)')
    ctx = b.new_context(viewport={'width': 1300, 'height': 900}, bypass_csp=True); hata = []
    def sekme(): pg = ctx.new_page(); pg.on('pageerror', lambda e: hata.append(str(e))); pg.goto(base + '#tasks'); pg.wait_for_function('window.__durus&&window.__durus.S'); pg.wait_for_timeout(200); return pg
    def kaydet(pg):
        if pg.is_hidden('#fSave'): pg.locator('#fSteps button:visible').last.click()
        pg.click('#fSave'); pg.wait_for_timeout(200)
    def ac_kayit(pg): git(pg, 'home'); pg.wait_for_timeout(200); pg.evaluate("()=>{const r=window.__durus.S.records[0]; [...document.querySelectorAll('[data-open]')].find(e=>e.dataset.open===r.id).click()}"); pg.wait_for_timeout(300)
    A = sekme(); yontem(A, 'noise'); A.click('#fExample')
    yer(A, 'Pres'); ac_kayit(A); B = sekme(); ac_kayit(B)
    B.fill('#fFields [data-ff=peak]', ''); B.focus('#fFields [data-ff=peak]'); B.keyboard.type('13')
    A.evaluate("()=>{const e=document.querySelector('#fFields [data-rf=\"rows.0.L\"]'); e.value='91'; e.dispatchEvent(new Event('input',{bubbles:true}))}"); kaydet(A); B.wait_for_timeout(300)
    B.keyboard.type('7'); d = B.evaluate("()=>[document.querySelector('#fFields [data-ff=peak]').value, document.querySelector('#fFields [data-rf=\"rows.0.L\"]').value]")
    denetle(d == ['137', '91'], f'yazılan 137 tam, öteki sekmenin 91 değeri geldi ({d})')
    if B.is_visible('#fNote'):
        B.fill('#fNote', 'yarim'); B.focus('#fNote'); A.evaluate("()=>{const e=document.querySelector('#fFields [data-rf=\"rows.0.L\"]'); e.value='92'; e.dispatchEvent(new Event('input',{bubbles:true}))}"); kaydet(A); B.wait_for_timeout(300); B.keyboard.type(' not')
        denetle(B.input_value('#fNote') == 'yarim not', f'not alanındaki yazı ve odak duruyor ({B.input_value("#fNote")})')
    denetle(not hata, 'sayfa hatası yok ' + '; '.join(hata[:3])); ctx.close()

def test_kart_dugmeleri_ve_ornek_taraf(b, base):
    print('Kayıt kartının bütün düğmeleri kartın içinde; örnek karede taraf seçimi yanıtsız kalmaz (gerçek bilgisayar denemesi, 2 Ocak 2027)')
    for dil, yol, soz in (('tr-TR', '', 'taraf değişmez'), ('en-GB', 'en/', 'the side stays')):
        for en in (1350, 390):
            pg = yeni_sayfa(b, base + yol + '#posture', en, 896, dil); pg.click('[data-work="lift"]'); pg.click('#sampleBtn')
            pg.wait_for_function('window.__durus.cur&&window.__durus.cur.sample'); pg.evaluate("()=>{const e=document.querySelector('#pSide');e.value='sol';e.dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('#autoBtn').click()}")
            pg.wait_for_function('window.__durus.cur.auto'); pg.wait_for_timeout(300)
            D = lambda: pg.evaluate("()=>{const c=window.__durus.cur;return [c.side,document.querySelector('#pSide').value,JSON.stringify(c.points)]}")
            once = D(); t2 = 'sol'; denetle(once[:2] == ['sag', 'sag'], f'{dil} {en}: örneğin noktaları sağ kolda, taraf da sağ ({once[:2]})')
            pg.evaluate("t=>{const e=document.querySelector('#pSide');e.value=t;e.dispatchEvent(new Event('change',{bubbles:true}))}", t2); pg.wait_for_timeout(100)
            denetle(D() == once and soz in pg.inner_text('#toast'), f'{dil} {en}: taraf ve noktalar aynı, nedeni yazıyor ({pg.inner_text("#toast")[:50]})')
            pg.evaluate("()=>{window.__durus.cur.time=2}"); adim(pg, 5); yer(pg, 'Kart', dugme='#saveBtn'); pg.wait_for_timeout(400)
            git(pg, 'stations'); pg.wait_for_timeout(300)
            pg.evaluate("()=>{if(!document.querySelector('.item [data-del]'))document.querySelector('[data-stog]').click()}"); pg.wait_for_timeout(300)
            k = pg.evaluate("()=>{const d=document.querySelector('.item [data-del]'); if(!d)return null; const c=d.closest('.item'); const t=()=>[...c.querySelectorAll('.acts button')].filter(x=>{const a=x.getBoundingClientRect(),k=c.getBoundingClientRect();return a.width<1||a.right>k.right+.5||a.left<k.left-.5||x.scrollWidth>x.clientWidth+1}).map(x=>x.textContent); const n=c.querySelectorAll('.acts button').length, ilk=t(); d.click(); return [n,ilk,t()]}")
            denetle(k == [5, [], []], f'{dil} {en}: beş düğme de kartın içinde, onay yazısında da ({k})')
            denetle(not pg._hatalar, f'{dil} {en}: sayfa hatası yok ' + '; '.join(pg._hatalar)); pg.context.close()

if __name__ == '__main__':
    with sunucu() as base, sync_playwright() as p:
        b = p.chromium.launch()
        # Liste elle tutulmaz: dosyadaki her test_ işlevi çalışır (Aralık 2026: listeye yazılmayan üç sınama hiç koşmamıştı).
        testler = [v for k, v in list(globals().items()) if k.startswith('test_')]
        for t in testler:
            try: t(b, base)
            except Exception as e:
                hatalar.append(f'{t.__name__}: {e}'); print('  ✗', t.__name__, e)
        b.close()
    print(f'\n{len(hatalar)} hata' if hatalar else f'\nHepsi geçti ({len(testler)} sınama).')
    sys.exit(1 if hatalar else 0)
