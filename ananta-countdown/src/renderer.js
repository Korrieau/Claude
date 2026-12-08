// Release moment, fixed to KST (+09:00). Countdown uses device clock (epoch ms), so local timezone does not matter.
const RELEASE = Date.parse('2027-01-15T11:00:00+09:00');

const I18N = {
  ko: {
    kicker: '글로벌 출시까지', dday: '일', hrs: '시간', min: '분', sec: '초', ddayZero: 'D-DAY',
    foot: '2027.01.15 (금) 오전 11:00 KST', outKicker: '글로벌 출시', out: '지금 출시!', outBar: '2027.01.15 11:00 KST',
    settings: '설정', lang: '언어', size: '크기', opacity: '불투명도', background: '배경', bgNone: '끔', bgKeyart: '키아트', bgTgs: 'TGS 키비주얼',
    bgTrailer: '출시 트레일러', bgHighlights: '하이라이트 영상', bgMode: '배경 투명도', solid: '불투명', semi: '반투명', clear: '투명', bgAlpha: '배경 진하기', alwaysOnTop: '항상 위', effects: '효과',
    showSeconds: '초 표시', char: '캐릭터', charSide: '캐릭터 위치', cTaffy: '타피', cLead: '주인공', cShiye: '흑발 소녀', cDuo: '듀오', left: '왼쪽', right: '오른쪽', off: '끔', hint: 'Ctrl+Shift+A : 보이기/숨기기', quit: '종료'
  },
  en: {
    kicker: 'GLOBAL RELEASE IN', dday: 'DAYS', hrs: 'HRS', min: 'MIN', sec: 'SEC', ddayZero: 'D-DAY',
    foot: 'JAN 15, 2027 · 11:00 AM KST', outKicker: 'GLOBAL RELEASE', out: 'OUT NOW!', outBar: '2027.01.15 11:00 KST',
    settings: 'SETTINGS', lang: 'Language', size: 'Size', opacity: 'Opacity', background: 'Background', bgNone: 'Off', bgKeyart: 'Key Art', bgTgs: 'TGS Visual',
    bgTrailer: 'Launch Trailer', bgHighlights: 'Highlights', bgMode: 'Background', solid: 'Solid', semi: 'Semi', clear: 'Clear', bgAlpha: 'BG Strength', alwaysOnTop: 'Always on Top', effects: 'Effects',
    showSeconds: 'Show Seconds', char: 'Character', charSide: 'Position', cTaffy: 'Taffy', cLead: 'Lead', cShiye: 'Black-haired', cDuo: 'Duo', left: 'Left', right: 'Right', off: 'Off', hint: 'Ctrl+Shift+A : Show / Hide', quit: 'Quit'
  }
};

const VIDEOS = {
  trailer: ['../assets/video/launch-trailer.mp4'],
  highlights: [1, 2, 3, 4, 5].map(i => `../assets/video/highlight-${i}.mp4`)
};

const $ = id => document.getElementById(id);
const root = document.documentElement;
let S = {};
let timeOffset = 0;
let released = null;
let videoKey = null;
let videoIdx = 0;
const prev = {};

// ---------- apply settings ----------
function apply() {
  const b = document.body;
  const t = I18N[S.lang] || I18N.ko;
  root.lang = S.lang === 'en' ? 'en' : 'ko';
  b.className = '';
  const clear = S.bgMode === 'clear';
  b.classList.add(clear ? 'transparent' : (S.background === 'trailer' || S.background === 'highlights' ? 'bg-video' : 'bg-' + S.background));
  if (S.bgMode === 'semi') b.classList.add('semi');
  root.style.setProperty('--bga', S.bgMode === 'semi' ? (S.bgAlpha || 50) / 100 : 1);
  $('bgAlphaRow').style.display = S.bgMode === 'semi' ? '' : 'none';
  $('bgAlpha').value = S.bgAlpha || 50; $('bgAlphaVal').textContent = (S.bgAlpha || 50) + '%';
  b.classList.add(S.char === 'off' ? 'taffy-off' : 'taffy-' + S.charSide, 'char-' + S.char);
  if (S.effects) b.classList.add('fx');
  if (!S.showSeconds) b.classList.add('no-seconds');
  if (released) b.classList.add('released');
  if (panelOpen) b.classList.add('panel-open');
  root.style.setProperty('--op', (S.opacity || 100) / 100);

  $('kicker').textContent = t.kicker;
  $('footText').textContent = t.foot;
  $('outKicker').textContent = t.outKicker;
  $('outText').textContent = t.out;
  $('outBar').textContent = t.outBar;
  document.querySelectorAll('.lbl').forEach(el => { el.textContent = t[el.dataset.k]; });
  document.querySelectorAll('[data-t]').forEach(el => { el.textContent = t[el.dataset.t]; });

  document.querySelectorAll('.seg-btns').forEach(g => g.querySelectorAll('button').forEach(btn => btn.classList.toggle('on', String(S[g.dataset.key]) === btn.dataset.v)));
  document.querySelectorAll('.toggle').forEach(tg => tg.classList.toggle('on', !!S[tg.dataset.key]));
  $('opacity').value = S.opacity; $('opacityVal').textContent = S.opacity + '%';

  setupVideo();
  tick(true);
}

