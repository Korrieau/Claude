const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('api', {
  getSettings: () => ipcRenderer.invoke('get-settings'),
  fakeNow: () => ipcRenderer.invoke('fake-now'),
  set: patch => ipcRenderer.send('set', patch),
  hide: () => ipcRenderer.send('hide'),
  quit: () => ipcRenderer.send('quit'),
  resizeStart: edge => ipcRenderer.send('resize-start', edge),
  resizeEnd: () => ipcRenderer.send('resize-end'),
  onSettings: cb => ipcRenderer.on('settings', (_e, s) => cb(s))
});
