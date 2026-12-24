# Mülakatta sorulabilecek sorular · Duruş

Bu kart, projeyi kendi ağzınla anlatabilmen için. Cevaplar kısa tutuldu; ayrıntısı [GELISTIRME.md](GELISTIRME.md)'de. Kod yapay zekâ (Claude) ile yazıldı; kapsam, öncelik ve aşağıdaki kararlar senin. Bunu saklama, açıkça söyle: "Ürünü ve kararları ben belirledim, kodu yapay zekâyla yazdım, her kararın nedenini anlatabilirim."

## Bir dakikada anlat

"Duruş, bir işin ergonomik riskini fotoğraftan ya da videodan ölçüyor. Önce işi soruyor: oturarak mı, sabit istasyonda mı, kaldırarak mı? Ona uyan yöntemi açıyor. Eklemleri cihazda buluyor, açıları hesaplıyor, puanı hesap dökümüyle veriyor. Önlemi uygulamadan önce deneyebiliyorsun. Sonunda sahada kullandığımız basılı formun aynısını PDF ya da Excel olarak alıyorsun. Görüntü cihazdan çıkmıyor."

## Ürün

**1. Bu proje ne yapıyor?**
Bir işi fotoğraftan, videodan ya da ölçümden ergonomik olarak değerlendiriyor, iş türüne uyan yöntemle puanlıyor ve imzalanabilir form veriyor.

**2. Yöntemi neden kullanıcı seçmiyor?**
İlk sürüm her kareyi REBA, RULA ve OWAS ile birden puanlıyordu. Ayakta koli kaldıran birine RULA puanı da veriyor, risk tablosuna en yüksek olanı taşıyordu. Aynı iş Fine-Kinney'de 126 yerine 540 görünüyordu. Şimdi önce iş türü soruluyor: oturarak ya da sabit istasyonda RULA, hareketli iş ve kaldırmada REBA, çok sayıda duruşta OWAS.

**3. 2.0'da neden alan kaldırdın?**
Uygulama yöntem eklendikçe kalabalıklaştı. "Bu ekranda analiz dışında ne var?" diye sordum; ofis kontrol listesi, rotasyon planı, maliyet hesabı ve tekrarlayan menüler çıktı. Geriye iki bölüm kaldı: Analiz ve Kayıtlar.

**4. Önce-sonra nasıl ölçülüyor?**
Yeniden ölçüm önleme bağlanıyor: aynı istasyon, görev ve yöntem. Yöntem farklıysa bağlanmıyor ve uyarıyor. Raporda tahmini senaryo ile sahada ölçülen iyileşme ayrı yazıyor.

## Teknik

**5. Eklem noktalarını nasıl buluyorsun?**
MediaPipe Pose tarayıcıda çalışıyor. Nokta kayarsa sürükleyip düzeltiyorsun; açının kaynağı (ölçülen, elle girilen, göz kararı) formda yazıyor.

