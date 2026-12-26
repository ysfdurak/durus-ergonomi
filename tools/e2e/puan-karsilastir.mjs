// REBA ve RULA puanlarını uygulamadan bağımsız yazılmış çalışma kâğıdı tablolarıyla (referans.mjs) karşılaştırır.
// Kullanım: node tools/e2e/puan-karsilastir.mjs   (index.html'deki hesap bloğunu okur; tarayıcı gerekmez)
import fs from 'node:fs'; import { reba, rula } from './referans.mjs';
const html = fs.readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
const bas = html.indexOf('const ANG=['), son = html.indexOf('function owasCodes');
const kod = 'const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));\n' + html.slice(bas, son) + '\nreturn {calcREBA,calcRULA,ADJ0};';
const { calcREBA, calcRULA, ADJ0 } = new Function(kod)();
let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648; const pick = a => a[Math.floor(rnd() * a.length)];
let fark = 0; const n = 20000, gorulen = {};
for (let i = 0; i < n; i++) {
  const a = { trunk: Math.round(rnd() * 130 - 30), neck: Math.round(rnd() * 70 - 30), ua: Math.round(rnd() * 200 - 50), la: Math.round(rnd() * 150), wr: Math.round(rnd() * 100 - 50), kn: Math.round(rnd() * 120) };
  const j = { loadKg: pick([0, 1, 3, 6, 12]), shock: rnd() < .15, coupling: pick([0, 1, 2, 3]), legMode: pick(['stand2', 'stand1', 'sit', 'sit2', 'kneel', 'walk']), trunkTwist: rnd() < .3, trunkSide: rnd() < .3, neckTwist: rnd() < .3, neckSide: rnd() < .3, laMidline: rnd() < .3, wristTwistEnd: rnd() < .3, uaAbd: rnd() < .2, uaRaised: rnd() < .2, uaSupported: rnd() < .2, wristDev: rnd() < .3, actStatic: rnd() < .3, actRepeat: rnd() < .3, actRapid: rnd() < .2 };
  const jj = Object.assign({}, ADJ0, j); for (const k in j) (gorulen[k] ||= new Set()).add(j[k]);
  if (reba(a, j) !== calcREBA(a, jj).v || rula(a, j) !== calcRULA(a, jj).v) { fark++; if (fark <= 3) console.error('fark', JSON.stringify({ a, j })); }
}
// Elle hesaplanmış örnek (McAtamney & Corlett 1993 çalışma kâğıdı): referans tablo da aynı yanlışı taşırsa rastgele deneme görmez.
// 23 Aralık 2026: üst kol 2, ön kol 1, bilek 3, dönüş 2 hücresi iki tabloda da 3 yazılmıştı; doğrusu 4 (Kol-bilek 7, RULA 7).
{
  const r = calcRULA({ ua: 30, la: 80, wr: 20, neck: 15, trunk: 10, kn: 0 }, Object.assign({}, ADJ0, { wristTwistEnd: true, loadKg: 3, actRepeat: true }));
  if (r.p.D !== 7 || r.p.E !== 5 || r.v !== 7) { fark++; console.error('elle hesaplanan örnek tutmadı', r.p, r.v); }
}
// Formdaki her işaret ve her bacak seçeneği denemeye girer (DUR-04): iki RULA işareti (bilek dönüşü, orta hat) uzun süre hiç denenmemişti.
{
  const form = [...new Set([...html.matchAll(/data-adj="(\w+)"/g)].map(m => m[1]))].filter(k => !/^ow|^work$/.test(k)), bacak = [...(html.match(/data-adj="legMode"[^]*?<\/select>/) || [''])[0].matchAll(/value="(\w+)"/g)].map(m => m[1]);
  const eksik = form.filter(k => !gorulen[k] || gorulen[k].size < 2).concat(bacak.filter(b => !gorulen.legMode.has(b)).map(b => 'legMode=' + b));
  if (form.length < 14 || bacak.length < 5) eksik.push('form okunamadı');
  if (eksik.length) { fark++; console.error('rastgele denemede geçmeyen form alanı:', eksik.join(', ')); }
}
// Eksi açılar (27 Aralık 2026, saha-olcum-03): bilek geriye bükülünce (ekstansiyon) nötr sayılıyordu; rastgele deneme bileği yalnız
// 0…40 arasında üretiyordu ve referans.mjs aynı eksiği taşıyordu. Aşağıda her eklem, yöntemin KENDİ tanımıyla derece derece denenir:
// mutlak değer yalnız bilekte doğrudur; gövde, boyun ve üst kolda geriye hareket ayrı puanlanır.
// "Dik / nötr sayılır" payı (±5°) uygulamanın tanımıdır; RULA gövde ekstansiyonu yöntemde tanımlı değildir, uygulama 2 verir.
let eksi = 0, izgara = 0, bolge = 0;
{
  const TANIM = {
    reba: {
      trunk: v => Math.abs(v) <= 5 ? 1 : v > 0 ? (v <= 20 ? 2 : v <= 60 ? 3 : 4) : (v >= -20 ? 2 : 3),   // dik 1 · 0–20° öne ya da geriye 2 · 20–60° öne, 20° üstü geriye 3 · 60° üstü öne 4
      neck: v => v >= -5 && v <= 20 ? 1 : 2,                                                            // 0–20° öne 1 · 20° üstü öne ya da geriye 2
      ua: v => v >= -20 && v <= 20 ? 1 : v < -20 || v <= 45 ? 2 : v <= 90 ? 3 : 4,                        // 20° geriye…20° öne 1 · 20° üstü geriye ya da 20–45° öne 2 · 45–90° 3 · 90° üstü 4
      la: v => v >= 60 && v <= 100 ? 1 : 2,                                                             // 60–100° 1 · dışı 2
      wr: v => Math.abs(v) <= 15 ? 1 : 2,                                                               // 0–15° öne ya da geriye 1 · 15° üstü (iki yönde) 2
    },
    rula: {
      trunk: v => Math.abs(v) <= 5 ? 1 : v < 0 ? 2 : v <= 20 ? 2 : v <= 60 ? 3 : 4,                       // dik 1 · 0–20° 2 · 20–60° 3 · 60° üstü 4 · geriye: yöntemde yok, uygulama 2
      neck: v => v < -5 ? 4 : v <= 10 ? 1 : v <= 20 ? 2 : 3,                                             // 0–10° 1 · 10–20° 2 · 20° üstü 3 · geriye 4
      ua: v => v >= -20 && v <= 20 ? 1 : v < -20 || v <= 45 ? 2 : v <= 90 ? 3 : 4,
      la: v => v >= 60 && v <= 100 ? 1 : 2,
      wr: v => Math.abs(v) <= 5 ? 1 : Math.abs(v) <= 15 ? 2 : 3,                                        // nötr 1 · 0–15° iki yönde 2 · 15° üstü iki yönde 3
    },
  };
  const NOTR = { trunk: 0, neck: 0, ua: 0, la: 80, wr: 0, kn: 0 }, hesap = { reba: calcREBA, rula: calcRULA }, yaz = (...x) => { eksi++; if (eksi <= 12) console.error(...x); };
  // 1) Tek eklem, derece derece (−60…150): parça puanı yöntemin tanımıyla aynı.
  for (const M of ['reba', 'rula']) for (const k of Object.keys(TANIM[M])) for (let v = -60; v <= 150; v++) {
    const p = hesap[M](Object.assign({}, NOTR, { [k]: v }), Object.assign({}, ADJ0)).p[k]; izgara++;
    if (p !== TANIM[M][k](v)) yaz(`${M} ${k} ${v}°: uygulama ${p}, tanım ${TANIM[M][k](v)}`);
  }
  // 2) Eksi açıların birleşimi: son puan bağımsız referansla aynı (eşiklerin iki yanı; 4.224 duruş × 3 işaret takımı).
  const J = [{}, { wristDev: true, loadKg: 6, coupling: 1 }, { legMode: 'stand1', trunkTwist: true, neckSide: true, uaAbd: true, wristTwistEnd: true, actRepeat: true }];
  for (const trunk of [-40, -21, -20, -6, -5, 0]) for (const neck of [-30, -6, -5, 0]) for (const ua of [-50, -21, -20, 0]) for (const wr of [-50, -16, -15, -6, -5, 0, 5, 6, 15, 16, 50]) for (const la of [80, 30]) for (const kn of [0, 45]) for (const j of J) {
    const a = { trunk, neck, ua, la, wr, kn }, jj = Object.assign({}, ADJ0, j), jr = Object.assign({ coupling: 0, loadKg: 0, legMode: 'stand2' }, j); izgara++;
    if (reba(a, jr) !== calcREBA(a, jj).v || rula(a, jr) !== calcRULA(a, jj).v) yaz('eksi açı ızgarası', JSON.stringify({ a, j }), 'REBA', calcREBA(a, jj).v, reba(a, jr), 'RULA', calcRULA(a, jj).v, rula(a, jr));
  }
  // 3) Çizim ile hesap: açı çizimindeki bölgeye dokununca yazılan açı, o bölgenin üstünde yazan puanı verir (aciSvg data-az ile aynı kural).
  const m = html.match(/function aciBolge\(M,k\)\{[^]*?\n\}/);
  if (!m) yaz('aciBolge okunamadı');
  else {
    const aciBolge = new Function(m[0] + '\nreturn aciBolge;')();
    for (const M of ['reba', 'rula']) for (const k of ['trunk', 'neck', 'ua', 'la', 'wr', 'kn']) {
      if (M === 'rula' && k === 'kn') continue;   // RULA diz açısını kullanmaz; formda da çizilmez (usesAng)
      const Z = aciBolge(M, k), lo = Z[0][0], hi = Z[Z.length - 1][1];
      if (k === 'wr' && lo >= 0) yaz(`${M} bilek çizimi eksi bölge sunmuyor: bu deneme boşa çıkar`);
      Z.forEach(([a, b, t], i) => {
        const orta = a === lo && a < 0 ? b - 12 : b === hi ? a + 15 : (a + b) / 2, v = Math.round(a <= 0 && b >= 0 && i ? 0 : orta);
        const p = hesap[M](Object.assign({}, NOTR, { [k]: v }), Object.assign({}, ADJ0)).p, puan = k === 'kn' ? '+' + (p.legs - 1) : String(p[k]); bolge++;
        if (puan !== t) yaz(`${M} ${k} çizimi: [${a}, ${b}] bölgesinde ${t} yazıyor, dokununca ${v}° yazılır, hesap ${puan}`);
      });
    }
  }
  // 4) Bilek açısı yön gözetmeden karşılaştırılır: hesapta ve çalışma kâğıdı satırında çıplak "a.wr <" / "a.wr >" kalmamalı.
  const ciplak = [...html.matchAll(/(?<!Math\.abs\()a\.wr\s*(?:<=|>=|<|>)/g)].length;
  if (ciplak) yaz(`bilek açısı ${ciplak} yerde mutlak değersiz karşılaştırılıyor (a.wr<… ya da a.wr>…)`);
  fark += eksi;
}
console.log(`${n} rastgele duruş, ${izgara} ızgara duruşu (eksi açılar), ${bolge} çizim bölgesi · REBA/RULA farkı: ${fark}`); process.exit(fark ? 1 : 0);
