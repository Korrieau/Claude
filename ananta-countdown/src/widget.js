// Release moment fixed to KST (+09:00). Remaining time = release epoch - device clock epoch.
const RELEASE = Date.parse('2027-01-15T11:00:00+09:00');

const BASE = {
  scene: [384, 166], hero: [300, 200], taffy: [250, 178], lead: [240, 180], shiye: [252, 178],
  comic: [272, 182], herologo: [320, 200], logo: [240, 124]
};

const T = {
  ko: { kicker: '글로벌 출시까지', units: '일 · 시 · 분 · 초', date: '2027.01.15 11:00 KST', out: '지금 출시!' },
  en: { kicker: 'GLOBAL RELEASE', units: 'D · H · M · S', date: '2027.01.15 11:00 KST', out: 'OUT NOW!' }
};

const IMG = '../assets/img/';
const n2 = f => `<span class="d2" data-f="${f}"><i>0</i><i>0</i></span>`;
const hms = () => `${n2('h')}<b>:</b>${n2('m')}<b>:</b>${n2('s')}`;
// Layout C: timer block that overlaps the art (kicker, big D-day, bar + h:m:s, date).
const tc = (t, x, y) => `
  <div class="tc hit" style="left:${x}px;top:${y}px">
    <div class="kicker">${t.kicker}</div>
    <div class="dd cd" data-f="dlabel">D-0</div>
    <div class="dd out">${t.out}</div>
    <div class="hl cd"><span class="bar"></span><span class="hms">${hms()}</span></div>
    <div class="date">${t.date}</div>
  </div>`;
// Official transparent art placed with an alpha-tested hit area.
const art = (file, x, y, w, h, cls = '') =>
  `<div class="char hit ${cls}" data-img="${IMG}${file}" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background-image:url(${IMG}${file})"></div>`;
const PANELS = ['taffy', 'shiye', 'lixi', 'saimo', 'captain', 'yinglong'];

const TPL = {
  // Official "Number of Global Pre-Registrations" scene without its background (positions from site CSS, 1rem = 15px).
  scene: t => `
    <div class="num num-r cd hit">${n2('m')}<i class="cm">:</i>${n2('s')}</div>
    <div class="title"><span class="tl">${t.kicker}</span><span class="tr">${t.units}</span></div>
    ${art('char-taffy.png', 234.3, 39.75, 44.25, 60.15)}${art('char-lead.png', 153.75, 8.1, 71.85, 113.85)}
    <div class="num num-l cd hit">${n2('dd')}<i class="cm">:</i><span class="d2" data-f="h"><i>0</i><i class="acc">0</i></span></div>
    <div class="out-scene out hit">${t.out}</div>
    ${art('char-shiye.png', 21.45, 64.5, 103.2, 134.85, 'c-shiye')}<div class="leaves"></div>`,
  hero: t => `${art('hero-chars.png', -6, 0, 213, 200, 'fade')}${tc(t, 150, 70)}`,
  taffy: t => `${art('char-taffy.png', 0, 2, 129, 176)}${tc(t, 86, 62)}`,
  lead: t => `${art('char-lead.png', 2, 2, 112, 178)}${tc(t, 80, 64)}`,
  shiye: t => `${art('char-shiye.png', 0, 2, 134, 176, 'fade')}${tc(t, 98, 60)}`,
  // Official character story panels from the site, cycled as a slanted comic-cut sticker.
  comic: t => `
    <div class="panel hit">${PANELS.map((p, i) => `<div class="pimg${i ? '' : ' on'}" style="background-image:url(${IMG}panels/${p}.jpg)"></div>`).join('')}</div>
    ${tc(t, 112, 66)}`,
  // Official hero characters + official main logo (Korean logo in KO, ANANTA logo in EN) over the timer.
  herologo: t => `${art('hero-chars.png', -6, 0, 213, 200, 'fade')}
    <div class="hlogo ${S.lang === 'en' ? 'en' : 'ko'}"></div>${tc(t, 152, 80)}`,
  logo: t => `
    <div class="logo-wrap hit ${S.lang === 'en' ? 'en' : 'ko'}"><div class="logo-outline"></div><div class="logo-fill"></div></div>
    <div class="row cd hit"><span class="dd" data-f="dlabel">D-0</span><span class="hms">${hms()}</span></div>
    <div class="row out hit"><span class="dd">${t.out}</span></div>
    <div class="ldate hit"><span class="kicker">${t.kicker}</span><span class="date">${t.date}</span></div>`
};

// ---------- state ----------
const $ = s => document.querySelector(s);
const root = document.documentElement;
let S = {}, offset = 0, released = null, built = '';

function build() {
  const key = S.theme + '|' + S.lang;
  if (key === built) return;
  built = key;
  const t = T[S.lang] || T.ko;
  const st = $('#stage');
  st.className = 'th-' + S.theme;
  st.innerHTML = (TPL[S.theme] || TPL.scene)(t);
  const [w, h] = BASE[S.theme] || BASE.scene;
  st.style.width = w + 'px'; st.style.height = h + 'px';
  released = null;
  fit(); tick(); intro(); loadAlpha();
}
function apply() {
  root.lang = S.lang === 'en' ? 'en' : 'ko';
  document.body.classList.toggle('fx', !!S.effects);
  root.style.setProperty('--op', (S.opacity ?? 100) / 100);
  build();
}
function fit() {
  const [w, h] = BASE[S.theme] || BASE.scene;
  root.style.setProperty('--s', Math.min(innerWidth / w, innerHeight / h).toFixed(4));
}
addEventListener('resize', fit);