// ---------- background video ----------
function setupVideo() {
  const v = $('bgVideo');
  const key = S.bgMode !== 'clear' && VIDEOS[S.background] ? S.background : null;
  if (key === videoKey) return;
  videoKey = key; videoIdx = 0;
  if (!key) { v.pause(); v.removeAttribute('src'); v.load(); return; }
  playVideo();
}
function playVideo() {
  const v = $('bgVideo');
  const list = VIDEOS[videoKey];
  v.loop = list.length === 1;
  v.src = list[videoIdx % list.length];
  v.play().catch(() => {});
}
$('bgVideo').addEventListener('ended', () => { if (videoKey) { videoIdx++; playVideo(); } });

// ---------- scaling ----------
function fit() {
  const s = Math.min(innerWidth / 520, innerHeight / 290);
  root.style.setProperty('--s', s.toFixed(4));
}
addEventListener('resize', fit);

// ---------- countdown ----------
const pad = n => String(n).padStart(2, '0');
function setNum(id, val) {
  if (prev[id] === val) return;
  prev[id] = val;
  const el = $(id);
  el.textContent = val;
  if (S.effects) { el.classList.remove('tick'); void el.offsetWidth; el.classList.add('tick'); }
}
function tick(force) {
  const now = Date.now() + timeOffset;
  const diff = RELEASE - now;
  const isOut = diff <= 0;
  if (isOut !== released) {
    released = isOut;
    document.body.classList.toggle('released', isOut);
    drawLogo();
  }
  if (isOut) { $('timecode').textContent = 'LIVE'; return; }
  const t = I18N[S.lang] || I18N.ko;
  const total = Math.floor(diff / 1000);
  const d = Math.floor(total / 86400);
  const h = Math.floor(total % 86400 / 3600);
  const m = Math.floor(total % 3600 / 60);
  const s = total % 60;
  if (force) Object.keys(prev).forEach(k => delete prev[k]);
  $('dday').textContent = d > 0 ? 'D-' + d : t.ddayZero;
  $('ddayUnit').textContent = d > 0 && S.lang === 'en' ? (d === 1 ? 'DAY' : t.dday) : '';
  setNum('hh', pad(h)); setNum('mm', pad(m)); setNum('ss', pad(s));
  $('timecode').textContent = `${pad(d)}:${pad(h)}:${pad(m)}:${pad(s)}`;
}

// ---------- official logo outline draw animation (sprite 2 x 7) ----------
let drawTimer = null;
function drawLogo() {
  clearInterval(drawTimer);
  const boxes = document.querySelectorAll('.logo-box');
  boxes.forEach(b => b.classList.remove('drawing', 'revealing'));
  if (!S.effects) return;
  let f = 0;
  const outlines = document.querySelectorAll('.logo-box .logo-outline');
  const setFrame = i => outlines.forEach(o => { o.style.backgroundPosition = `${(i % 2) * 100}% ${Math.floor(i / 2) / 6 * 100}%`; });
  setFrame(0);
  boxes.forEach(b => b.classList.add('drawing'));
  drawTimer = setInterval(() => {
    f++;
    if (f < 14) { setFrame(f); return; }
    clearInterval(drawTimer);
    boxes.forEach(b => { b.classList.add('revealing'); });
    setTimeout(() => boxes.forEach(b => b.classList.remove('drawing', 'revealing')), 900);
  }, 80);
}

// ---------- settings panel ----------
let panelOpen = false;
function setPanel(open) { panelOpen = open; document.body.classList.toggle('panel-open', open); }
$('btnSettings').onclick = () => setPanel(!panelOpen);
$('btnClose').onclick = () => setPanel(false);
$('btnHide').onclick = () => window.api.hide();
$('btnQuit').onclick = () => window.api.quit();

function update(patch) {
  const effectsTurnedOn = patch.effects === true && !S.effects;
  Object.assign(S, patch);
  window.api.set(patch);
  apply();
  if (effectsTurnedOn) drawLogo();
}
document.querySelectorAll('.seg-btns').forEach(g => g.addEventListener('click', e => {
  const btn = e.target.closest('button'); if (!btn) return;
  update({ [g.dataset.key]: btn.dataset.v });
}));
document.querySelectorAll('.toggle').forEach(tg => tg.addEventListener('click', () => update({ [tg.dataset.key]: !S[tg.dataset.key] })));
$('opacity').addEventListener('input', e => update({ opacity: Number(e.target.value) }));
$('bgAlpha').addEventListener('input', e => update({ bgAlpha: Number(e.target.value) }));

// ---------- edge resize ----------
document.querySelectorAll('.rz').forEach(h => h.addEventListener('mousedown', e => {
  e.preventDefault();
  window.api.resizeStart(h.dataset.e);
  const up = () => { window.api.resizeEnd(); removeEventListener('mouseup', up); };
  addEventListener('mouseup', up);
}));

// ---------- init ----------
(async () => {
  S = await window.api.getSettings();
  const fake = await window.api.fakeNow();
  if (fake) timeOffset = fake - Date.now();
  window.api.onSettings(s => { S = s; apply(); });
  fit();
  apply();
  drawLogo();
  setInterval(() => tick(false), 250);
})();
