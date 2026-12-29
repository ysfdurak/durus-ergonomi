# Duruş · Proje rehberi

Yaşayan belge: kod değişince aynı commit'te güncellenir. Burada ürünün ne yaptığı, neden böyle kurulduğu ve soru gelince nasıl anlatılacağı var. Kodun ince ayrıntısı ve geçmişi [GELISTIRME.md](GELISTIRME.md)'de, mülakat kartı [MULAKAT.md](MULAKAT.md)'de, çekim öncesi bilgilendirme [KVKK_VE_CALISAN_BILGILENDIRME.md](KVKK_VE_CALISAN_BILGILENDIRME.md)'dedir.

**Nasıl okunur.** 15 dakika: 1, 2 ve 5.1. Bir saat: hepsi. Kod değiştireceksen önce 5.4.

## 1. Bir bakışta

| | |
|---|---|
| **Ne** | Bir işin ergonomik riskini fotoğraftan, videodan ya da ölçümden hesaplar; sonucu imzalanabilir Excel ya da PDF formu olarak verir |
| **Kimin için** | İSG uzmanı, süreç geliştirme, yalın ekip, ergonomi değerlendirmesi yapan herkes |
| **Yöntem** | 21: duruş analizinde REBA, RULA, OWAS; formlarda 18 yöntem (NIOSH, KIM, OCRA, QEC, Liberty Mutual…); RSI, HAL, DUET, LiFFT "Uzman yöntemleri" altında |
| **Üç yerde** | Tarayıcı, telefon tarayıcısı, Windows uygulaması (Electron); hepsi aynı dosya |
| **Canlı adres** | https://durus.ysfdurak.com/ (TR), `/en/` (EN) |
| **Sürüm ve durum** | [DURUM.md](../DURUM.md), [RELEASE_NOTES.md](../RELEASE_NOTES.md) |
| **Lisans** | PolyForm Shield 1.0.0 |

## 2. Sorun ve kararlar

**Sorun.** Ergonomi formu çoğunlukla kâğıtta doldurulur, açı göz kararı yazılır. Tablo okumak zaman alır. Yanlış yöntem seçilirse yanlış iş öne geçer.

**Olay.** İlk sürüm her kareyi üç yöntemle puanlayıp en yükseğini risk tablosuna yazıyordu. Koli kaldırmada tabloya RULA giriyor, aynı iş Fine-Kinney'de 126 yerine 540 görünüyordu.

| Karar | Neden | Bedeli |
|---|---|---|
| Önce **iş türü** sorulur, tek yöntem puanlar | Yöntemi bilmeyen yanlış seçer | Eski kayıtlar yeniden sınıflanmadı, üç yöntemle görünür |
| 2.0'da **alan kaldırıldı** (rotasyon, maliyet, ofis listesi) | Ekran analiz dışı işlerle dolmuştu | O hesabı isteyen başka araç kullanır |
| **Form bir kez** tanımlı; Excel, PDF ve rehber aynı modelden | Rehberdeki form uygulamadakinden farklı çıkmıştı | Form değişince site de yeniden üretilir |
| Çalışanın **adı tutulmaz** | Puan işe aittir | Ad çıktıda elle yazılır |
| **Senaryo ile ölçüm** ayrı yazılır | Tahmin, sahada ölçülmüş gibi okunmasın | Raporda bir sütun daha |
| Yöntem, başkasının cevaplamadığı soruya cevap veriyorsa kalır | Liste uzadıkça kimse bulamıyor | KIM 2001 ve ilk Strain Index kalktı |
| EAWS **yok** | Puan tabloları lisanslı | Otomotivde bunu isteyen olabilir |
| Saha fotoğrafının tam boyu **yedeğe girmez**, ekran bunu söyler (24 Aralık 2026) | Yedek dosyası büyümesin | Bilgisayar değiştiren, telefondaki "Bilgisayara aktar"ı kullanmalı |

## 3. Mimari ve veri akışı

```mermaid
flowchart LR
  F[Fotoğraf / video / elle açı] --> P[MediaPipe Pose<br/>cihazda]
  P --> N[Eklem noktaları<br/>sürüklenip düzeltilir]
  N --> A[Açılar] --> T[İş türüne uyan yöntem<br/>REBA / RULA / OWAS]
  G[Gözlem: yük, tekrar, kavrama] --> T
  T --> S[Puan ve hesap dökümü]
  S --> R[(Kayıt: yalnız bu cihaz)]
  R --> X[Excel, PDF, risk tablosu]
  R --> O[Önlem → yeniden ölçüm]
```

Sunucu yoktur. Kaynak tek dosyadır: `tools/i18n/source.html`. Ondan iki sayfa üretilir:

```
source.html → extract.mjs (yeni metinleri sözlüğe yazar) → en.json (çeviri) → build.mjs
            → index.html (TR), en/index.html (EN) → Cloudflare
                                                  → desktop/hazirla.mjs → Windows uygulaması
```

### 3a. Veri modeli: ne nerede durur?

| Kayıt | Yeri | Neden |
|---|---|---|
| İstasyon, görev, kayıt, önlem | `localStorage` (tek JSON) | Hızlı ve basit; yaklaşık 5 MB sınırı var |
| Duruş kaydının tam karesi | IndexedDB `durus_media`, anahtar `r_<kayıt>` | 37. fotoğraflı kayıtta localStorage doluyordu |
| Saha fotoğrafının tam boyu | IndexedDB, anahtar fotoğraf kimliği | Aynı neden |
| Duruş kaydının küçük resmi | IndexedDB, anahtar `k_<kayıt>`; açılışta belleğe alınır | Kaydın içindeyken 523. fotoğraflı kayıtta localStorage doluyordu |
| Saha fotoğrafının küçük resmi | Kaydın içinde | Az sayıda; liste hızlı açılsın |

**Yedekte ne var?** "Yedeği indir" bütün kayıtları ve duruş karelerini alır. Saha fotoğraflarının yalnız küçük resmi girer. Telefondaki "Bilgisayara aktar" dosyası tam boy fotoğrafları da taşır.

