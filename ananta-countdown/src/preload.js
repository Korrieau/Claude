const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  getSettings: () => ipcRenderer.invoke('get-settings'),
  fakeNow: () => ipcRenderer.invoke('fake-now'),
  set: patch => ipcRenderer.send('set', patch),
  openOptions: () => ipcRenderer.send('open-options'),
  hide: () => ipcRenderer.send('hide'),
  quit: () => ipcRenderer.send('quit'),
  mouseThrough: v => ipcRenderer.send('mouse-through', v),
  dragStart: () => ipcRenderer.send('drag-start'),
  dragEnd: () => ipcRenderer.send('drag-end'),
  zoom: dir => ipcRenderer.send('zoom', dir),
  onSettings: cb => ipcRenderer.on('settings', (_e, s) => cb(s))
});
