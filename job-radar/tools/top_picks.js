// Today's best new postings for the morning report, scored by the app itself with the user's spec.
// usage: node job-radar/tools/top_picks.js <profile.json> [days=1] [n=5] [min=60]
//   profile.json: the app DB profile/me document (ArtifactData get output). Nothing is written anywhere.
// Prints JSON: {new, picks:[{company,title,score,missing,url,id}]}
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const PWA = path.resolve(__dirname, '..', 'pwa');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.webmanifest': 'application/json', '.css': 'text/css', '.woff2': 'font/woff2' };
(async () => {
  const [pf, days = '1', n = '5', min = '60'] = process.argv.slice(2);
  let prof = JSON.parse(fs.readFileSync(pf, 'utf8')); if (prof && prof.data && typeof prof.data === 'object') prof = prof.data;
  const b = await chromium.launch();
  try {
    const ctx = await b.newContext();
    await ctx.route('http://jr.local/**', r => {
      let u = new URL(r.request().url()).pathname.replace(/^\/+/, '') || 'index.html';
      const f = path.join(PWA, decodeURIComponent(u));
      if (!f.startsWith(PWA) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return r.fulfill({ status: 404, body: '' });
      r.fulfill({ status: 200, body: fs.readFileSync(f), headers: { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' } });
    });
    const p = await ctx.newPage();
    await p.addInitScript(pr => { try { localStorage.setItem('jr_pwa_profile', JSON.stringify(pr)); localStorage.setItem('jr_pwa_profile_at', '99999999999999'); } catch (e) { } }, prof);
    await p.goto('http://jr.local/index.html#jobs', { waitUntil: 'domcontentloaded' });
    await p.waitForFunction(() => typeof S !== "undefined" && S.ready && (S.jobs || []).length > 0, null, { timeout: 60000 });
    await p.waitForTimeout(1500);
    const out = await p.evaluate(([days, n, min]) => {
      const since = new Date(Date.now() - days * 864e5).toISOString().slice(0, 10);
      const fresh = bPool('rec').filter(x => (x.j.added || '').slice(0, 10) >= since && x.sc.total >= min);
      const seen = new Set(), picks = [];
      for (const x of fresh) { const k = shortName(x.j.company) + '|' + x.j.title; if (seen.has(k)) continue; seen.add(k);
        const miss = x.sc.reqs.filter(r => r.kind === 'must' && r.status !== 'ok').map(r => r.text).slice(0, 2);
        picks.push({ id: x.j.id, company: shortName(x.j.company), title: x.j.title, score: x.sc.total, missing: miss, url: x.j.url });
        if (picks.length >= n) break; }
      return { new: S.jobs.filter(j => !j.closed && (j.added || '').slice(0, 10) >= since).length, picks };
    }, [+days, +n, +min]);
    process.stdout.write(JSON.stringify(out, null, 1));
  } finally { await b.close(); }
})().catch(e => { console.error(String(e)); process.exit(1); });
