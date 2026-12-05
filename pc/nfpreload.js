// Runs inside the Netflix panel. Only lets the page report the player's position back to DriveWatch.
const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('__dwnfPost', s => ipcRenderer.send('nf-state', String(s).slice(0, 4000)));
