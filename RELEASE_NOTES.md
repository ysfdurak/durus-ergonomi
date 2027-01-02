# Duruş · sürüm notları

Web sürümü (durus.ysfdurak.com) sürüm numarası taşımaz; her başlık yayın tarihidir. Windows paketinin sürümleri ve dosyaları GitHub Releases'tadır.

# Yayınlanmadı

- **Düzeltilmiş kayıt yeniden aktarılınca sorulur:** telefonda düzeltilen kayıt ikinci kez içe aktarıldığında sessizce atlanıyor, ekran yalnız "0 kayıt içe aktarıldı" diyordu. Artık kaç kaydın farklı olduğu ve hangi görevde olduğu söylenir, hangisinin kalacağı sorulur.
- **"En büyük katkı" doğru satırı gösterir:** gürültü, titreşim, LiFFT ve DUET'te süresi ya da sayısı 0 olan satır varsa numara kayıyordu.
- **Çalışma yüksekliği:** sınırdan yarım santimden az sapma "+0 cm" yerine "Uygun" yazar.
- **İki sekme:** öteki sekme kaydettiği anda bu sekmede yazılan alan odağını kaybetmiyor, harf düşmüyor.
- **Kayıt kartında "Sil" görünür:** videodan alınan duruş kaydında beşinci düğme kartın dışında kalıyor, kayıt fareyle silinemiyordu. Düğmeler artık alt satıra geçer.
- **Örnek karede taraf:** sol taraf seçilince noktalar değişmiyor, nedeni yazmıyordu. Artık örneğin noktalarının sabit olduğu söylenir, taraf olduğu gibi kalır.

# 2027-01-01 (web ve masaüstü 2.0.35) · Aynı kayıt iki sekmede açıkken ölçü kaybolmuyor

- **Düzeltilen hata:** aynı kayıt iki sekmede açıkken ikinci kaydeden, birincinin değiştirdiği ölçüyü eski hâline döndürüyordu (yük 20 kg yapılmışken yeniden 12 kg). Artık yalnız o sekmede değişen alan yazılır, öteki sekmede değişen değer açık forma gelir. Aynı alan iki yerde değiştiyse kayıt durur, iki değer de yazar; yeniden kaydedersen buradaki geçer. Yöntem formları, duruş analizi, saha kaydı, istasyon, görev, işyeri ve önlem pencereleri kapsandı.

# 2026-12-30 (web ve masaüstü 2.0.34) · Sayfa koddan önce açılıyor

- **Hız:** uygulama kodu ayrı dosyada; ana sayfa onu beklemeden görünüyor. İngilizce ziyaretçi artık Türkçe kodu indirmiyor.
- **Yeni:** kod inemezse boş duran sayfa yerine ne yapılacağını söyleyen ileti çıkıyor.
- **Değişmeyen:** hesaplar, puanlar, kayıtlar, örnek kareler ve bağlantılar aynı; internetsiz kullanım da.

# 2026-12-30 (web ve masaüstü 2.0.33) · Telefonda daha hızlı açılış

- **Hız:** açılışı bekleten üç küçük dosya sayfanın içine alındı; çekim örnekleri artık yalnız göründükleri ekranda iniyor.
- **Değişmeyen:** hesaplar, puanlar, kayıtlar, örnek kareler ve `#ornek-…`, `#yontem-…` bağlantıları aynı.

# 2026-12-30 (web ve masaüstü 2.0.32) · İşi yapan kol ölçülüyor

- **Düzeltilen hata:** "Değerlendirilen taraf"ı değiştirmek noktaları değiştirmiyordu; seçim ancak kaydederken yazılıyor, puan eski kolda kalıyordu. Artık taraf değişince noktalar yeni tarafta yeniden bulunur.
- **Yeni soru:** taraf seçilmemişse program kameraya daha iyi görünen kolu ölçer. Öteki kol belirgin biçimde daha zor duruştaysa bunu söyler ve hangi kolun değerlendirileceğini sorar. Video taramasında ve raporda da belirtilir.
- **Düzeltilen hata:** başın üstüne kalkmış kol bazı karelerde "geride kol" (ör. -151°) okunuyor ve 4 yerine 2 puan alıyordu.
- **Etkilenmiş olabilecek kayıtlar:** tek kolla çalışılan kareler (boya, uzanma) ve tarafı elle değiştirilmiş kayıtlar. Kareyi açıp doğru tarafı seçmen yeterli.

# 2026-12-29 (web ve masaüstü 2.0.31) · Yöntemi doğrudan açan bağlantılar

- **Yeni:** `#yontem-niosh` gibi biten adres o yöntemi açar. GitHub sayfasındaki "Hangi yöntem nerede?" tablosunda her yöntem artık tıklanır.

# 2026-12-29 (web ve masaüstü 2.0.30) · Her yöntemin örneğini doğrudan açan bağlantı

- **Yeni:** `#ornek-owas`, `#ornek-rula` ve `#ornek-reba` ile biten adres, örnek kareyi o yöntemle puanlanmış açar. GitHub sayfasındaki "Dene" satırında üçü de var.
- **Neden:** ana sayfadaki "1 dakikada örnekle dene" hep REBA ile açılıyordu; OWAS ya da RULA arayan kişi yanlış yöntemi görüyordu.

# 2026-12-29 (web ve masaüstü 2.0.29) · Örnek kare seçtiğin yöntemle açılıyor

