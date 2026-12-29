// Gürültü, titreşim, ısı (WBGT) ve OCRA: hesaplar yayımlanmış örnek ve tablolarla aynı mı? (29 Aralık 2026)
// Kullanım: node tools/e2e/ortam-ve-ocra.mjs   (index.html'deki hesap bloklarını okur; tarayıcı gerekmez)
//   Gürültü: HSE L108'deki örnek (aktaran: assess.unisim.co.uk/ergo/knowledge-base/noise).
//   Titreşim: AB "Non-binding guide to good practice" (2002/44/EC), Bölüm I Ek E.1–E.2, Bölüm II Ek E.1–E.2.
//   Isı: ISO 7243:2017 Ek A, Tablo A.1 ve iki denklem.
//   OCRA: Occhipinti ve Colombini'nin kontrol listesi (özgün form ve süre çarpanları; INSHT belgesindeki toplam ve bantlar).
import fs from 'node:fs';
const html = fs.readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
const blok = (bas, son) => { const a = html.indexOf(bas), b = html.indexOf(son, a + 1); if (a < 0 || b < a) throw new Error('hesap bloğu bulunamadı: ' + bas); return html.slice(a, b); };
const F = new Function(`
  const nul=(nm)=>({v:null,nm}), f2=v=>v.toFixed(2).replace('.',','), pctS=v=>'%'+v, sicakUyari=()=>'';
  ${blok('const WBGT_TABLO=', '\n')}
  ${blok('const OCRA_DUR=', '\n')}
  return {${blok("noise:{g:'Ortam", "light:{g:'Ortam")} ${blok("ocra:{g:'Tekrarlı iş'", '\n});')}};`)();
let hata = 0, n = 0;
const bak = (ad, bulunan, beklenen, pay = 0) => { n++; const tamam = typeof beklenen === 'number' ? Math.abs(bulunan - beklenen) <= pay + 1e-9 : bulunan === beklenen; if (!tamam) hata++; console.log(`${tamam ? 'uygun ' : 'HATA  '}${ad} · ${typeof bulunan === 'number' ? +bulunan.toFixed(3) : bulunan} / ${beklenen}`); };

// --- Gürültü ---
const gur = (rows, peak = '') => F.noise.calc({ rows: rows.map(([L, T]) => ({ L, T })), peak });
bak('L108: 80 dB 5 sa, 86 dB 2 sa, 95 dB 45 dk', gur([[80, 5], [86, 2], [95, .75]]).v, 87, .5);
bak('L108 puanı (100 puan = 85 dB)', 100 * 10 ** ((gur([[80, 5], [86, 2], [95, .75]]).v - 85) / 10), 145, 3);
for (const [L, T] of [[88, 4], [91, 2], [94, 1]]) bak(`3 dB kuralı: ${L} dB ${T} sa = 85 dB 8 sa`, gur([[L, T]]).v, 85, .05);
for (const [L, lv] of [[79.9, 1], [80, 2], [84.9, 2], [85, 3], [86.9, 3], [87, 4]]) bak(`eşik ${L} dB(A)`, gur([[L, 8]]).lv, lv);
for (const [p, lv] of [[134, 1], [135, 2], [137, 3], [140, 4]]) bak(`tepe ${p} dB(C)`, gur([[70, 8]], p).lv, lv);

// --- Titreşim ---
const tit = (kind, rows) => F.vib.calc({ kind, rows: rows.map(([a, T]) => ({ a, T })) });
bak('Çalı kesici 4 m/s² 4,5 sa', tit('hav', [[4, 4.5]]).v, 3, .05);
bak('Üç alet: 4 (2,5 sa), 3 (1 sa), 20 (15 dk)', tit('hav', [[4, 2.5], [3, 1], [20, .25]]).v, 4.3, .05);
bak('Üç alet: eylem üstü, sınır altı', tit('hav', [[4, 2.5], [3, 1], [20, .25]]).lv, 3);
bak('Hasat makinesi y ekseni 1,4 × 0,4, 6,5 sa', tit('wbv', [[1.4 * .4, 6.5]]).v, .5, .05);
// Teslimat şoförü: rehber her ekseni ayrı toplar (x 0,3 · y 0,4 · z 0,4), en yükseğini alır.
const eks = [[1.4 * .5, 1.4 * .2, .3], [1.4 * .3, 1.4 * .3, .4], [.9, .3, .4]].map(([f, k, b]) => { const v = tit('wbv', [[f, 1], [k, 6]]).v; bak('Forklift 1 sa + kamyon 6 sa, tek eksen', v, b, .05); return v; });
const karma = tit('wbv', [[.9, 1], [1.4 * .3, 6]]).v;   // form "en yüksek eksen" ister: forklift z, kamyon y
bak('Eksenler karışınca sonuç güvenli yönde yüksek', karma >= Math.max(...eks) && karma - Math.max(...eks) < .1, true);

