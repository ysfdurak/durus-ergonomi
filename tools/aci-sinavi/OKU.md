# Açı sınavı: programın açı hatası nasıl ölçüldü

Gerçek fotoğrafta doğru açıyı bilmeyiz. Burada tersinden gidilir: insan modeli bilinen açıda pozlanır, bilinen kamera yönünden çizilir,
kare programa verilir ve okunan açı gerçekle karşılaştırılır.

1. **Modeller:** [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) (MIT). Boş bir çalışma klasöründe `av/<kişi>/a.fbx` ve
   `*_color*.png` dokuları. Depoya konmaz (her biri yaklaşık 80 MB). `npm i three@0.170`.
2. **Kareler:** `python3 <depo>/tools/aci-sinavi/uret.py` → `kare/` ve `kare.json` (gerçek eklem yerleri).
3. **Ölçüm:** Python 3.11 ve `mediapipe==0.10.21`; `python olc.py 1` (1 orta, 2 büyük model). Model dosyası programdakiyle bit bit aynı.
4. **Tablo:** `node <depo>/tools/aci-sinavi/tablo.mjs kare.json`. Açılar `source.html`'deki fonksiyonlarla hesaplanır.

`hesap.mjs` içindeki `yeni`, programdaki `aciBirlestir` ile aynı kuralı taşır; biri değişirse öteki de değişmeli.
Her sürümde koşan küçük hâli: `tools/e2e/acili-kareler/`.
