const THEMES = [
  { id: 'herologo', ko: ['듀오 + 로고', '메인 두 캐릭터 + 공식 로고 + 타이머'], en: ['Duo + Logo', 'Main duo + official logo + timer'] },
  { id: 'hero', ko: ['메인 듀오', '메인 두 캐릭터 + 타이머'], en: ['Hero Duo', 'Main duo + timer'] },
  { id: 'taffy', ko: ['타피', '타피 + 타이머'], en: ['Taffy', 'Taffy + timer'] },
  { id: 'lead', ko: ['주인공', '출시일 슬레이트 든 주인공 + 타이머'], en: ['Lead', 'Lead with release slate + timer'] },
  { id: 'shiye', ko: ['시예', '시예 + 타이머'], en: ['Shi Ye', 'Shi Ye + timer'] },
  { id: 'comic', ko: ['코믹 컷', '6인 공식 캐릭터 컷이 7초마다 바뀜'], en: ['Comic Cut', '6 official character cuts, rotating'] },
  { id: 'scene', ko: ['사전예약 씬', '공식 사전예약 화면의 세 캐릭터 + 숫자'], en: ['Scene', 'Official pre-reg scene: trio + numbers'] },
  { id: 'logo', ko: ['로고', '공식 로고 + 타이머'], en: ['Logo', 'Official logo + timer'] }
];
const L = {
  ko: { title: '옵션', design: '디자인 시안', settings: '설정', lang: '언어', size: '크기', opacity: '전체 불투명도', 
    alwaysOnTop: '항상 위', effects: '효과', hint: 'Ctrl+Shift+A : 위젯 보이기/숨기기 · 끌어서 이동 · Ctrl+휠 크기 · 더블클릭 옵션',
    toggle: '위젯 보이기/숨기기', quit: '종료', selected: '선택됨' },
  en: { title: 'Options', design: 'Designs', settings: 'Settings', lang: 'Language', size: 'Size', opacity: 'Opacity', 
    alwaysOnTop: 'Always on Top', effects: 'Effects', hint: 'Ctrl+Shift+A : show/hide widget · drag to move · Ctrl+wheel to zoom · double-click for options',
    toggle: 'Show / Hide Widget', quit: 'Quit', selected: 'Selected' }
};
const $ = s => document.querySelector(s);
let S = {};

function render() {
  const t = L[S.lang] || L.ko;
  document.documentElement.lang = S.lang === 'en' ? 'en' : 'ko';
  document.querySelectorAll('[data-t]').forEach(el => { el.textContent = t[el.dataset.t]; });
  $('#themes').innerHTML = THEMES.map(th => {
    const [name, desc] = th[S.lang] || th.ko;
    const on = S.theme === th.id;
    return `<button class="card${on ? ' on' : ''}" data-id="${th.id}">
      <span class="strip">${name}</span>
      <span class="pic"><img src="../assets/previews/${th.id}-${S.lang === 'en' ? 'en' : 'ko'}.png" alt=""></span>
      <span class="desc">${on ? '✓ ' + t.selected : desc}</span>
    </button>`;
  }).join('');
  document.querySelectorAll('.seg').forEach(g => g.querySelectorAll('button').forEach(b => b.classList.toggle('on', String(S[g.dataset.key]) === b.dataset.v && !(g.dataset.key === 'size' && S.scale))));
  document.querySelectorAll('.toggle').forEach(tg => tg.classList.toggle('on', !!S[tg.dataset.key]));
  $('#opacity').value = S.opacity; $('#opacityVal').textContent = S.opacity + '%';
}
function set(patch) { Object.assign(S, patch); window.api.set(patch); render(); }

$('#themes').addEventListener('click', e => { const c = e.target.closest('.card'); if (c) set({ theme: c.dataset.id }); });
document.querySelectorAll('.seg').forEach(g => g.addEventListener('click', e => { const b = e.target.closest('button'); if (b) set({ [g.dataset.key]: b.dataset.v }); }));
document.querySelectorAll('.toggle').forEach(tg => tg.addEventListener('click', () => set({ [tg.dataset.key]: !S[tg.dataset.key] })));
$('#opacity').addEventListener('input', e => set({ opacity: +e.target.value }));
$('#btnToggle').onclick = () => window.api.hide();
$('#btnQuit').onclick = () => window.api.quit();

(async () => { S = await window.api.getSettings(); window.api.onSettings(s => { S = s; render(); }); render(); })();
