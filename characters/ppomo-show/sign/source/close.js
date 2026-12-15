const { chromium } = require('playwright'); const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(process.argv[4]||'out');
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); } else { s.writeHead(200, { 'Content-Type': f.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); s.end(d); } }); }).listen(8792);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader'] });
  const f = process.argv[2], out = process.argv[3];
  const p = await b.newPage({ viewport: { width: 900, height: 900 } });
  await p.goto(`http://localhost:8792/view.html?f=${f}&tilt=0.7&l=-1,0.3,0.4`); await p.waitForFunction(() => document.title === 'done', null, { timeout: 120000 });
  await p.screenshot({ path: out }); await b.close(); srv.close();
})();
