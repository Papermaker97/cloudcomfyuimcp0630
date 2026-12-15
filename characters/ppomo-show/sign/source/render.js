const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(process.argv[2]||'out');
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); } else { s.writeHead(200, { 'Content-Type': f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); s.end(d); } }); }).listen(8791);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader'] });
  const jobs = [['ppomo-sign-letters-assembled.stl', 0, 1800, 650, 'r-assembled.png'], ['ppomo-sign-letters-assembled.stl', 1.0, 1800, 650, 'r-assembled-tilt.png']];
  for (const n of (process.argv[3] || '1_P_pink,2_P_purple,3_O_blue,4_M_pink,5_O_mint').split(',')) jobs.push([`ppomo-letter-${n}.stl`, 0.9, 500, 500, `r-${n}.png`]);
  for (const [f, tilt, w, h, out] of jobs) {
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.goto(`http://localhost:8791/view.html?f=${f}&tilt=${tilt}`); await p.waitForFunction(() => document.title === 'done', null, { timeout: 120000 });
    await p.screenshot({ path: path.join(root, out) }); await p.close();
  }
  await b.close(); srv.close();
})();
