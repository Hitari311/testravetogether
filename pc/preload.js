// Gives the DriveWatch page a small, safe way to ask the Windows app for Google sign-in.
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('DWDesktop', {
  signIn: (clientId, clientSecret) => ipcRenderer.invoke('dw-signin', clientId, clientSecret),
  getToken: () => ipcRenderer.invoke('dw-token'),
  signOut: () => ipcRenderer.invoke('dw-signout'),
  playing: on => ipcRenderer.invoke('dw-playing', on),
  httpPost: (url, body, headers) => ipcRenderer.invoke('dw-http', url, body, headers),
  // Netflix (each person signs into their own account inside the app)
  netflix: {
    open: (url, script) => ipcRenderer.invoke('nf-open', url, script),
    bounds: b => ipcRenderer.invoke('nf-bounds', b),
    cmd: c => ipcRenderer.invoke('nf-cmd', c),
    close: () => ipcRenderer.invoke('nf-close'),
    onState: cb => { ipcRenderer.removeAllListeners('nf-state'); ipcRenderer.on('nf-state', (e, s) => cb(s)); }
  }
});
