// Masaüstü uygulaması (Electron kabuğu) gerçek videoyla uçtan uca, Türkçe ve İngilizce: video → eklem bulma → sonuç → kayıt → Excel.
// Ekran kartı olmadan koşar: uzak/sanal masaüstündeki kullanıcıyla aynı durum (22 Aralık 2026'da burada eklem bulma çalışmıyordu).
// Önce: cd desktop && npm ci && node hazirla.mjs · Çalıştırma: xvfb-run -a node tools/e2e/masaustu-test.cjs [playwright yolu]
const { chromium } = require(process.argv[2] || 'playwright-core');
const fs = require('fs'), os = require('os'), path = require('path'), { spawn } = require('child_process');
const KOK = path.join(__dirname, '..', '..'), D = path.join(KOK, 'desktop'), VIDEO = path.join(__dirname, 'kisa-video.webm');
const exe = path.join(D, 'node_modules', 'electron', 'dist', process.platform === 'win32' ? 'electron.exe' : 'electron');
let hata = 0; const ok = (k, ad) => { if (!k) hata++; console.log((k ? '✓ ' : '✗ ') + ad); };
const uyu = (ms) => new Promise((r) => setTimeout(r, ms));
const bekle = async (w, f, ms, ad) => { const t = Date.now(); while (Date.now() - t < ms) { if (await w.evaluate(f)) return true; await uyu(250); } throw new Error('zaman aşımı: ' + ad); };

async function dene(dil, kapi) {
  const ud = fs.mkdtempSync(path.join(os.tmpdir(), 'durus-')); fs.mkdirSync(path.join(ud, 'Durus')); fs.writeFileSync(path.join(ud, 'Durus', 'ayar.json'), JSON.stringify({ dil }));
  const p = spawn(exe, ['--no-sandbox', '--remote-debugging-port=' + kapi, D], { env: { ...process.env, XDG_CONFIG_HOME: ud, APPDATA: ud, DURUS_GUNCELLEME: 'kapali' }, stdio: 'ignore' });
  try {
    let b, w; for (let i = 0; i < 60 && !b; i++) { await uyu(700); b = await chromium.connectOverCDP('http://127.0.0.1:' + kapi).catch(() => null); }
    for (let i = 0; i < 40 && !w; i++) { w = b.contexts().flatMap((c) => c.pages()).find((x) => x.url().startsWith('app://')); await uyu(300); }
    const js = []; w.on('pageerror', (e) => js.push(String(e).slice(0, 160)));
    await bekle(w, () => document.readyState === 'complete' && !!document.querySelector('#fileIn'), 15000, 'sayfa'); await uyu(500);
    ok(w.url().includes(dil === 'en' ? 'durus/en/' : 'durus/') && (await w.evaluate(() => document.documentElement.lang)) === dil, dil + ': seçilen dilde açılıyor');
    await w.evaluate(() => { location.hash = '#posture'; }); await bekle(w, () => !!document.querySelector('[data-work="lift"]'), 5000, 'iş türü'); await w.click('[data-work="lift"]'); await w.setInputFiles('#fileIn', VIDEO);
    await bekle(w, () => document.querySelector('#vid').videoWidth > 0, 20000, 'video'); await w.click('#grabBtn'); await uyu(600); await w.click('#autoBtn');
    await bekle(w, () => !document.querySelector('#psteps [data-pgo="4"]').disabled, 90000, 'eklem bulma'); ok(true, dil + ': eklemler gerçek videoda bulundu (internetsiz, ekran kartsız)');
    await w.click('#psteps [data-pgo="4"]'); await w.fill('[data-adj="loadKg"]', '12'); await w.click('#psteps [data-pgo="5"]');
    for (const e of await w.$$('[data-yer]')) if (await e.isVisible()) await e.fill('Dock 3');
    const puan = await w.evaluate(() => (/REBA\s*(\d+)/.exec(document.querySelector('[data-view="posture"]').innerText) || [])[1]); ok(+puan >= 8, `${dil}: eğilerek 12 kg kaldırma yüksek risk (REBA ${puan})`);
    await w.click('#saveBtn'); await uyu(500); await w.evaluate(() => { location.hash = '#report'; }); await uyu(500);
    const boy = await w.evaluate(() => new Promise((r) => { const o = URL.createObjectURL; URL.createObjectURL = (x) => { if (x.size > 5000) r(x.size); return o.call(URL, x); }; document.querySelector('#xlAll').click(); setTimeout(() => r(0), 20000); }));
    ok(boy > 8000, `${dil}: Excel raporu üretildi (${boy} bayt)`); ok(!js.length, dil + ': sayfa hatası yok ' + js.join(' | '));
  } catch (e) { ok(false, dil + ': ' + e.message.slice(0, 300)); } finally { p.kill(); await uyu(800); }
}
(async () => { await dene('en', 9471); await dene('tr', 9472); console.log(hata ? hata + ' HATA' : 'Hepsi geçti'); process.exit(hata ? 1 : 0); })();
