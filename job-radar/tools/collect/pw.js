// Browser collectors. Usage: node pw.js <mode> [args...] > out.json
//   gamejob                      full GameJob list (all pages)
//   jobkorea <query...>          JobKorea search results (3 pages each)
//   moka <url#/jobs> <kw...>     Moka board keyword search (links)
//   feishu <host>                every posting of a Feishu board (pages of 100, response capture)
//   anycolor                     ANYCOLOR career list (response capture)
//   wanted <query...>            Wanted (wanted.co.kr) position search, all pages (in-page API; direct calls are blocked)
//   page <url...>                body text of pages (for details)
const { chromium } = require('playwright');
const [mode, ...args] = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage(); const out = [];
  const wait = ms => p.waitForTimeout(ms);
  try {
    if (mode === 'gamejob') {
      await p.goto('https://www.gamejob.co.kr/Recruit/joblist?menucode=duty&duty=24', { waitUntil: 'domcontentloaded', timeout: 45000 }); await wait(2000);
      const seen = new Set();
      for (let page = 1; page <= 80; page++) {
        const rows = await p.evaluate(async page => {
          const r = await fetch('/Recruit/_GI_Job_List/', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8', 'X-Requested-With': 'XMLHttpRequest' }, body: `page=${page}&condition%5Bmenucode%5D=&condition%5Btabcode%5D=1&direct=0&order=1&pagesize=40&tabcode=1` });
          const d = document.createElement('div'); d.innerHTML = await r.text();
          return [...d.querySelectorAll('a[href*="GI_No="]')].map(a => { const tr = a.closest('tr,li'); return { t: a.innerText.trim().replace(/\s+/g, ' '), id: (a.getAttribute('href').match(/GI_No=(\d+)/) || [])[1], ctx: (tr ? tr.innerText : '').replace(/\s+/g, ' ').slice(0, 320) }; });
        }, page);
        let n = 0; for (const r of rows) if (r.id && !seen.has(r.id)) { seen.add(r.id); n++; out.push({ src: 'GameJob', title_original: r.t, url: `https://www.gamejob.co.kr/Recruit/GI_Read/View?GI_No=${r.id}`, key: 'gj-' + r.id, ctx: r.ctx, country: 'KR' }); }
        if (!n) break;
      }
    } else if (mode === 'wanted') {
      await p.setExtraHTTPHeaders({ 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36' });  // the CDN refuses HeadlessChrome
      const gr = await p.goto('https://www.wanted.co.kr/search?query=%EA%B2%8C%EC%9E%84&tab=position', { waitUntil: 'domcontentloaded', timeout: 45000 }).catch(e => { console.error('wanted goto', e.message); return null; }); await wait(3000);
      console.error('wanted page', gr && gr.status(), await p.title());
      const seen = new Set();
      for (const q of args) for (let off = 0; off < 1000; off += 20) {
        const d = await p.evaluate(async ([q, off]) => { try { const r = await fetch(`/api/chaos/search/v1/position?${Date.now()}=&query=${encodeURIComponent(q)}&country=all&years=-1&sort=job.latest_order&limit=20&offset=${off}`,
          { headers: { 'wanted-user-agent': 'user-web', 'wanted-user-language': 'ko', 'wanted-user-country': 'KR', accept: 'application/json, text/plain, */*' } }); return r.ok ? await r.json() : { err: r.status }; } catch (e) { return { err: String(e) }; } }, [q, off]);
        if (d && d.err) { console.error('wanted api', q, off, d.err); break; }
        const rows = (d && d.data) || []; let n = 0;
        for (const j of rows) { if (!j.id || seen.has(j.id)) continue; seen.add(j.id); n++;
          const loc = j.address || {}, co = j.company || {};
          out.push({ src: 'Wanted', q, title_original: j.position || j.title || '', url: `https://www.wanted.co.kr/wd/${j.id}`, key: String(j.id), company: co.name || '',
            ctx: [co.name, co.industry_name, loc.location, loc.district].filter(Boolean).join(' '), country: (loc.country || 'KR').toUpperCase().slice(0, 2),
            place: [loc.location, loc.district].filter(Boolean).join(' '), deadline_date: j.due_time || null }); }
        if (!n || rows.length < 20) break; await wait(300);
      }
    } else if (mode === 'jobkorea') {
      const seen = new Set();
      for (const q of args) for (let pg = 1; pg <= 3; pg++) {
        await p.goto(`https://www.jobkorea.co.kr/Search/?stext=${encodeURIComponent(q)}&tabType=recruit&Page_No=${pg}`, { waitUntil: 'domcontentloaded', timeout: 30000 }).catch(() => { }); await wait(3000);
        const r = await p.evaluate(() => [...document.querySelectorAll('a[href*="/Recruit/GI_Read/"]')].map(a => { const c = a.closest('article,li,div[class*=item],div[class*=list]'); return [a.innerText.replace(/\s+/g, ' ').trim(), a.href.split('?')[0], c ? c.innerText.replace(/\s+/g, ' ').slice(0, 260) : ''] }).filter(x => x[0].length > 5));
        let n = 0; for (const [t, h, c] of r) { const id = h.split('/').pop(); if (!seen.has(id)) { seen.add(id); n++; out.push({ src: 'JobKorea', q, title_original: t, url: h, key: 'jk-' + id, ctx: c, country: 'KR' }); } }
        if (!n) break;
      }
    } else if (mode === 'moka') {
      const [base, ...kws] = args;
      for (const kw of kws) {
        const u = `${base}?keyword=${encodeURIComponent(kw)}`;
        await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 40000 }).catch(() => { }); await wait(6000);
        const r = await p.evaluate(() => [...document.querySelectorAll('a')].map(a => [a.href, a.innerText.replace(/\s+/g, ' ').trim().slice(0, 160)]).filter(x => /#\/job\/|position\/\d+/.test(x[0])));
        for (const [h, t] of r) out.push({ src: mode, kw, url: h, title_original: t.split(' ')[0], ctx: t });
      }
    } else if (mode === 'feishu') {
      // feishu <host>: the list page signs its own /api/v1/search/job/posts call (first try 405, retry 200).
      // The ?keywords= URL param is NOT applied by the API (always 0 rows) -> open every page (limit=100) and capture the 200 response.
      const [host, base = 'index'] = args; const seen = new Set(); let total = null;
      for (let pg = 1; pg <= 15; pg++) {
        let d = null;
        const h = async r => { if (/search\/job\/posts/.test(r.url()) && r.status() === 200 && !d) { try { d = JSON.parse(await r.text()); } catch (e) { } } };
        p.on('response', h);
        await p.goto(`https://${host}/${base}/position/list?current=${pg}&limit=100`, { waitUntil: 'domcontentloaded', timeout: 40000 }).catch(() => { });
        for (let i = 0; i < 20 && !d; i++) await wait(500);
        p.off('response', h);
        const L = (d && d.data && d.data.job_post_list) || [];
        if (d && d.data) total = d.data.count;
        let n = 0;
        for (const x of L) if (!seen.has(x.id)) { seen.add(x.id); n++; out.push({ src: 'Feishu', title_original: x.title, key: x.id, url: `https://${host}/${base}/position/${x.id}/detail`, raw: `${x.description || ''}\n${x.requirement || ''}`.slice(0, 3000), ctx: (x.city_info && x.city_info.name) || (x.recruit_type && x.recruit_type.name) || '' }); }
        if (!n || (total && seen.size >= total)) break;
      }
    } else if (mode === 'mokaall') {
      // mokaall <url#/jobs>: every posting of a Moka board. Pages through button[data-page] or "load more"/scroll until no new links.
      const [base] = args; const seen = new Map();
      await p.goto(base, { waitUntil: 'domcontentloaded', timeout: 45000 }).catch(() => { }); await wait(6000);
      const grab = async () => { const r = await p.evaluate(() => [...document.querySelectorAll('a[href*="#/job/"]')].map(a => [a.href, a.innerText.replace(/\s+/g, ' ').trim().slice(0, 200)])); let n = 0; for (const [h, t] of r) if (!seen.has(h)) { seen.set(h, t); n++; } return n; };
      await grab();
      for (let i = 0; i < 60; i++) {  // Moka list has span.pagination-item.next-page (class gets "disabled" on the last page)
        const nx = await p.$('[class*="next-page"]:not([class*="disabled"])');
        if (!nx) break;
        await nx.click(); await wait(2000);
        if (!(await grab())) break;
      }
      for (const [h, t] of seen) out.push({ src: 'Moka', url: h, key: h.split('/job/')[1], title_original: t.replace(/^急\s*/, '').split(/\s+(全职|实习|兼职|校招)/)[0], ctx: t });
    } else if (mode === 'mihoyo') {
      // mihoyo: the ATS list API only answers from a page on jobs.mihoyo.com (hireType 1 = all open postings).
      await p.goto('https://jobs.mihoyo.com/', { waitUntil: 'domcontentloaded', timeout: 45000 }).catch(() => { }); await wait(4000);
      for (let pg = 1; pg <= 10; pg++) {
        const d = await p.evaluate(async pg => { try { const r = await fetch('https://ats.openout.mihoyo.com/ats-portal/v1/job/list', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ pageNo: pg, pageSize: 100, channelDetailIds: [1], hireType: 1, positionName: '', jobNature: '', projectIds: [], jobTypeIds: [], addressIds: [] }) }); return await r.json(); } catch (e) { return null; } }, pg);
        const L = (d && d.data && d.data.list) || []; for (const x of L) out.push({ src: 'miHoYo', raw_item: x, key: 'mhy-' + x.id });
        if (L.length < 100) break;
      }
    } else if (mode === 'anycolor') {
      // the career page calls api.anycolor.co.jp/recruits with its own app key header; let the page do it and capture the response
      let d = null; p.on('response', async r => { if (/api\.anycolor\.co\.jp\/recruits$/.test(r.url()) && r.status() === 200 && !d) { try { d = JSON.parse(await r.text()); } catch (e) { } } });
      await p.goto('https://recruit.anycolor.co.jp/career/', { waitUntil: 'networkidle', timeout: 45000 }).catch(() => { }); await wait(1500);
      for (const cat of (d && d.items) || []) for (const l of cat.recruitLinks || []) out.push({ src: 'ANYCOLOR', title_original: l.occupation, url: l.url, ctx: cat.categoryName });
    } else if (mode === 'page') {
      await p.setExtraHTTPHeaders({ 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36' });
      for (const u of args) { await p.goto(u, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => { }); await wait(2500); out.push({ url: u, text: await p.evaluate(() => document.body.innerText) }); }
    }
  } finally { process.stdout.write(JSON.stringify(out)); await b.close(); }
})();