- **Düzeltilen hata:** iş türünü seçtikten sonra "Örnek kareyle dene"ye basınca program sormadan kaldırma işine ve REBA'ya geçiyordu. Artık seçtiğin iş türü ve yöntemi (OWAS, RULA, REBA) korunur.
- **Etkilenen kayıt yok:** hata yalnız örnek karedeydi.

# 2026-12-29 (web ve masaüstü 2.0.28) · Nasıl çekileceği, fotoğraftan önce örnek resimle

- **Örnek resimler:** kareyi seçmeden önce aynı duruşun üç çekimi görünüyor: yandan (doğru), önden ve önü kapalı (yanlış). Saha kaydında da var.
- **Düzeltilen eksik:** diz görünmediğinde bacak düz sayılıyordu ve ekran bunu söylemiyordu; puan olduğundan düşük çıkabiliyordu. Artık ekranda ve raporda uyarı var.
- **Etkilenmiş olabilecek kayıtlar:** bacağı kapalı ya da kadraj dışı olan REBA ve OWAS kayıtları. Puanları değişmez; açınca uyarı görünür, diz açısını tabloya girebilirsin.

# 2026-12-29 (web ve masaüstü 2.0.27) · Önden çekilmiş karede nokta düzeltmek artık açıyı bozmuyor

- **Düzeltilen hata:** önden ya da çaprazdan çekilmiş karede omuz, kalça, kulak ya da dirsek noktasını taşıyınca açı iyileşmek yerine bozulabiliyordu (birkaç piksellik düzeltmede üst kol onlarca derece sıçrıyordu). Artık noktanın yeri senden, derinliği otomatik okumadan alınır.
- **Etkilenmiş olabilecek kayıtlar:** 2.0.26 ve öncesinde önden ya da çaprazdan çekilmiş ve noktası elle taşınmış kareler. Kayıtlı puanlar değişmez; bu kareleri açıp "Noktaları otomatik bul"a yeniden basman önerilir.
- **Üst kol, yana yakın çekimde:** iki okumanın ortası alınıyor. İki gerçek kişinin yandan karelerinde ortalama hata 7°'den 5°'ye indi.
- **Daha az uğraş:** noktaların hepsini kontrol etmen gerekmez; yalnız açıkça yanlış yerde duranı düzelt.

# 2026-12-29 (web ve masaüstü 2.0.26) · Otomatik açılar gerçek kişilerle eğitildi

- **Gövde, dirsek ve diz:** otomatik okumaya küçük bir düzeltme eklendi. Kaldırma işi yapan 19 kişinin beş kameralı ölçümüyle eğitildi. Programın hiç görmediği iki kişinin 805 karesinde dirsek hatası 8,3°'den 5,8°'ye, gövde 5,0°'den 4,7°'ye, diz 10,9°'den 10,2°'ye indi.
- **Üst kol değişmedi:** yandan ortalama 7°, önden 16° şaşıyor. Kol açısı için yandan kare kullan.
- **Boyun açısı:** ortalama hata 11°'den 8°'ye indi (açısı bilinen, programın hiç görmediği 9 kişi). Gerçek videolarda dik duran boynu "eğik" okuma yarıya indi (61 karede 36'dan 17'ye).
- **Dönme ve yana eğilme:** artık her çekim yönünde soruluyor. Ayrı 23 videonun karelerinde belirgin yana eğilmelerin 10'da 9'u, belirgin dönmelerin 16'da 10'u soruldu. Hafif dönmenin çoğu hâlâ görülmez; soru çıkmasa da fotoğrafa bakılmalı. Puana ancak onaylayınca girer.
- **Eski kayıtlar:** kayıtlı analizler değişmez. Aynı kare yeniden okunursa REBA ya da RULA puanı değişebilir.
- **Kendi karelerinde otomatik okuma ne kadar şaşıyor:** beş karede nokta düzelttikten sonra Açılar tablosunun altında açı açı ortalama fark yazar. Yalnız cihazdaki kayıtlardan hesaplanır.

# 2026-12-29 (web ve masaüstü 2.0.25) · Depo aydınlatması, OCRA'nın güncel hesabı, giysi düzeltmesi

- **Aydınlatmada depo değerleri yenilendi:** EN 12464-1'in 2021 baskısında yükleme rampası 150 değil 200 lx, paketlemede düzgünlük 0,60 değil 0,50. Raf arası koridor (150 lx) ve açık stok alanı (200 lx) ayrı satır oldu. Eski rampa ve paketleme kayıtları yeni değerle değerlendirilir; 150–199 lx ölçülen rampa artık "yeterli" çıkmaz.
- **OCRA'da güncel hesap:** toparlanma artık puan değil çarpan (yeterli molası olmayan saat sayısından). Bir saatten kısa işlerde süre çarpanı da ayrıntılı. Eski kayıtlar klasik hesapla kalır, puanları değişmez; formda istersen klasik hesabı seçebilirsin.
- **Isı stresinde giysi:** koruyucu tulum, iki kat giysi ya da buhar geçirmez önlük seçilince standarttaki düzeltme eklenir (0–12 °C). Seçilmemiş eski kayıtların sonucu aynı.
- **Önden ve çaprazdan çekimde açık uyarı:** üst kol açısının o yönden ortalama kaç derece şaştığı ve puanın düşük çıkabileceği yazar.
- **Yana eğilme doğru yerden soruluyor:** önden karede omuz ve kalça çizgisinden okunur. Yandan ve çaprazdan okunamadığı ölçüldü; oralarda artık boşuna sorulmaz.
- **Çok görevli kaldırma:** NIOSH kılavuzunun dört örneğiyle sınandı. Yük değişiyorsa en ağırının yazılacağı eklendi.
- **İngilizcede kalan bir Türkçe sözcük:** OCRA ve KIM formlarında "Duruş" adımı artık "Body".

