# Durum

Bu tablo projenin şu anki gerçek durumudur; ayrıntı `docs/` altındaki proje rehberindedir.
Her sürümde ya da doğrulamada güncellenir; `tools/durum-kontrol.mjs` CI'da tutarlılığını denetler (şablon: ysfdurak.com/sablonlar/durum).

| Alan | Değer |
|---|---|
| **Sürüm** | sürüm numarası yok (web); yayın notları `RELEASE_NOTES.md`, Windows paketi sürümleri GitHub Releases'ta |
| **Son doğrulama** | 2026-12-16 · Sade menü ve 21 yöntem: 24 arayüz sınaması Chromium'da geçti, form çıktıları gerçek Microsoft Excel'de örneklemle açıldı (REBA, RULA, KIM kaldırma, NIOSH, çok görevli NIOSH); denenmeyen: gerçek telefonda kamera ve paylaşım · önceki: 2026-12-15 · aşağıdaki kararlar ortak geri bildirim penceresiyle (#55, #56, #59, #60) birleştirildi; sayfalar yeniden üretildi, arayüz testleri Chromium'da geçti · önceki: 2026-12-14 · kullanıcı kararları uygulandı: OCRA'da bölüm başına “Bu bölümde sorun yok (tümü 0)” ve kayıt/CSV/PDF'te “toplu seçildi” işareti; KIM-LHC duruş ağırlığında resmî BAuA formuna (dile göre, 2. sayfa, yeni sekme) bağlantı; Nordik az katılım ve Fine-Kinney F 10 eşiği için “İşyeri kuralları” (varsayılan etiketi, “İşyeri kuralı” metni, yedekle taşınma); `tools/e2e/arayuz-test.py` Chromium'da geçti · önceki: 2026-12-14 · incelemenin kalan maddeleri: İngilizcede tarih “1 Dec 2026” (ekran, PDF, Excel), rapordaki yöntem sınırlılıkları kullanıcıya dönük, KIM-LHC duruş satırlarında yazılı kaynak olmadığı ekranda, OCRA puanı ekranda ve CSV'de aynı; ana daldaki diğer 47 bulgu yeniden denendi, hiçbiri yeniden üretilmedi; ürün kararı gereken 4 madde kullanıcıya soruldu · önceki: 2026-12-14 · kullanıcı gözüyle incelemenin doğrulanan bulguları düzeltildi (önce–sonra aynı yöntem, yeniden ölçüm güncel durum, İngilizce sayfa ve dışa aktarmalarda Türkçe, aralık denetimi, Escape); `tools/e2e/arayuz-test.py` Chromium'da geçti · önceki: 2026-12-08 · CSP satır içi betik için 'unsafe-inline' yerine derlemede hesaplanan SHA-256 özetleri (tools/i18n/build.mjs); dil bağlantısındaki satır içi onclick yerine data-dil + dinleyici; TR/EN sayfa CSP ihlalsiz açıldı, dil seçimi saklanıyor; REBA/RULA 20000 rastgele duruşta fark 0, 3B açı denetimi geçti; ortak ajan (gezgin, telefon, erişilebilirlik, dosya) 0 bulgu · önceki: 2026-12-01 · GitHub proje denetim kaydı (GH-001…038) gözden geçirmesi, CI yeşil |
| **Test** | `kontroller.yml`: i18n derleme, REBA/RULA tabloları, 3B açılar, arayüz testleri (`tools/e2e/arayuz-test.py`, Chromium), SW önbellek sürümü, masaüstü paketinin web ile eşitliği (`tools/masaustu-esit.mjs`) · `masaustu.yml`: gerçek Electron penceresi tarayıcıyla karşılaştırılır |
| **Demo** | https://durus.ysfdurak.com/ |
| **Yayın** | Cloudflare Workers (statik varlık, `cf-derleme.yml`); Windows paketi `masaustu.yml` |
| **Bilinen sınır** | Poz tahmini yardımcıdır, ölçüm değildir; puanlar ergonomi uzmanınca doğrulanmadı. |
| **Sonraki adım** | İsteğe bağlı: piktogramları uygulamada göstermek için BAuA'dan yazılı izin (izin gelmeden yalnız bağlantı). Ergonomi uzmanı incelemesi (kullanıcı ayarlayacak). |

Commit bilgisi bilerek bu tabloda yok: belge kendi commit'ini yazamaz; doğrulanan commit, CI çalıştırmasının özetinde görünür.
