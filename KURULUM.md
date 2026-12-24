# Duruş: kurumda kurulum (Windows)

Electron (Chromium) masaüstü uygulaması, Windows 10/11 x64. Sunucu, veritabanı ya da internet bağlantısı gerekmez; veri kullanıcının bilgisayarında kalır.

> **Kısaca:** [Sürümler](https://github.com/ysfdurak/durus-ergonomi/releases) sayfasından `Durus-<sürüm>-kurulum.exe` (kurulum) ve `Durus-<sürüm>-tasinabilir.exe` (kurulumsuz) indirin,
> özetini doğrulayın, aşağıdaki sessiz kurulum komutuyla ya da Intune/SCCM ile dağıtın.

## 1. İndirip doğrulayın

```powershell
Get-FileHash .\Durus-<sürüm>-kurulum.exe -Algorithm SHA256   # SHA256SUMS.txt ile karşılaştırın
```

## 2. Tek bilgisayar

İndirilen dosyayı çalıştırın (ya da zip'i açıp `.exe`'yi başlatın). Kod imzası olmadığı için Windows SmartScreen
"Tanınmayan yayımcı" uyarısı verebilir: **Ek bilgi → Yine de çalıştır**. Kurumda bu uyarı yerine aşağıdaki yöntemle
özetine güvenerek izin verin.

## 3. Kurumsal dağıtım (Intune, SCCM, GPO)

```powershell
Durus-<sürüm>-kurulum.exe /S                 # sessiz kurulum, kullanıcı başına (%LOCALAPPDATA%\Programs\Duruş)
Durus-<sürüm>-kurulum.exe /S /D=C:\Uygulamalar\Durus   # klasör seçerek (/D en sonda, tırnaksız)
```

| Yöntem | Not |
|---|---|
| **Intune (Win32 uygulama)** | Paketi `IntuneWinAppUtil.exe -c <klasör> -s <dosya> -o <çıktı>` ile `.intunewin` yapın; yükleme komutu yukarıdaki satır, kaldırma `"%LOCALAPPDATA%\Programs\Duruş\Uninstall Duruş.exe" /S`. Algılama kuralı: program dosyasının varlığı. |
| **SCCM / MECM** | Aynı komutlarla "Uygulama"; algılama: dosya varlığı ve sürüm. |
| **GPO** | Başlangıç betiğiyle zip'i ağ paylaşımından kopyalayın; masaüstü kısayolunu Tercihler → Kısayollar ile verin. |
| **AppLocker / WDAC** | Kod imzası yok: kuralı **dosya özetiyle** (SHA256) yazın; her yeni sürümde güncelleyin. |

## 4. BT için: veri nerede, dışarıya ne gider?

| Soru | Cevap |
|---|---|
| Veri nerede? | `%APPDATA%\Durus` (kayıtlar, fotoğraflar; uygulama içi yedekleme ile dışa alınır) |
| Dışarıya ne gider? | Kullanım ölçümü ya da sayaç yok. Haftada bir, açılıştan 8 sn sonra `api.github.com`'dan son sürüm numarasını **okur** (veri göndermez), yenisi varsa kullanıcıya indirme sayfasını önerir. Kurumda kapatmak için sistem ortam değişkeni: `DURUS_GUNCELLEME=kapali` (Intune/GPO ile). Elle denetim (Yardım → Güncellemeleri denetle) açık kalır. |
| Geri bildirim nereye gider? | Alttaki ve Yardım menüsündeki “Geri bildirim ver” yalnız e-posta/GitHub bağlantısı açar, veri göndermez; varsayılan alıcı geliştiricidir (iletisim@ysfdurak.com). Kurum kendi adresine yönlendirmek ya da kapatmak isterse: masaüstünde `Duruş.exe`'nin yanına veya kullanıcı veri klasörüne `geri-bildirim.json` → `{"adres": "isg@kurum.example"}` ya da `{"kapali": true}`; web kurulumunda `index.html` ve `en/index.html` içindeki `geri-bildirim.js` etiketine `data-adres="…"` ya da `data-kapali`. Kurum adresi yazılınca GitHub düğmesi gizlenir. |
| Güncelleme? | Kendiliğinden güncellenmez. Yeni sürüm aynı yolla dağıtılır; kullanıcı verisi korunur. |
| Yönetici hakkı? | Gerekmez (kullanıcı başına kurulum). Bilgisayar geneli için /D ile Program Files seçilir ve yönetici gerekir. |

## 5. Kullanıyorsanız haber verin (isteğe bağlı)

Kurumunuzda kullanıyorsanız [bir e-posta](mailto:iletisim@ysfdurak.com?subject=Duruş%20kurumda%20kullan%C4%B1l%C4%B1yor)
bizi sevindirir ve güvenlik güncellemelerinden haberdar olmanızı sağlar. Uygulama kendiliğinden bildirim göndermez.

## 6. Lisans

PolyForm Shield 1.0.0: kişisel, okul ve kurum içi kullanım ücretsizdir ve izin gerektirmez; satış ve rakip ürün yazılı
izne bağlıdır (`LICENSE.md`).

---

## English summary

Duruş is a Windows desktop app; no server, database or internet connection needed, data stays on the PC
(`%APPDATA%\Duruş`). Download from [Releases](https://github.com/ysfdurak/durus-ergonomi/releases), verify the SHA256,
then deploy with the silent command above (Intune Win32 app, SCCM or GPO). The app is not code-signed: allow it by
file hash (AppLocker/WDAC). It sends no analytics; once a week, on start, it reads the latest version number from api.github.com (nothing is sent). Set the system environment variable `DURUS_GUNCELLEME=kapali` to turn that off. Feedback (“Give feedback”) only opens an email/GitHub link and sends nothing; to route it to your own address put `geri-bildirim.json` with `{"adres": "…"}` (or `{"kapali": true}`) next to the exe or in the user data folder; on a web install add `data-adres` to the `geri-bildirim.js` tag. Licence: PolyForm Shield 1.0.0 (free for
personal, school and internal use).
