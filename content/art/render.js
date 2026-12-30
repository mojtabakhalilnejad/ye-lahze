// node render.js SVG_DIR PNG_DIR : rasterises at 3x with a transparent ground.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const [src, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 3 });
  for (const f of fs.readdirSync(src).filter((f) => f.endsWith('.svg')).sort()) {
    const svg = fs.readFileSync(path.join(src, f), 'utf8');
    const [, w, h] = svg.match(/width="([\d.]+)" height="([\d.]+)"/);
    await page.setViewportSize({ width: Math.ceil(+w), height: Math.ceil(+h) });
    await page.setContent(`<style>html,body{margin:0}svg{display:block}</style>${svg}`);
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({
      path: path.join(out, f.replace('.svg', '.png')),
      omitBackground: true,
      clip: { x: 0, y: 0, width: +w, height: +h },
    });
  }
  await browser.close();
})();