## 4. Teknoloji seçimleri

| Seçim | Neden | Elenen |
|---|---|---|
| Her şey tarayıcıda | Çalışan görüntüsü cihazdan çıkmaz | Sunucu ve veritabanı: ekip aynı kaydı görürdü ama görüntü de giderdi |
| Tek HTML kaynağı | Üç yerde aynı sürüm | React gibi bir çatı: derleme zinciri; mağaza uygulaması: ayrı kod ve onay |
| MediaPipe Pose | Tarayıcıda çalışır, Apache 2.0 | Bulut servis (görüntü gider), giyilebilir sensör (donanım) |
| Electron | Web'in aynısını Windows'ta açar | Ayrı C# uygulaması: iki kez yazmak |
| Kütüphaneler depoda (`lib/`) | İnternetsiz çalışır, dış adres yok | CDN |

**Tasarım kararları.** Ekran tek soruyla açılır. Uzun form yerine her adımda bir soru vardır, canlı puan altta durur. Renk tek başına anlam taşımaz; düzeyin adı da yazar. Örnek değerle ya da eksik açıyla kaydedilen form bunu başlığında söyler, çünkü kâğıt el değiştirir, ekrandaki uyarı değiştirmez.

**Ya şöyle olsaydı?** Ekip ortak kayıt isterse sunucu, giriş, yetki ve görüntü için saklama süresi gerekir. Bugün paylaşım dosyayladır. Bildirim (ör. "önlemin süresi geçti") istenseydi de sunucu ya da takvim dosyası gerekirdi; bugün geciken önlem açılışta gösterilir.

## 5. Kod turu

### 5.1 Kareden puana: koli kaldırma örneği

**Neden var.** REBA kâğıtta üç tablo okutur. Bir satır kaydırmak puanı değiştirir.

Örnek karede gövde 73° eğik, yük 12 kg, dakikada dörtten fazla tekrar var. Kodun yaptığı (`calcREBA`):

```js
let t = 1;                                  // gövde puanı
… t = v <= 20 ? 2 : v <= 60 ? 3 : 4;        // 73° → 4
const load = (kg < 5 ? 0 : kg <= 10 ? 1 : 2) + (j.shock ? 1 : 0);   // 12 kg → 2
const A = clamp(REBA_A[n-1][t-1][l-1] + load, 1, 12);               // skor A = 7
const B = clamp(REBA_B[la-1][u-1][w-1] + cp, 1, 12);                // skor B = 5
const C = REBA_C[A-1][B-1];                                         // Tablo C = 9
const s = C + act;                                                  // tekrar +1 → REBA 10
```

Ekrandaki hesap dökümü aynı yolu üç satırda yazar:

```
Gövde 4 · Boyun 1 · Bacak 2 → Tablo A 5 + yük 2 = Skor A 7
Üst kol 3 · Ön kol 2 · Bilek 1 → Tablo B 4 + kavrama 1 = Skor B 5
Tablo C 9 + aktivite 1 = REBA 10
```

Bu üç satır iki işe yarar. Uzman, basılı tabloyu açıp aynı sayıya ulaşır; program "bana güven" demez. Süreç geliştirmeci de puanı neyin yükselttiğini görür: burada en büyük pay 73° eğilen gövdede ve 12 kiloluk yükte. Önlem de oradan başlar. "Önlemi dene" ile koli yükseltilmiş palete konunca gövde 20°'ye iner, REBA 10'dan 6'ya düşer.

**Kontrol nasıl yapılıyor?** Önce tablolar, yayımlanmış tablolarla hücre hücre; sonra kurallar, ikinci bir yazımla:

```
$ node tools/e2e/tablo-karsilastir.mjs
1536 hücre (üç dosyada altışar tablo) · yayımlanmış tablodan farklı: 0
$ node tools/e2e/puan-karsilastir.mjs
20000 rastgele duruş · REBA/RULA farkı: 0
$ node tools/e2e/yayimlanmis-ornekler.mjs
12 örnek · 0 hata
```

Bu denetim yetmediği bir gün oldu: 23 Aralık 2026'da RULA Tablo A'da bir hücrenin yanlış yazıldığı bulundu. Karşılaştırma bilek dönüşünü denemiyordu, üstelik karşılaştırılan tablo da aynı yanlışı taşıyordu. Artık tablolar iki üniversite ve kurum yayınından alınan hâliyle karşılaştırılır (RULA: Valensiya Politeknik, Ergonautas; REBA: INSST NTP 601).

### 5.2 "Kaydedildi" ne demek?

**Kavram.** Tarayıcının deposu bir raftır. Dolunca yeni koli reddedilir, ama bazen rafa koyduktan sonra geri düşer. İki durumu da izlemek gerekir.

```js
// Yanlış: yalnız hatayı dinlemek. Depo işlem kapanırken dolarsa söz hiç dönmez, fotoğraf ekranda görünmez.
t.oncomplete = () => res(…); t.onerror = () => rej(t.error);
// Doğru: iptal de dinlenir
t.onerror = t.onabort = () => rej(t.error || new Error('depo'));
```

Fotoğraf büyük depoya yazılamazsa kaydın içinde tutulur (`storePhoto`). Kayıt da yazılamazsa kapanmayan bir uyarı çıkar ve yedek düğmesi verir (`depoUyar`).

**Karar ve sonucu.** Tam kareler küçük çekmeceden (localStorage) büyük depoya (IndexedDB) taşındı. Kazancı, 36 fotoğrafta tıkanan kaydın 45 fotoğrafta da eksiksiz kalması. Bedeli, veri iki yerde durur: yedek alırken ikisi birleştirilmek zorunda (`backupJSON`). Biri unutulursa yedek eksik olur; sınama yedeğin içindeki kareleri tek tek sayar.

**Kontrol soruları**

