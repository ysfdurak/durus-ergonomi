# Duruş — geliştirici notları

Bu belge, projeyi kendin değiştirebilmen ve sorulduğunda anlatabilmen için yazıldı. Her bölüm “ne var, neden böyle, nasıl değiştirilir” sırasıyla gider.

## 1. Klasör yapısı

```
durus-ergonomi/
├─ tools/i18n/source.html   ← DÜZENLEDİĞİN TEK DOSYA (Türkçe, uygulamanın tamamı)
├─ tools/i18n/en.json       ← İngilizce sözlük: "Türkçe metin" → "English text"
├─ tools/i18n/segments.mjs  ← kaynaktaki çevrilecek metinleri bulur
├─ tools/i18n/extract.mjs   ← yeni metinleri sözlüğe ekler
├─ tools/i18n/build.mjs     ← index.html, en/index.html ve iki uygulama.js dosyasını üretir
├─ index.html               ← ÜRETİLİR: Türkçe yayın (elle düzenleme, üzerine yazılır)
├─ en/index.html            ← ÜRETİLİR: İngilizce yayın
├─ uygulama.js, en/uygulama.js ← ÜRETİLİR: kaynaktaki <script>'in aynısı (sayfa önce çizilsin diye ayrı dosya)
├─ desktop/                 ← Windows masaüstü uygulaması (Electron)
├─ .github/workflows/masaustu.yml ← Windows .exe üretimi
├─ wrangler.jsonc, .assetsignore  ← Cloudflare yayını
└─ sitemap.xml, robots.txt, favicon.svg, og.jpg
```

## 2. Uygulamanın içi (source.html)

Tek dosya: üstte CSS, ortada HTML iskeleti (başlık, sekmeler), altta tek bir `<script>`. Kodun neredeyse tamamı bir `(function(){ ... })();` bloğunun içinde; bu yüzden yeni yardımcı fonksiyonlar bu bloğun içine, `window.__durus=` satırından önce eklenir.

Önemli yapılar:

| Ad | Ne işe yarar |
|---|---|
| `FORMS` | Her yöntem bir kayıt: `{g: grup, n: ad, intro, fields:[...], calc(d)}`. `calc` girilen değerleri alır, `{v, txt, lv, nm, tips, bd}` döndürür (`lv` 0–4 risk düzeyi, `txt` ekranda büyük görünen puan, `bd` hesap dökümü). |
| `fields` | Form alanları: `sel` (seçim), `num` (sayı), `chk`, `yn`, `rows`; `show:d=>...` alanı koşula bağlar, `h` yardım metni. |
| `FG`, `ORD`, `CORE` | Formlar sekmesindeki gruplar, sıra ve “temel set” (ilk görünen 8 yöntem). |
| `LIB` + yöntem bilgileri | Yöntem kartları: düzey, süre, araç, ne zaman kullanılmaz, benzerleri. |
| `AREA_OF` | Yöntemin risk haritasında hangi sütuna düştüğü. |
| `HELP` | Kılavuz sekmesinin bölümleri `{id, t, b}`. |
| `LV` | Düzey renkleri. |

Yeni bir yöntem eklemek = `FORMS`'a bir kayıt + `ORD`/`FG`/`AREA_OF`/`LIB` satırları. QEC bu şekilde eklendi: puan tablolarındaki her hücre `2×(satır+sütun−1)`; bölge puanı etkileşimlerin toplamı; sırt için statik/hareketli iş ayrı sınırlarla değerlendirilir; sonuç en kötü bölgedir.

**EAWS neden yok?** EAWS'ın puan tabloları lisanslıdır (MTM/IAD); izinsiz kopyalanamaz. Kılavuzda bu açıklanıyor.

### Benzer araçlardan alınan özellikler

Kasım 2026'da ticari ve akademik ergonomi yazılımlarına bakılarak Duruş'a uygun olan özellikler eklendi:

| Özellik | Esin kaynağı | Duruş'ta nerede | Kodda |
|---|---|---|---|
| Eklemleri görüntüden otomatik bulma | TuMeke, Ergoniza Intelligent, ErgoPlus 360, VelocityEHS (yapay zekâ ile poz tahmini) | Duruş analizi → “Noktaları otomatik bul” | `loadPose`, `detectPose`, `autoPoints` |
| Vücut bölgesi profili | ErgoPlus Job Screen (her bölge için ayrı risk), QEC | İstasyonlar → Vücut bölgeleri | `regionLv`, `taskRegions`, `renderBody`, `bodySVG` |
| Senaryo dene (“şunu değiştirsem ne olur?”) | MCP ile sohbetten hesap yerine programın içinde; Ergoniza/VelocityEHS’teki önlem önerisi ve kontrol akışı | Formlar ve Duruş analizi → “Senaryo dene” | `SC`, `AD` (bağdaştırıcılar), `renderScen`, `formDiff`, `postureDiff` |

