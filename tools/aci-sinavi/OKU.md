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

## Gerçek videoyla

Kaynak: [stanfordnmbl/opencap-test-data](https://github.com/stanfordnmbl/opencap-test-data) (`Data/labvalidation-fixtures` ve
`Data/sync_2-cameras`). Lisansı belirtilmediği için video ve kare depoya konmaz.

1. Depoyu `otd` adıyla çalışma klasörüne al, `python kareler.py` → `k/` ve `g.json`.
2. `olc.py 1 g.json`, çıktısı ikiye bölünerek `og0.json` ve `og1.json`.
3. `node <depo>/tools/aci-sinavi/gercek.mjs`. Kamera ile ölçüm arasındaki zaman kayması diz hareketinden bulunur.

**Önce referansı sına:** dik duran kişide gövde ve diz sıfıra yakın çıkmalı. İlk denemede resimdeki kalça noktası kullanılınca gövde 9° geriye
yatık çıktı; bu yüzden anatomik kalça merkezi (`RHJC_study`, `LHJC_study`) esas alınır.

**İki yön ve ekler (29 Aralık 2026):** yana eğilme, dönme ve kol açıklığı ile puan farkı `ikiyon.mjs` ile hesaplanır.

**Ek açılar ağı (30 Aralık 2026):** `uret-cok.py` (30 kişi, rastgele duruş) → `kareler.py`/ölçüm → `ozellik.mjs` (63 sayı) → `egit.py "(32,)3"` (`ag.json`) →
`boyun.py` (puan basamağı, açma katsayısı). Betikler çalışma klasöründeki dosya adlarını bekler; avatarlar Microsoft Rocketbox (MIT), depoya konmaz.
Sınama kişileri (Adult 13–15 ve üç meslek modeli) eğitime girmez.

**Gerçek kişide sınama (29 Aralık 2026):** üretilmiş karede geçen her kural yayından önce gerçek kişide de denenir. Tarayıcıda açılan egzersiz videosu
duraklatılır, kare `yeni` ve `ekAcilar` ile ölçülür. En değerlisi döner platformda duran kişi ("360 turnaround pose reference"): duruş aynı, açı da aynı kalmalı.
Arkadan görünen kareler mutlaka olsun; ağın hatası orada çıktı. Video indirilmez, kare depoya konmaz.

**Gerçek kişiyle eğitim (30 Aralık 2026), `gercek/`:** önden ve yandan aynı anı gösteren kareler `l.json`, döner platform kareleri `ld.json` olarak listelenir,
`olc_hiz.py` ile ölçülür. `uc.py` iki yönden, `doner_coz.py` dönen kareden üç boyutlu duruşu çözer. `xyaz.mjs` ve `doner.mjs` ağın girdisini yazar, `gercek-egit.py`
eğitir, oyuncuları ayırarak sınar ve `ag2.json` (EK_AG2) verir. Boyun için kullanılmaz: çözülen boyun dik duranda da 14–24° çıkıyor.

**Beş kameralı kaldırma verisi (29 Aralık 2026), `sync/`:** SyncMMH vücut noktaları (Sehee Jung ve Xu Xu, NC State, 2026, CC BY 4.0, github.com/s2h22/SyncMMH);
veri depoya konmaz. Sıra: `oku.c` ve `basla.py` (metni ikili dosyaya çevirir, blok dizini) → `kal2.py` (kamera yerleri) → `ger.py` (her karenin doğru duruşu, öteki
kameralardan) → `oz.py`, `fz.py` (girdi, gerçek açı, programın açısı) → `k1.py` (dönme ve yana eğilme karşılaştırması), `k2.py`, `k3.py` (gövde, dirsek, diz) →
`k4.py a` ve `k4.py b` (EK_AG3, DZ_AG). `dene.mjs` programın kendi koduyla bütün sınama kümelerini ölçer. Betikler çalışma klasöründeki yolları bekler.

**Hassas ölçüm (29 Aralık 2026), `iki-yon/`:** `iki.mjs` programdaki `ikCoz` ile aynı çözüm. `kes.py` OpenCap videolarından aynı ana ait kareleri keser (kameralar arası kayma elle yazılı;
kaymayı düzeltmeden karşılaştırma yapma). `t1.mjs`, `t3.mjs` otomatik noktayla tek kare ve iki yön; `t2.mjs` elle konmuş nokta benzetimi; `t4.mjs` ± tahmininin denetimi; `art.mjs` uyuşmazlık
eşiği; `kol.mjs`, `kar.mjs` 2B ve 3B payının taranması. Betikler çalışma klasöründeki yolları bekler.