<details><summary>Depo doluyken "Kaydedildi" yazarsa ne kaybedilir?</summary>
Kullanıcı sayfayı kapatır, kayıt yoktur. Bu yüzden ileti, yazma gerçekten bittiyse çıkar.
</details>
<details><summary>Tarayıcı verisi silinince neler gider?</summary>
Hepsi: kayıtlar, kareler, saha fotoğrafları. Tek güvence indirilen yedektir.
</details>

### 5.3 İki dil tek kaynaktan

Türkçe metin anahtardır, karşılığı `en.json`'dadır. `build.mjs` metni değiştirir, ondalık virgülü noktaya, `%49`'u `49%`'a çevirir. Çevrilmemiş Türkçe kalırsa sayısını yazar; CI 0 olmasını ister. Metin değişince anahtar da değişir, bu yüzden her Türkçe düzeltmeden sonra sözlükteki karşılık da yazılır.

### 5.4 Aynı dosya, üç yer: masaüstü neden geride kalmıyor?

**Neden var.** Aynı ürünün iki sürümü ayrı elden yürürse biri unutulur. Kullanıcı Windows'ta başka, webde başka puan görür.

**Kavram.** İki depoya aynı ürün ağacını dağıtmak gibi. Merkezde ağaç değişince iki depo da aynı sürüm numarasını almak zorunda; numara aynı kalırsa sevkiyat durur.

**İçeride ne oluyor.**

1. `desktop/hazirla.mjs` web dosyalarını olduğu gibi `desktop/web/` içine kopyalar. Masaüstüne özel ekran kodu yoktur.
2. `tools/masaustu-esit.mjs` iki tarafı dosya dosya karşılaştırır. Web değişmiş, `desktop/package.json` sürümü artmamışsa CI durur.
3. `masaustu-test.cjs` gerçek Electron penceresini açar, aynı adımları tarayıcıyla karşılaştırır.
4. Değişiklik `main`'e gelince Windows kurulum dosyası kendiliğinden yayımlanır.

**Karar ve sonucu.** Masaüstü ince bir kabuktur: dil seçimi, dosya kaydetme penceresi ve güncelleme uyarısı dışında kendi işi yoktur. Bedeli, tek bir cümle değişse bile yeni Windows sürümü çıkmasıdır. Uygulama kendini güncellemez, yeni sürüm olduğunu söyler; imzasız programın kendini değiştirmesi Windows uyarılarına takılıyordu.

### 5.5 Önce ve sonra: iyileşme ne zaman iyileşmedir?

Önlem kartında üç değer ayrı durur: önce (ölçüm), tahmini senaryo, sahada yeniden ölçüm. "Yeniden ölçülen iyileşme" yazısı ancak şu koşullar tutunca çıkar:

- Yeni kayıt önleme bağlı, istasyon, görev ve yöntem aynı.
- Aynı tutulan koşullar işaretli: benzer çalışan, aynı yük, aynı hız, aynı vardiya dönemi, aynı çekim açısı.
- Önce ve sonra fotoğrafı ile yeniden ölçüm tarihi girili.

Gerekçe basit: farklı yöntemle ya da daha hafif yükle ölçülen "sonra" değeri iyileşme değil, başka bir ölçümdür. Bedeli, kullanıcının birkaç kutu daha işaretlemesidir.

### 5.6 "Şunu değiştirmek istersem"

| İstek | Dokunulacak yer, sırasıyla |
|---|---|
| Ekran yazısı | `source.html` → `node i18n/extract.mjs` → `en.json` → `node i18n/build.mjs` |
| Yeni yöntem | `FORMS` + `ORD`, `FG`, `AREA_OF`, `LIB` → `tools/e2e/arayuz-test.py` |
| Forma satır | `formModels` → site `scripts/rehber_formlari_durus.py` yeniden çalışır |
| Yardım metni | `HELP`; “…” içindeki her ad ekranda bulunmalı, sınama denetler |
| Yeni sürüm | `desktop/package.json` ve kilit dosyası + `sw.js CACHE` + `RELEASE_NOTES.md` |

**Şöyle daha iyi olur:** `source.html` 4.600 satır. Yöntem tabloları ayrı bir dosyaya alınırsa sitedeki hesaplayan formlar da aynı tabloyu okuyabilir.

## 6. Yayın

- **Web:** `main`'e gönderim → Cloudflare. `.assetsignore` belgeleri, araçları ve `tests/` klasörünü dışarıda bırakır.
- **Windows:** Web içeriği değişince `desktop/package.json` sürümü artmak zorunda; artmazsa CI durur. `main`'e gelince kurulum dosyası kendiliğinden yayımlanır.
- **Önbellek:** `sw.js` içindeki ad değişmezse ziyaretçi eski sayfayı görür; CI denetler.

## 7. Testler ve ölçülmüş sayılar

| Kontrol | Ne sınar |
|---|---|
| `tools/e2e/arayuz-test.py` | 46 sınama, gerçek tarayıcı: yöntem seçimi, taşma, video tarama, yeniden ölçüm, dolu depo, yardım metni |
| `tablo-karsilastir.mjs` | REBA ve RULA tablolarının her hücresi, yayımlanmış tabloyla |
| `puan-karsilastir.mjs`, `yayimlanmis-ornekler.mjs` | REBA, RULA, NIOSH hesabı |
| `ortam-ve-ocra.mjs` | Gürültü (HSE L108), titreşim (AB rehberi), ısı (ISO 7243 Tablo A.1), OCRA (özgün form). Isıda denklem ile tablo 1,6 °C'ye kadar ayrılır; Duruş düşük olanı alır (karar 29 Aralık 2026). OCRA'da tam bir vakanın yayımlanmış puan dökümü bulunamadı, puanlar ve kurallar sınandı |
| `aci3b-kontrol.mjs`, `lux-kontrol.mjs` | 3B açılar, aydınlatma değerleri |
| `masaustu-test.cjs`, `masaustu-esit.mjs` | Windows uygulaması web ile aynı mı |
| `tests/ekran/` | Telefon ve bilgisayar düzeni, iki dil |

