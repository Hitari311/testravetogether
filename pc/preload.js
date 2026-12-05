// Gives the DriveWatch page a small, safe way to ask the Windows app for Google sign-in.
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('DWDesktop', {
  signIn: (clientId, clientSecret) => ipcRenderer.invoke('dw-signin', clientId, clientSecret),
  getToken: () => ipcRenderer.invoke('dw-token'),
  signOut: () => ipcRenderer.invoke('dw-signout'),
  playing: on => ipcRenderer.invoke('dw-playing', on),
  httpPost: (url, body, headers) => ipcRenderer.invoke('dw-http', url, body, headers)
});
