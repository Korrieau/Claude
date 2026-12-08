const { app, BrowserWindow, Tray, Menu, globalShortcut, ipcMain, screen, nativeImage } = require('electron');
const path = require('path');
const fs = require('fs');

const SIZES = { S: [380, 212], M: [520, 290], L: [720, 402], XL: [960, 536] };
const DEFAULTS = {
  lang: 'ko', size: 'M', opacity: 100, background: 'keyart', bgMode: 'solid', bgAlpha: 50,
  alwaysOnTop: true, effects: true, showSeconds: true, char: 'taffy', charSide: 'left', bounds: null
};

const settingsFile = () => path.join(app.getPath('userData'), 'settings.json');
let settings = { ...DEFAULTS };
let win = null;
let tray = null;
let saveTimer = null;
let resizeTimer = null;

function loadSettings() {
  try { settings = { ...DEFAULTS, ...JSON.parse(fs.readFileSync(settingsFile(), 'utf8')) }; } catch { settings = { ...DEFAULTS }; }
  if (settings.transparent === true) settings.bgMode = 'clear';
  delete settings.transparent;
  if (settings.taffy) { if (settings.taffy === 'off') settings.char = 'off'; else settings.charSide = settings.taffy; delete settings.taffy; }
}
function saveSettings() {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    try { fs.mkdirSync(path.dirname(settingsFile()), { recursive: true }); fs.writeFileSync(settingsFile(), JSON.stringify(settings, null, 2)); } catch {}
  }, 300);
}

function visibleBounds(b) {
  if (!b) return null;
  const ok = screen.getAllDisplays().some(d => {
    const a = d.workArea;
    return b.x + 60 > a.x && b.y + 30 > a.y && b.x < a.x + a.width - 60 && b.y < a.y + a.height - 30;
  });
  return ok ? b : null;
}

function createWindow() {
  const [w, h] = SIZES[settings.size] || SIZES.M;
  const b = visibleBounds(settings.bounds);
  const wa = screen.getPrimaryDisplay().workArea;
  win = new BrowserWindow({
    x: b ? b.x : wa.x + wa.width - w - 40,
    y: b ? b.y : wa.y + 40,
    width: b ? b.width : w,
    height: b ? b.height : h,
    minWidth: 240, minHeight: 134,
    frame: false, transparent: true, hasShadow: false, resizable: false,
    backgroundColor: '#00000000', skipTaskbar: true, show: false,
    alwaysOnTop: settings.alwaysOnTop,
    icon: path.join(__dirname, '..', 'assets', 'img', 'icon.ico'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false }
  });
  if (settings.alwaysOnTop) win.setAlwaysOnTop(true, 'floating');
  win.loadFile(path.join(__dirname, 'index.html'));
  win.once('ready-to-show', () => win.show());
  const remember = () => { if (!win.isMinimized()) { settings.bounds = win.getBounds(); saveSettings(); } };
  win.on('moved', remember);
  win.on('resized', remember);
  win.on('move', remember);
}

function toggleVisible() {
  if (!win) return;
  if (win.isVisible()) win.hide(); else { win.show(); win.focus(); }
  buildTray();
}

const T = {
  ko: { show: '보이기', hide: '숨기기', top: '항상 위', quit: '종료' },
  en: { show: 'Show', hide: 'Hide', top: 'Always on Top', quit: 'Quit' }
};

function setAlwaysOnTop(v) {
  settings.alwaysOnTop = v;
  win.setAlwaysOnTop(v, 'floating');
  saveSettings();
  buildTray();
  win.webContents.send('settings', settings);
}

function buildTray() {
  const t = T[settings.lang] || T.ko;
  if (!tray) {
    const icoPath = path.join(__dirname, '..', 'assets', 'img', process.platform === 'win32' ? 'icon.ico' : 'icon-tray.png');
    tray = new Tray(nativeImage.createFromPath(icoPath));
    tray.setToolTip('ANANTA Countdown');
    tray.on('click', toggleVisible);
  }
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: win && win.isVisible() ? t.hide : t.show, click: toggleVisible },
    { label: t.top, type: 'checkbox', checked: settings.alwaysOnTop, click: m => setAlwaysOnTop(m.checked) },
    { type: 'separator' },
    { label: t.quit, click: () => app.quit() }
  ]));
}

// IPC
ipcMain.handle('get-settings', () => settings);
ipcMain.handle('fake-now', () => {
  const a = process.argv.find(x => x.startsWith('--fake-now='));
  return a ? Date.parse(a.slice(11)) : null;
});
ipcMain.on('set', (_e, patch) => {
  Object.assign(settings, patch);
  if ('alwaysOnTop' in patch) setAlwaysOnTop(!!patch.alwaysOnTop);
  if ('size' in patch && SIZES[patch.size]) {
    const [w, h] = SIZES[patch.size];
    const b = win.getBounds();
    win.setBounds({ x: b.x, y: b.y, width: w, height: h });
    settings.bounds = win.getBounds();
  }
  if ('lang' in patch) buildTray();
  saveSettings();
});
ipcMain.on('hide', () => toggleVisible());
ipcMain.on('quit', () => app.quit());

// custom edge resize (transparent windows cannot use native resize on Windows)
ipcMain.on('resize-start', (_e, edge) => {
  const start = screen.getCursorScreenPoint();
  const b0 = win.getBounds();
  clearInterval(resizeTimer);
  resizeTimer = setInterval(() => {
    const p = screen.getCursorScreenPoint();
    const dx = p.x - start.x, dy = p.y - start.y;
    let { x, y, width, height } = b0;
    if (edge.includes('e')) width = b0.width + dx;
    if (edge.includes('s')) height = b0.height + dy;
    if (edge.includes('w')) { width = b0.width - dx; }
    if (edge.includes('n')) { height = b0.height - dy; }
    width = Math.max(240, width); height = Math.max(134, height);
    if (edge.includes('w')) x = b0.x + b0.width - width;
    if (edge.includes('n')) y = b0.y + b0.height - height;
    win.setBounds({ x: Math.round(x), y: Math.round(y), width: Math.round(width), height: Math.round(height) });
  }, 16);
});
ipcMain.on('resize-end', () => {
  clearInterval(resizeTimer); resizeTimer = null;
  settings.bounds = win.getBounds(); saveSettings();
});

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', () => { if (win) { win.show(); win.focus(); } });
  app.whenReady().then(() => {
    if (process.platform === 'win32') app.setAppUserModelId('com.personal.ananta-countdown');
    loadSettings();
    createWindow();
    buildTray();
    globalShortcut.register('CommandOrControl+Shift+A', toggleVisible);
  });
  app.on('will-quit', () => globalShortcut.unregisterAll());
  app.on('window-all-closed', () => app.quit());
}