12 yayımlanmış örnekte REBA ve RULA aynı çıktı; NIOSH sınırları %2–4 daha düşük. Nedeni kılavuzun inç ve libre, Duruş'un santimetre ve kilo kullanması. 45 fotoğraflı kayıtta tam karelerin 45'i de yerinde kaldı.

**Örneklem (24 Aralık 2026, yerel, gerçek tarayıcı):**

| Adım | Beklenen | Gözlenen | Durum |
|---|---|---|---|
| Kayıtlar › Dışa aktar açıklaması, TR ve EN | Saha fotoğrafının küçük resmi söylenir | Aynı | Geçti |
| Yardımdaki 54 düğme ve alan adı | Hepsi ekranda bulunur | Aynı | Geçti |
| Fotoğraf deposu kapanışta dolar, fotoğraf eklenir | Fotoğraf listede görünür | Eski kodda görünmüyordu, yenide görünüyor | Geçti |
| Depo tamamen dolu, form kaydedilir | Kapanmayan uyarı, "Kaydedildi" yok | Aynı | Geçti |
| Telefondan aktarım dosyası bilgisayarda açılır | Tam boy fotoğraf geçer, kayıt çoğalmaz | Aynı | Geçti |

**Burada bir test daha yapalım:** Aynı on kareyi iki kişi ayrı ayrı işaretlesin, puan farkına bakılsın. Hesap doğru, ölçüm farkı bilinmiyor.

### Otomatik açı ne kadar şaşıyor? (28 Aralık 2026)

Gerçek fotoğrafta doğru açıyı bilmediğimiz için hatayı ölçemiyorduk. Tersinden gittik: insan modelini bilinen açıda pozladık, bilinen yönden
çizdik ve programa okuttuk (`tools/aci-sinavi/`). Kural 6 kişinin 432 karesinde yazıldı, hiç kullanılmamış 3 kişinin 216 karesinde sınandı.

| Açı | 20°'den büyük hata, eski | yeni |
|---|---|---|
| Gövde | %17 | %16 |
| Boyun | %23 | %17 |
| Dirsek | %32 | %25 |
| Bilek | %11 | %6 |
| Diz | %16 | %14 |
| Üst kol | %26 | %26 |

**Neden iki okuma var?** Model her eklemi hem resimde (2B) hem tahmini uzayda (3B) verir. Yandan bakışta 2B diz ve bilek için çok iyidir. Boyunda
kötüdür: kol öne uzanınca yakın omuz da öne gelir ve 2B bunu boyun eğilmesi sanır. Önden bakışta 2B gövdeyi az, 3B çok eğik gösterir; ikisinin
arası gerçeğe daha yakın çıkar. Dizde ortalama hata için 2B daha iyiydi, ama önden bakışta çok bükülü 41 dizin 21'ini düz gösteriyordu; riski kaçırmamak için
orada büyük olan alınır. `aciBirlestir` bu seçimi yapar.

**Denendi, alınmadı:**
- **Büyük model** (28 MB, orta boy 6 MB): gövdede biraz iyi (%13 yerine %12), boyunda çok kötü (20° üstü hata %22 yerine %57); iki kat yavaş.
- **Aynı kareyi birkaç kez ölçüp ortalamak:** hata küçülmedi. Hata rastgele değil, aynı yöne kayıyor. Ama iki ölçümün ayrışması yanlışı haber veriyor: gövdede 20°'den çok ayrılanların %58'i, 10°'den az ayrılanların %3'ü 20°'den fazla yanlıştı. Uyarı buradan geldi.
- **Videoda komşu karelerin ortancası:** 96 kısa dizide fark 0,3° oldu; taramayı 3–5 kat yavaşlatmaya değmez.

**Gerçek videoda da tutuyor mu? (29 Aralık 2026)** Stanford OpenCap'in açık sınama verisi: iki gerçek kişi, çömelme, kol kaldırma, yürüme;
aynı an birkaç telefondan çekilmiş, eklemler bu görüntülerin birleşiminden 3B hesaplanmış. 805 karede ortalama hata:

| Çekim yönü | Gövde, eski → yeni | Üst kol | Dirsek, eski → yeni | Diz, eski → yeni |
|---|---|---|---|---|
| Yandan | 5,0° → 4,3° | 7° | 9° → 8° | 8° → 9° |
| Çaprazdan | 4,6° → 5,2° | 12° | 17° → 9° | 9° → 9° |
| Önden | 7,8° → 5,2° | 16° | 6° → 8° | 12° → 12° |

**Gerçek video neyi değiştirdi?** Yalnız üretilmiş karelere bakınca diz için çizim (2B) seçilebilirdi. Gerçekte önden bakışta çizim, 30°'den çok
bükülü 275 dizin 219'unu düz gösterdi. Gövdede de yarı yarıya karışım çapraz çekimi kötüleştiriyordu; şimdi 3B'nin payı dik duruşta üçte iki, kişi
eğildikçe tama çıkıyor. Üretilmiş veri yön gösterir, son sözü gerçek veri söyler.

### Formül yetmeyince: küçük bir ağ (30 Aralık 2026)

Boyun, dönme ve yana eğilme noktalardan formülle hesaplanıyordu ve iyi çıkmıyordu. Nokta bulma modeli bu üçünde düzenli bir hata yapıyor: dönmeyi az
gösteriyor, boynu çekim yönüne göre kaydırıyor. Düzenli hata öğrenilebilir. 30 üretilmiş insan modeli, açıları bilinen yaklaşık 4.600 karede çizildi;
63 sayı alan (21 noktanın kalçaya göre yeri), 32 ara düğümlü bir ağ bu üç açıyı bulmayı öğrendi. Ağ 10 KB'dir ve cihazda çalışır.