# 2026-12-29 (web ve masaüstü 2.0.24) · Isı stresi daha temkinli

- **Isı stresi (WBGT):** ISO 7243 referans değeri hem denklemle hem tabloyla verir ve ikisi 1,6 °C'ye kadar ayrılır. Duruş yalnız denklemi kullanıyordu; artık ikisinden düşük olanı alınıyor. En büyük fark ısıya alışık olmayan ve çok ağır iş yapan kişide: 21,6 °C yerine 20 °C.
- **Eski kayıtlar:** sonuç girdiden yeniden hesaplandığı için kayıtlı ısı değerlendirmelerinin düzeyi bir basamak ağırlaşabilir. Rapor verdiyseniz yeniden alın.
- **English:** the heat stress (WBGT) reference is now the lower of the ISO 7243 equation and Table A.1 values. Saved heat assessments may move up one level.

# 2026-12-29 (web ve masaüstü 2.0.23) · Daha doğru otomatik açılar, video tarama önde

- **Videoyu tara öne çıktı:** video açılınca "Videonun tamamını tara" oynatıcının üstünde açık durur; eskiden sayfanın altında kapalı bir kutudaydı. Tek kare seçmek yine hemen altında.
- **En kötü kare tek dokunuşla:** tarama bitince en kötü puanın yanında videodaki anı yazar, "En kötü kareyi aç" o kareyi noktaları ve sonucuyla açar.
- **Her fotoğraf sıfırdan çözülür:** otomatik nokta bulma, önce açılan fotoğraftaki kişinin yerinden devam ediyordu; ikinci fotoğrafta kişi bulunamıyor ya da noktalar kayıyordu. Artık her kare tek başına çözülür.
- **Güvenilmez karede uyarı:** kişi güvenilir bulunamadıysa (karede iki kişi, kapatılmış baş) "8 nokta yerleştirildi" demekle kalmaz, noktaların başka birine konmuş olabileceğini söyler. Taramada bu kareler sayılır ve en kötü kare önce güvenilir karelerden seçilir.
- **Ters yön uyarısı:** gövde 15°'den fazla geriye eğik çıkarsa yönü kontrol etmeni ister; yön değişince 3B açılar da çevrilir.
- **OWAS'ta sarkan kol:** gövde iyice eğilip kol aşağı sarkınca kol "omuz hizasında" sayılıyordu, sonuç bir basamak yüksek çıkabiliyordu. Artık kolun yüksekliğine bakılıyor. Eski OWAS kayıtları kendiliğinden yeniden hesaplanır.
- **Kişi bulunamazsa ikinci deneme:** kapüşonlu, yüzü görünmeyen ya da kareyi dolduran kişide kare genişletilip, yakınlaştırılıp, aynalanıp yeniden bakılır. Böyle bulunan noktalar için "hepsini kontrol et" uyarısı çıkar.
- **Dönme, yana eğilme ve kol açılması soruluyor:** otomatik nokta bulmadan sonra Gözlemler adımında "Gövde dönük görünüyor, sen de öyle görüyor musun?" diye sorar. İşaretlemezsen puan değişmez; yalnız unutmayı önler. El ile düzeltilen ya da güvenilmez karede sorulmaz.
- **Otomatik açılar daha az şaşıyor:** boyun, bilek, diz, dirsek ve gövde açısı artık her biri için daha doğru çıkan okumadan alınıyor. Gerçek videoda (iki kişi, 805 kare) gövdede ortalama hata 7°'den 5°'ye, çaprazdan çekimde dirsekte 17°'den 9°'ye indi. Üst kol açısı değişmedi: önden bakışta ortalama 16° şaşıyor, kolu yandan çek. Kayıtlı ölçümler eski sonucuyla kalır.
- **Açı kesin değilse söylüyor:** aynı kare iki kez ölçülür; gövde ya da üst kol farklı çıkarsa iki açı da yazılır ve noktaları kontrol etmen istenir.
- **Bir noktayı düzeltince ötekiler yerinde kalıyor:** taşıdığın noktaya bağlı olmayan açılar artık değişmez.
- **English:** automatic neck, wrist, knee, elbow and trunk angles now come from whichever reading proved more accurate on frames with known angles; if two measurements of the same frame disagree, both are shown. Saved records keep their results. In OWAS, an arm hanging down from a bent trunk is no longer counted as raised. If no person is found, the app tries again with a wider, closer and mirrored picture and asks you to check the points. After automatic points, the Observations step asks whether the trunk looks twisted or bent sideways and whether the arm is raised sideways; nothing is scored until you confirm.  "Scan the whole video" now sits open above the player, and "Open the worst frame" takes you straight to the riskiest moment after a scan. Each photo is now analysed from scratch (before, the result could depend on the photo opened earlier), and frames where the person cannot be found reliably, or the trunk comes out leaning back, show a warning.

# 2026-12-28 (web ve masaüstü 2.0.22) · HAL eylem sınırı düzeltildi

