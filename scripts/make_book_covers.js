#!/usr/bin/env node
/* Render page 1 of each free eBook's PDF to site/covers/<slug>.jpg (small JPEGs).

   Yaqeen's indexes and books API don't list cover image URLs, but each book's first PDF page is its
   cover. Run after scripts/snapshot.py; it only renders covers that are missing (use --all to redo).

   Needs: npm i playwright-core  (set NODE_PATH to its node_modules if it isn't local) and Chrome/Edge.
   Usage: node scripts/make_book_covers.js [--all]
*/
const fs = require('fs'), path = require('path'), http = require('http');
const { chromium } = require('playwright-core');
const SITE = path.join(__dirname, '..', 'site'), OUT = path.join(SITE, 'covers');
const ALL = process.argv.includes('--all');
const CHROME = [process.env.CHROME_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium']
  .find(p => p && fs.existsSync(p));
const slugOf = u => u.replace(/\/$/, '').split('/').pop();

(async () => {
  const snap = JSON.parse(fs.readFileSync(path.join(SITE, 'data', 'snapshot.json'), 'utf8'));
  fs.mkdirSync(OUT, { recursive: true });
  const todo = snap.books.filter(b => b.pdf && (ALL || !fs.existsSync(path.join(OUT, slugOf(b.u) + '.jpg'))));
  if (!todo.length) return console.log('All covers already exist.');
  const srv = http.createServer((q, r) => {
    const f = path.join(SITE, decodeURIComponent(q.url.split('?')[0]));
    fs.readFile(f, (e, d) => e ? (r.writeHead(404), r.end()) : (r.writeHead(200, { 'content-type': f.endsWith('.js') ? 'text/javascript' : 'text/html' }), r.end(d)));
  }).listen(0);
  const port = srv.address().port;
  const br = await chromium.launch({ executablePath: CHROME });
  const pg = await br.newPage();
  await pg.goto(`http://localhost:${port}/index.html`);
  await pg.evaluate(() => loadPdfJs());
  for (const b of todo) {
    try {
      const b64 = await pg.evaluate(async url => {
        const buf = new Uint8Array(await (await fetch(url, { credentials: 'omit' })).arrayBuffer());
        const doc = await pdfjsLib.getDocument({ data: buf }).promise, page = await doc.getPage(1);
        const v0 = page.getViewport({ scale: 1 }), vp = page.getViewport({ scale: 440 / v0.width });
        const cv = document.createElement('canvas'); cv.width = Math.round(vp.width); cv.height = Math.round(vp.height);
        const cx = cv.getContext('2d'); cx.fillStyle = '#fff'; cx.fillRect(0, 0, cv.width, cv.height);
        await page.render({ canvasContext: cx, viewport: vp }).promise; doc.destroy();
        return cv.toDataURL('image/jpeg', 0.8).split(',')[1];
      }, b.pdf);
      const f = path.join(OUT, slugOf(b.u) + '.jpg');
      fs.writeFileSync(f, Buffer.from(b64, 'base64'));
      console.log('ok  ', slugOf(b.u), Math.round(fs.statSync(f).size / 1024) + ' KB');
    } catch (e) { console.log('FAIL', slugOf(b.u), e.message.split('\n')[0]); }
  }
  await br.close(); srv.close();
})();
