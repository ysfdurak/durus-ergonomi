// Duruş iki dil üretimi: index.html (Türkçe kaynak) + i18n/en.json → yayın dosyaları.
//   index.html      → aynı dosya, dil düğmesi ve hreflang eklenmiş Türkçe sürüm (yerinde güncellenir)
//   en/index.html   → İngilizce sürüm
// Kaynakta değişiklik yaptıktan sonra:  cd tools && node i18n/extract.mjs  (yeni metinleri sözlüğe ekler)
//                                       → i18n/en.json içinde boş çevirileri doldur
//                                       → node i18n/build.mjs
// Kaynak dosyada yalnızca işaretler (<!--DIL-->, <!--HREFLANG-->) bulunur; build bunları doldurur.
// Bu yüzden build her zaman işaretli kaynak üzerinden çalışır: i18n/source.html (ilk çalıştırmada index.html'den alınır).
import fs from 'node:fs';
import { createHash } from 'node:crypto';
import { findSegments, visibleText } from './segments.mjs';

const ROOT = new URL('../../', import.meta.url);
const SRC = new URL('i18n/source.html', new URL('../', import.meta.url));
const DICT = JSON.parse(fs.readFileSync(new URL('./en.json', import.meta.url), 'utf8'));
const SITE = 'https://durus.ysfdurak.com/';

// Kaynak: işaretli Türkçe dosya. İlk kurulumda kökteki index.html'den kopyalanır.
if (!fs.existsSync(SRC)) fs.copyFileSync(new URL('index.html', ROOT), SRC);
const src = fs.readFileSync(SRC, 'utf8');
if (!src.includes('<!--DIL-->') || !src.includes('<!--HREFLANG-->')) throw new Error('Kaynakta <!--DIL--> veya <!--HREFLANG--> işareti yok.');

const HREFLANG = `<link rel="alternate" hreflang="tr" href="${SITE}">\n<link rel="alternate" hreflang="en" href="${SITE}en/">\n<link rel="alternate" hreflang="x-default" href="${SITE}">`;

// ?lang=en / ?lang=tr ile gelen ziyaretçiyi doğru dile yönlendir (portföy sitesi bu parametreyle bağlantı verir)
// Dil seçimi (ilk eşleşen kazanır):
//   1) ?lang=tr|en  2) kişinin önceki seçimi (localStorage durus_dil)  3) yalnız Türkçe sayfada: tarayıcı dili Türkçe değilse İngilizceye.
// Arama motoru botları ve masaüstü uygulaması (app://) yönlendirilmez; her dil kendi adresinde dizinlenir.
const yon = (buDil, hedefDil, hedefYol, tarayici) => `<script>(function(){try{var q=new URLSearchParams(location.search),p=q.get('lang'),k='durus_dil',git=function(){q.delete('lang');var s=q.toString();location.replace('${hedefYol}'+(s?'?'+s:'')+location.hash);};
if(p==='tr'||p==='en'){localStorage.setItem(k,p);if(p==='${hedefDil}')git();return;}
if(location.protocol==='app:'||/bot|crawl|spider|slurp|lighthouse/i.test(navigator.userAgent))return;
var s=localStorage.getItem(k);if(s==='${hedefDil}'){git();return;}
${tarayici ? `if(!s&&!(navigator.languages||[navigator.language]).some(function(l){return /^tr/i.test(l||'');}))git();` : ''}}catch(e){}})();
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-dil]');if(a){try{localStorage.setItem('durus_dil',a.getAttribute('data-dil'))}catch(x){}a.href=a.getAttribute('href').split('#')[0]+location.hash;}});</script>`;
// Dil seçimi tıklaması satır içi onclick yerine data-dil + yukarıdaki dinleyici: CSP satır içi olay işleyicisine izin vermez.
// Dinleyici adresteki sekmeyi (#stations gibi) bağlantıya ekler: dil değişince aynı sayfada kalınır.
const secim = (d) => ` data-dil="${d}"`;

