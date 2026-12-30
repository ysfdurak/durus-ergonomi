# Duruş — Ergonomi Analiz Merkezi

*English: [README.en.md](README.en.md)*

**Bir iş istasyonunu videodan, fotoğraftan ya da ölçümden ergonomik olarak değerlendiren uygulama. Türkçe ve İngilizce; tarayıcıda ya da Windows masaüstü uygulaması olarak çalışır. Hesap yok.**

| | Üç kullanım yolu |
|---|---|
| **1. Dene** | [durus.ysfdurak.com](https://durus.ysfdurak.com/) adresini aç: kurulum yok, hesap yok. Hazır örnekle başla: **[OWAS örneği](https://durus.ysfdurak.com/#ornek-owas)** · **[RULA örneği](https://durus.ysfdurak.com/#ornek-rula)** · **[REBA örneği](https://durus.ysfdurak.com/#ornek-reba)**. Kendi fotoğrafınla: **[OWAS](https://durus.ysfdurak.com/#yontem-owas)** · **[RULA](https://durus.ysfdurak.com/#yontem-rula)** · **[REBA](https://durus.ysfdurak.com/#yontem-reba)**. Öteki yöntemlerin bağlantıları bu sayfada, "Hangi yöntem nerede?" tablosunda. ([English](https://durus.ysfdurak.com/en/)) |
| **2. Kendi bilgisayarında çalıştır** | Hangisini kullanabiliyorsan; ikisi aynı işi yapar ve aynı yedek dosyasını açar. **Tarayıcı uygulaması:** aynı adresi Chrome ya da Edge'de aç, **Yükle**'yi seç (adres çubuğundaki simge ya da menü → *Yükle*). Kendi penceresinde açılır, internetsiz de çalışır (otomatik nokta bulma, internet varken bir kez kullanıldıktan sonra), yönetici izni istemez. **Windows programı:** [Sürümler](https://github.com/ysfdurak/durus-ergonomi/releases/latest) sayfasından `Durus-…-kurulum.exe` (kurulumlu) ya da `Durus-…-tasinabilir.exe` (kurulumsuz); internet gerekmez. Program imzasız olduğu için Windows ilk açılışta "Tanınmayan yayımcı" uyarısı verir: **Ek bilgi → Yine de çalıştır**. Önce dosyayı `SHA256SUMS.txt` ile doğrulayabilirsin ([nasıl](KURULUM.md)). Görüntüler ve kayıtlar iki sürümde de cihazından çıkmaz. |
| **3. Kurumda kur** | Tek bilgisayar, Intune/SCCM/GPO ile dağıtım ve BT bilgi tablosu: [KURULUM.md](KURULUM.md). |

Windows programı tarayıcı sürümünün dosyalarını birebir taşır; her değişiklikte `tools/masaustu-esit.mjs` ikisinin aynı olduğunu denetler.

> **English:** Duruş is an ergonomic risk analysis app (REBA, RULA, OWAS, QEC, NIOSH lifting equation, KIM, Liberty Mutual, OCRA, ROSA, Nordic questionnaire and more) with Excel/PDF reports. **Three ways to use it:** (1) *Try it* at [durus.ysfdurak.com/en/](https://durus.ysfdurak.com/en/), nothing to install; (2) *Run it on your own computer*, whichever you can use: install it from the browser (Chrome or Edge → *Install*; works offline, automatic joint detection after it has been used once online; no administrator rights) or download the Windows program from [Releases](https://github.com/ysfdurak/durus-ergonomi/releases/latest) (unsigned, so Windows shows an "unrecognised publisher" notice: *More info → Run anyway*; verify the file with `SHA256SUMS.txt` first). Both do the same work and open the same backup file; (3) *Deploy it in your organisation*: [KURULUM.md](KURULUM.md). Images and records stay on your device.

![Duruş analizi: gerçek bir depo videosunda koliyi yerden alan çalışanın eklemleri otomatik bulunmuş; gövde 73°; 12 kg yük ve tekrarla REBA 10](docs/ekran/durus-analizi.webp)

<sub>Ekrandaki kare gerçek bir depo videosundan (Pexels, Pexels Lisansı; yüzler bulanıklaştırıldı).</sub>


**Kurumda kullanacaksan:** Çalışanların kişisel verisi işlenir. KVKK notları, çalışan duyurusu ve (video projelerinde) çekim öncesi onay şablonu: [docs/KVKK_VE_CALISAN_BILGILENDIRME.md](docs/KVKK_VE_CALISAN_BILGILENDIRME.md).

## Hangi yöntem nerede?

| Yöntem (tıklayınca programda açılır) | Açılış ekranından yol |
|---|---|
| **[OWAS](https://durus.ysfdurak.com/#yontem-owas)** | *Çalışma duruşu* → *Çok sayıda duruş* → fotoğraf ya da video |
| **[RULA](https://durus.ysfdurak.com/#yontem-rula)** | *Çalışma duruşu* → *Oturarak* ya da *Ayakta, sabit istasyon* → fotoğraf ya da video |
| **[REBA](https://durus.ysfdurak.com/#yontem-reba)** | *Çalışma duruşu* → öteki iş türleri → fotoğraf ya da video |
| **[NIOSH](https://durus.ysfdurak.com/#yontem-niosh)** | *Kaldırılabilir ağırlık sınırı* |
| **KIM (BAuA):** [kaldırma, taşıma](https://durus.ysfdurak.com/#yontem-kim19) · [itme, çekme](https://durus.ysfdurak.com/#yontem-kimpp) | *Kaldırma, tutma, taşıma* ya da *İtme, çekme* |
| **[OCRA](https://durus.ysfdurak.com/#yontem-ocra)** | *Tekrarlı el işi* |
| [LiFFT](https://durus.ysfdurak.com/#yontem-lifft) · [DUET](https://durus.ysfdurak.com/#yontem-duet) · [Revize Strain Index](https://durus.ysfdurak.com/#yontem-rsi) · [HAL](https://durus.ysfdurak.com/#yontem-hal) | *Diğer yöntemler* → *Uzman yöntemlerini göster* |
| [QEC](https://durus.ysfdurak.com/#yontem-qec) · [ROSA](https://durus.ysfdurak.com/#yontem-rosa) · [Nordik anket](https://durus.ysfdurak.com/#yontem-nmq) · [Liberty Mutual](https://durus.ysfdurak.com/#yontem-lmm) · [gürültü](https://durus.ysfdurak.com/#yontem-noise) · [titreşim](https://durus.ysfdurak.com/#yontem-vib) · [ısı](https://durus.ysfdurak.com/#yontem-heat) · [aydınlatma](https://durus.ysfdurak.com/#yontem-light) | *Diğer yöntemler* |

Açılar elindeyse fotoğraf gerekmez: iş türünü seçtikten sonra *Açıları elle gir*.

## Neler var?
- **En yaygın yöntemler tek yerde:** REBA, RULA, OWAS, QEC (Quick Exposure Check — sırt, omuz-kol, el-bilek ve boyun için hızlı tüm vücut taraması), NIOSH kaldırma denklemi, KIM kaldırma-tutma-taşıma ve KIM itme-çekme (BAuA), Liberty Mutual (Snook) itme-çekme-taşıma, OCRA kontrol listesi, ROSA (ofis) ve Nordik kas-iskelet anketi.
- **Çalışma yüksekliği ve ortam ölçümü:** Masa ya da tezgâh yüksekliği; gürültü, titreşim, ısı stresi (WBGT) ve aydınlatma.
- **Uzman yöntemleri:** Revize Strain Index, ACGIH el aktivite düzeyi (HAL), DUET ve LiFFT; listede kapalı gelir.
- **Duruş analizi:** Video ya da fotoğraftan kare seç; eklemleri **otomatik bul** (MediaPipe Pose, görüntü cihazdan çıkmaz) ya da elle işaretle. Açılar hesaplanır, önce iş türü seçilir, kare işe uyan yöntemle puanlanır (oturarak ya da sabit istasyon → RULA, hareketli iş ve kaldırma → REBA, çok sayıda duruş → OWAS). Görüntü yoksa açılar elle girilebilir. Mesafe ölçümü (kalibrasyon) var.
- **Nokta düzeltmesinin etkisi:** Bir noktayı sürükleyip bırakınca hangi açının (ör. Bilek 21° → 6°) ve hangi puanın (ör. REBA 5 → 4) değiştiği gösterilir; "Geri al" noktayı eski yerine koyar. **Belirsiz nokta örneği** elin koli arkasında kaldığı bir karede bunu denetir: nokta yerinin sonucu değiştirip değiştirmediği görülür.
- **Rehber ve yorum desteği:** Hangi sonucun kullanılacağı, sınıra yakın açılar, girilmemiş yük ve yandan görünmeyen durumlar için uyarılar; kılavuzda sonuçların sınırları ile mevzuat ve sorumluluk bölümleri.
- **Rehber:** İşte olan durumlara (yük kaldırma, tekrarlı el işi, gürültü gibi) dokunulur; her biri için bir yöntem ve nedeni önerilir.
- **Saha modu:** Sahada fotoğraf çek ya da videodan kare al, tehlikeleri işaretle; analizi masaya dönünce yap.
- **İstasyonlar ve önlemler:** İşyeri, istasyon ve görev yapısı; Fine-Kinney ya da 5×5 matrisle risk değerlendirme tablosu; önlem takibi ve önlem sonrası yeniden ölçüm.
- **Önce–sonra bağı:** Yeniden ölçüm önleme bağlanır: aynı istasyon, görev ve yöntem; aynı tutulan koşullar, önce ve sonra fotoğrafı, yeniden ölçüm tarihi. Kart ve raporlar “tahmini senaryo (ölçüm değil)” ile “sahada yeniden ölçülen iyileşme”yi ayrı etiketler ([ayrıntı](docs/GELISTIRME.md#önce–sonra-bağı-kasım-2026)).
- **Videoyu otomatik tara:** Videonun tamamından belirli aralıklarla kare alıp noktaları otomatik bulur, her kareyi göreve kaydeder; vardiyadaki yüksek riskli süre payı ve zaman grafiği bu karelerden çıkar. Tarama bitince en kötü kare tek dokunuşla açılır.
- **Senaryo dene:** Mevcut durumu sabitleyip değerleri değiştir (ör. yük 25 → 15 kg); sonuçlar yan yana karşılaştırılır, beğenilen senaryo tek tıkla önleme dönüşür ve yeniden ölçümde beklenenle karşılaştırılır.
- **Vücut bölgeleri:** Her görevin boyun, sırt-bel, omuz, dirsek, el-bilek ve bacak bölgelerini ne düzeyde zorladığı vücut figürü ve tabloyla.
- **Raporlar ve yedek:** Excel (tüm kayıtlar, görev raporu, tek kayıt değerlendirme formu; vücut bölgeleri sayfası), PDF rapor (aynı bölümlerle; önlem planında senaryoda beklenen sonuç); yedek alınmadıysa başlangıçta hatırlatma; tüm kayıtları tek .json dosyasına indirip başka cihazda geri yükleme.

| Başlangıç | Formlar (NIOSH) | Rehber |
|---|---|---|
| ![](docs/ekran/baslangic.webp) | ![](docs/ekran/formlar-niosh.webp) | ![](docs/ekran/rehber.webp) |

- **İki dil:** Türkçe ve İngilizce; sağ üstteki düğmeyle geçilir, seçim hatırlanır. Tarayıcı dili Türkçe olmayan ziyaretçi ilk girişte İngilizce sürüme yönlendirilir. İki dil aynı kayıtları kullanır.

## Ne kadar sınandı?
- **Puan hesabı:** REBA ve RULA tabloları yayımlanmış tablolarla göz göz karşılaştırıldı; REBA, RULA ve NIOSH için yayımlanmış 12 çözümlü örnek her değişiklikte yeniden hesaplanır. OWAS'ta yayımlanmış 252 kodun eylem sınıfı aynı çıktı.
- **Fotoğraftan okunan açı:** Stanford OpenCap'in açık verisindeki iki kişinin 805 karesi, birkaç kamerayla hesaplanan açılarla karşılaştırıldı. Ortalama fark gövdede 5°, dirsekte 6°, dizde 10°; üst kolda yandan çekimde 5°, önden çekimde 16°. Yandan kareler iki kişiden yalnız birine ait; bu yüzden sonuç ilk kanıttır.
- **Henüz yapılmadı:** işyeri görüntülerinde uzman ya da laboratuvar ölçümüyle karşılaştırma; boyun ve bileğin gerçek videoda sınanması. Dönme ve tek bacak kendiliğinden puana girmez, kullanıcı işaretler.

## Nasıl çalışıyor?
- Tek bir HTML dosyası; sunucu yok. Hesaplar tarayıcıda yapılır.
- Düzenlenen tek kaynak `tools/i18n/source.html` (Türkçe). İngilizce sürüm ve yayındaki `index.html` bu kaynaktan üretilir (ayrıntı: [docs/GELISTIRME.md](docs/GELISTIRME.md)).
- Kayıtlar yalnızca kullanıcının tarayıcısında saklanır (localStorage, fotoğraf ve kareler için IndexedDB). Video ve fotoğraflar hiçbir sunucuya gönderilmez.
- **Dış bağlantı yok:** ExcelJS, pdfmake, MediaPipe Pose (otomatik nokta bulma) ve IBM Plex yazı tipleri depodaki `lib/` klasöründen gelir; CDN'e ya da Google Fonts'a istek gitmez. Sayfadaki güvenlik kuralı (CSP, `connect-src 'self'`) başka adrese bağlantıyı tarayıcı düzeyinde engeller. `lib/` klasörünü `node tools/kutuphaneler.mjs` üretir (sürümler `desktop/package.json`'da sabit); lisans bildirimleri `lib/lisanslar/`.
- **İnternetsiz çalışma:** Web sürümü ilk açılıştan sonra internet olmadan da açılır (`sw.js`). Otomatik nokta bulma dosyaları (~25 MB) ilk kullanımda indirilir, sonra internetsiz de çalışır.
- Sonuçlar karar desteği içindir; bir iş güvenliği uzmanının ya da işyeri hekiminin değerlendirmesinin yerine geçmez.

## Yayın
- Canlı adres **durus.ysfdurak.com**: Cloudflare Workers, `main` dalına her gönderimde otomatik yayın (ayarlar `wrangler.jsonc`, yayın dışı dosyalar `.assetsignore`).
- Kendi bilgisayarında: depo kökünde `python -m http.server 8000`, sonra http://localhost:8000/ (İngilizce: /en/).
- **Masaüstü güncellemeleri:** Uygulama haftada bir, açılışta yeni sürüm olup olmadığını sessizce denetler, varsa indirme sayfasını önerir (Yardım → Güncellemeleri denetle). Kendini değiştirmez; yeni kurulum dosyası kayıtları korur.
- **Masaüstü web ile aynı:** Web içeriği değişince `desktop/package.json` sürümü de artırılır (artırılmazsa CI durdurur); değişiklik `main`'e gelince Windows sürümü kendiliğinden yayımlanır. Yayından önce aynı adımlar tarayıcıda ve gerçek masaüstü penceresinde yapılıp sonuçlar karşılaştırılır. Yayımlanmış bir sürümün dosyaları sonradan değiştirilmez (ayrıntı: [docs/GELISTIRME.md](docs/GELISTIRME.md)). Elle denemek için: `cd desktop && npm install && npm start`.

## Nasıl yapıldı?
Ürünü, kapsamı ve yöntem seçimini Yusuf Durak belirledi; kod ve içerik yapay zekâ (Claude) ile geliştirildi. İlk sürüm bir claude.ai artifact'ı olarak yapıldı; bu depodaki sürüm bağımsız çalışacak şekilde uyarlandı (dosya indirme tarayıcının kendi indirmesiyle yapılır).

Portföy: https://ysfdurak.com/tr/projeler/durus-ergonomi-analizi/

**Aynı gruptaki projeler (Operasyon ve Depo):** [Video İş Etüdü: videodan zaman etüdü](https://github.com/ysfdurak/video-zaman-etudu) · [İvme: öneri ve kaizen](https://github.com/ysfdurak/ivme-oneri-kaizen) · [Destek Merkezi: işgücü desteği](https://github.com/ysfdurak/destek-merkezi) · [Emanet: bilgi bağımlılığı](https://github.com/ysfdurak/emanet) · [bütün projeler](https://github.com/ysfdurak)

## Lisans

Bu proje [PolyForm Shield 1.0.0](LICENSE.md) lisansıyla yayınlanır. Kaynak kodu açıktır, ancak resmi anlamda bir "açık kaynak" lisansı değildir.

- **Serbest:** Kişiler, okullar ve şirketler kendi işlerinde ücretsiz kullanabilir, değiştirebilir ve kendi bilgisayarlarına ya da sunucularına kurabilir. İzin almak gerekmez.
- **Yazılı izin gerekir:** Yazılımı satmak, adını değiştirip ürün gibi sunmak ya da bununla (ücretsiz olsa bile) rakip bir ürün veya hizmet sunmak.
- **Garanti yok:** Yazılım olduğu gibi sunulur. Bağlayıcı olan İngilizce lisans metnidir.
- Üçüncü taraf bileşenler kendi lisanslarına tabidir.

Kurumunuzda kullanıyorsanız haber verirseniz sevinirim: kurulumda yardımcı olabilir, kurumunuza özel ihtiyaçları birlikte değerlendirebiliriz. İletişim: iletisim@ysfdurak.com

### License (English)

Released under [PolyForm Shield 1.0.0](LICENSE.md). The source is available, but this is not an OSI "open source" licence.

- **Free:** individuals, schools and companies may use it in their own work, change it and run it on their own computers or servers. No permission needed.
- **Needs written permission:** selling it, rebranding it as a product, or providing a product or service that competes with it (even free of charge).
- **No warranty:** provided as is. The English licence text is binding.
- Third-party components keep their own licences.

Using it in your organisation? I'd be glad to hear from you: I can help with setup and look at your organisation's needs together. Contact: contact@ysfdurak.com