// --- Isı ---
const isi = (o) => F.heat.calc({ env: 'in', tnw: 25, tg: 35, ta: 30, M: '300', acc: '1', ...o });
const ref = (M, acc) => { const r = isi({ M: String(M), acc }); return (.7 * 25 + .3 * 35) - r.v; };
bak('WBGT iç ortam 0,7·25 + 0,3·35', isi({}).txt, '28,0°'); bak('WBGT güneşte 0,7·25 + 0,2·35 + 0,1·30', isi({ env: 'out' }).txt, '27,5°');
const TABLO = { 115: [33, 32], 180: [30, 29], 300: [28, 26], 415: [26, 23], 520: [25, 20] };
// Referans, standardın denklemi ile tablosundan düşük olanıdır (karar 29 Aralık 2026).
for (const [M, t] of Object.entries(TABLO)) for (const acc of ['1', '0']) { const den = acc === '1' ? 56.7 - 11.5 * Math.log10(M) : 59.9 - 14.1 * Math.log10(M); bak(`WBGT referansı ${M} W, ${acc === '1' ? 'alışık' : 'alışık değil'}`, ref(M, acc), Math.min(den, t[acc === '1' ? 0 : 1]), .001); }

// --- OCRA ---
const bos = { hand: 'r', min: 450, rec: '0', dyn: '0', sta: '0', fm: '0', fi: '0', fx: '0', sh: '0', ovh: '0', elb: '0', wri: '0', grp: '0', ste: '0', phy: '0', org: '0' };
const oc = (o) => F.ocra.calc({ ...bos, ...o });
for (const [dk, c] of [[60, .5], [120, .5], [121, .65], [180, .65], [181, .75], [240, .75], [241, .85], [300, .85], [301, .925], [360, .925], [361, .95], [420, .95], [421, 1], [480, 1]]) bak(`süre çarpanı ${dk} dk`, oc({ min: dk, fx: '24', rec: '10', dyn: '6' }).v, Math.round(400 * c) / 10, .05);
const puan = (id) => F.ocra.fields.find((f) => f.id === id).o.map((x) => +x[0]).join(' ');
for (const [id, p] of Object.entries({ rec: '0 2 3 4 6 10', dyn: '0 1 3 4 6 8 10', sta: '0 2.5 4.5', fx: '0 6 12 24 32', fi: '0 4 8 16 24', fm: '0 2 4 6 8', sh: '0 1 2 6 12 24', elb: '0 2 4 8', wri: '0 2 4 8', grp: '0 2 4 8', ste: '0 1.5 3', phy: '0 2 3', org: '0 1 2' })) bak('puanlar ' + id, puan(id), p);
bak('sıklık: dinamik ve statikten yükseği', oc({ dyn: '3', sta: '4.5' }).v, 4.5); bak('duruş: en yüksek bölge + stereotipi', oc({ sh: '2', elb: '4', wri: '8', ste: '3' }).v, 11); bak('kuvvet basamakları toplanır', oc({ fm: '2', fi: '4', fx: '6' }).v, 12);
for (const [o, lv] of [[{ rec: '6', ste: '1.5' }, 1], [{ rec: '10' }, 2], [{ rec: '10', dyn: '4' }, 3], [{ rec: '10', dyn: '6' }, 4]]) bak('bant ' + oc(o).v, oc(o).lv, lv);
console.log(`${n} karşılaştırma · ${hata} hata`); process.exit(hata ? 1 : 0);