Duruş'ta zaten olanlar: önce-sonra karşılaştırması ve doğrulanmış iyileşme (VelocityEHS Risk Reduction Index'e benzer), saha turu ve hızlı tarama (ErgoPlus Quick Screen'e benzer), vardiya içi riskli süre payı (“time at risk”), istasyon-görev yapısı ve Excel/PDF raporlar.

Bilerek alınmayanlar: çok kullanıcılı bulut veritabanı ve kullanıcı girişi (sunucu, yani VPS gerektirir), 3B hareket yakalama ve giyilebilir sensörler (ek donanım ister), EAWS (lisanslı).

**Otomatik bulma nasıl çalışıyor?** MediaPipe Pose (Google, Apache 2.0 lisanslı) görüntüde 33 vücut noktası tahmin eder. `detectPose` bunlardan Duruş'un 8 noktasını seçer: kulak, omuz, dirsek, bilek, işaret ve serçe parmak köklerinin ortası (el), kalça, diz, ayak bileği. Taraf, “Değerlendirilen taraf” seçiliyse o taraf, değilse görünürlük puanı yüksek olan taraftır; yön, burnun kulağa göre konumundan bulunur. Görünürlüğü 0,3'ün altındaki noktalar konmaz. Model web sürümünde jsDelivr'den ilk kullanımda iner (yaklaşık 10 MB); masaüstünde `desktop/web/lib/pose/` içinde gelir.

**Bölge düzeyleri:** Duruş analizinde REBA bileşen skorları doğrudan düzeye çevrilir (gövde 1–5 → en çok 4, boyun 1–3, üst kol 1–6 → en çok 4, ön kol 1–2, bilek 1–3, bacak 1–4). Diğer formlarda yöntemin genel sonucu `REG_OF` tablosundaki bölgelere yazılır. Bu bir özet görünümdür; yöntemin kendi sonucu her zaman önceliklidir.

**Senaryo dene nasıl çalışıyor?** Her ekran bir bağdaştırıcı verir (`AD.form`, `AD.posture`): durumu al (`get`), durumu yükle (`set`), durumdan sözde kayıt üret (`rec`), iki durum arasındaki farkları yaz (`diff`). Senaryo başlarken mevcut durum `SC[anahtar].base` olarak kopyalanır; ekrandaki değerler “bu senaryo”dur, “Sakla” ile listeye eklenir. Sonuçlar normal kayıtlar gibi `results()` ile hesaplanır, yani senaryo için ayrı hesap kodu yoktur. Senaryodan önlem oluşturulunca önleme `before` (mevcut), `exp` (beklenen) ve formlarda `sdata` (senaryo değerleri) yazılır; “Yeniden ölç” formu `sdata` ile açar. Senaryolar kaydedilmez, sayfa yenilenince silinir. Senaryo modunda Kaydet düğmesi kapalıdır; böylece senaryo değerleri yanlışlıkla gerçek kayıt olmaz.

**Videoyu otomatik tara nasıl çalışıyor?** `scanVideo` videoyu seçilen aralıkla (`seekTo` ile) ilerletir, her kareyi en fazla 1280 piksel genişliğinde bir tuvale çizer ve `detectPose`'a verir. Omuz ve kalça dahil en az 5 nokta bulunan kareler, 160 piksellik küçük resimle ve `scan` kimliğiyle duruş kaydı olarak eklenir; tam kare saklanmaz (yer tasarrufu). Noktalar 1280 piksellik kare ölçüsünde tutulduğu için kayıt, aynı video açıkken açılınca `openRecord` kareyi videodan yeniden alır ve noktalar doğru yere oturur. “Bu taramayı geri al” aynı `scan` kimliğine sahip kayıtları siler.

**Raporlardaki yeni bölümler:** PDF'te bölüm numaraları artık sayaçla (`N()`) verilir; vücut bölgeleri (`taskRegions`) ekran ile aynı fonksiyonları kullanır. Excel'de `addBodySheet` sayfası eklenir; önlem planında “Senaryoda beklenen” ve “Tahmini maliyet” sütunları vardır.

**Masaüstü güncelleme denetimi:** `main.js` içindeki `guncellemeDenetle`, GitHub API'den son sürümü alır ve `app.getVersion()` ile karşılaştırır. Yeni sürüm varsa indirme sayfasını önerir; “Bu sürümü atla” seçimi ve son denetim tarihi `ayar.json`'a yazılır; otomatik denetim haftada birdir (`DENETIM_GUN`), elle denetim her zaman çalışır. Kendini otomatik güncellemez, çünkü imzasız uygulamalarda otomatik güncelleme Windows uyarılarıyla sorun çıkarır.

**Rehber (Aralık 2026):** `AREAS` tablosu: her alan ya doğrudan yöntem (`rec`) ya da tek soru (`q`, `o`) verir; ortam alanı `multi`. Alt soru yalnız cevap yöntemi değiştiriyorsa sorulur. `planList` aynı yönteme giden alanları birleştirir. `test_rehber` 16 yolun hepsini dener.

**Yöntem seçme kuralı (Aralık 2026):** Bir yöntem, başka hiçbirinin cevaplamadığı bir soruya cevap veriyorsa durur. Bu yüzden KIM 2001 ve ilk Strain Index (yeni sürümleri var) ile ofis kontrol listesi (ROSA aynı işi puanlı yapar) kaldırıldı. `CORE` dışında kalan RSI, HAL, DUET ve LiFFT “Uzman yöntemleri” altında kapalı gelir. Programda olmayan yöntemle yapılmış kayıt açılışta ve içe aktarmada atlanır.

**Kaldırılanlar (Aralık 2026):** CSV ve JSON kopyalama (Excel ve yedek dosyası yeter), kayıt sayısı kutuları, “Değerlendirmeden sonra” kartları. İşyeri kuralları “İşyeri bilgileri” penceresinden açılır. İş rotasyonu planı ile maliyet ve geri ödeme hesabı, araç analize odaklansın diye çıkarıldı. Eski yedekteki `rot` ve `roi` alanları okunmaz, hata vermez. Önlemdeki “Tahmini maliyet” alanı duruyor.

### Önce–sonra bağı (Kasım 2026)

**Ne var?** Önlem kartı ve raporlar üç değeri ayrı yazar: **önce (ölçüm)**, **tahmini senaryo (ölçüm değil)** ve **sahada yeniden ölçüm**. Tahmini senaryo “Senaryo dene” ekranındaki değerlerden hesaplanır; sahada bir şey ölçülmemiştir. “Sahada yeniden ölçülen iyileşme” etiketi yalnız şu koşulların hepsi tutunca çıkar:

1. Sonraki kayıt önleme **bağlı** (`a.ver.after`) ve önceki ölçümle aynı **istasyon › görev** ve aynı **yöntem**de (kod bunu kendisi denetler; farklıysa bağ sayılmaz).
2. Karşılaştırma **koşulları** işaretli: aynı çalışan ya da benzer boy/deneyim, aynı yük-ürün-ekipman, aynı iş hızı-adet, aynı vardiya dönemi-ortam; duruş analizinde ayrıca aynı çekim açısı-mesafe.
3. **Önce ve sonra fotoğrafı** seçili ve **yeniden ölçüm tarihi** girili.
4. Risk düzeyi önceki ölçümden **düşük**.

Eksik varsa kart “karşılaştırma koşulları eksik” yazar ve eksikleri sayar. Bağlanmamış sonraki ölçüm (eski kayıtlar) “önleme bağlanmadı” diye görünür; iyileşme sayısına girmez.

**Akış:** Önlem kartında “Yeniden ölç” → kayıt kaydedilince `linkRemeasure` onu önleme bağlar (tarih = kayıt günü, fotoğraf = varsa kaydın küçük resmi). “Ölçümü bağla / bağı düzenle” penceresi (`openVerDlg`) kaydı, tarihi, koşulları, notu ve fotoğrafları düzenler. Fotoğraf görevdeki duruş karelerinden, saha kayıtlarından seçilir ya da yüklenir; 320 piksellik küçük resim olarak önlemde saklanır (JSON yedeğe girer).

| Ad | Ne işe yarar |
|---|---|
| `a.ver` | `{after, date, cond:{worker,load,pace,env,view}, note, phB, phA}` |
| `verOf(a)` | Bağlı ölçümün sonucu, eksik koşullar; bağ yoksa eski yol (`legacyAfter`) |
| `measLabel(a)`, `EST_L` | Kart, Excel ve PDF'teki ölçüm türü etiketi |
| `fieldVerified(a)` | “Sahada yeniden ölçülen iyileşme” sayılır mı |
| `baBlock(a)` | Karttaki üç satır ve fotoğraf çifti |

Excel “Önlem planı” sayfasında yeni sütunlar: Önce (ölçüm), Tahmini senaryo (ölçüm değil), Sahada yeniden ölçüm, Yeniden ölçüm tarihi, Ölçüm türü, Karşılaştırma koşulları. PDF önlem planı aynı etiketleri kullanır ve “Önce–sonra fotoğrafları” bölümünü ekler.

### Değerlendirme zinciri (Kasım 2026)

Önlem kartında açılır “Değerlendirme zinciri”: **gözlenen** (önceki ölçüm ve tarihi) → **değerlendirme gerekçesi** (puanın hesabı, `primary(rec).m.bd`) → **önerilen iş düzenlemesi** (önlem başlığı ve ayrıntısı) → **yeniden değerlendirme** (bağlı sonraki ölçüm, iyileşme ve yeni hesap). Bağlı ölçüm varsa iki kayıt arasındaki girdi farkları “Sonucu değiştiren girdiler” başlığıyla listelenir: duruşta `postureDiff`, formlarda `formDiff` (Senaryo dene'deki fonksiyonların aynısı). Kod: `chainBlock(a)`. Fark hesaplanamazsa “Girdi farkları hesaplanamadı” yazar; “fark yok” demez.

**Aynı gün yeniden ölçüm:** Duruşta bir günün sonucu o gün o görevdeki karelerin en kötüsüdür (`postureDay`). Önlemden önceki kareler (önlemin önceki ölçümü dahil) bu gruptan çıkarılır (`postureDay(tk, rec, a)`); böylece önlem aynı gün uygulanıp yeniden ölçülürse sonucu önceki kareler belirlemez. Kasım 2026'dan önce bu durumda iyileşme “aynı seviye” görünüyordu.

**Aynı yöntemle karşılaştırma (Aralık 2026):** Önce ve sonra her zaman aynı yöntemle karşılaştırılır: `snapM(rec, a.before.n)` kayıttaki o yöntemin sonucunu verir (duruş kaydında REBA, RULA ve OWAS ayrı). Önceden “sonra” kaydın en kötü yöntemi alınıyordu ve kart “OWAS AC3 → RULA 2 iyileşti” gibi iki farklı yöntemi karşılaştırabiliyordu. Duruş önerileri (`postureTips`) üçüncü öğe olarak öneriyi doğuran yöntemi taşır (bileşen skorları REBA'dan); öneriden açılan önlemin “önce” sonucu o yöntemdendir. Senaryodan açılan önlemde beklenen sonuç da aynı yöntemle yazılır. Kart ve zincir duruş kaydı için üç yöntemi bilgi olarak ayrıca gösterir.

**Yeniden ölçüm güncel durumdur:** `currentRecs` (risk haritası, risk tablosu, Fine-Kinney, vücut bölgeleri, maruziyet ve PDF'in ortak kaynağı) son gün önleme bağlı bir yeniden ölçüm bulursa o önlemden önceki kareleri güncel durum saymaz; haritadaki hücreye “yeniden ölçüldü” yazar. “Yeniden ölç” duruş sayfasını boş açar (eski kayıt açık kalıp üzerine yazılmasın) ve sayfanın üstünde hangi görev, önlem ve önceki sonucun ölçüldüğünü gösterir (`renderRem`).

### Silme ve ortak cihaz (19 Kasım 2026)

Ortak cihazda bir çalışmanın fotoğrafları ve kayıtları birlikte silinmeli. Kontrolde dört açık bulundu ve kapatıldı:

| Durum | Önce | Şimdi (kod) |
|---|---|---|
| Saha kaydını silmek | Yalnız düzenlerken tek tek fotoğraf kaldırılabiliyordu | Kartta “Sil” (iki basış): kayıt ve IndexedDB'deki tam boy fotoğraflar (`MDB.del`) silinir |
| İstasyon / görev silmek | Analiz kaydı yoksa siliniyordu; o görevin saha kayıtları ve fotoğrafları görünmez hâlde kalıyordu | Saha kaydı da sayılır; varsa silme engellenir ve sayısı söylenir |
| Analiz kaydı silmek | Önlemdeki yeniden ölçüm bağı ve önce/sonra fotoğraf kopyası kalıyordu | `dropRecord`: bağ ve aynı küçük resmin kopyaları silinir |
| “Tümünü sil” | Yalnız analiz kayıtlarını siliyordu | `wipeAll`: localStorage (`durus_v3`, `durus_v1`), IndexedDB `durus_media`, önlemler, saha kayıtları ve tanımlar. MDB bağlantısı `onversionchange` ile kapanır; yoksa silme sayfa kapanana kadar bekliyordu |

Sentetik kayıtla tarayıcıda denendi (kayıt, saha fotoğrafı, önlem fotoğrafı, tümünü sil). Kılavuz › Veriler bölümüne ortak cihaz notu eklendi.

### Girdi denetimi ve pencereler (Aralık 2026)

Kullanıcı gözüyle incelemede doğrulanan bulgular üzerine:

| Ne | Kod |
|---|---|
| Sınırı olan sayı alanı (min/max) sınır dışında sessizce değiştirilmez; alan kırmızı çerçeve alır, altında kalıcı uyarı çıkar, değer hesaba girmez, kaydetme durur | `rangeMsg`, `markRange`, `badField` |
| Pencerelerde zorunlu alan, aynı adlı istasyon, vardiya × sayı > 24 saat, görev süresi > vardiya: alanın altında uyarı ve odak | `formDlg` → `onSave(v, err)` |
| Escape en üstteki pencereyi kapatır, odak açan düğmeye döner; düzenleme penceresinin adı başlıktan (`aria-labelledby="editTitle"`) | `keydown` dinleyicisi, `MutationObserver` |
| İlk kayıtta istasyon yoksa kayıt sessizce “İstasyon 1”e alınmaz; istasyon penceresi açılır, kaydedilince kayıt sürer | `ctxTask(retry)` |
| Formlar boş açılır; örnek değerler yalnız “Örnek değerleri doldur” ile gelir (sarı, “Örnek değer” notlu). Zorunlu alan boşken sonuç “Bilgi eksik”, kaydetme durur ve her boş alanın altında uyarı çıkar | `defaults`, `exampleOf`, `missingReq`, `markMissing`, `FEX`, `FMISS` |
| Saha kaydından forma geçişte yalnız saha kaydındaki değerler gelir; gerisi boş kalır ve “Saha kaydından gelmedi” diye işaretlenir (örnek değer karışmaz); NIOSH sıklığı tablonun bir üst satırına yuvarlanır | `startFromCapture` |
| Nordik oranı yanıtlayanlar içindedir; çalışan sayısına göre katılım yazılır, az katılımda renklendirilmez (eşik işyeri kuralı) | `nmqRate(recs, workers, siteId)` |

**Boş form ve örnek değerler (Aralık 2026, C24–C25):** Önceden her form alan tanımındaki `def` değerleriyle (NIOSH 12 kg, H 30, V 75…) dolu açılıyordu; hiçbir şeye dokunmadan kaydedilen form gerçek ölçüm gibi görünüyordu. Şimdi:

- `def` yalnız örnek değerdir. `defaults(k)` örnek değeri olan sayı ve seçim alanlarını boş verir (seçimlerde “— seç —”); satırlı alanlar en az satır sayısında boş satırla açılır, “+ satır ekle” de boş satır ekler.
- **Zorunlu alan** = `def`i dolu olan sayı/seçim alanı ve satırlı alanların hücreleri (`reqF`, `missingReq`). `def: ''` olan alanlar (ör. tepe ses basıncı) eskisi gibi isteğe bağlıdır.
- Her `FORMS[k].calc` açılışta sarılır: görünen zorunlu alan boşsa `nul('Bilgi eksik', …)` döner. Böylece ekran, senaryo, Excel ve PDF eksik formdan puan üretmez. Koşula bağlı olup görünmeyen alanlar hesaba eskisi gibi örnek değerle girer, ekranda ve raporda görünmez; bu sayede örnek değerlerle sonuç eskisiyle birebir aynıdır (test her yöntem için denetler).
- “Örnek değerleri doldur” yalnız **boş** alanları doldurur; kullanıcının ya da saha kaydının girdiği değer ezilmez. Dolan alanlar `FEX`'e yazılır, sarı görünür; kaydederken toast kaç alanın örnek değerle kaydedildiğini söyler.
- Kaydet'e boş zorunlu alanla basılırsa `FMISS[k]` uyarı metnini tutar, `markMissing` her boş alanın altına uyarı koyar (aynı `markRange` altyapısı) ve ilk boş alana odaklanır. Yazınca uyarı kalkar; form yeniden çizilirse hâlâ boş olanlar yeniden işaretlenir.
- Saha kaydından forma geçişte (`startFromCapture`) saha kaydından gelmeyen alanlar boş kalır ve “Saha kaydından gelmedi; ölçüp gir.” diye baştan işaretlenir.

Testi: `python3 tools/e2e/arayuz-test.py` (CI'da gerçek Chromium ile).

### Kartlı form akışı (16 Aralık 2026)

**Ne var?** KIM kaldırma ve KIM itme-çekme (BAuA 2019) uzun form yerine adım adım, kart seçerek doldurulur. Altta canlı puan, son adımda sonuç, risk satırı ve kayıt vardır.

**Nasıl çalışır?** `KART[yöntem]` hangi bölümün hangi adımda olduğunu söyler. `<select data-ff>` sayfada gizli kalır, kart onu değiştirir; bu yüzden zorunlu alan, örnek değer, “tümü 0”, senaryo, kayıt ve Excel kodu değişmedi. `kartHTML` kartları, `kartSync` adımları ve canlı puanı çizer. Risk satırı `riskSatir` ile duruş analizindekiyle ortaktır.

**Yeni yöntemi karta çevirmek:** `KART` tablosuna satır ekle; bölümde “yok” seçenekleri çoksa bölüme `zero:[...]` ver. Çizim gerekiyorsa `FIG`.

**Bölüm biçimleri:** Bölümde `mat:1` çizelge (Yok / Ara sıra / Sık), `liste:1` tek liste demektir. Listede dokunulmayan satır 0 sayılır (resmî formdaki “yalnız varsa işaretle”); hiç dokunulmamış liste boş sayılır, “Yok” seçilmelidir.

**Çıktı:** `formModels(rec)` tek kaynaktır; Excel (`addModelSheet`) ve PDF (`modelPdfDoc`) aynı modeli basar. Bütün yöntemler aynı basılı form kalıbındadır: KIM için `formModel`, REBA/RULA/OWAS için `durusModel` (A ve B grubu, Tablo A/B/C, aktivite, derecelendirme, çalışma duruşu fotoğrafı), kalan yöntemler için alan tanımından üreten `genelModel`. Yeni yöntem eklenince çıktısı kendiliğinden gelir. **Açı kılavuzu:** `aciSvg(k,açı,yöntem)` yandan figürü ve puan bölgelerini kodla çizer (özgün; BAuA ya da başka formdan kopya değil); açı ekranında ve REBA/RULA/OWAS çıktısında aynı çizim kullanılır. Bölge sınırları `aciBolge`'dedir, `test_aci_kilavuzu` her dereceyi hesaplanan puanla karşılaştırır. Görüntüsüz analizde bölgeye dokunmak açıyı girer.

**Sade akış (16 Aralık 2026):**
- **Menü** iki bölümdür: Analiz, Kayıtlar (`GRP`); `#nav` yalnız Kayıtlar'ın alt sekmeleridir (İstasyonlar, Önlemler, Risk tablosu). Analiz yolları başlangıç ekranındadır. Risk tablosu, vücut bölgeleri ve dışa aktarma `data-view="report"` altındadır. `renderUyari` bekleyen saha kaydını ve geciken önlemi yalnız varsa gösterir.
- **Rapor** ayrı sayfa değildir: sonuç ekranının alt çubuğundaki, kayıttaki, istasyondaki ve işyerindeki “Rapor oluştur” aynı pencereyi açar (`raporSec`), PDF ya da Excel seçilir. Sonuç ekranında önce kaydeder (`kaydetDurus`, `kaydetForm`), sonra kaydın kendisini basar: rapor ile kayıt hep aynıdır.
- **Kaydetme** tek alandır: “Nerede?” (`yerCoz`, `yerKur`). “İstasyon › görev” yazılabilir, yeni ad kendiliğinden oluşur, son kullanılan hazır gelir.
- **Adımlı form** (`KART`): KIM kaldırma, KIM itme-çekme, NIOSH, OCRA. `f.dd` kart yerine açılır liste, `f.puan` değeri puan olan seçenek, `f.ciz` ölçü çizimi demektir. Aralık dışı değer varken adım değişmez (gizli adımda unutulmasın).
- **Gözlemler** resimli düğmedir (`GCIZ`, özgün); altında aynı `data-adj` kutuları vardır. Yük yanıtlanmadan sonuca geçilmez (`cur.yukOk`).
- **Yeniden ölç** (`kopyala`): iş türü, açı, gözlem ve yer gelir, fotoğraf gelmez; formda açı “önceki analizden” yazar (`rec.kop`).

**Telefon görünümü (600 px altı):** Ayrı sürüm değildir; aynı sayfa, aynı hesap. `.tel` yalnız telefonda, `.pc` yalnız geniş ekranda görünür. Menü Analiz ve Kayıtlar'dır; yardım ve dil sağ üstteki “?” düğmesindedir. Risk tablosu, yedek ve silme Kayıtlar'ın altındaki bağlantıdan açılır.

**Telefondan bilgisayara aktarım:** `#aktarBtn` yedeği saha fotoğraflarının tam boyuyla (`foto`) tek dosya yapar ve telefonun paylaşım menüsünü açar; açılamazsa indirir. Sunucu yoktur. Bilgisayarda “Telefondan al” okur; aynı adlı işyeri, istasyon ve görev birleşir, aynı kayıt iki kez eklenmez. Dosyada çalışan görüntüsü olabilir; gönderim yolu (kurum e-postası, kablo) kullanıcının sorumluluğundadır.

**Açının kaynağı:** Formda ölçülen (görüntüden), elle girilen ve göz kararı (çizimden seçilen, `rec.est`) ayrı yazılır. Sığmayan form dikey sayfaya geçer; o da yetmezse yalnız seçilen seçenekler yazılır. Düzen sahada kullanılan basılı KIM formuna göredir: tek yatay A4, solda zaman, araç ve konum, sağda yük, uygulama ve risk bölgesi, altta risk skoru formülü. Ekran hızlı doldurmak, çıktı imza ve denetim içindir. Bütün seçenekler yazılır, seçilen satır ● ile işaretlenir. Çalışanın adı uygulamada tutulmaz, çıktıda elle doldurulur (KVKK). Yöntem `calc` içinde `prt` (puan parçaları) döndürürse çıktı çalışır. Erkek ve kadın puanı iki yöntemde de birlikte verilir; kayda yüksek olan geçer (itme-çekmede kadın × 1,3, `prt.kat`). Cinsiyetin sorulduğu eski itme-çekme kayıtları kendi puanında kalır. ExcelJS'te aynı resim numarası birden çok hücrede kullanılınca yanlış resme bağlanıyor; bu yüzden her çizim ayrı eklenir ve test 20 çizimin hücresini denetler.

**Neden 2019 sürümü?** BAuA yöntemleri 2019'da yeniledi. Sınırlar 10/25/50 yerine 20/50/100 olduğu için eski ve yeni puan karşılaştırılmaz; 2001 formu Aralık 2026'da kaldırıldı.

**Koruma:** `tools/e2e/arayuz-test.py` → `test_kartli_kim` (10 duruş satırının tamamı iki yönde, elle hesaplanmış iki sonuç).

### İş türüne göre yöntem ve adımlı ekran (16 Aralık 2026)

**Sorun:** Her kare REBA, RULA ve OWAS ile birlikte puanlanıyor, `primary(rec)` düzeyi en yüksek olanı risk tablosuna taşıyordu. Koli kaldırma örneğinde REBA 10 ve RULA 7 çıkınca tabloya RULA giriyor, Fine-Kinney 126 yerine 540 oluyordu. RULA kol ve boyun ağırlıklı, oturarak ya da sabit yapılan işler içindir.

**Karar:** Yöntem iş türünden seçilir (`WORK`, kayıtta `adj.work`): `sit`, `fixed` → RULA; `move`, `lift` → REBA; `many` → OWAS. `results(rec)` yalnız o yöntemi döndürür; risk tablosu, harita, PDF, Excel ve önlemler buradan beslendiği için hepsi aynı yöntemi yazar.

- **Yalnız “oturuyor mu?” sorulmadı:** RULA ayakta, sabit montaj ve paketlemede de kullanılır.
- **Eski kayıtlar:** `adj.work` yoksa üç yöntem de görünür, sonuç değişmez. Kayıt açılınca iş türü sorulur. Geçmiş puanlar sessizce değiştirilmez.
- **Yeniden ölçüm:** Önceki iş türü hazır gelir; yöntem farklıysa `linkRemeasure` kaydı önleme bağlamaz ve uyarır.
- **Adımlar:** `pstep` 1 iş türü, 2 kare, 3 açılar, 4 gözlemler, 5 sonuç. `data-ps` hangi adımda, `data-m` hangi yöntemde görüneceğini söyler (`showPs`, `setMethod`). Senaryo açıkken 3–5 birlikte görünür.
- **RULA bacak puanı:** “Oturuyor, ayaklar desteksiz” (`sit2`) eklendi, RULA bacak puanı 2 olur.
- **Koruma:** `tools/e2e/arayuz-test.py` → `test_is_turu`, `test_yontem_uyusmazligi`.

### Rehberdeki formlar uygulamadan üretilir (17 Aralık 2026)

**Sorun:** ysfdurak.com rehberlerinden inen form ayrı çizilmişti. Uygulamadaki form sahadaki basılı düzene göre yenilenince ikisi ayrıştı.

**Karar:** Form bir yerde tanımlı kalır, site oradan üretir.

```
durusModel / formModel / genelModel (source.html)
   ├─ uygulamada: Excel (addModelSheet) ve PDF (modelPdfDoc), dolu kayıtla
   └─ ysfdurak.com/scripts/rehber_formlari_durus.py: boş PDF ve hesaplayan Excel, TR ve EN
```

- **Boş hâl nasıl çıkıyor?** Aynı form, seçimleri birbirinden farklı kayıtlarla kurulur. Bir hücrenin seçilmemiş görünümü, seçili olmadığı kayıttan alınır (`bos_formlar.js`).
- **Excel nasıl hesaplıyor?** İşaret kutuları ve skor hücreleri üretim sırasında jeton taşır (`§m`, `§t`, `§r`), sonra formüle çevrilir. Puanlar formdaki tablodan `INDEX` ile okunur; ikinci bir tablo yoktur.
- **NIOSH, gürültü, WBGT** aynı kalıpta ama kendi orta bölümüyle kurulur (`bos_formlar_ek.js`); alan adları ve çizimler yine buradan gelir.
- **Uygulamaya dokunmaz:** Betik, sayfa açılırken bellekte eklenir; yayınlanan dosya değişmez.

**Form düzeni değişirse:** site deposunda `python3 scripts/rehber_formlari_durus.py ../durus-ergonomi`, sonra `python3 -m unittest scripts/test_rehber_formlari.py`. Satır sayısı beklenenden farklıysa üretici durur.

**“Nasıl hesaplanır?”** bağlantıları `GUIDES` tablosundadır: `yöntem: ['tr-adres', 'en-adres']`. İngilizce adres yoksa İngilizcede bağlantı çıkmaz. Yeni rehber önce sitede yayına girer, sonra buraya eklenir.

### Kaydın kaybolmaması (17 Aralık 2026)

| Durum | Ne oluyordu | Şimdi | Sınama |
|---|---|---|---|
| OCRA, HAL, DUET, Revize Strain Index'te kol değişince | Önceki kolun kaydı siliniyordu | İki ayrı kayıt; `currentRecs` ikisini de güncel sayar | `test_cikti_uyarisi` |
| Açık kayıt listeden silinip yeniden kaydedilince | “Kaydedildi” yazıyor, kayıt eklenmiyordu | Yeniden eklenir | `test_silinen_acik_kayit` |
| Örnek değer ya da eksik açı | Yalnız ekranda söyleniyordu | Form başlığında ve listelerde yazar (`recUyari`) | `test_cikti_uyarisi` |

**Ders:** “Kaydedildi” iletisi, listeye gerçekten eklendikten sonra anlam taşır. Kayıt yolunda “bulunduysa güncelle” yazılıyorsa “bulunamadıysa ne olacak?” da yazılmalıdır.

### Fine-Kinney önerileri (Aralık 2026, C14–C16)

Risk tablosu her istasyonun her risk alanı için başlangıç değeri önerir; uzman “Düzenle” ile değiştirir (`S.riskOv`). İncelemede üç sorun bulundu: Kılavuz “≥120 dk/vardiya → sürekli” dediği hâlde 420 dk'lık OCRA kaydı F 6 alıyordu (kod yalnız görev süresine bakıyordu, OCRA'nın kendi süresine değil); kas-iskelet tehlikelerinde şiddet her zaman 7'ydi, oysa olası zararlar (bel fıtığı, karpal tünel) meslek hastalığıdır; şiddet 1 ve 3'ün tanımı neredeyse aynıydı.

| Ne | Kural | Kod |
|---|---|---|
| Frekans | Tek tablo: eşik (işyeri kuralı, varsayılan 120 dk) ve üstü → F 10 (sürekli); altı → F 6; süre yoksa F 6. Öneri, tablo notu, Kılavuz ve PDF notu bu tablodan yazılır; metin ve kod ayrışamaz. | `fkBands(R)`, `FK_FREQ_NONE`, `fkBand`, `fkFreqTxt(siteId)` |
| Süre nereden? | Önce yöntemin kendi alanı (OCRA net tekrarlı süre, RSI günlük saat, KIM tutma ya da itme-çekme süresi, NIOSH/CLI toplam iş süresi, QEC günlük süre, gürültü ve titreşim satır süreleri toplamı), yoksa kaydın geldiği saha kaydının görev süresi (`rec.fieldId`), yoksa görev süresi. Seçimli alanlarda bandın alt sınırı kullanılır (NIOSH “1–2 saat” → 120'nin altı → F 6; “2–8 saat” → F 10). Koşula bağlı alan görünmüyorsa (KIM'de tutma değilse) sayılmaz. | `DUR_SRC`, `recDur`, `fkDur`, `fkFreq` |
| Şiddet | Kas-iskelet alanlarında (duruş, elle taşıma, tekrarlı iş, ofis) 7. Kayıt yöntemin kendi en üst risk bandındaysa (uygulamadaki düzey 4) 15: REBA ≥ 11, RULA 7, OWAS AC4, QEC çok yüksek, NIOSH LI / CLI > 3, KIM (LHC, PP) ≥ 100, LM-MMH çalışanların %25'inden azı, LiFFT/DUET olasılık ≥ %50, OCRA > 14 (kırmızı/mor), SI > 7, RSI > 10, HAL tepe kuvvet > 1,5 × TLV. Ofis yöntemlerinde (ROSA, kontrol listesi, çalışma yüksekliği) 15 önerilmez. 5×5 matriste aynı kural 3 / 4 ile. | `SEV_HI`, `MSD_AR`, `sevSug` |
| Gerekçe | Düzenle penceresi “F 10: OCRA · Vardiyadaki net tekrarlı iş süresi: 420 dakika · vardiyada 120 dk ve üstü → F 10” ve “Ş 15: OCRA 19,5 en üst risk bandında (OCRA 14'ün üstünde…)” yazar; tabloda Ş hücresinin altında “OCRA üst bant”. Excel risk sayfasında “Önerilen değerlerin gerekçesi” sütunu. | `riskRows` → `why`, `openRiskDlg`, `addRiskSheet` |
| Onay notu | Tablo, pencere, Kılavuz, Excel ve PDF'te tek satır: “Frekans ve şiddet eşlemeleri uygulamanın önerisidir; İSG uzmanı onaylamalıdır.” | `FK_NOTE` |
| Şiddet 1 / 3 | 1 “Önemsiz (ihmal edilebilir; tedavi gerekmez)”, 3 “Hafif (küçük yaralanma; ilk yardım, iş günü kaybı yok)” | `FK_S` |

**Neden düzey 4?** Her yöntemin düzey 4 eşiği, o yöntemin kendi yayımlanmış en yüksek bandıdır (ör. REBA 11–15 “çok yüksek”, OCRA kırmızı/mor). Böylece yeni bir eşik uydurulmadı; `SEV_HI` yalnız gerekçe metnini ve hangi yöntemlerin 15'e çıkabileceğini tutar. Yeni bir kas-iskelet yöntemi eklenirse `SEV_HI`'ye satırı eklenmezse 15 önerilmez (güvenli taraf: gerekçesiz yükseltme yok).

**Neden PDF'te “→” yok?** PDF yazı tipinde ok işareti çizilmiyor; PDF notunda bantlar “120 dk ve üstü: F 10” biçiminde yazılır.

Testi: `arayuz-test.py` → `test_fine_kinney` (420 dk OCRA → F 10, düşük OCRA → Ş 7 ve gerekçesi; OCRA 19,5 ve 100 dk → Ş 15 gerekçeli, F 6; uzman Ş'yi 7'ye çekebilir; Kılavuz bantları tablodan yazıyor; şiddet 1/3 ayrı).

### Kullanıcı kararları (14 Aralık 2026)

**1. OCRA “Bu bölümde sorun yok (tümü 0)”.** Bölüm başlığı alanına `zero:[alan kimlikleri]` yazılınca `fieldHTML` başlıkta düğmeyi çizer (`data-fzero`). Düğme o bölümde boş olan (ya da “Örnek değerleri doldur” ile gelen) alanları `'0'` yapar ve kimliklerini taslağa `data.bulk0` olarak yazar; önceden seçilmiş sıfırdan farklı değer ezilmez. Alan tek tek değiştirilince kimliği `bulk0`'dan çıkar. `bulkIds(d)` yalnız hâlâ 0 olanları sayar; `bulkSecs(k,d)` bölüm adlarını, `bulkTxt` görünen metni verir. Metin `FORMS[k].calc` sarmalayıcısında hesap dökümüne (`bd`) eklenir; böylece ekran, Excel “Hesap ayrıntısı” ve yöntem sayfası aynı yerden alır. `recInputs` alanın değerine “(toplu seçildi)” ekler; CSV'de `toplu_secilen` sütunu, PDF istasyon ayrıntısında değerlendirme hücresi. OCRA'da yalnız Kuvvet, Vücut duruşu, Ek faktörler bölümlerinde `zero` var; süre, kol, toparlanma ve sıklık her zaman tek tek seçilir. Neden B (nötr varsayılan) değil: OCRA toplamsal puan; 0 nötr değil en düşük risk, sessiz varsayılan kaydı yeşile çeker. Kaydederken taslak `jclone` ile kopyalanır (`bulk0` dizisi taslakla paylaşılmasın).

**2. KIM-LHC piktogram bağlantısı.** `BAUA_KIM` iki resmî PDF'in BAuA'daki adresini ve yöntem sayfasını tutar; `bauaLhc()` arayüz diline göre (İngilizce sayfada `lang="en"`) birini seçer. Alanın `ext` tanımı `fieldHTML`'de `<a target="_blank" rel="noopener noreferrer">` olarak çizilir; masaüstünde `setWindowOpenHandler` bağlantıyı sistem tarayıcısında açar. Bu yalnız gezinmedir: CSP'de `navigate-to` yok, `img-src`/`frame-src`'e BAuA eklenmedi, sayfa BAuA'dan kaynak yüklemez. Piktogram ve PDF depoya alınmaz (BAuA bütün çoğaltma haklarını saklı tutar). Sayfa numarası 14 Aralık 2026'da iki PDF'in metni sayfa sayfa okunarak doğrulandı: duruş bölümü (Körperhaltung / Body posture) her iki formda 2. sayfada (V12.5, 04.2019). BAuA dosyayı güncellerse `v=` değeri değişebilir; o zaman `BAUA_KIM` güncellenir, yöntem sayfası bağlantısı yine çalışır.

**3. İşyeri kuralları.** `RULE0` varsayılanları (Nordik 5 yanıtlayan ve %50, Fine-Kinney 120 dk) tutar; işyerinin kendi değerleri `site.rules`'ta yalnız varsayılandan farklıysa saklanır. `siteRules(siteId)` geçerli değerleri ve `nmqOwn`/`fkOwn` bayraklarını verir; `nmqRuleLine`, `fkRuleLine`, `ruleLines` metni üretir: varsayılanda “… · Duruş kuralı (yöntemden değil)”, değiştirilmişte “İşyeri kuralı: … (varsayılan …)”. Pencere `openRulesDlg` (İstasyonlar başlığı ve risk tablosu notu); Ş 15 eşlemesi aynı pencerede gerekçesiyle bilgi olarak yazar. `site.rules` işyeri kaydında olduğu için `backupJSON` ve JSON kopyası ile taşınır; içe aktarmada aynı işyeri zaten varsa ve kendi kuralı yoksa yedektekiler alınır. Kurallar risk tablosu, satır penceresi, risk haritası dipnotu, Excel risk sayfası (tablonun altı) ve PDF (risk tablosu notu, istasyon Nordik satırı, “Yöntemler ve onay” › Kurallar) metinlerine girer.

Testi: `arayuz-test.py` → `test_ocra_toplu_sifir`, `test_baua_baglanti`, `test_isyeri_kurallari`.

### Yöntem sınırlılıkları ve kaynak (Aralık 2026, C18, C28, C36)

- **Sınırlılık metni rapor okuru içindir.** `LIB[].lim` PDF'in “Yöntemler ve onay” bölümüne aynen basılır. “Doğrulanamadı” gibi geliştirme notları yerine uygulamanın ne yaptığı yazılır: ROSA “ek puan resmî formda var, yazılı açıklamada yok”.
- **KIM-LHC kadın yük puanları.** Eski not “30–35 ve 40 kg üzeri kadın yük puanları çıkarımla 100 alındı” diyordu; resmî BAuA formu (KIM-LHC, 2019) bu satırlarda 100 yazıyor. Değerler (`KIM19_F`) zaten formla aynıydı; yalnız yanlış not kaldırıldı.
- **KIM-LHC duruş seçimi (C28, 16 Aralık 2026'da güncellendi).** Resmî form (V12.5) 10 duruş satırını yalnız piktogram çiftiyle verir. Satırlar dört duruşun (dik, hafif eğik / kollar yukarıda, derin eğilme, çömelme / diz çökme) alma ve bırakma eşleşmesidir; ekran varsayılan olarak resmî formun düzenini gösterir (sol blok 0–9, sağ blok 10–20; formu bilen satırı tanısın, denetimde karşılaştırılsın). Puan satırın kendisidir; `PW4` satırın hangi iki duruştan oluştuğunu verir. Adlar ve çizimler Duruş'a aittir, piktogram kopyalanmaz (BAuA hakları saklı); resmî forma bağlantı durur. Formun 3 numaralı dipnotuna göre KIM-ABP önerisi artık 9 puandan başlar (önceden 10'du) ve sık uzak yük ile sık omuz üstünde de çıkar.
- **OCRA puanı tek sayı (C36).** Bantlar tek ondalıkla yayımlanır (≤7,5 · 7,6–11 …); puan hesapta bir kez yuvarlanır, ekran, bant ve raporlar aynı sayıyı kullanır (önce CSV 6,65, ekran 6,7 diyordu).

Testi: `arayuz-test.py` → `test_tarih_kaynak_yuvarlama`.

## 3. İki dil nasıl çalışıyor?

Uygulama Türkçe yazılır; İngilizce sürüm otomatik üretilir. Kodu iki kez yazmazsın.

1. `segments.mjs` kaynaktaki görünen metinleri bulur: HTML metinleri, `title/placeholder/aria-label/alt` öznitelikleri ve JavaScript içindeki metin dizeleri. Kod gibi görünen dizeleri (`'Escape'`, `'image/jpeg'`) atlar. Sayfadaki **bütün** `<script>` blokları taranır. (Kasım 2026 düzeltmesi: önceden yalnız son blok taranıyordu; sayfanın sonuna service worker betiği eklenince ana betiğin metinleri İngilizce sürümde Türkçe kalmış, sayaç yine de 0 göstermişti.)
2. `en.json` bu metinlerin çevirilerini tutar. Anahtar Türkçe metnin kendisidir. Değeri boş bırakılan ya da hiç yazılmayan metin İngilizce sürümde Türkçe kalır (kod parçaları bilerek böyle).
3. `build.mjs` her metni çevirisiyle değiştirir ve ayrıca İngilizce sürümde:
   - ondalık ayırıcıyı virgülden noktaya çevirir (`0,78` → `0.78`),
   - tarih biçimini `tr-TR` → `en-GB` yapar; tarihler ay adıyla yazılır (`const DTF={}` → `{dateStyle:'medium'}`, ekranda ve PDF'te “1 Dec 2026”, Excel hücresinde `d mmm yyyy`). Sebep: `01/12/2026` ABD'de 12 Ocak okunur (C46). Değişimlerden biri kaynakta bulunamazsa derleme durur; İngilizce betikte `'tr-TR'` kalırsa da durur,
   - yüzde işaretini sayının arkasına alır (`%49` → `49%`),
   - `lang`, canonical ve hreflang etiketlerini ayarlar, dil düğmesini koyar.
   - Bir çevirideki HTML etiketleri orijinalle aynı değilse durur ve hatayı söyler (bozuk sayfa yayınlanmasın diye).

**Hangi dil açılır?** Her iki sayfanın başında `build.mjs`'in eklediği küçük bir betik var. Sırasıyla: adreste `?lang=tr|en` varsa o dil seçilir ve hatırlanır; kişi daha önce dil düğmesine bastıysa (tarayıcıda `durus_dil`) o dil açılır; hiç seçim yoksa ve tarayıcı dili Türkçe değilse Türkçe sayfa İngilizceye yönlendirilir. Arama motoru botları ve masaüstü uygulaması (`app://`) yönlendirilmez; böylece iki dil de kendi adresinde dizinlenir, masaüstünde dil menüden seçilir.

**Bir şey değiştirdiğinde iş akışı:**

```bash
# 1) tools/i18n/source.html dosyasını düzenle
cd tools && npm install          # ilk seferde
node i18n/extract.mjs            # yeni metinleri en.json'a boş olarak ekler, sayısını söyler
# 2) en.json'da boş ("") değerleri doldur
node i18n/build.mjs              # index.html ve en/index.html üretilir
```

`build.mjs` sonunda “çevrilmemiş Türkçe metin” listesi verir; 0 olmalı. Marka adı gibi aynen kalacak metinler (`&L&8Duruş · `) sözlüğe kendisiyle aynı değerle yazılır.

- **Kod sanılıp atlanan Türkçe:** `segments.mjs`, kod gibi görünüp atlanan ama Türkçe harf içeren dizeleri de toplar; `build.mjs` bunları çevrilmemiş sayar (`.__other">Başka yöntem…` seçici gibi başladığı için İngilizce sayfada Türkçe kalmıştı). Türkçe harfsiz Türkçe sözcükler (`Eksik: `, `Not: `) bu sayaçta görünmez; `tools/e2e/arayuz-test.py` İngilizce ekranda, Excel'de ve PDF'te bunları da arar.
- **Sayı + ad:** `cnt(n, 'önlem')` Türkçede “1 önlem”, İngilizcede “1 action / 2 actions” yazar. Sözlükte ad çoğul çevrilir; `build.mjs` İngilizce sürümde `PL1` tablosunu tekil karşılıklarla doldurur. Yeni bir ad eklenirse `PL1` satırına tekili eklenir.
- **Kod düzeyinde çeviri:** Sözlüğe girmeyen kod biçimli metinler `build.mjs`'te değiştirilir (yedek dosya adı `durus-yedek-` → `durus-backup-`). Dışa aktarmada kayıttaki kodlar görünen ada çevrilir (taraf `sag/sol` → `sideN`).

## 4. Web yayını

Cloudflare Workers statik dosya olarak depo kökünü yayınlar (`wrangler.jsonc` içinde `assets.directory: "./"`). `.assetsignore` yayına girmeyecekleri listeler (`tools`, `desktop`, `docs`...). `main`'e her gönderim otomatik yayına çıkar. Cloudflare'deki proje adı `wrangler.jsonc` içindeki `name` (`durus-ergonomi`) ile aynı olmalı.

## 5. Masaüstü uygulaması (desktop/)

Electron ile yazılmış ince bir kabuk; içinde web sürümünün aynısı çalışır.

- `hazirla.mjs`: üretilmiş `index.html`, `en/index.html` ve kütüphaneleri (ExcelJS, pdfmake, MediaPipe Pose, IBM Plex yazı tipleri) `desktop/web/` klasörüne kopyalar.
- `main.js`:
  - Sayfaları `app://durus/` adresinden açar. Tek adres kökü olduğu için Türkçe ve İngilizce aynı kayıtları paylaşır.
  - Web sürümünün CDN'e giden isteklerini (`YEREL` tablosu) uygulama içindeki kopyalara yönlendirir. Böylece kaynak dosyada masaüstüne özel bir değişiklik yok ve internet gerekmiyor.
  - İlk açılışta dil sorar; seçimi `%APPDATA%\Durus\ayar.json` dosyasına yazar. Menüde “Dil / Language” ile değişir; sayfadaki dil düğmesi de seçimi günceller.
  - Kayıtlar (localStorage/IndexedDB) `%APPDATA%\Durus` altında durur.
  - Dış bağlantılar varsayılan tarayıcıda açılır; dosya indirirken “Farklı kaydet” penceresi çıkar.
- Paketleme `electron-builder` ile: `package.json` → `build` bölümü. Kurulumlu (NSIS, Türkçe/İngilizce kurulum ekranı) ve taşınabilir iki `.exe` üretir.

**Yeni sürüm çıkarmak:**

`desktop/package.json` içindeki `"version"` değerini artır (`cd desktop && npm version 2.1.0 --no-git-tag-version`) ve PR'ı `main`'e birleştir. Yayın kendiliğinden çıkar: web Cloudflare'den, Windows sürümü aynı commit'ten. Artırmayı unutursan `tools/masaustu-esit.mjs` PR'ı durdurur; böylece tarayıcı ile masaüstü ayrışmaz.

Elle yayımlamak gerekirse aynı numarayla etiket gönder:

```bash
git tag v1.5.0 && git push origin v1.5.0
```

GitHub Actions Windows makinesinde paketler, yeni bir Release oluşturur ve iki `.exe` ile `SHA256SUMS.txt` dosyasını yükler.

Kurallar (aynı sürüm numarası her zaman aynı dosya demek):
- PR'da EXE'ler yalnızca derlenir ve gerçek Electron penceresi tarayıcıyla karşılaştırılır (`tools/e2e/masaustu-test.mjs`: aynı adımlar, aynı puanlar, Excel ve PDF); EXE'ler Actions çalıştırmasının **Artifacts** bölümünde 30 gün durur. Release yalnız `main`'de ve o sürüm yayımlanmamışsa oluşur. Yayımlamadan önce denemek için buradan indir.
- Etiket `package.json` sürümüyle aynı değilse iş durur.
- O etiket için Release zaten varsa iş durur; yayımlanmış dosyalar değiştirilmez. Düzeltme gerekiyorsa sürümü artırıp yeni etiket gönder.

Uygulama imzasız olduğu için Windows ilk açılışta SmartScreen uyarısı verebilir (“Ek bilgi → Yine de çalıştır”); bunu kaldırmak için kod imzalama sertifikası gerekir (ücretli).

**Kendi bilgisayarında denemek:** `cd desktop && npm install && npm start` (önce kökte `node tools/i18n/build.mjs` çalışmış olmalı).

## 6. Sık sorulabilecek sorular

- **Veriler nereye gidiyor?** Hiçbir yere. Web'de tarayıcıda, masaüstünde `%APPDATA%\Durus` klasöründe.
- **Sunucu (VPS) gerekir mi?** Şu an hayır. Birden çok kişinin aynı kayıtları görmesi, merkezi yedek ya da kullanıcı girişi istenirse gerekir.
- **Neden iki ayrı HTML var da tek dosyada dil seçimi yok?** Arama motorları her dili ayrı adreste görmek ister (`/` ve `/en/`), ve çeviri derleme anında yapıldığı için uygulama kodu tek dilde kalıp sadeleşir.
- **Hesaplar doğru mu?** Her yöntemin kaynağı yöntem kartında yazar; örnek değerlerle test edildi. Sonuçlar karar desteğidir; uzman değerlendirmesinin yerine geçmez.

## 7. Uçtan uca denetim · 23 Kasım 2026 (masaüstü 1.4.5)

- **Puan doğrulaması iki adımdır** (24 Aralık 2026, DUR-04):
  - *Tablolar:* TR ve EN sayfadaki altı tablo (512 hücre) yayımlanmış tablolarla hücre hücre karşılaştırılır (`tools/e2e/tablo-karsilastir.mjs`). RULA: Ergonautas, Universitat Politècnica de València. REBA: INSST NTP 601. Adresler ve erişim tarihi `tools/e2e/yayin-tablolari.mjs` başında. Fark yok. Özgün makaleler (1993, 2000) ücretli olduğu için onlara bakılmadı.
  - *Kurallar:* `puan-karsilastir.mjs` 20.000 rastgele duruşu ikinci bir yazımla karşılaştırır; formdaki her işaretin ve bacak seçeneğinin denenmesi zorunludur.
  - Eskiden yalnız ikincisi vardı ve referans tablo uygulamayla aynı yanlış hücreyi taşıdığı için yeşil kalıyordu.
- **Tarayıcıda uçtan uca (TR ve EN):** Örnekle dene, otomatik nokta bulma, kaydetme, 10 formun sonucu, PDF ve Excel rapor, yedek indir, tümünü sil, yedekten geri yükle. İngilizce PDF'te Türkçe metin kalmadı.
- **Düzeltme:** "Tümünü sil"den sonra kendiliğinden boş bir "İşyerim" açılıyordu; yedek geri yüklenince yedekteki işyeri onun yanına ekleniyor, iki işyeri oluyordu. İçe aktarmada yedekte işyeri varsa bu boş varsayılan işyeri atılıyor (kaynak: `tools/i18n/source.html`, `#ioLoad`).


## 8. Gerçek videoyla deneme · 23 Kasım 2026 (masaüstü 1.4.6)

Açık lisanslı (Pexels) gerçek depo videoları ve fotoğraflarıyla "Videoyu tara" ve "Noktaları otomatik bul" sınandı (Chromium, Playwright).

- **Bulgu:** Kişi yandan görünmediğinde 2B çizimden ölçülen açı ciddi biçimde kısalıyordu. Kameraya çapraz dönük, yerden koli alan çalışanda göze 70–100° görünen gövde eğilmesi 2B'de 15–34° ölçüldü; bir karede yüz yönü (burun-kulak) yanlış seçildiği için öne eğilme geriye eğilme sayıldı. Tarama en kötü kareyi REBA 5 gösterdi.
- **Düzeltme:** MediaPipe'ın 3B dünya noktalarından (`poseWorldLandmarks`) gövdeye göre açılar hesaplanıyor (`angles3`): gövde öne eğilme ve yana eğilme, boyun, üst kol (gövdeye göre), dirsek, bilek, diz. Omuzlar arası 2B uzaklığın gövde boyuna oranı 3B'deki oranın yarısından azsa kişi yandan görünüyor sayılır ve eski 2B ölçüm kullanılır; değilse 3B açılar geçerli olur ve ekranda "Kişi yandan görünmüyor" uyarısı çıkar. Bir nokta elle sürüklenince 3B açılar silinir, çizim esas alınır. Yüz yönü önce ayak ucu-topuktan bulunur.
- **Sonuç:** Aynı videoda 16 karenin 10'unda 3B açı kullanıldı; derin eğilmede gövde 72–108°, en kötü kare REBA 8 (yüksek risk). Yandan görünen karelerde iki yöntem birkaç derece içinde aynı.
- **Denetim:** `node tools/e2e/aci3b-kontrol.mjs` bilinen 12 duruştan üretilmiş 3B noktalarla açıları doğrular (CI'da çalışır).
- **Nokta kabulü (ikinci tur):** Kamyon yüklemesi fotoğrafında (arkası dönük, kollar yukarıda) kulak ve el noktaları kolinin üstüne, görüntü dışında kalan kalça görüntünün kenarına konuyordu. Artık bir nokta ancak model yeterince eminse (görünürlük ≥ 0,5), görüntünün içindeyse ve kişinin silüetinin (MediaPipe segmentasyon maskesi) üstünde ya da 2% yakınındaysa konuyor; değilse boş kalır ve elle konur. Aynı videolarda tarama sonucu değişmedi (en kötü kare REBA 8).
- **Açı etiketleri:** Eğilmiş gövdede eklemler birbirine yakın düştüğü için Gövde, Üst kol ve Boyun etiketleri üst üste biniyor, nokta işaretleri yazıyı kapatıyordu. Etiketler artık birbirini ve noktaları engel sayarak yerleşiyor; uzağa kayan etiket ince bir çizgiyle eklemine bağlanıyor.
- **Bilinen sınırlar:** Karede birden çok kişi varsa model en belirgin olanı seçer; hangi kişinin ölçüleceği seçilemiyor. Arkası dönük ve kollar başın üstündeyken 3B kol açısı az çıkabiliyor. Uzaktaki küçük kişide (görüntünün ~%20'sinden kısa) nokta bulunamıyor. Bu durumlarda noktaları elle koymak gerekir.

## 9. Windows'ta kurulum ve uçtan uca deneme · 24 Kasım 2026 (masaüstü 1.4.6)

Gerçek bir Windows 11 bilgisayarda, kurulu 1.4.1'in üzerine yapıldı (örneklem; her adım değil, kullanıcının ilk yapacakları):

| Adım | Sonuç |
|---|---|
| Güncelleme bildirimi | 1.4.1, Yardım menüsü açılınca "Yeni sürüm var: 1.4.6" penceresini gösterdi. |
| Kurulum (`Durus-1.4.6-kurulum.exe`, SHA256 sürüm sayfasıyla aynı) | "Sadece benim için" + varsayılan klasör. Eski sürüm açıkken "Duruş çalışıyor, kapatmak için Tamam" uyarısı çıktı, Tamam ile kapattı ve kurdu. Yardım › Sürüm 1.4.6. |
| Kayıtlar | Güncellemeden önceki kayıt korundu (Son kayıtlar: 1). |
| Video tarama | Bulanıklaştırılmış gerçek yükleme videosu (8,4 sn, 2 sn aralık): 2 kare kaydedildi, en kötü REBA 3; 1 karede 3D açı kullanıldı. |
| Tek kare | Noktalar kişinin üzerinde, kolilerde değil; etiketler çakışmıyor; "Kişi yandan görünmüyor" uyarısı çıktı. |
| PDF rapor | İstasyonlar › PDF rapor indir: 3 sayfa, Türkçe karakterler doğru. |

**Kapanış (doğrulandı, sorun yok):** Kurulumdaki "Duruş çalışıyor" uyarısı, denemede eski pencerenin kapatma düğmesi yerine yanına tıklandığı için çıktı. Ayrıca ölçüldü: Duruş açıkken 4 süreç (Electron ana + yardımcılar), X ile kapatınca 0. `main.js` `window-all-closed` olayında `app.quit()` çağırıyor; tepside bekleme yok.

**Not:** Taşınabilir exe Gezgin'den başlatılırken bu oturumda pencere açılmadı (otomasyon kısıtından olabilir); kullanıcının kendisinin bir kez çift tıklayıp SmartScreen uyarısı çıkıp çıkmadığını görmesi yeterli.
