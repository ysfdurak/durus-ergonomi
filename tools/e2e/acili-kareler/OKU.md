# Açısı bilinen sınav kareleri

Sekiz üretilmiş kare ve her karenin gerçek açıları (`acilar.json`; `sag` ve `sol`, ölçülen beden tarafı). `test_acisi_bilinen_kareler` her
sürümde programın otomatik açılarını bunlarla karşılaştırır.

- **Nasıl üretildi:** Microsoft Rocketbox insan modelleri (MIT lisansı, © 2020 Microsoft) three.js ile bilinen açılarda pozlandı ve bilinen
  kamera yönünden çizildi. Gerçek açı, modelin eklem merkezlerinden programın kendi tanımıyla hesaplanır.
- **Seçim:** 3 kişi × 12 duruş × 6 kamera yönünden oluşan 216 karelik setten sabit aralıkla alındı; sonuca bakılarak seçilmedi. Bu kişiler
  açı kuralı yazılırken kullanılmadı.
- **Sınırı:** Üretilmiş görüntüdür; gerçek işyeri fotoğrafındaki doğruluğu göstermez.

`yana-egik.jpg` (18° yana eğik) ve `yana-duz.jpg` önden çekilmiş iki karedir; yana eğilme sorusunun doğru karede çıktığını sınar. `donuk.jpg` (24° dönük, çaprazdan) dönme sorusunu sınar. Bunlar davranışı
göstermek için seçildi, doğruluk ölçüsü değildir; ölçü `docs/PROJE.md`'de.

`iki-yan.jpg` ve `iki-on.jpg` aynı duruşun iki yönüdür (gövde 36°, üst kol 72°, dirsek 84°); hassas ölçüm ekranını sınar.
