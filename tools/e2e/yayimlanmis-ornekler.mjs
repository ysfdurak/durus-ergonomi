// Yayımlanmış çözümlü örnekler: puanları bizim üretmediğimiz vakalarla sınama (22 Aralık 2026).
// Kullanım: node tools/e2e/yayimlanmis-ornekler.mjs   (index.html'deki hesap bloklarını okur; tarayıcı gerekmez)
//   REBA ve RULA: ErgoPlus adım adım kılavuzlarının örnekleri (ergo-plus.com/reba-assessment-tool-guide, …/rula-assessment-tool-guide).
//   NIOSH çok görevli: aynı kılavuz, örnek 7–10 (29 Aralık 2026). OCRA: openrisk.cloud çözümlü örneği ve Tirloni ve ark. 2020'nin 3,5 saatlik
//   çarpanı. Gürültü: HSE hazır tablosu (91 dB(A) 2 saat = 85 dB(A)). WBGT: ISO 7243 Ek A sınıf değerleri ve Ek F giysi düzeltmesi.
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
const { FORMS, ocraRec } = new Function('document', "const $=()=>null,$$=()=>[],f2=v=>(+v).toFixed(2),clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),pctS=x=>x+'%',cnt=(a,b)=>a+' '+b;" + blok('const NF_KEYS=', '/* ---- ROSA ve KIM-LHC') + '\nreturn {FORMS,ocraRec};')({ documentElement: { lang: 'tr' } });
// Çok görevli kaldırma: [yük lb, H, V, D inç, A, F, kavrama]. Örnek 8'de sıklık molalı çalışmaya göre 2,4'tür (15 dakikanın 12'si iş).
// Örnek 10'da kılavuz iki ayrı yük kullanır (FILI en ağır, STLI ortalama) ve 3,6 bulur; formda tek yük vardır. Ortalama yükle kılavuzun çarpanları 2,7 verir.
const CLI = [
  ['7', '0', [[12, 18, 4, 16, 0, 2.4, 1], [12, 16, 20, 0, 0, 2.4, 1], [12, 16, 36, 16, 0, 2.4, 1], [12, 16, 52, 32, 0, 2.4, 1], [12, 16, 68, 48, 0, 2.4, 1]], 1.4],
  ['8', '0', [[30, 17, 23, 13, 45, 2.4, 2], [30, 17, 23, 7, 45, 2.4, 2], [30, 22, 50, 27, 45, 2.4, 2]], 2.9],
  ['9', '2', [[25, 21, 38, 2, 0, 1, 2], [25, 10, 0, 6, 0, 1, 1]], 1.7],
  ['10 (ortalama yükle)', '2', [[22, 16, 0, 30, 0, 1, 1], [33, 12, 0, 6, 0, 2, 1], [11, 8, 30, 9, 0, 5, 1]], 2.7],
];
let ek = 0; const bak2 = (...a) => { ek++; bak(...a); };
for (const [ad, dur, r, cli] of CLI) { const v = FORMS.cli.calc({ dur, rows: r.map(([L, H, V, D, A, F, cp]) => ({ kg: L * .45359237, H: H * 2.54, V: V * 2.54, D: D * 2.54, A, F, cp })) }).v; bak2('NIOSH çok görevli ' + ad, v / cli > .97 && v / cli < 1.08, `CLI ${v.toFixed(2)}/${cli}`); }
const oc = (d) => FORMS.ocra.calc({ ver: 'c', min: 450, nh: 4, dyn: '3', sta: '0', fm: '2', fi: '0', fx: '0', sh: '1', ovh: '0', elb: '0', wri: '4', grp: '0', ste: '3', phy: '0', org: '0', ...d }).v;
bak2('OCRA 12 puan, 4 saat molasız', oc({}) === 16, `${oc({})}/16,0`); bak2('OCRA 12 puan, 2 saat molasız', oc({ nh: 2 }) === 13.4, `${oc({ nh: 2 })}/13,4`);
bak2('OCRA 3,5 saat çarpanı', Math.abs(ocraRec(3.5) - 1.265) < 1e-9, `${ocraRec(3.5)}/1,265`);
bak2('OCRA klasik kayıt değişmedi', oc({ ver: undefined, rec: '4' }) === 16, `4 + 12 = ${oc({ ver: undefined, rec: '4' })}`);
const gu = FORMS.noise.calc({ rows: [{ L: 91, T: 2 }] }).v; bak2('Gürültü 91 dB(A) 2 saat', Math.abs(gu - 85) < .1, `${gu.toFixed(1)}/85`);
for (const [M, a, n] of [[115, 33, 32], [180, 30, 29], [300, 28, 26], [415, 26, 23], [520, 25, 20]]) { const f = (acc) => 40 - FORMS.heat.calc({ env: 'in', tnw: 40, tg: 40, M: String(M), acc }).v; bak2('WBGT referansı ' + M + ' W', Math.abs(f('1') - a) < 1 && Math.abs(f('0') - n) < 1.7, `alışık ${f('1').toFixed(1)}/${a}, alışık değil ${f('0').toFixed(1)}/${n} (eğri/sınıf tablosu)`); }
const isi = (cav) => FORMS.heat.calc({ env: 'in', tnw: 20, tg: 20, M: '300', acc: '1', cav }).txt; bak2('WBGT giysi düzeltmesi', isi('11') === '31,0°' && isi(undefined) === '20,0°', `20 + 11 = ${isi('11')}; giysisiz eski kayıt ${isi(undefined)}`);
console.log(`${NIOSH.length + 2 + ek} örnek · ${hata} hata`); process.exit(hata ? 1 : 0);
