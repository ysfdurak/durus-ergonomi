// Uygulamadaki (TR ve EN) ve referans.mjs'teki REBA/RULA tablolarını yayımlanmış tablolarla HÜCRE HÜCRE karşılaştırır (DUR-04).
// Rastgele deneme (puan-karsilastir.mjs) iki tablo aynı yanlışı taşıyınca yeşil kalıyordu: 23 Aralık 2026'da RULA Tablo A'nın bir
// hücresi ikisinde de 3'tü, doğrusu 4. Kaynak ve erişim tarihi: yayin-tablolari.mjs. Kullanım: node tools/e2e/tablo-karsilastir.mjs
import fs from 'node:fs'; import { YAYIN } from './yayin-tablolari.mjs'; import { TABLO } from './referans.mjs';
const oku = m => m.trim().split('\n').map(s => s.trim().split(/\s+/).map(Number));
const Y = Object.fromEntries(Object.entries(YAYIN).map(([k, v]) => [k, oku(v)]));
// [ad, satır sayısı, sütun sayısı, yayındaki (satır, sütun) → tablodaki hücre, hücrenin adı]
const TANIM = [
  ['rulaA', 18, 8, (T, r, c) => T[Math.floor(r / 3)][r % 3][c >> 1][c & 1], (r, c) => `üst kol ${Math.floor(r / 3) + 1}, ön kol ${r % 3 + 1}, bilek ${(c >> 1) + 1}, dönüş ${(c & 1) + 1}`],
  ['rulaB', 6, 12, (T, r, c) => T[r][c >> 1][c & 1], (r, c) => `boyun ${r + 1}, gövde ${(c >> 1) + 1}, bacak ${(c & 1) + 1}`],
  ['rulaC', 8, 7, (T, r, c) => T[r][c], (r, c) => `kol-bilek ${r + 1}, boyun-gövde ${c + 1}`],
  ['rebaA', 5, 12, (T, r, c) => T[Math.floor(c / 4)][r][c % 4], (r, c) => `gövde ${r + 1}, boyun ${Math.floor(c / 4) + 1}, bacak ${c % 4 + 1}`],
  ['rebaB', 6, 6, (T, r, c) => T[Math.floor(c / 3)][r][c % 3], (r, c) => `üst kol ${r + 1}, ön kol ${Math.floor(c / 3) + 1}, bilek ${c % 3 + 1}`],
  ['rebaC', 12, 12, (T, r, c) => T[r][c], (r, c) => `A ${r + 1}, B ${c + 1}`],
];
const uygulama = yol => {
  const html = fs.readFileSync(new URL('../../' + yol, import.meta.url), 'utf8'), bas = html.indexOf('const ANG=['), son = html.indexOf('function owasCodes');
  if (bas < 0 || son < bas) throw new Error(yol + ': hesap bloğu bulunamadı');
  return new Function('const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));\n' + html.slice(bas, son) + '\nreturn {rulaA:RULA_A,rulaB:RULA_B,rulaC:RULA_C,rebaA:REBA_A,rebaB:REBA_B,rebaC:REBA_C};')();
};
let hata = 0, hucre = 0;
for (const [kim, T] of [['index.html', uygulama('index.html')], ['en/index.html', uygulama('en/index.html')], ['referans.mjs', TABLO]])
  for (const [ad, R, C, al, tarif] of TANIM) {
    const y = Y[ad]; if (y.length !== R || y.some(s => s.length !== C || s.some(x => !Number.isInteger(x)))) { console.error(`yayın tablosu eksik: ${ad}`); hata++; continue; }
    for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
      hucre++; let v; try { v = al(T[ad], r, c); } catch { v = undefined; }
      if (v !== y[r][c]) { hata++; console.error(`HATA ${kim} ${ad} · ${tarif(r, c)}: ${v}, yayında ${y[r][c]}`); }
    }
  }
console.log(`${hucre} hücre (üç dosyada altışar tablo) · yayımlanmış tablodan farklı: ${hata}`); process.exit(hata ? 1 : 0);