| Ölçü (eğitimde olmayan 9 kişi) | Formül | Ağ |
|---|---|---|
| Boyun, ortalama hata | 11,3° | 8,3° |
| Boyun, RULA basamağı doğru | %58 | %65 |
| Dönme (15° ve üstü): yakalanan / boşuna sorulan | %12 / %2 | %39 / %3 (iki ağın ortası) |
| Yana eğilme (10° ve üstü): yakalanan / boşuna sorulan | %26 / %9 | %57 / %4 |
| Gerçek video, dik duran kişide boyun 10°'nin üstünde | %81 ve %2 (iki kişi) | %14 ve %2 |

- **Neden gövde, kol ve dizde kullanılmıyor?** Üretilmiş karede iyi, gerçek videoda kötü çıktı (gövde 5,0° → 8–9°). Yalnız iki sınavı da geçen açılar alındı.
- **Ağ neden ayrıca "açıldı"?** Hatayı küçültmek için uçları ortaya çekiyordu: dik boynu eğik, çok eğiği az gösteriyordu. Eğitim kişilerinden bulunan katsayıyla yarı yarıya geri açıldı.
- **Denenip alınmayan:** kişinin dik karesini sıfır saymak. Hata 8,6°'den 12,1°'ye çıktı; tek karenin rastgele hatası öteki karelere taşınıyor.

**Gerçek kişilerle sınama (29 Aralık 2026).** Üretilmiş karede iyi görünen kural gerçek kişide yanılabilir. YouTube'da oynatılan 23 egzersiz, fizyoterapi ve
döner platform videosunun 81 karesi ölçüldü; kareler gözle "dönük, eğik, düz" diye ayrıldı, videolar indirilmedi, kareler saklanmadı.

| Gerçek kişi | Yayındaki 2.0.25 | İlk taslak (yalnız ağ) | İkinci ağla son hâli |
|---|---|---|---|
| Dik duran boyun 10°'nin üstünde okunuyor | 36/61 | 17/61 | 17/61 |
| Dönük olan soruluyor | 10/16 | 11/16 | 10/16 |
| Düz duran boşuna "dönük" soruluyor | 1/50 | 10/50 | 1/50 |
| Yana eğik olan soruluyor | 10/10 | 10/10 | 9/10 |
| Dik duran boşuna "eğik" soruluyor | 3/70 | 6/70 | 3/70 (üçüncü ağla 2/70) |

- **Bulunan hata:** ağ, arkadan görünen düz duran kişiyi dönük sanıyordu. Çözüm ikinci ağ (aşağıda) ve arkadan görünende daha yüksek eşik (20°) oldu.
- **Sınır:** gerçek karelerin açısı ölçülü değil, gözle ayrıldı; dönmeler belirgindi. Hafif dönmenin çoğu hâlâ görülmüyor.

**Gerçek kişilerle eğitim (30 Aralık 2026).** Gerçek kişinin açısını bilmek için aynı duruşu birden çok yönden görmek yeter: önden bakış sağ-solu, yandan
bakış derinliği verir; kemik boyları sabit tutulup üç boyutlu duruş çözülür.

- **Kaynak:** önden ve yandan aynı anı gösteren golf vuruşu videoları (23 oyuncu, 157 an) ve döner platformda aynı duruşta dönen bir kişi (5 duruş, 80 kare).
  Yayınlandıkları sayfada oynatılıp duraklatıldı; video indirilmedi, kareler ölçümden sonra silindi, ağda yalnız eğitilmiş katsayılar kaldı.
- **Doğru cevabın denetimi:** aynı kare aynalanarak iki kez çözüldü, 6–8°'den çok ayrılan anlar atıldı. Dönmede 157 anın 97'si kaldı.
- **Sınama:** oyuncular beşe bölündü, her grup kendisini görmeyen ağla ölçüldü.

| Eğitime girmeyen oyuncular | Formül | İlk ağ | İki ağın ortası |
|---|---|---|---|
| Yana eğilme hatası, önden | 11,7° | 10,4° | 7,5° |
| Yana eğilme hatası, yandan ve arkadan | 7,8° | 6,5° | 5,7° |
| Dönme hatası, önden | 9,4° | 7,0° | 6,8° |
| Dönme hatası, yandan ve arkadan | 10,4° | 7,7° | 6,9° |

- **Boyun neden bu veriyle eğitilmedi?** Dik duran kişide bile "gerçek" boyun 14–24° çıktı: nokta modelinin kulak ve omuz yeri iki yönde de aynı tarafa
  kayık. Kayık cetvelle eğitilen ağ kaymayı öğrenir. Boyun eski ağda kaldı.
- **Neden yalnız yeni ağ değil?** Golfte daha iyiydi ama öteki videolarda dik duranı daha sık eğik saydı. İki ağın ortası üç sınavda da dengeli kaldı.
- **Sınır:** döner platformda tek kişi var; arkadan görünümün başka kişilerde düzeldiği kanıtlanmadı. İki yön videolarında vuruşlar elle eşlenmiş, birkaç derece kayabilir.

### Beş kamerayla ölçülmüş kaldırma işi: SyncMMH (29 Aralık 2026)

Golf ve döner platform az kişiydi ve iş değildi. SyncMMH (Jung ve Xu, NC State, 2026; CC BY 4.0; github.com/s2h22/SyncMMH) 24 kişiyi raftan kutu alıp koyarken beş yönden çekmiş; açık
olarak yalnız vücut noktaları veriliyor, video ve işaretleyici verisi yok. Doğru cevabı bu yüzden kendimiz hesapladık.

1. **Kameraları bulmak.** Kameraların yeri yayımlanmamış. Aynı anın beş görüntüsünden kamera yerleri ve noktalar birlikte çözüldü. İyi kişilerde noktalar
   4–6 pikselle tutuyor (omuzda yaklaşık 2 cm). Tutmayan kayıtlar atıldı; 24 kişiden 19'u kaldı.
