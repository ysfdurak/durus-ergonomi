// Yayımlanmış çözümlü örnekler: puanları bizim üretmediğimiz vakalarla sınama (22 Aralık 2026).
// Kullanım: node tools/e2e/yayimlanmis-ornekler.mjs   (index.html'deki hesap bloklarını okur; tarayıcı gerekmez)
//   REBA ve RULA: ErgoPlus adım adım kılavuzlarının örnekleri (ergo-plus.com/reba-assessment-tool-guide, …/rula-assessment-tool-guide).
//   NIOSH: Applications Manual for the Revised NIOSH Lifting Equation, 94-110 (2021 baskısı), örnek 1–6; değerler inç ve libre.
// NIOSH kılavuzu ABD birimleriyle (51 lb, 10 inç) ve yuvarlanmış çarpanlarla hesaplar; Duruş metrik denklemi (23 kg, 25 cm)
// kullanır. İkisi de kılavuzdadır, aralarında en çok %4 fark çıkar ve metrik olan biraz daha temkinlidir.
import fs from 'node:fs';
const html = fs.readFileSync(new URL('../../index.html', import.meta.url), 'utf8');
const blok = (bas, son) => { const a = html.indexOf(bas), b = html.indexOf(son); if (a < 0 || b < a) throw new Error('hesap bloğu bulunamadı: ' + bas); return html.slice(a, b); };
const { calcREBA, calcRULA, ADJ0 } = new Function('const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));\n' + blok('const ANG=[', 'function owasCodes') + '\nreturn {calcREBA,calcRULA,ADJ0};')();
const { nioshParts, fmAt } = new Function(blok('const NF_KEYS=', 'const liLevel=') + '\nreturn {nioshParts,fmAt};')();
let hata = 0; const bak = (ad, tamam, ayrinti) => { if (!tamam) hata++; console.log((tamam ? 'uygun ' : 'HATA  ') + ad + ' · ' + ayrinti); };

const r = calcREBA({ trunk: 15, neck: 10, ua: 100, la: 50, wr: 20, kn: 0 }, { ...ADJ0, trunkTwist: true, uaRaised: true, uaAbd: true, wristDev: true, loadKg: 7, coupling: 1, actRepeat: true });
bak('REBA örneği', r.v === 9 && r.p.A === 3 && r.p.B === 10, `A ${r.p.A}/3, B ${r.p.B}/10, puan ${r.v}/9`);
const u = calcRULA({ trunk: 15, neck: 15, ua: 85, la: 55, wr: 20, kn: 0 }, { ...ADJ0, neckTwist: true, uaAbd: true, wristDev: true, loadKg: 5, actRepeat: true });
bak('RULA örneği', u.v === 7, `puan ${u.v}/7`);

// [örnek, yük lb, H, V, D (inç), A derece, kaldırma/dk, süre sütunu, kavrama, kılavuzdaki RWL lb]
const NIOSH = [
  ['1 başlangıç', 44, 23, 15, 48, 0, .2, 0, 1, 16.3], ['1 varış', 44, 23, 63, 48, 0, .2, 0, 1, 14.5],
  ['2 başlangıç', 35, 15, 27, 17, 0, .2, 0, 2, 28.0], ['2 varış', 35, 20, 10, 17, 0, .2, 0, 2, 18.1],
  ['3', 40, 18, 15, 21, 45, .2, 0, 1, 18.9], ['4 başlangıç', 26, 10, 22, 37, 0, 3, 0, 1, 34.9], ['4 varış', 26, 20, 59, 37, 0, 3, 0, 1, 15.2],
  ['5 başlangıç', 20, 20, 44, 37, 30, 5, 0, 0, 14.4], ['5 varış', 20, 20, 7, 37, 30, 5, 0, 0, 13.3], ['6 başlangıç', 25, 14, 24, 16, 90, 1, 2, 1, 16.4],
];
for (const [ad, L, H, V, D, A, f, dur, cp, rwl] of NIOSH) {
  const cm = 2.54, x = nioshParts({ H: H * cm, V: V * cm, D: D * cm, A, cp }).base * fmAt(f, dur, V * cm) / .45359237, fark = x / rwl - 1;
  bak('NIOSH ' + ad, fark <= .005 && fark >= -.045, `RWL ${x.toFixed(1)}/${rwl} lb (%${(fark * 100).toFixed(1)}), LI ${(L / x).toFixed(1)}/${(L / rwl).toFixed(1)}`);
}
console.log(`${NIOSH.length + 2} örnek · ${hata} hata`); process.exit(hata ? 1 : 0);
