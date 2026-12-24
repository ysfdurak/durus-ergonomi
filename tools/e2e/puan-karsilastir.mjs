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
  const a = { trunk: Math.round(rnd() * 130 - 30), neck: Math.round(rnd() * 70 - 30), ua: Math.round(rnd() * 200 - 50), la: Math.round(rnd() * 150), wr: Math.round(rnd() * 40), kn: Math.round(rnd() * 120) };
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
console.log(`${n} rastgele duruş · REBA/RULA farkı: ${fark}`); process.exit(fark ? 1 : 0);