// ---------- countdown ----------
const pad = n => String(n).padStart(2, '0');
function setField(el, val) {
  const parts = el.classList.contains('d2') ? [...el.children] : [el];
  const vals = parts.length > 1 ? val.split('') : [val];
  parts.forEach((p, i) => {
    if (p.textContent === vals[i]) return;
    p.textContent = vals[i];
    if (S.effects) { p.classList.remove('tick'); void p.offsetWidth; p.classList.add('tick'); }
  });
}
function tick() {
  const diff = RELEASE - (Date.now() + offset);
  const isOut = diff <= 0;
  if (isOut !== released) { released = isOut; document.body.classList.toggle('released', isOut); }
  if (isOut) return;
  const total = Math.floor(diff / 1000);
  const d = Math.floor(total / 86400), h = Math.floor(total % 86400 / 3600), m = Math.floor(total % 3600 / 60), s = total % 60;
  const v = { dd: pad(d), h: pad(h), m: pad(m), s: pad(s), dlabel: d > 0 ? 'D-' + d : 'D-DAY' };
  document.querySelectorAll('#stage [data-f]').forEach(el => setField(el, v[el.dataset.f]));
}

// ---------- official logo outline sprite (2 x 7 frames), then fill ----------
let introTimer = null, panelTimer = null;
function intro() {
  clearInterval(introTimer);
  clearInterval(panelTimer);
  const imgs = [...document.querySelectorAll('#stage .pimg')];
  if (imgs.length) {
    let k = 0;
    panelTimer = setInterval(() => { imgs[k].classList.remove('on'); k = (k + 1) % imgs.length; imgs[k].classList.add('on'); }, 7000);
  }
  const wrap = $('#stage .logo-wrap');
  if (!wrap) return;
  const lo = wrap.querySelector('.logo-outline');
  const set = i => { lo.style.backgroundPosition = `${(i % 2) * 100}% ${Math.floor(i / 2) / 6 * 100}%`; };
  wrap.classList.remove('drawing', 'filled');
  if (!S.effects || wrap.classList.contains('ko')) { wrap.classList.add('filled'); return; }
  wrap.classList.add('drawing');
  let f = 0; set(0);
  introTimer = setInterval(() => {
    f++; set(Math.min(f, 13));
    if (f >= 13) { clearInterval(introTimer); wrap.classList.add('filled'); }
  }, 85);
}

// ---------- shaped hit testing: only opaque pixels of characters + text catch the mouse ----------
const alphaMaps = new Map();
function loadAlpha() {
  document.querySelectorAll('#stage [data-img]').forEach(el => {
    const src = el.dataset.img;
    if (alphaMaps.has(src)) return;
    const img = new Image();
    img.onload = () => {
      const w = 160, h = Math.round(160 * img.height / img.width);
      const c = document.createElement('canvas'); c.width = w; c.height = h;
      const ctx = c.getContext('2d'); ctx.drawImage(img, 0, 0, w, h);
      alphaMaps.set(src, { w, h, data: ctx.getImageData(0, 0, w, h).data });
    };
    img.src = src;
  });
}
function opaqueAt(el, x, y) {
  const m = alphaMaps.get(el.dataset.img);
  if (!m) return true;
  const r = el.getBoundingClientRect();
  const px = Math.floor((x - r.left) / r.width * m.w), py = Math.floor((y - r.top) / r.height * m.h);
  if (px < 0 || py < 0 || px >= m.w || py >= m.h) return false;
  return m.data[(py * m.w + px) * 4 + 3] > 24;
}
function hitAt(x, y) {
  for (const el of document.elementsFromPoint(x, y)) {
    if (el.closest('#controls')) return true;
    const h = el.closest('.hit');
    if (!h) continue;
    if (h.dataset.img ? opaqueAt(h, x, y) : true) return true;
  }
  return false;
}
let through = true, dragging = false, hideTimer = null;
function setThrough(v) {
  if (v === through) return;
  through = v; window.api.mouseThrough(v);
  clearTimeout(hideTimer);
  if (!v) document.body.classList.add('hover');
  else hideTimer = setTimeout(() => document.body.classList.remove('hover'), 900);
}
addEventListener('mousemove', e => { if (!dragging) setThrough(!hitAt(e.clientX, e.clientY)); });
document.addEventListener('mouseleave', () => { if (!dragging) setThrough(true); });
addEventListener('mousedown', e => {
  if (e.button !== 0 || e.target.closest('#controls') || !hitAt(e.clientX, e.clientY)) return;
  dragging = true; window.api.dragStart();
});
addEventListener('mouseup', () => { if (dragging) { dragging = false; window.api.dragEnd(); } });
addEventListener('dblclick', e => { if (hitAt(e.clientX, e.clientY)) window.api.openOptions(); });
addEventListener('wheel', e => { if (e.ctrlKey && hitAt(e.clientX, e.clientY)) window.api.zoom(e.deltaY < 0 ? 1 : -1); }, { passive: true });

$('#btnOptions').onclick = () => window.api.openOptions();
$('#btnHide').onclick = () => window.api.hide();

(async () => {
  S = await window.api.getSettings();
  const fake = await window.api.fakeNow();
  if (fake) offset = fake - Date.now();
  window.api.onSettings(s => { S = s; apply(); });
  apply();
  setInterval(tick, 200);
})();
