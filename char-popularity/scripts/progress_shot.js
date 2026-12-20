// Render /mnt/project-files/char-popularity-progress/progress.html to a PNG. usage: node progress_shot.js <out.png>
const { chromium } = require('playwright');
(async () => {
  const out = process.argv[2] || '/mnt/project-files/char-popularity-progress/progress.png';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 960, height: 600 }, deviceScaleFactor: 2 });
  await p.goto('file:///mnt/project-files/char-popularity-progress/progress.html');
  await p.locator('.w').screenshot({ path: out });
  await b.close();
})();
