// Aydınlatma referansları EN 12464-1'deki Ēm (lx) ve U₀ ile aynı mı? (18 Aralık 2026: "Kaba montaj, yükleme-boşaltma"
// satırı iki farklı işi tek satırda 200 lx / U₀ 0,40 diye birleştiriyordu; standartta kaba montaj 200 lx / 0,60,
// yükleme rampası 150 lx / 0,40.) ysfdurak.com rehberindeki hesaplayıcı da aynı değerleri kullanır (public/js/hesaplayicilar.js).
// 29 Aralık 2026: depo satırları 2021 baskısına geçti (eski baskı rampaya 150 lx, paketlemeye U₀ 0,60 veriyordu).
// Çalıştırma: node tools/lux-kontrol.mjs
import { readFileSync } from 'node:fs';
const BEKLENEN = { corr: [100, 0.4], store: [100, 0.4], rack: [150, 0.5], open: [200, 0.4], pick: [300, 0.5], ramp: [200, 0.4], coarse: [200, 0.6], med: [300, 0.6], office: [500, 0.6], fine: [750, 0.7], vfine: [1000, 0.7] };
let hata = 0;
for (const dosya of ['tools/i18n/source.html', 'uygulama.js', 'en/uygulama.js']) {
  const m = readFileSync(new URL('../' + dosya, import.meta.url), 'utf8').match(/const LUX=(\[[^;]*\]);/);
  if (!m) { console.error(`${dosya}: LUX tablosu bulunamadı`); hata++; continue; }
  const lux = Function(`return ${m[1]}`)();
  const anahtar = lux.map((x) => x[0]);
  if (JSON.stringify(anahtar) !== JSON.stringify(Object.keys(BEKLENEN))) { console.error(`${dosya}: satırlar farklı: ${anahtar}`); hata++; }
  for (const [k, , e, u] of lux) if (BEKLENEN[k] && (BEKLENEN[k][0] !== e || BEKLENEN[k][1] !== u)) { console.error(`${dosya}: ${k} ${e} lx / ${u} ≠ ${BEKLENEN[k].join(' lx / ')}`); hata++; }
}
console.log(hata ? `lux-kontrol: ${hata} sorun` : 'lux-kontrol: tamam (EN 12464-1:2021)');
process.exit(hata ? 1 : 0);
