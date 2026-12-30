// Yayındaki sayfanın bütün kaynağı: HTML + ayrı dosyadaki uygulama kodu (build.mjs böler). Hesap denetimleri yayına giden kodu okur.
import fs from 'node:fs';
const KOK = new URL('../', import.meta.url);
export const sayfa = (yol = 'index.html') => fs.readFileSync(new URL(yol, KOK), 'utf8') + '\n' + fs.readFileSync(new URL(yol.replace('index.html', 'uygulama.js'), KOK), 'utf8');