2. **Çöpü ayıklamak.** Kişi rafın arkasında kalınca model iskeleti rafa oturtuyor (bilek kalçanın üstünde). Böyle kareler elendi.
3. **Kendini sınamayan cevap.** Bir kameranın karesinin doğru cevabı öteki kameralardan hesaplandı; yoksa ağ kendi hatasını doğru sanırdı.
4. **Kişiler ayrı.** Kişiler beşe bölündü, her grup kendisini görmeyen ağla ölçüldü.

İki ağ çıktı: `EK_AG3` (dönme ve yana eğilme; öteki iki ağla ortalaması alınır) ve `DZ_AG` (gövde, dirsek ve dizdeki kaymayı kestirir, yarısı uygulanır).

| Ortalama hata, önce → sonra | SyncMMH, arkadan | SyncMMH, yandan | Üretilmiş kare | OpenCap (eğitimde yok) |
|---|---|---|---|---|
| Gövde | 7,2° → 5,4° | 3,5° → 3,1° | 9,5° → 8,0° | 5,0° → 4,7° |
| Dirsek | 24,6° → 18,6° | 24,0° → 18,7° | 16,6° → 15,1° | 8,3° → 5,8° |
| Diz (yalnız önden bakışta uygulanır) | 7,0° → 6,2° | uygulanmaz | 11,6° → 10,7° | 10,9° → 10,2° |