- **ACGIH el aktivite düzeyi (HAL):** eylem sınırı (AL) olması gerekenden yüksek hesaplanıyordu; orta ve hızlı tempolu işlerde sınırı aşan kuvvet "Eylem sınırının altında" görünebiliyordu (ör. HAL 5, kuvvet 1: sınır 0,8 iken 1,8 alınıyordu). Artık ACGIH 2018'deki gibi AL = TLV − 2. Eşik değer (TLV) doğruydu, değişmedi.
- **Yuvarlama:** sıklık ve görev döngüsünden hesaplanan HAL, belgede istendiği gibi tam sayıya yuvarlanıyor.
- **Eski kayıtlar:** sonuçlar girdiden yeniden hesaplandığı için kayıtlı HAL değerlendirmeleri kendiliğinden düzelir; düzeyi değişen olabilir, HAL kullandıysanız raporu yeniden alın.
- **English:** the HAL action limit was too high, so some jobs above it were shown as below. It now follows ACGIH 2018 (AL = TLV − 2), and a calculated HAL is rounded to a whole number. The TLV itself was right. Saved HAL records are recalculated automatically; export your report again if you used HAL.

# 2026-12-27 (masaüstü 2.0.21) · Geriye bükülen bilek

- **Geriye bükülen bilek:** elle ya da çizime dokunarak girilen eksi bilek açısı (geriye bükme) REBA ve RULA'da düz bilek sayılıyordu; çizim "2" ya da "3" derken puan 1 hesaplanıyordu. Bilek artık iki yönde aynı puanlanır: REBA'da 15°'ye kadar 1, üstü 2; RULA'da nötr 1, 15°'ye kadar 2, üstü 3. Çalışma kâğıdındaki bilek satırı da doğru satırı işaretler. Otomatik ölçüm eksi bilek açısı üretmediği için fotoğraftan ölçülen kayıtlar değişmez; eksi bilek açısı elle girilmiş kayıtların puanı aynı kalır ya da yükselir.
- **English:** a negative wrist angle (bent backwards), typed or picked on the angle drawing, was scored as a straight wrist in REBA and RULA. The wrist is now scored the same in both directions.

# 2026-12-25 (web ve masaüstü 2.0.20) · Binlerce fotoğraflı kayda yer var

- **Yer:** kayıt alanı 523. fotoğraflı kayıtta doluyordu. Küçük resimler de tarayıcının büyük deposuna geçti; 1.500 fotoğraflı kayıt artık bu alanın altıda birini kaplıyor. Eski kayıtlar ilk açılışta kendiliğinden taşınır, yedeğe yine girer.
- **Masaüstünde yedek:** kaydetme penceresinden vazgeçilse de "Son yedek bugün alındı" yazıyordu. Artık yalnız dosya kaydedilince yazar.
- **English:** thumbnails moved to the browser database, so storage no longer fills up at about 520 photo records. On the desktop, a cancelled backup is no longer reported as taken. One Turkish unit ("dk.") left in the English risk note is now "min.".

# 2026-12-25 (web ve masaüstü 2.0.19) · İş türü yoksa puan da yok

- **Tek yöntem:** iş türü sorulmadan önceki eski kayıtlarda REBA, RULA ve OWAS yan yana yazıyor, raporda ve risk tablosunda en yüksek olan alınıyordu; koli kaldıran kişide RULA öne çıkabiliyordu. Artık bu kayıtlarda puan yerine "İş türünü seç" çıkar; seçilince yalnız işe uyan yöntem hesaplanır. Kayıtlar, fotoğraflar ve noktalar korunur.
- **Küçük resim:** tam karesi olmayan eski bir kayıt düzeltilip kaydedilince küçük fotoğrafı siliniyordu; artık kalır.
- **Raporlar:** iş türü seçilmemiş kayıt PDF, Excel, vardiya dağılımı ve vücut haritasına puanla girmez.
- **English:** records saved before the work type question no longer show REBA, RULA and OWAS side by side; they ask for the work type first and then show only the method that fits the job.

# 2026-12-24 (masaüstü 2.0.18) · Güncelleme sorusu haftada bir

- **Güncelleme:** Windows programı yeni sürümü her açılışta değil, haftada bir denetler; sık sürüm çıkınca her açılışta pencere çıkıyordu. Yardım → Güncellemeleri denetle istediğiniz an bakar.
- **English:** the desktop app now checks for a new version once a week instead of on every start; Help → Check for updates still checks at any time.

# 2026-12-24 (web ve masaüstü 2.0.17) · Yedek açıklaması gerçeği söylüyor

- **Yedek:** "Yedeği indir tam yedektir" yazıyordu; saha fotoğraflarının yalnız küçük resmi giriyor. Açıklama artık bunu ve tam boy fotoğrafın telefondaki "Bilgisayara aktar" ile taşındığını söylüyor.
- **Yardım:** 2.0.0'da kalkan "JSON kopyala" düğmesi metinden çıktı.
- **Fotoğraf deposu dolarsa:** tarayıcı bunu işlem kapanırken bildirdiğinde eklenen fotoğraf hiç görünmüyordu; artık kaydın içinde tutulur.
- **English:** the backup note now says site photos are included only as thumbnails; the removed "Copy JSON" button is gone from Help; a photo is no longer lost when the browser's photo store fills up.

# 2026-12-23 (web ve masaüstü 2.0.16) · Depo dolunca kayıtlar sessizce kaybolmuyor