// CSP: satır içi betikler 'unsafe-inline' yerine SHA-256 özetiyle izinli (Aralık 2026 portföy taraması). Özet derlemede
// hesaplanır; kaynak betik değişince CSP de kendiliğinden değişir.
const ozetliCsp = (html) => {
  const oz = [...new Set([...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => `'sha256-${createHash('sha256').update(m[1], 'utf8').digest('base64')}'`))];
  return html.replace(/(Content-Security-Policy" content="[^"]*script-src 'self') 'unsafe-inline'/, `$1 ${oz.join(' ')}`);
};

// İlk boyamayı bekleten üç küçük dosya (yazı tipi tanımları, ortak-arayuz.js, ortak-zaman.js) sayfaya gömülür: her biri ayrı
// istek olduğunda telefonda açılış yaklaşık 0,9 sn uzuyordu (LCP bütçesi, 30 Aralık 2026). Kaynak yine o dosyalardır; sıra ve
// içerik aynı kalır. Dosya değişince derleme yeniden çalıştırılır (CI, sayfanın güncel olduğunu denetler).
const oku = (f) => fs.readFileSync(new URL(f, ROOT), 'utf8');
const gom = (html) => {
  const yer = (isaret, icerik) => {
    if (html.split(isaret).length !== 2) throw new Error(`Gömülecek satır kaynakta bir kez olmalı: ${isaret}`);
    html = html.replace(isaret, () => icerik);
  };
  yer('<link href="/lib/fonts/fonts.css" rel="stylesheet">', `<style>\n${oku('lib/fonts/fonts.css').replace(/url\((?!\/)/g, 'url(/lib/fonts/')}</style>`);
  for (const f of ['ortak-arayuz.js', 'ortak-zaman.js']) {
    const js = oku(f);
    if (/<\/script/i.test(js)) throw new Error(`${f} içinde </script geçiyor, gömülemez.`);
    yer(`<script src="/${f}"></script>`, `<script>${js}</script>`);
  }
  return html;
};

// Uygulama kodu (~540 KB) ayrı dosyaya yazılır (30 Aralık 2026): sayfanın içindeyken ilk boyama onun inmesini bekliyordu; tarayıcı
// dili Türkçe olmayan ziyaretçi de İngilizceye geçmeden önce Türkçe kodu indiriyordu. Kod kaynaktaki <script> ile bayt bayt aynıdır.
// ?v=<özet>: sayfa ile kod aynı derlemeden gelsin. Kod inmezse sayfa sessizce ölü kalmaz, ileti çıkar.
const YUKLENEMEDI = {
  tr: 'Uygulama yüklenemedi. İnternet bağlantını kontrol edip sayfayı yenile; kayıtların bu cihazda duruyor.',
  en: 'The app could not load. Check your internet connection and reload the page; your records are still on this device.',
};
const ayir = (html, dil) => {
  const bas = html.lastIndexOf('<script>\n(()=>{'), son = html.indexOf('</script>', bas);
  if (bas < 0 || html.indexOf('<script>\n(()=>{') !== bas) throw new Error('Uygulama betiği kaynakta tam bir kez bulunmalı.');
  const kod = html.slice(bas + '<script>'.length, son), v = createHash('sha256').update(kod, 'utf8').digest('hex').slice(0, 10);
  const yol = dil === 'en' ? 'en/uygulama.js' : 'uygulama.js';
  const uyari = `<script>addEventListener('error',function(e){if(!e.target||e.target.id!=='uygulama')return;var d=document.createElement('div');d.id='yuklenemedi';d.setAttribute('role','alert');d.style.cssText='position:fixed;left:12px;right:12px;bottom:12px;z-index:99;padding:14px;border-radius:12px;background:#7f1d1d;color:#fff';d.textContent=${JSON.stringify(YUKLENEMEDI[dil])};document.body.appendChild(d);},true);</script>`;
  return { yol, kod, html: html.slice(0, bas) + uyari + `\n<script id="uygulama" src="/${yol}?v=${v}" defer>` + html.slice(son) };
};

// ---------- Türkçe ----------
let tr = src.replace('<!--HREFLANG-->', HREFLANG).replace('<!--DILYON-->', yon('tr', 'en', 'en/', true))
  .replace('<!--DIL-->', `<a class="langsw" href="en/" hreflang="en" lang="en" title="English version"${secim('en')}>English</a>`);

// ---------- İngilizce ----------
const segs = findSegments(src);
const warn = [], err = [];
const TR_CHAR = /[çğıöşüÇĞİÖŞÜ]/;
const tagNames = (s) => (s.match(/<\/?[a-zA-Z][\w-]*/g) || []).join(' ');
let out = '', pos = 0;
for (const sg of segs) {
  let t = DICT[sg.raw];
  if (t === undefined || t === '') { t = sg.raw; if (TR_CHAR.test(visibleText(sg.raw))) warn.push(sg.raw); }
  else {
    if (tagNames(t) !== tagNames(sg.raw)) err.push(`etiketler farklı: ${JSON.stringify(sg.raw).slice(0, 90)}`);
    if (sg.kind === 'js') {
      const q = src[sg.start - 1];
      if (/\n/.test(t)) err.push(`tek tırnaklı dizede satır sonu: ${sg.raw.slice(0, 60)}`);
      t = t.replace(new RegExp(`(?<!\\\\)${q}`, 'g'), '\\' + q);
    } else if (sg.kind === 'tpl') {
      t = t.replace(/(?<!\\)`/g, '\\`').replace(/\$\{/g, '\\${');
    } else if (sg.kind === 'attr') {
      t = t.replace(/"/g, '&quot;');
    }
  }
  out += src.slice(pos, sg.start) + t; pos = sg.end;
}
out += src.slice(pos);
for (const r of segs.skipped || []) warn.push('(kod sanılıp atlandı) ' + r);

// Kod düzeyindeki yerel ayarlar (yalnız İngilizce sürümde).
const sIdx = out.indexOf('<script>'), eIdx = out.lastIndexOf('</script>');
let head = out.slice(0, sIdx), js = out.slice(sIdx, eIdx), tail = out.slice(eIdx);
js = js
  .replace(/\.replace\('\.',','\)/g, ".replace('.','.')")           // ondalık virgül → nokta
  .replace(/'tr-TR'/g, "'en-GB'")
  .replace(/localeCompare\(([^()]*(?:\([^()]*\))?[^()]*),'tr'\)/g, "localeCompare($1,'en')")
  .replace(/toLocaleLowerCase\('tr'\)/g, "toLocaleLowerCase('en')")
  // Tarih: "1 Dec 2026" (gün/ay sırası ABD ve Avrupa okurunda karışmasın); Excel hücreleri de aynı biçimde.
  .replace('const DTF={};', "const DTF={dateStyle:'medium'};")
  .replace("{dateStyle:'short',timeStyle:'short'}", "{dateStyle:'medium',timeStyle:'short'}")
  .replace(/'dd\.mm\.yyyy'/g, "'d mmm yyyy'")
  .replace(/txt:'%'\+pct,/g, "txt:pct+'%',")
  .replace("const pct=P=>'%'+Math.round(P*100);", "const pct=P=>Math.round(P*100)+'%';")
  .replace("txt:'%'+Math.round(worst*100),", "txt:Math.round(worst*100)+'%',")
  .replace("const pctS=x=>'%'+x;", "const pctS=x=>x+'%';")
  .replace(/'%'\+(Math\.round\([^()]*(?:\([^()]*\))?[^()]*\))/g, "$1+'%'")
  .replace("'durus-yedek-'", "'durus-backup-'")
  // Sayı + ad (cnt): İngilizcede 1 için tekil ad. Anahtarlar sözlükteki çoğul çevirilerdir.
  .replace('const PL1={};', "const PL1={actions:'action','field records':'field record',tasks:'task',records:'record',regions:'region',respondents:'respondent',workers:'worker',workstations:'workstation','posture records':'posture record',people:'person',frames:'frame','risk rows':'risk row'};")                   // yedek dosya adı (kod gibi göründüğü için sözlüğe girmez)
  .replace(/%\$\{((?:[^{}]|\{[^{}]*\})*)\}/g, '${$1}%');             // "%42" → "42%"
head = head
  .replace('<html lang="tr">', '<html lang="en">')
  .replace(`<link rel="canonical" href="${SITE}">`, `<link rel="canonical" href="${SITE}en/">`)
  .replace(`property="og:url" content="${SITE}"`, `property="og:url" content="${SITE}en/"`)
  .replace('href="favicon.svg"', 'href="../favicon.svg"')
  .replace('<!--HREFLANG-->', HREFLANG)
  .replace('<!--DILYON-->', yon('en', 'tr', '../', false))
  .replace('<!--DIL-->', `<a class="langsw" href="../" hreflang="tr" lang="tr" title="Türkçe sürüm"${secim('tr')}>Türkçe</a>`);
// Yerel ayar değişimleri sessizce boşa düşmesin (kaynakta satır değişirse derleme durur).
for (const z of ["const DTF={dateStyle:'medium'};", "{dateStyle:'medium',timeStyle:'short'}", "'d mmm yyyy'"])
  if (!js.includes(z)) err.push(`İngilizce yerel ayar uygulanamadı: ${z}`);
if (/\(%'\+|'%'\+[a-zM]/.test(js)) err.push('İngilizce betikte başta yüzde işareti kaldı ("(%95)"); kaynakta pctS kullan');
if (/'tr-TR'/.test(js)) err.push("İngilizce betikte 'tr-TR' kaldı");
const en = head + js + tail;

if (err.length) { console.error('HATA:\n' + err.join('\n')); process.exit(1); }
fs.mkdirSync(new URL('en/', ROOT), { recursive: true });
for (const [sayfa, metin, dil] of [['index.html', tr, 'tr'], ['en/index.html', en, 'en']]) {
  const { yol, kod, html } = ayir(gom(metin), dil);
  fs.writeFileSync(new URL(yol, ROOT), kod);
  fs.writeFileSync(new URL(sayfa, ROOT), ozetliCsp(html));
}
console.log(`Türkçe: index.html · İngilizce: en/index.html · parça ${segs.length} · çevrilmemiş Türkçe metin ${warn.length}`);
if (warn.length) console.log(warn.slice(0, 20).map((w) => '  · ' + JSON.stringify(w).slice(0, 100)).join('\n'));