- **Neden yarısı?** Tamı uygulanınca SyncMMH'de daha iyi, OpenCap'te gövde kötüydü. Bir veriye fazla uymak, öteki kişide zarar demektir.
- **Neden üst kol yok?** SyncMMH'de 20°'den 13°'ye iniyordu ama OpenCap'te yandan 7°'den 10°'ye çıkardı. Kaldırma işinde kol hep kutuya uzanıyor; ağ o alışkanlığı öğreniyor.
- **Dirsekteki büyük sayı:** raf ve kutu eli kapatıyor; bu hatanın bir bölümü doğru cevabın kendi belirsizliğidir.
- **Dönme:** eğitime girmeyen golf oyuncularında önden yana eğilme hatası 7,5° → 6,6°. Kaldırma yapanlarda ayak da döndüğünden 15° üstü dönme azdır; gerçek
  videoda yakalanan dönme sayısı değişmedi (16'da 10).
- **Sınır:** doğru cevap da aynı nokta modelinin beş yönünden geliyor; modelin her yönde aynı yaptığı hatayı göremez. Bunun için işaretleyici verisi gerekir.
  Diz için "yalnız önden" kuralı OpenCap'e bakılarak seçildi, o satır bu yüzden biraz iyimserdir.

### Çekim bilgisi neden fotoğraftan önce? (29 Aralık 2026, 2.0.28)

Program "kişi önden görünüyor" uyarısını fotoğraf açıldıktan sonra veriyordu. O sırada kullanıcı çoğu kez sahadan ayrılmıştır, yeniden çekemez. Bilgi artık "Kareyi seç" ekranında
ve saha kaydında, düğmelerin üstünde duruyor. Üç resim aynı kişi ve aynı duruştur; yalnız kamera ya da engel değişir. Programın bu üç resmi okuması:

| Resim | Üst kol | Diz | Ne oluyor |
|---|---|---|---|
| Yandan | 39° | 30° | Karşılaştırmanın temeli |
| Önden | 11° | 22° | Kol neredeyse sarkıyor görünüyor |
| Önü kapalı | 44° | okunamadı | Bacak düz sayılıyordu, uyarı yoktu |

- **Üçüncü resim bir hatayı ortaya çıkardı:** eksik açı listesi dizi bilerek dışarıda bırakıyordu; diz bulunamayınca bacak sessizce düz sayılıyordu. `dizYok` artık REBA ve OWAS'ta, ayakta duran
  kişide ekranda ve raporda söyler. RULA diz açısını kullanmaz; oturan, diz çöken ve yürüyen kişide de sorulmaz.
- **Neden gerçek fotoğraf değil?** Aynı anı iki yönden gösteren, yüzü açık olmayan ve yayımlama izni belli bir fotoğraf yoktu. Resimler Microsoft Rocketbox (MIT) kişisiyle üretildi; toplam 16 KB,
  çevrimdışı da görünür.

### Kullanıcı düzeltince açı neden bozuluyordu? (29 Aralık 2026, 2.0.27)

Kullanıcı noktayı taşıyınca o noktaya bağlı açılar yalnız çizimden okunuyordu. Yandan bu doğrudur. Önden ise çizimde derinlik yoktur: kameraya uzanan kol
aşağı sarkıyor görünür. Yani düzelten kullanıcı, dokunmayandan kötü sonuç alıyordu. Bir karede üç piksellik düzeltme üst kolu 38°'den −62°'ye, boynu 34°'den 100°'ye götürdü.

**Çözüm:** modelin üç boyutlu noktaları kayıtta kalır (`w3`, yaklaşık 400 karakter). Taşınan noktanın sağ-sol ve yukarı-aşağı yeri kullanıcının koyduğu yerden, derinliği
modelden alınır, açı yeniden hesaplanır (`w3Aci`). Diz ve bilekte çizim daha iyi çıktığı için onlar çizimden okunur.

| Bütün noktalar doğru yere konunca, ortalama hata | Dokunulmadan | Eski yöntem | Yeni yöntem |
|---|---|---|---|
| Önden (474 kare): gövde / boyun / üst kol / dirsek | 12 / 9 / 24 / 18° | 24 / 34 / 50 / 25° | 11 / 10 / 21 / 16° |
| Çaprazdan (163) | 5 / 7 / 14 / 12° | 8 / 16 / 13 / 12° | 4 / 7 / 9 / 11° |
| Yandan (193) | 4 / 7 / 11 / 12° | 5 / 8 / 7 / 8° | 3 / 6 / 7 / 8° |
| REBA risk düzeyi doğru (830 kare) | %68 | %54 | %65 |
| RULA risk düzeyi doğru (830 kare) | %86 | %82 | %90 |

Üretilmiş, açısı bilinen kareler; noktanın elle konması 1 cm rastgele kaymayla benzetildi.

- **REBA neden düzeltmeyle iyileşmiyor?** Nokta düzelince birkaç derece kazanılıyor, ama REBA'nın eşikleri (5°, 20°) dar; kazanç risk düzeyine yansımıyor. Bu yüzden ekran artık bütün
  noktaları kontrol ettirmiyor, yalnız açıkça yanlış duranı düzelttiriyor.
- **Neden daha önce yakalanmadı?** Otomatik okuma ve çizim ayrı ayrı sınanmıştı; "kullanıcı düzelttikten sonra daha mı iyi?" sorusu hiç sorulmamıştı.

**Denenip alınmayanlar (hiçbiri kullanıcıdan iş istemiyordu ya da az istiyordu):**

- **Videoda yalnız yandan kareleri kullanmak:** 216 kayıtta en kötü an çoğu kez kişi dönükken oluyor ve kaçıyor; en büyük üst kol açısındaki hata 18°'den 41°'ye çıktı.
- **En riskli anı komşu karelerle doğrulatmak:** 407 kayıtta seçilen karenin üst kol hatası 22,9°'den 20,6°'ye indi, gövdede fark yok; taramayı uzatmaya değmedi.
- **"Puanı değiştirebilecek noktaya önce bak" demek:** gösterilen noktayı düzeltmek, aynı sayıda rastgele noktayı düzeltmekten iyi çıkmadı.
- **İki yönden çekilen iki fotoğraf:** noktalar elle konunca çok daha doğru (üst kol 4–7°), ama sahada kimse uğraşmaz. Kod `hassas-olcum` dalında duruyor.

**Üst kolda yana yakın çekim:** omuz genişliğinin görünen payı 0,25–0,5 arasındaysa 2B ile 3B'nin ortası alınır: OpenCap 8,2° → 4,7°, üretilmiş kare 13,1° → 11,1°, SyncMMH 15,4° → 14,2°.

**İşyerinde doğruluk:** açık bir işyeri verisi bulunamadı. Yerine kullanıcının kendi düzeltmesi ölçü oldu: nokta bulununca açılar kayda yazılır (`oto`), nokta
taşınınca fark hesaplanır. Yalnız düzeltilen açı sayılır, dokunulmayan kare "doğru" sayılmaz; bu yüzden sayı bütün karelerin ortalama hatası değildir.

### İki fotoğraf çeksek daha mı doğru olur? (29 Aralık 2026)

Akla yatkın görünüyordu: kol ve gövde yandan, dönme ve yana eğilme önden okunsun. Kodu yazmadan ölçtük. Açısı bilinen 595 karede, gerçek
açılarla ve gerçek eklerle hesaplanan REBA puanından ortalama fark (yük 0, dönmeyi kullanıcı işaretliyor):

| Kare | Kuralın yazıldığı 3 kişi | Başka 3 kişi |
|---|---|---|
| Yalnız yandan | 1,14 | 0,79 |
| Yandan + önden | 1,12 | 0,79 |
| Yalnız önden | 1,42 | 1,38 |
| Yalnız çaprazdan | 1,43 | 1,35 |

**Karar:** ikinci fotoğraf eklenmedi; kullanıcıya iş çıkarıyor, puanı iyileştirmiyor. Asıl kayıp önden ve çaprazdan çekimde ve hata çoğunlukla
düşük yönde. Bu yüzden özellik yerine uyarı kondu.

**Ölçerken çıkan hata (2.0.26'da ağ bunun yerini aldı):** "Gövde yana eğik görünüyor" sorusu 3B okumaya dayanıyordu. Bu okuma eğik kişilerin yandan %18'ini, önden %8'ini
yakalıyordu, düz duranların %5–17'sinde de boşuna soruyordu. Önden karede omuz ve kalça çizgisinin resimdeki farkı çok daha iyi çıktı (gövde
eğilmesi 30°'den az iken 98 eğik kişinin 58'i; düz duran 91 kişinin 20'si; gerçek videoda %0–4). Dönme hiçbir yönde iyi okunmuyor.

**YouTube'daki depo görüntüleri:** 10 iş güvenliği videosunun kapak karesinde kişi ve eklemler hepsinde yerine oturdu (gözle bakıldı; doğru açı
bilinmediği için ölçüm sayılmaz, bazıları yapay zekâ üretimi olabilir). Önden eğilmiş iki kişide çizim gövdeyi yanlış okuyordu; program 3B'yi aldı ve
"açı kesin değil" diye uyardı.

**Referansa da güvenme, sına:** ilk karşılaştırmada dik duran kişi 9° geriye yatık görünüyordu. Zemin düzdü; fark, kalçanın tanımından geliyordu
(resimdeki kalça noktası ile anatomik kalça eklemi). Anatomik olan esas alınınca kazanç küçüldü ve kural yeniden yazıldı.

**Hangi yönden çekmeli?** Yandan; özellikle kol açısı için. **Sınırları:** iki kişi, laboratuvar; karşılaştırılan değer işaretleyicili hareket
yakalama değil, çok kameralı hesap (onun da birkaç derece hatası var). Boyun ve bilek bu veride ölçülemedi. Video depoya konmadı, lisansı belirtilmemiş.

### Sorun giderme

| Belirti | Olası neden | Ne yap |
|---|---|---|
| Video açılmıyor | HEVC/H.265 | MP4 (H.264) yap ya da telefonda "En uyumlu" seç |
| Açı kısa çıkıyor | Kişi yandan görünmüyor | Yandan çek ya da "yandan görünmüyor" işaretle |
| "SAKLANMADI" uyarısı | Depo dolu | Yedeği indir, eski kayıtları sil |
| Noktalar otomatik bulunmuyor | Model dosyası inmedi | İnternetle bir kez aç; ya da elle işaretle |
| Kamera yerine galeri açılıyor | Sohbet uygulamasının içindeki tarayıcı | Sayfayı Chrome ya da Safari'de aç |

## 8. Sınırlar

- Poz tahmini yardımcıdır. Puanlar ergonomi uzmanınca doğrulanmadı.
- Kayıt tek cihazdadır.
- Otomatik açı iki kişinin gerçek videosunda ölçüldü; işyerinde ve uzman ölçümüyle karşılaştırılmadı. En zayıf açı, önden bakışta üst kol.
- Sonuç karar desteğidir; İSG uzmanının değerlendirmesinin yerine geçmez.

## 9. Sorular ve cevaplar

Cevaplar örnektir; söylemeden önce kendi deneyimine göre düzelt. Daha fazlası [MULAKAT.md](MULAKAT.md)'de.

- **"Neden yöntemi kullanıcıya bırakmadın?"** Bıraktığımızda yanlış iş öne geçti: 126 olması gereken risk 540 göründü.
- **"Ayakta paketlemede neden RULA?"** RULA yalnız oturan için değildir. Yer sabit, yük az, zorlanan kol ve bilek.
- **"Mobil uygulama neden yok?"** Aynı sayfa telefonda dar düzenle açılıyor. Ayrı uygulama ikinci bir kod demek.
- **"1000 kişi aynı anda kullansa?"** Site yalnız dosya sunar; hesap herkesin kendi cihazında.
- **"Hiç yanlış puan verdin mi?"** Evet. RULA Tablo A'da bir hücre yanlış yazılmıştı; belirli bir duruşta puan bir eksik çıkıyordu. Bağımsız denetim o sütunu denemiyordu. Hücre düzeldi, denetim genişledi, eski kayıtlar açılışta yeniden hesaplanıyor.
- **"Sadeleştirirken bir şey bozdun mu?"** Yer adı alanını son adıma taşıyınca yeni kullanıcı video taramayı başlatamadı. Bizde eski kayıt olduğu için görmedik. Şimdi ana akışlar boş tarayıcıda sınanıyor.
- **"BAuA'nın formunu mu kopyaladın?"** Hayır. Puanlar yayımlanmış yöntemden, çizim ve düzen bize ait. Formda resmî belge olmadığı yazıyor.
- **"En zayıf yanı?"** Ölçüm farkı. Hesabı 20.000 rastgele duruşla sınadık, iki kişinin aynı kareyi nasıl işaretlediğini sınamadık.

<details><summary>Senaryo REBA'yı 6'ya düşürdü. Raporda "iyileşme" yazabilir miyim?</summary>
Hayır, tahmin olarak yazılır. İyileşme, aynı istasyon ve yöntemle sahada yeniden ölçülünce yazılır.
</details>
<details><summary>Bilgisayarını değiştiriyorsun, saha fotoğrafların ne olacak?</summary>
Yedekte yalnız küçük resimleri var. Tam boyları için telefondaki "Bilgisayara aktar" dosyasını kullan.
</details>
<details><summary>Web değişti, masaüstü sürümünü artırmadın. Ne olur?</summary>
CI durur; iki sürüm farklılaşmadan yayına çıkamaz.
</details>

**Bozarak öğren (yerel kopyada).** `source.html`'de yardım metnine “JSON kopyala” yaz, derle, `python3 tools/e2e/arayuz-test.py` koş. Yardım sınaması "olmayan: ['JSON kopyala']" der. Geri al.

**5 dakikalık anlatım:** Örnek kareyi aç → noktaları göster, birini kaydır → REBA 10 ve dökümü → Önlemi dene: 6 → formu PDF indir → "görüntü bu cihazdan çıkmadı".

## 10. Kavram sözlüğü

| Terim | Anlamı |
|---|---|
| REBA / RULA / OWAS | Bütün vücut / kol, boyun ağırlıklı / çok sayıda duruş için puanlama |
| NIOSH | Elle kaldırmada önerilen ağırlık sınırı |
| Fine-Kinney | Risk = olasılık × frekans × şiddet |
| Poz tahmini | Görüntüde omuz, dirsek, kalça gibi noktaları bulma |
| localStorage | Tarayıcının küçük çekmecesi |
| IndexedDB | Tarayıcının büyük deposu |
| Skor A / Skor B | REBA'da gövde-boyun-bacak ve kol tarafının ara puanları |
| Hesap dökümü | Sonuca hangi satırdan gelindiğini gösteren liste |
| Service worker (`sw.js`) | Sayfayı internetsiz açan önbellek görevlisi |
| Electron | Web sayfasını Windows programı gibi açan kabuk |

## 11. Değişiklik günlüğü

| Tarih | Ne oldu |
|---|---|
| 2026-12-28 | Rakip karşılaştırması (ViveLab, Ergo Assess, ErgoRisk): tarama oynatıcının üstüne alındı, bitince en kötü kare tek dokunuşla açılıyor (sıradaki sürüm) |
| 2026-12-24 | REBA ve RULA tabloları yayımlanmış tablolarla hücre hücre karşılaştırılıyor (sürüm değişmedi, fark çıkmadı) |
| 2026-12-25 | 2.0.20: duruş kayıtlarının küçük resimleri de IndexedDB'de; masaüstünde vazgeçilen yedek alınmış sayılmıyor |
| 2026-12-25 | 2.0.19: iş türü olmayan eski kayıtta üç yöntemin puanı yerine "İş türünü seç" (`isTuruYok`, `results`) |
| 2026-12-24 | 2.0.18: masaüstü yeni sürümü her açılışta değil haftada bir denetler (`DENETIM_GUN`) |
| 2026-12-24 | 2.0.17: yedek açıklaması ve yardım gerçeğe uydu, fotoğraf deposu dolunca fotoğraf kaybolmuyor; bu belge yazıldı |
| 2026-12-23 | 2.0.15–2.0.16: RULA Tablo A hücresi, dolu depoda sessiz kayıp |
| 2026-12-22 | 2.0.13–2.0.14: İngilizce yüzde, ekran kartsız bilgisayarda otomatik bulma, ortak çatı |
| 2026-12-21 | 2.0.12: açılışta kayma yok |