- **Fotoğraflar kaybolmuyor:** 37. fotoğraflı kayıtta önceki bütün tam kareler sessizce siliniyordu. Tam kareler artık tarayıcının büyük deposunda durur; eski kayıtlarınki ilk açılışta oraya taşınır. Yedeğe yine girerler.
- **Kayıt saklanamazsa söylenir:** depo doluyken "Kaydedildi" yazıp saklamıyordu. Artık yedek indirme düğmesiyle kapanmayan bir uyarı çıkar; depo %80 dolunca da önceden söyler.
- **English:** full frames now live in the browser database, so they are no longer dropped after about 36 photo records. A record that cannot be saved shows a lasting warning instead of "Saved".

# 2026-12-23 (web ve masaüstü 2.0.15) · RULA Tablo A'da bir hücre düzeldi

- **RULA:** üst kol 2, ön kol 1, bilek 3 ve bilek dönüşü 2 birlikteyken Tablo A puanı 3 yerine 4. Bu duruşta toplam puan bir basamak artabilir; örnek: tekrarlı paketlemede RULA 6 yerine 7 ("Hemen inceleme ve değişiklik gerekli"). Eski kayıtlar açılışta yeniden hesaplanır, bu yüzden bazı kayıtlarda puan değişmiş görünebilir.
- **Denetim:** bağımsız karşılaştırma artık bilek dönüşünü ve orta hattı geçen kolu da deniyor, ayrıca elle hesaplanmış bir örneği.
- **English:** one RULA Table A cell was corrected (upper arm 2, lower arm 1, wrist 3, twist 2: 4 instead of 3), so some saved assessments may show a higher score.

# 2026-12-22 (web ve masaüstü 2.0.14) · Ortak çatı

- **Sayı alanları:** odaktaki alan, sayfa kaydırılınca fare tekerleğiyle değişmez.
- **Rapor tarihi:** cihazın günüdür; gece 00.00–03.00 arasında bir önceki gün yazılmaz.
# 2026-12-22 (web ve masaüstü 2.0.13) · İngilizcede yüzde yazımı

- İngilizce sürüm bütün yöntemlerle (NIOSH, OCRA, KIM, titreşim, gürültü…) örnekten rapora ve Excel'e kadar gezildi. Gürültü, titreşim ve aydınlatma önerilerinde "(%95)" yazıyordu, "(95%)" oldu. Derleme artık bu yazımı İngilizce sayfada kabul etmez.
- **Masaüstü:** ekran kartı hızlandırması olmayan bilgisayarda (uzak masaüstü, sanal masaüstü) "Noktaları otomatik bul" çalışmıyordu; artık yazılımla çalışır. Çalışmazsa ileti gerçek nedeni söyler (önceden her durumda "model internetten indirilir" diyordu).

# 2026-12-21 (web ve masaüstü 2.0.12) · Açılışta kayma yok

- **Açılış:** yazı tipleri önyükleniyor (`font-display: optional`); menü, "henüz kayıt yok" ve veri notu metni HTML'de hazır geliyor. Masaüstünde (1280) açılış kayması 0,09–0,10'dan 0'a indi; ekran testindeki gevşek 0,15 sınırı kaldırıldı (varsayılan 0,1).
- **Geri bildirim:** ortak `geri-bildirim.js` sürüm 5 (üst çubuk yer tutucusu; Duruş kendi düğmesini kullandığı için görünen değişiklik yok).

# 2026-12-21 (masaüstü 2.0.11) · Electron güvenlik güncellemesi

- **Electron 45.8.2** (17 Aralık 2026; Chromium güvenlik yamaları). Yalnız Windows paketi değişti; web sürümü, kayıtların yeri ve biçimi aynı.

# 2026-12-19 (web ve masaüstü 2.0.10) · Kullanıcı kararları

- **Isı stresi (WBGT):** sıcaklık alanlarında üst sınır yok (fırın başı gibi uç ortamlar ölçülebilir). 60 °C üstündeki ölçüm hesaba girer, sonuçta "olağan dışı yüksek sıcaklık; ölçümü kontrol et" uyarısı çıkar.
- **Tüm vücut titreşimi:** birden çok kaynak girilince sonuçta "farklı eksenli kaynaklarda sonuç güvenli yönde yüksektir" notu görünür.
- **Kurumunda kur:** alt bilgide kurum kurulum belgesine (KURULUM.md) bağlantı (TR/EN).
- **İçe aktarma:** yedekteki çalışan sayısı, vardiya süresi ve sayısı, görev dakikası ve risk satırının olasılık/frekans/şiddet değeri formdaki kuralla denetlenir; sayı olmayan ya da aralık dışındaki değer alınmaz (boş ya da varsayılan kalır), kaçı alınmadıysa iletide söylenir.
- **İngilizce Excel formu:** NIOSH çarpanları metin değil sayı yazılır.
- **Ortak ekran testi:** `tests/ekran/ekran.json` (düzen, boş form, indirilen Excel) her PR'da koşar; hoyrat testi de `tests/ekran/` altına taşındı.
- **Koruma:** `tools/e2e/arayuz-test.py` › `test_kararlar_19_aralik`, `test_ice_aktarma_aralik`; `tests/ekran/ekran_testleri.py`.

# 2026-12-19 (web ve masaüstü 2.0.9) · Kötü niyetli yedek

- Yedek ya da telefon aktarım dosyasındaki istasyon çalışan sayısı, vardiya süresi, görev süresi ve önlem sonuç metni artık ekrana düz metin olarak basılır; dosyaya yazılmış HTML öğe oluşturmaz.
- Yedekteki bozuk alan adı kaydı açarken sayfa hatası vermez.