**6. Veri nerede?**
Tarayıcıda (fotoğraflar IndexedDB'de) ya da masaüstü sürümde bilgisayarda. Hesap ve sunucu yok.

**7. Teknik yapı?**
Tek HTML dosyası. Türkçe ve İngilizce sayfalar aynı kaynaktan derleniyor; Windows sürümü Electron. CI, masaüstünün web ile aynı dosyalardan oluştuğunu denetliyor, yeni sürümü kendisi yayımlıyor.

**8. Excel ile PDF neden hep aynı?**
Form bir kez tanımlı: `formModels` satırları üretiyor, Excel ve PDF aynı satırları basıyor. Rehberden indirilen boş formlar da bu modelden üretiliyor.

**9. Hesabın doğru olduğunu nereden biliyorsun?**
Yöntem tabloları yayımlanmış kaynaklardan. Uygulama her değişiklikte gerçek tarayıcıda baştan sona sınanıyor. Sitedeki hesaplayan formların dokuzunda 60'ar rastgele girdi, ayrı yazılmış bir hesapla karşılaştırılıyor.

## Zor sorular

**10. Puanlar ne kadar güvenilir?**
Hesap doğru, ölçüm değişebilir. Aynı videoyu iki kişi ölçünce ne kadar fark çıktığını henüz ölçmedim. Kamera yandan değilse açı kısa çıkabiliyor; uygulama uyarıyor ama ortadan kaldırmıyor.

**11. Çalışan mahremiyeti?**
Çekimden önce bilgilendirme ve onay gerekiyor. Çalışanın adı uygulamada tutulmuyor, formda elle yazılıyor. Puan işe ait, kişinin sağlığına ya da performansına değil. Şablon: [KVKK_VE_CALISAN_BILGILENDIRME.md](KVKK_VE_CALISAN_BILGILENDIRME.md).

**12. Bu projede yaptığın bir hatayı anlat.**
Ekranı sadeleştirirken yer adı alanını son adıma taşıdık. Video tarama o alanı istiyordu, yeni kullanıcı taramayı başlatamıyordu. Kendi tarayıcımızda eski kayıt olduğu için görmedik; boş tarayıcıda tanıtım videosu çekerken çıktı. Şimdi ana akışlar boş tarayıcıda, gerçek videoyla her değişiklikte sınanıyor.

**13. Kodu yapay zekâ yazdıysa sen ne yaptın?**
Sorunu, kapsamı ve sırayı ben belirledim. RULA'nın yanlış işte kullanıldığını, formun sahadaki forma benzemesi gerektiğini ve hangi alanların fazlalık olduğunu ben söyledim. Çıkan ekranları saha gözüyle ben denetledim.

**14. Bugün baştan yapsan neyi değiştirirdin?**
İş türü sorusuyla başlardım ve formu ilk günden tek kaynaktan üretirdim. İkisi de sonradan geldi ve çok yeri değiştirdi. Silme akışını ve çekim onayını da baştan tasarlardım.

**15. BAuA'nın formunu mu kopyaladın?**
Hayır. Puanlar BAuA'nın yayımladığı yöntemden. Çizimler ve düzen bize ait, resmî belge olmadığı yazıyor ve resmî forma bağlantı veriliyor.

## Bu projede verdiğim kararlar (sorun → karar → bedel)

- **Yöntem seçimi:** Yanlış yöntem yanlış öncelik veriyordu → iş türü soruluyor, tek yöntem puanlıyor → eski kayıtlar yeniden sınıflanmadı, üç yöntemle görünmeye devam ediyor.
- **Sadelik:** Çok alan vardı → analiz dışındaki ekranlar kaldırıldı → rotasyon ve maliyet hesabı isteyen başka araç kullanacak.
- **Basılı form:** Rapor sahadaki forma benzemiyordu → çıktı o düzende, tek sayfa → yeni yöntemde düzen ayrıca düşünülüyor.
- **Tek kaynak:** Rehberdeki form uygulamadakinden farklı çıkmıştı → rehber formları uygulamadan üretiliyor → form değişince site de yeniden üretilmeli.
- **Mağaza uygulaması yok:** Aynı sayfa telefonda da çalışıyor → ayrı uygulama ve bakım yok → kamera, uygulama içi tarayıcılarda açılmayabiliyor.
- **Ortak cihazda silme:** Fotoğraflar kayıtla birlikte silinmiyordu → birlikte siliniyor → iki dokunuşla onay gerekiyor.
- **Görüntü cihazda:** Gizlilik için → sunucuya hiçbir şey gitmiyor → cihazlar arası paylaşım dosyayla yapılıyor.

## Kendini dene

Cevabı önce kendin söyle, sonra aç.

<details><summary>Ayakta sabit montaj yapan birinde hangi yöntem açılır, neden REBA değil?</summary>RULA. Yük az, risk kol, bilek ve boyunda; RULA bu bölgeleri daha ayrıntılı puanlar. REBA tüm vücudun çalıştığı işler içindir.</details>
<details><summary>KIM'de aynı iş neden kadın ve erkek için farklı puan alır?</summary>Yük ağırlığının puanı farklıdır: 12 kg erkekte 8, kadında 12. Günlük 300 kaldırmada fark dört katına çıkar.</details>
<details><summary>Örnek değerle kaydedilen formu başkası görürse ne anlar?</summary>Formun başlığında "ÖRNEK DEĞER İÇERİR, gerçek ölçüm değil" yazar; Excel, PDF ve listelerde de aynıdır.</details>

---
Son güncelleme: 17 Aralık 2026 (2.0.4).
