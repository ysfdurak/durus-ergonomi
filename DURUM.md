# Durum

Bu tablo projenin şu anki gerçek durumudur; ayrıntı `docs/` altındaki proje rehberindedir.
Her sürümde ya da doğrulamada güncellenir; `tools/durum-kontrol.mjs` CI'da tutarlılığını denetler (şablon: ysfdurak.com/sablonlar/durum).

| Alan | Değer |
|---|---|
| **Sürüm** | sürüm numarası yok, yayın tarihleri sürüm notlarında / commit geçmişinde |
| **Son doğrulama** | 2026-12-14 · geri bildirim ortak pencereye taşındı (ysfdurak.com/sablonlar/geri-bildirim; kurum adresi web etiketinde ve masaüstünde geri-bildirim.json; Yardım menüsünde “Geri bildirim ver”) · alttaki “Geri bildirim ver” bölümü eklendi (e-posta ve GitHub yolu; kayıt gönderilmez, açılışta dış istek yok; masaüstünde mailto açılıyor); `test_geri_bildirim` iki dilde geçti · kullanıcı gözüyle incelemenin doğrulanan bulguları düzeltildi (önce–sonra aynı yöntem, yeniden ölçüm güncel durum, İngilizce sayfa ve dışa aktarmalarda Türkçe, aralık denetimi, Escape); `tools/e2e/arayuz-test.py` Chromium'da geçti · önceki: 2026-12-08 · CSP satır içi betik için 'unsafe-inline' yerine derlemede hesaplanan SHA-256 özetleri (tools/i18n/build.mjs); dil bağlantısındaki satır içi onclick yerine data-dil + dinleyici; TR/EN sayfa CSP ihlalsiz açıldı, dil seçimi saklanıyor; REBA/RULA 20000 rastgele duruşta fark 0, 3B açı denetimi geçti; ortak ajan (gezgin, telefon, erişilebilirlik, dosya) 0 bulgu · önceki: 2026-12-01 · GitHub proje denetim kaydı (GH-001…038) gözden geçirmesi, CI yeşil |
| **Test** | `kontroller.yml`: i18n derleme, REBA/RULA tabloları, 3B açılar, arayüz testleri (`tools/e2e/arayuz-test.py`, Chromium), SW önbellek sürümü |
| **Demo** | https://durus.ysfdurak.com/ |
| **Yayın** | Cloudflare Workers (statik varlık, `cf-derleme.yml`); Windows paketi `masaustu.yml` |
| **Bilinen sınır** | Poz tahmini yardımcıdır, ölçüm değildir; puanlar ergonomi uzmanınca doğrulanmadı. |
| **Sonraki adım** | Ergonomi uzmanı incelemesi (kullanıcı ayarlayacak). |

Commit bilgisi bilerek bu tabloda yok: belge kendi commit'ini yazamaz; doğrulanan commit, CI çalıştırmasının özetinde görünür.