# 2026-12-18 (web ve masaüstü 2.0.8) · İki sekme, bozuk yedek, açılamayan saha videosu, olamayacak değerler

- **İki sekme:** Duruş iki sekmede açıkken bir sekmenin kaydı ötekinin kaydını sessizce siliyordu (her sekme bütün veriyi yazıyordu). Artık başka sekmede yapılan değişiklik açık sekmeye de alınır; bu sekmenin seçili istasyonu ve görevi korunur.
- **Bozuk yedek:** noktaları bozuk bir duruş kaydı ya da fotoğraf listesi olmayan saha kaydı içeren yedek, "JSON okunamadı" dedirtirken kaydın yarısını alıyor ve ekranları çökertiyordu. Artık bozuk öğe alınmaz ve sayısı söylenir; içe aktarma ekranları çizemezse bütünüyle geri alınır.
- **Saha videosu:** açılamayan video saha ekranında boş oynatıcı bırakıyordu, "Kare al" sessiz kalıyordu. Artık söylenir.
- **Olamayacak değerler:** RSI'da kuvvet %100 MVC'yi, günlük süre 24 saati; HAL'de görev döngüsü %100'ü; OCRA ve KIM itme-çekmede günlük süre 1440 dakikayı aşamaz (alan işaretlenir, hesaba girmez).
- **Koruma:** `tools/e2e/arayuz-test.py` içinde `test_iki_sekme`, `test_bozuk_yedek`, `test_acilmayan_saha_videosu`, `test_fiziksel_sinir`.

# 2026-12-18 (web ve masaüstü 2.0.7) · Titreşim ve aydınlatma rehberleri

- Titreşim ve aydınlatma sonuç kutularında "Nasıl hesaplanır?" bağlantısı artık sitedeki rehbere gider (TR/EN). Titreşim rehberi gerçek forklift ölçümleri (NIOSH) ve HSE alet değerleriyle yazıldı.

# 2026-12-18 (web ve masaüstü 2.0.6) · Türkçe dökümde ondalık virgül

- **Gürültü dökümü:** ses düzeyi ondalıklı girilince (83,9 gibi) dökümde "83.9 dB(A)" yazıyordu; süreler ise virgüllüydü. Artık Türkçede ses düzeyi ve tepe değer de virgülle yazılır. Aynı düzeltme ACGIH el aktivite dökümündeki sıklık ve görev döngüsü için de yapıldı.
- **Koruma:** `tools/e2e/arayuz-test.py` içinde `test_ondalik_virgul` Türkçe ve İngilizce dökümü sınar.

# 2026-12-18 (web ve masaüstü 2.0.5) · Aydınlatma referansları standartla aynı

- **Yükleme rampası ayrı satır:** "Kaba montaj, yükleme-boşaltma" tek satırda 200 lx ve düzgünlük 0,40 diyordu. EN 12464-1'de bunlar iki ayrı iştir: kaba montaj 200 lx ve U₀ 0,60, yükleme rampası 150 lx ve U₀ 0,40. Artık iki satır var.
- **Dikiş:** "İnce montaj, kalite kontrol" satırının adına dikiş eklendi (750 lx, U₀ 0,70); tekstil atölyesinde hangi satırın seçileceği belli.
- **Koruma:** `tools/lux-kontrol.mjs` her değişiklikte değerleri standartla karşılaştırır.

# 2026-12-17 (web ve masaüstü 2.0.4) · Açılamayan fotoğraf söylenir

- **Açılamayan fotoğraf:** Çalışma duruşunda boş ya da bozuk bir fotoğraf seçilince hiçbir şey olmuyordu. Artık “Bir fotoğraf açılamadı.” yazar.
- **Uzun dosya adı:** Telefonda çok uzun dosya adı ekranı yana taşırmaz.

# 2026-12-17 (web ve masaüstü 2.0.3) · Sessiz kalan dört hata

- **Sağ ve sol kol:** OCRA, HAL, DUET ve Revize Strain Index'te kol değiştirip kaydedince önceki kolun kaydı siliniyordu. Artık iki ayrı kayıt olur; risk haritası ikisinin yükseğini alır.
- **Eksik açı:** Bir açıyla alınan duruş formunda, eksik açıların nötr sayıldığı Excel ve PDF'te de yazar.
- **Örnek değer:** Örnek değerle ya da örnek kareyle alınan form ve listelerde bunun gerçek ölçüm olmadığı yazar.
- **Silinen kayıt:** Ekranda açık olan analiz Kayıtlar'dan silinip sonra yeniden kaydedilince “Kaydedildi” yazıyor ama kayıt eklenmiyordu. Artık yeniden eklenir.

# 2026-12-17 (web ve masaüstü 2.0.2) · KIM rehberleri ve İngilizce düzeltmeleri

- **“Nasıl hesaplanır?”:** KIM kaldırma-taşıma ve itme-çekme sonucunda da var; İngilizcede RULA, OWAS, ROSA ve gürültü için de çıkıyor.
- **İngilizce:** KIM itme-çekme formunda süre birimi “dk” kalmıştı, “min” oldu; araç adı dar sütunda bölünmüyor; video taramasında “1 records” yazmıyor.

# 2026-12-16 (web ve masaüstü 2.0.1) · Dört düzeltme

