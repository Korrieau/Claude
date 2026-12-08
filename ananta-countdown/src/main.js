const { app, BrowserWindow, Tray, Menu, globalShortcut, ipcMain, screen, nativeImage } = require('electron');
const path = require('path');
const fs = require('fs');

// Base widget size per theme (width x height at scale 1). Keep in sync with widget.css.
const THEMES = {
  scene: [384, 166], hero: [300, 200], taffy: [250, 178], lead: [240, 180], shiye: [252, 178],
  comic: [272, 182], herologo: [320, 200], logo: [240, 124]
};
const SCALES = { S: 0.8, M: 1, L: 1.35, XL: 1.8 };
const DEFAULTS = { theme: 'herologo', lang: 'ko', size: 'M', opacity: 100, alwaysOnTop: true, effects: true, pos: null, scale: null };

const IMG = path.join(__dirname, '..', 'assets', 'img');
const settingsFile = () => path.join(app.getPath('userData'), 'settings.json');
let S = { ...DEFAULTS };
let widget = null, options = null, tray = null;
let saveTimer = null, dragTimer = null;

function load() {
  try { S = { ...DEFAULTS, ...JSON.parse(fs.readFileSync(settingsFile(), 'utf8')) }; } catch { S = { ...DEFAULTS }; }
  if (!THEMES[S.theme]) S.theme = DEFAULTS.theme;
}
function save() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    try { fs.mkdirSync(path.dirname(settingsFile()), { recursive: true }); fs.writeFileSync(settingsFile(), JSON.stringify(S, null, 2)); } catch {}
  }, 250);
}

const scale = () => S.scale || SCALES[S.size] || 1;
function sizeFor(theme, sc) { const [w, h] = THEMES[theme]; return [Math.round(w * sc), Math.round(h * sc)]; }

function onScreen(p, w, h) {
  return p && screen.getAllDisplays().some(d => {
    const a = d.workArea;
    return p.x + w > a.x + 40 && p.y + h > a.y + 20 && p.x < a.x + a.width - 40 && p.y < a.y + a.height - 20;
  });
}

function createWidget() {
  const [w, h] = sizeFor(S.theme, scale());
  const wa = screen.getPrimaryDisplay().workArea;
  const p = onScreen(S.pos, w, h) ? S.pos : { x: wa.x + wa.width - w - 32, y: wa.y + 32 };
  widget = new BrowserWindow({
    x: p.x, y: p.y, width: w, height: h,
    frame: false, transparent: true, hasShadow: false, resizable: false, maximizable: false, fullscreenable: false,
    backgroundColor: '#00000000', skipTaskbar: true, show: false, alwaysOnTop: S.alwaysOnTop,
    icon: path.join(IMG, 'icon.ico'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true }
  });
  if (S.alwaysOnTop) widget.setAlwaysOnTop(true, 'floating');
  widget.loadFile(path.join(__dirname, 'widget.html'));
  widget.once('ready-to-show', () => { widget.setIgnoreMouseEvents(true, { forward: true }); widget.show(); });
  widget.on('moved', rememberPos);
  widget.on('move', rememberPos);
}
function rememberPos() { const b = widget.getBounds(); S.pos = { x: b.x, y: b.y }; save(); }

function applySize() {
  const [w, h] = sizeFor(S.theme, scale());
  const b = widget.getBounds();
  widget.setBounds({ x: b.x, y: b.y, width: w, height: h });
}

function openOptions() {
  if (options) { options.show(); options.focus(); return; }
  options = new BrowserWindow({
    width: 560, height: 680, minWidth: 480, minHeight: 520, title: S.lang === 'en' ? 'ANANTA Countdown - Options' : 'ANANTA 카운트다운 - 옵션',
    backgroundColor: '#111111', autoHideMenuBar: true, icon: path.join(IMG, 'icon.ico'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true }
  });
  options.setMenu(null);
  options.loadFile(path.join(__dirname, 'options.html'));
  options.on('closed', () => { options = null; });
}

function toggleWidget() {
  if (widget.isVisible()) widget.hide(); else { widget.show(); }
  buildTray();
}

