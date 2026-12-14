# Duruş · sürüm notları

Web sürümü (durus.ysfdurak.com) sürüm numarası taşımaz; her başlık yayın tarihidir. Windows paketinin sürümleri ve dosyaları GitHub Releases'tadır.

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