- **Videoyu tara:** 2.0.0'da yeni kullanıcı taramayı başlatamıyordu: uygulama yer adı istiyor, ama o adımda yazılacak alan yoktu. “Nerede?” artık tarama kutusunda.
- **OWAS:** Önce “Oturarak”, sonra “Çok sayıda duruş” seçilince bacaklar sessizce “oturuyor” kalıyor ve kategori düşük çıkabiliyordu; artık ayakta başlar.
- **PDF form:** Yer adı uzun olunca form ikinci sayfaya taşıyor, duruş fotoğrafı orada kalıyordu; artık fotoğraf ve gerekirse yazı küçülür, form tek sayfada kalır.
- **Sonuç sayısı:** Gürültü ve ısı stresinde büyük sonuç sayısı dar kartta iki satıra bölünmez.

# 2026-12-16 (web ve masaüstü 2.0.0) · Sade menü

- **İki bölüm:** Menüde yalnız Analiz ve Kayıtlar var; yardım ve dil sağ üstte. Yöntemler, rehber ve fotoğraf toplama başlangıç ekranından açılır.
- **Bekleyen işler:** Başlangıçta analiz bekleyen saha kaydı ve geciken önlem, Kayıtlar'ın üstünde açık önlem sayısı yalnız varsa görünür.
- **Diğer yöntemler:** Nordik, QEC, ROSA ve Liberty Mutual adım adım ve dokunarak doldurulur. Nordik'te ek sorular yalnız işaretlenen bölge için çıkar; kayıttan sonra “Sıradaki çalışan” aynı yerde yeni anket açar.
- **Düzeltme:** Sayı alanları fare tekerleği ve yukarı/aşağı okla sessizce değişmez; satırlı tabloda oklar satır değiştirir. Gürültü ve titreşimde 24 saatten uzun süre, gürültüde 140 dB(A) üstü kabul edilmez.
- **Düzeltme:** Excel formlarında sayılar sayı olarak yazılır; NIOSH sıklığı ve görev numaralarında çıkan yeşil uyarı üçgeni kalktı.
- **Açı çizimleri:** Baştan çizildi: parmaklı el, ayağı yere basan ve dizini büken insan, yönü belli baş. Puan bölgeleri dış halkada, ölçülen uzuv mavi, nötr duruş kesik çizgi. Formda her çizimin üstünde adı ve açısı yazar.
- **Fotoğraf:** Saha kaydında “Fotoğraf çek” kamerayı, “Fotoğraf seç” galeriyi açar (tek düğmeydi, telefonda galeriden seçtirmiyordu). Uygulama içi tarayıcıda kamera açılmayabileceği yazar.
- **Simgeler:** Bilek ve boyun gözlem simgeleri el ve yüzle yeniden çizildi; KIM duruş figürlerinin altında adları yazar; NIOSH ölçü çizimleri forma ve çok görevli ekrana da girdi.
- **Dar ekran:** Gürültü, titreşim, ısı stresi, çalışma yüksekliği, HAL, Liberty Mutual ve ROSA ekranları ile yardım sayfası telefonda sağa taşmıyor.
- **Rehber:** Evet/hayır soruları ve üç kat alt soru yerine dokunarak seçilen 8 alan ve en çok bir kısa soru; telefonda taşan yöntem tablosu düz listeye döndü.
- **Ölçekler:** Borg, HAL ve OMNI ölçeklerinin her değerinde açıklama var.
- **İşyeri:** Tek işyeri varken seçici görünmez, ad verilmediyse “İşyerim” rapora yazılmaz.
- **Düzeltme:** Boş Nordik anketi artık “şikâyet yok” sayılmaz; “Hiçbirinde yok” seçilmelidir. QEC'te “yük taşıma yok” seçilince sabit duruş sorusu hemen gelir.
- **Kaldırılan yöntemler:** KIM 2001, ilk Strain Index ve ofis kontrol listesi; bunlarla yapılmış kayıtlar açılmaz. Çalışma yüksekliği ve ortam ölçümleri öne alındı; RSI, HAL, DUET ve LiFFT “Uzman yöntemleri” altında.
- **Sadeleşen sayfalar:** Sayı kutuları, “Değerlendirmeden sonra” kartları, CSV ve JSON kopyalama kalktı; işyeri kuralları “İşyeri bilgileri” içinde.
- **Kaldırıldı:** İş rotasyonu planı ile maliyet ve geri ödeme hesabı (ekran, Excel, PDF). Eski yedekler sorunsuz açılır; bu iki bölümün verisi alınmaz.

# 2026-12-15 · Sonuçtan rehbere bağlantı (web)

- REBA, RULA, OWAS, NIOSH, ROSA, gürültü ve WBGT sonucunun altında **Nasıl hesaplanır?** bağlantısı: yöntemin tabloları ve örneğiyle rehberi yeni sekmede açar. İngilizce sürümde yalnız İngilizcesi olan rehberler (REBA, NIOSH, WBGT) görünür.
- Sayfa rehberden hiçbir şey yüklemez; ölçüm ve görüntüler yine cihazda kalır.

# 2026-12-15 (masaüstü 1.5.0) · Aralık düzeltmeleri Windows paketinde

- 1.4.6'dan bu yana web sürümünde yayımlanan bütün değişiklikler (aşağıdaki 14 Aralık başlıkları ve **Geri bildirim ver**) Windows paketine girer.
- Electron 45.7: önceki pakete göre güvenlik yamaları. Kayıtların yeri ve biçimi değişmedi.

# 2026-12-14 (web) · Kullanıcı kararları: OCRA toplu 0, BAuA formu, işyeri kuralları

