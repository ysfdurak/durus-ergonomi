// Masaüstü (Windows) ve tarayıcı sürümü aynı mı? Önce: node desktop/hazirla.mjs
// 1) Pakete giren dosyalar köktekiyle birebir aynı; service worker'ın önbelleğe aldığı ya da sayfanın /lib, /ornek
//    altından istediği hiçbir dosya paketten eksik değil.
// 2) Web içeriği, desktop/package.json'daki sürümle yayımlanmış etiketten farklıysa sürüm artırılmalı: web main'e
//    gelince kendiliğinden canlıya çıkar, Windows sürümü ise yalnız numara artınca yayımlanır.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const hata = [], WEB = 'desktop/web';
if (!existsSync(WEB)) { console.error('desktop/web yok: önce node desktop/hazirla.mjs'); process.exit(1); }
const gez = (d) => readdirSync(join(WEB, d), { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? gez(join(d, e.name)) : [join(d, e.name)]));
const paket = gez('');
for (const f of paket) if (!existsSync(f) || !readFileSync(f).equals(readFileSync(join(WEB, f)))) hata.push(`pakette farklı: ${f}`);

// Yalnız tarayıcıda işe yarayanlar: kurulum bildirimi, uygulama simgesi, service worker.
const YALNIZ_WEB = /^(sw\.js|(en\/)?manifest\.webmanifest|ikon\/.*)$/;
const istenen = new Set();
for (const f of ['sw.js', 'index.html', 'en/index.html', 'uygulama.js', 'en/uygulama.js'])
  for (const m of readFileSync(f, 'utf8').matchAll(/["'`]\/?((?:lib|ornek|ikon)\/[\w./-]+\.\w+|[\w-]+\.(?:js|svg|webmanifest))["'`]/g)) if (existsSync(m[1])) istenen.add(m[1]);
for (const f of istenen) if (!YALNIZ_WEB.test(f) && !paket.includes(f)) hata.push(`pakette yok: ${f}`);

const surum = JSON.parse(readFileSync('desktop/package.json', 'utf8')).version, etiket = 'v' + surum;
const git = (...a) => execFileSync('git', a, { encoding: 'utf8' }).trim();
if (git('tag', '--list', etiket)) {
  const fark = git('diff', '--name-only', etiket, '--', 'index.html', 'en/index.html', 'uygulama.js', 'en/uygulama.js', 'geri-bildirim.js', 'ortak-arayuz.js', 'ortak-zaman.js', 'lib', 'ornek', 'desktop/main.js');
  if (fark) hata.push(`${etiket} yayımlandıktan sonra şunlar değişti: ${fark.split('\n').join(', ')}. desktop/package.json (ve package-lock.json) sürümünü artır; birleştirilince Windows sürümü de kendiliğinden yayımlanır.`);
}
if (hata.length) { console.error(hata.map((h) => 'HATA: ' + h).join('\n')); process.exit(1); }
console.log(`Masaüstü = web: ${paket.length} dosya birebir aynı, ${istenen.size} istenen dosya tamam, sürüm ${surum}.`);

// Güncelleme denetimi haftada bir (karar 24 Aralık 2026): kuralın kendisi main.js'ten alınıp denenir.
{
  const { readFileSync } = await import('node:fs');
  const kaynak = readFileSync(new URL('../desktop/main.js', import.meta.url), 'utf8');
  const parca = /const DENETIM_GUN = \d+;\nconst zamaniMi = .*;/.exec(kaynak)?.[0];
  if (!parca) { console.error('HATA: desktop/main.js içinde DENETIM_GUN / zamaniMi yok'); process.exit(1); }
  const { zamaniMi, DENETIM_GUN } = new Function(parca + ' return { zamaniMi, DENETIM_GUN };')();
  const an = Date.parse('2026-12-24T12:00:00Z'), once = (gun) => new Date(an - gun * 864e5).toISOString();
  const beklenen = [[undefined, true], ['bozuk', true], [once(-1), true], [once(0.5), false], [once(DENETIM_GUN - 0.1), false], [once(DENETIM_GUN), true]];
  for (const [son, sonuc] of beklenen) if (zamaniMi(son, an) !== sonuc) { console.error(`HATA: güncelleme zamanı (${son}) ${sonuc} olmalı`); process.exit(1); }
  console.log(`Güncelleme denetimi ${DENETIM_GUN} günde bir.`);
}
