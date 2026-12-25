// Masaüstü uygulaması (Electron) ile tarayıcı aynı sonucu veriyor mu?
// Aynı adımlar iki yerde yapılır; ekran adları, REBA ve bütün form puanları karşılaştırılır, rapor iki biçimde indirilir.
// CI'da Windows'ta çalışır (masaustu.yml). Önce: cd desktop && npm ci && npm run hazirla && npm i --no-save playwright-core
import { createRequire } from 'node:module';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';

const KOK = path.resolve(import.meta.dirname, '../..'), DESK = path.join(KOK, 'desktop'), WEB = path.join(DESK, 'web');
const req = createRequire(path.join(DESK, 'package.json'));
const { chromium, _electron } = req(process.env.PW || 'playwright-core');
const hata = [], bak = (k, m) => { console.log((k ? '  ✓ ' : '  ✗ ') + m); if (!k) hata.push(m); };

async function gez(pg, indir) {
  const s = { hatalar: [], puan: {} };
  pg.on('pageerror', (e) => s.hatalar.push(String(e)));
  const git = async (v) => { await pg.evaluate((h) => { if (location.hash === '#' + h) dispatchEvent(new HashChangeEvent('hashchange')); else location.hash = h; }, v); await pg.waitForTimeout(80); };
  await pg.waitForFunction('window.__durus&&window.__durus.S');
  s.menu = await pg.locator('#nav button, #mnav button').allTextContents();
  await git('posture');
  await pg.click('[data-work="lift"]'); await pg.click('#noImgBtn');
  for (const [k, v] of Object.entries({ trunk: 42, neck: 25, ua: 60, la: 40, wr: 20, kn: 35 })) await pg.fill(`[data-ang="${k}"]`, String(v));
  await pg.click('#psteps [data-pgo="5"]');
  s.duru = (await pg.locator('[data-view="posture"]').innerText()).replace(/\s+/g, ' ');
  await pg.locator('[data-yer]:visible').first().fill('Deneme');
  s.boy = {};
  for (const [tur, dgm] of [['xlsx', '#rapXl'], ['pdf', '#rapPdf']]) {
    await pg.click('#pRap');
    const b = await indir(pg, dgm, tur);
    s.boy[tur] = b.subarray(0, 2).toString() + (b.length > 5000 ? ' dolu' : ' boş');
  }
  await git('tasks');
  const ks = await pg.evaluate('Object.keys(window.__durus.FORMS)');
  for (const k of ks) {
    if (k === 'cli') continue;   // NIOSH'un içindeki ikinci kip
    await git('tasks');
    if (!(await pg.locator('#ftabs').isVisible())) await pg.click('#fTabsT');
    if (!(await pg.locator(`#ftabs [data-ftab="${k}"]`).isVisible())) await pg.click('#advT');
    await pg.click(`#ftabs [data-ftab="${k}"]`);
    if (await pg.locator('#fExample').isVisible()) await pg.click('#fExample');
    const son = pg.locator('#fSteps li:last-child button'); if (await son.count() && await son.isVisible()) await son.click();
    s.puan[k] = (await pg.locator('#fResult').textContent()).replace(/\s+/g, ' ').trim();
  }
  return s;
}

// --- tarayıcı
const TUR = { '.html': 'text/html', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.css': 'text/css', '.woff2': 'font/woff2', '.wasm': 'application/wasm' };
const srv = http.createServer((q, y) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(WEB, p); if (!f.startsWith(WEB) || !fs.existsSync(f)) { y.writeHead(404).end(); return; }
  y.writeHead(200, { 'content-type': TUR[path.extname(f)] || 'application/octet-stream' }).end(fs.readFileSync(f));
});
await new Promise((r) => srv.listen(0, '127.0.0.1', r));
const t = await chromium.launch(), tp = await (await t.newContext({ viewport: { width: 1344, height: 840 }, locale: 'tr-TR', acceptDownloads: true })).newPage();
await tp.goto(`http://127.0.0.1:${srv.address().port}/`);
const web = await gez(tp, async (pg, dgm) => { const [d] = await Promise.all([pg.waitForEvent('download'), pg.click(dgm)]); return fs.readFileSync(await d.path()); });
await t.close(); srv.close();
bak(web.duru.includes('REBA') && Object.keys(web.puan).length >= 15 && Object.values(web.puan).every(Boolean), `tarayıcı: ${Object.keys(web.puan).length} form ve REBA gezildi`);