- **OCRA “Bu bölümde sorun yok (tümü 0)”:** Kuvvet, Vücut duruşu ve Ek faktörler bölümlerinin başında tek tıkla o bölümün boş alanlarını 0 yapan düğme. Bu alanlar “toplu seçildi” diye işaretlenir; işaret kayıtta saklanır ve hesap ayrıntısında, Excel formunda, CSV'nin yeni `toplu_secilen` sütununda ve PDF'in istasyon ayrıntısında görünür. Önceden seçilen değerler ezilmez; tek tek değiştirilen alanın işareti kalkar. Süre, kol ve sıklık toplu doldurulmaz; form yine boş açılır.
- **KIM-LHC “Piktogramı resmî BAuA formunda gör”:** Duruş ağırlığı alanının altındaki düğme resmî formu BAuA'nın kendi adresinde, duruş bölümünün bulunduğu 2. sayfada (`#page=2`) yeni sekmede açar: Türkçe arayüzde Almanca asıl form (LMM-HHT), İngilizcede İngilizce form (KIM-LHC). Yanında BAuA yöntem sayfasına (Türkçe dahil diğer diller) bağlantı var. Piktogram ve PDF depoya kopyalanmaz, barındırılmaz, gömülmez; sayfa BAuA'dan hiçbir kaynak yüklemez.
- **İşyeri kuralları (İstasyonlar › İşyeri kuralları):** Nordik anketinin “az katılım” eşiği (varsayılan 5 yanıtlayan ve %50) ve Fine-Kinney F 10 eşiği (varsayılan vardiyada 120 dk) işyeri başına tek yerden girilir. Varsayılanlar “Duruş kuralı (yöntemden değil)” diye etiketlenir; farklı değer girilince risk tablosunda, risk haritasında, Excel risk sayfasında ve PDF'te “İşyeri kuralı: …” yazar. Şiddet 15 eşlemesi aynı pencerede gerekçesiyle görünür (ayar değildir). Kurallar işyeri kaydında durur; yedekle ve JSON dışa/içe aktarmayla taşınır.
- Arayüz testleri `test_ocra_toplu_sifir`, `test_baua_baglanti`, `test_isyeri_kurallari` bu üç kararı gerçek Chromium'da sınar (TR ve EN, CSV, Excel, PDF, yedekten geri yükleme).

# 2026-12-14 (web) · İnceleme: kalan maddeler

- **İngilizcede tarih ay adıyla:** “Due: 1 Dec 2026”, PDF'te “Date: 14 Dec 2026”, Excel hücrelerinde `d mmm yyyy`. Önceden `01/12/2026` yazıyordu; ABD'li okur bunu 12 Ocak anlar. Türkçe sürüm `01.12.2026` olarak kaldı.
- **Rapordaki yöntem sınırlılıkları:** PDF'in “Yöntemler ve onay” bölümünde “doğrulanamadı” gibi geliştirme notları yerine uygulamanın ne yaptığı yazılır (OCRA: klasik sürüm uygulanır, 2011 revize sürüm bu araçta yoktur; ROSA: ek puan resmî formda var, yazılı açıklamada yok; LiFFT: makaledeki bir örnek değer bu katsayılarla birebir çıkmaz).
- **KIM-LHC (BAuA 2019):** “Kadın yük puanları çıkarımla 100 alındı” notu yanlıştı; resmî formda bu satırlar 100'dür, hesap değişmedi. Duruş ağırlığı satırlarının resmî formda yalnız piktogramla verildiği, yazılı tanımı olmadığı ve Duruş'un piktogramları göstermediği alanın yardımında açıkça yazar. Sağ blok (10–20 puan) seçilince formun notu öneri olarak çıkar: alt faaliyeti ayrıca KIM-ABP ile değerlendir.
- **OCRA puanı tek sayı:** Puan hesapta bir kez tek ondalığa yuvarlanır; ekran, risk bandı, CSV ve raporlar aynı sayıyı gösterir (önce ekran 6,7, CSV 6,65 diyordu).
- Arayüz testi `test_tarih_kaynak_yuvarlama` bu dört maddeyi gerçek Chromium'da sınar; derleme, İngilizce tarih değişimi uygulanmazsa durur.

# 2026-12-14 (web) · Kullanıcı gözüyle incelemenin doğrulanan bulguları

- Önce–sonra karşılaştırması her zaman aynı yöntemle yapılır; önleme bağlı yeniden ölçüm risk haritası, risk tablosu, vücut bölgeleri ve PDF'te güncel durum sayılır.
- İngilizce ekranda ve dışa aktarmalarda (CSV, Excel, PDF, yedek dosyası) Türkçe metin kalmadı; tekil/çoğul düzeldi.
- Aralık dışı sayılar sessizce değiştirilmez: alanın altında uyarı çıkar, kayıt durur; maliyet alanlarında odak korunur.
- Formlar boş açılır; “Örnek değerleri doldur” örneği getirir ve sarı işaretler. Saha kaydından forma yalnız ölçülen değerler gelir.
- Fine-Kinney: frekans kaydın kendi süresinden, şiddet yöntemin en üst risk bandından önerilir; gerekçesi ve “İSG uzmanı onaylamalıdır” notu görünür.
- Escape pencereleri kapatır; pencerelerin erişilebilir adı başlıktan gelir; dil değişince aynı sayfa açık kalır; telefonda bütün sekmeler görünür.