const TT = {
  ko: { show: '보이기', hide: '숨기기', options: '옵션', top: '항상 위', quit: '종료' },
  en: { show: 'Show', hide: 'Hide', options: 'Options', top: 'Always on Top', quit: 'Quit' }
};
function buildTray() {
  const t = TT[S.lang] || TT.ko;
  if (!tray) {
    tray = new Tray(nativeImage.createFromPath(path.join(IMG, process.platform === 'win32' ? 'icon.ico' : 'icon-tray.png')));
    tray.setToolTip('ANANTA Countdown');
    tray.on('click', toggleWidget);
  }
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: widget && widget.isVisible() ? t.hide : t.show, click: toggleWidget },
    { label: t.options, click: openOptions },
    { label: t.top, type: 'checkbox', checked: S.alwaysOnTop, click: m => update({ alwaysOnTop: m.checked }) },
    { type: 'separator' },
    { label: t.quit, click: () => app.quit() }
  ]));
}

function update(patch) {
  const themeChanged = patch.theme && patch.theme !== S.theme;
  Object.assign(S, patch);
  if ('size' in patch) S.scale = null;
  if ('alwaysOnTop' in patch) widget.setAlwaysOnTop(!!S.alwaysOnTop, 'floating');
  if (themeChanged || 'size' in patch) applySize();
  if ('lang' in patch || 'alwaysOnTop' in patch) buildTray();
  if ('lang' in patch && options) options.setTitle(S.lang === 'en' ? 'ANANTA Countdown - Options' : 'ANANTA 카운트다운 - 옵션');
  save();
  for (const w of [widget, options]) if (w && !w.isDestroyed()) w.webContents.send('settings', S);
}

ipcMain.handle('get-settings', () => S);
ipcMain.handle('fake-now', () => { const a = process.argv.find(x => x.startsWith('--fake-now=')); return a ? Date.parse(a.slice(11)) : null; });
ipcMain.on('set', (_e, patch) => update(patch));
ipcMain.on('open-options', openOptions);
ipcMain.on('hide', toggleWidget);
ipcMain.on('quit', () => app.quit());

// Shaped widget: transparent pixels let clicks through; the renderer turns hits back on over characters/text.
ipcMain.on('mouse-through', (_e, through) => { if (widget) widget.setIgnoreMouseEvents(!!through, { forward: true }); });
ipcMain.on('drag-start', () => {
  const c0 = screen.getCursorScreenPoint();
  const b0 = widget.getBounds();
  clearInterval(dragTimer);
  dragTimer = setInterval(() => {
    const c = screen.getCursorScreenPoint();
    widget.setBounds({ x: b0.x + c.x - c0.x, y: b0.y + c.y - c0.y, width: b0.width, height: b0.height });
  }, 12);
});
ipcMain.on('drag-end', () => { clearInterval(dragTimer); dragTimer = null; rememberPos(); });
ipcMain.on('zoom', (_e, dir) => {
  const sc = Math.min(3, Math.max(0.6, +(scale() * (dir > 0 ? 1.08 : 1 / 1.08)).toFixed(3)));
  S.scale = sc;
  const [w, h] = sizeFor(S.theme, sc);
  const b = widget.getBounds();
  widget.setBounds({ x: b.x + Math.round((b.width - w) / 2), y: b.y + Math.round((b.height - h) / 2), width: w, height: h });
  rememberPos(); save();
  if (options) options.webContents.send('settings', S);
});


if (!app.requestSingleInstanceLock()) app.quit();
else {
  app.on('second-instance', () => { widget.show(); openOptions(); });
  app.whenReady().then(() => {
    if (process.platform === 'win32') app.setAppUserModelId('com.personal.ananta-countdown');
    load();
    createWidget();
    buildTray();
    globalShortcut.register('CommandOrControl+Shift+A', toggleWidget);
    if (process.argv.includes('--options')) openOptions();
  });
  app.on('will-quit', () => globalShortcut.unregisterAll());
  app.on('window-all-closed', () => app.quit());
}