// --- masaüstü: dil sorusu çıkmasın diye ayar önceden yazılır
if (!process.env.YALNIZ_TARAYICI) {
  const veri = path.join(process.env.APPDATA || path.join(os.homedir(), '.config'), 'Durus');
  fs.mkdirSync(veri, { recursive: true }); fs.writeFileSync(path.join(veri, 'ayar.json'), '{"dil":"tr"}');
  const app = await _electron.launch({ executablePath: req('electron'), args: [DESK, ...(process.platform === 'linux' ? ['--no-sandbox'] : [])], env: { ...process.env, DURUS_GUNCELLEME: 'kapali' } });
  const mp = await app.firstWindow(); await mp.waitForLoadState();
  bak(mp.url().startsWith('app://durus/'), `masaüstü açıldı: ${mp.url()}`);
  const kl = fs.mkdtempSync(path.join(os.tmpdir(), 'durus-'));
  // “Farklı kaydet” penceresi yerine belirli klasöre kaydet (pencere sınamayı bekletir)
  await app.evaluate(({ session }, kl) => {
    globalThis.__asilIndirme = session.defaultSession.listeners('will-download');
    session.defaultSession.removeAllListeners('will-download');
    session.defaultSession.on('will-download', (_e, i) => i.setSavePath(kl + '/' + Date.now() + '-' + i.getFilename()));
  }, kl);
  const mas = await gez(mp, async (pg, dgm, tur) => {
    await pg.click(dgm);
    for (let i = 0, boy = -1; i < 120; i++) {
      await pg.waitForTimeout(250);
      const f = fs.readdirSync(kl).find((x) => x.endsWith('.' + tur)); if (!f) continue;
      const b = fs.readFileSync(path.join(kl, f)); if (b.length && b.length === boy) return b; boy = b.length;
    }
    throw new Error(tur + ' inmedi');
  });
  // Yedek: “Farklı kaydet”te vazgeçilirse "Son yedek bugün alındı" yazmamalı; kaydedilirse yazmalı (24 Aralık 2026).
  // Uygulamanın kendi dinleyicisi geri takılır; yalnız pencerenin yerine kayıt yeri ya da vazgeçme konur.
  const yedekle = async (iptal) => {
    await app.evaluate(({ session }, { kl, iptal }) => {
      const s = session.defaultSession; s.removeAllListeners('will-download'); globalThis.__asilIndirme.forEach((f) => s.on('will-download', f));
      s.on('will-download', (_e, i) => { i.setSavePath(kl + '/yedek-' + Date.now() + '.json'); if (iptal) i.cancel(); });
    }, { kl, iptal });
    await mp.evaluate(() => { location.hash = '#home'; }); await mp.waitForTimeout(400);
    await mp.evaluate(() => document.querySelector('#dataNote [data-backup]').click()); await mp.waitForTimeout(2000);
    return mp.locator('#dataNote').innerText();
  };
  const vaz = await yedekle(true), kay = await yedekle(false);
  bak(/Henüz yedek alınmadı/.test(vaz), 'vazgeçilen yedek alınmış sayılmıyor');
  bak(/Son yedek bugün alındı/.test(kay), 'kaydedilen yedek yazılıyor');
  await app.close();
  bak(JSON.stringify(mas.menu) === JSON.stringify(web.menu), 'menü aynı: ' + web.menu.join(' · '));
  bak(mas.duru === web.duru, 'duruş sonucu aynı');
  for (const k of new Set([...Object.keys(web.puan), ...Object.keys(mas.puan)])) if (web.puan[k] !== mas.puan[k]) bak(false, `${k}: tarayıcı "${web.puan[k]?.slice(0, 80)}" · masaüstü "${mas.puan[k]?.slice(0, 80)}"`);
  bak(Object.keys(mas.puan).length === Object.keys(web.puan).length, `${Object.keys(mas.puan).length} formun sonucu aynı`);
  bak(mas.boy.xlsx === 'PK dolu' && mas.boy.pdf === '%P dolu', `masaüstünde Excel ve PDF indi (${JSON.stringify(mas.boy)})`);
  bak(!mas.hatalar.length, 'masaüstünde sayfa hatası yok ' + mas.hatalar.join('; '));
}
bak(web.boy.xlsx === 'PK dolu' && web.boy.pdf === '%P dolu', 'tarayıcıda Excel ve PDF indi');
bak(!web.hatalar.length, 'tarayıcıda sayfa hatası yok ' + web.hatalar.join('; '));
console.log(hata.length ? `\n${hata.length} fark var.` : process.env.YALNIZ_TARAYICI ? '\nTarayıcı yarısı tamam (masaüstü denenmedi).' : '\nMasaüstü ve tarayıcı aynı.'); process.exit(hata.length ? 1 : 0);
