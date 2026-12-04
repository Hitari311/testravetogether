const { app, BrowserWindow, shell, dialog } = require('electron');
const { autoUpdater } = require('electron-updater');
const path = require('path');

// The app screen is loaded from here, so updates arrive without reinstalling.
// Change this if your GitHub username or repository name is different.
const REMOTE_URL = 'https://hitari311.github.io/testravetogether/';
const LOCAL_FILE = path.join(__dirname, 'app', 'index.html');

// Look like regular Chrome so Google's sign-in page accepts this app.
app.userAgentFallback = app.userAgentFallback.replace(/\s?Electron\/\S+/, '').replace(/\s?drivewatch\/\S+/i, '');
const isGoogleLogin = url => /^https:\/\/([\w-]+\.)*(google\.[a-z.]+|youtube\.com)\//i.test(url);

// Let the partner's "play" start the video without a click on this side.
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');

function createWindow() {
  const win = new BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 640,
    minHeight: 420,
    title: 'DriveWatch',
    icon: path.join(__dirname, 'icon.png'),
    backgroundColor: '#0e0d14',
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      // Needed when falling back to the built-in local copy.
      webSecurity: false
    }
  });

  // If the online version can't be reached, use the copy built into the app.
  let fellBack = false;
  const fallback = () => { if (!fellBack) { fellBack = true; win.loadFile(LOCAL_FILE); } };
  win.webContents.on('did-fail-load', (e, code, desc, url, isMainFrame) => { if (isMainFrame) fallback(); });
  win.webContents.on('did-navigate', (e, url, httpResponseCode) => { if (httpResponseCode >= 400) fallback(); });

  win.webContents.setWindowOpenHandler(({ url }) => {
    // YouTube sign-in opens inside the app so the login applies to the player.
    if (isGoogleLogin(url)) return { action: 'allow', overrideBrowserWindowOptions: { width: 520, height: 720, autoHideMenuBar: true, title: 'Sign in to YouTube', parent: win } };
    shell.openExternal(url); return { action: 'deny' };
  });
  win.webContents.on('did-create-window', child => {
    child.webContents.on('did-navigate', (e, url) => {
      if (/^https:\/\/(www|m)\.youtube\.com\//.test(url)) {
        child.close();
        win.webContents.executeJavaScript('window.ytSignedIn && window.ytSignedIn()').catch(() => {});
      }
    });
  });

  // Always fetch the newest version.
  win.webContents.session.clearCache()
    .finally(() => win.loadURL(`${REMOTE_URL}?app=pc&v=${app.getVersion()}`).catch(() => {}));
}

app.whenReady().then(() => {
  createWindow();
  // New versions are published to GitHub Releases; download them in the background.
  if (app.isPackaged) autoUpdater.checkForUpdates().catch(() => {});
});
autoUpdater.on('update-downloaded', info => {
  dialog.showMessageBox({
    type: 'info',
    buttons: ['Restart now', 'Later'],
    defaultId: 0,
    title: 'DriveWatch update',
    message: `DriveWatch ${info.version} is ready`,
    detail: 'Restart the app to finish updating. If you choose Later, it updates the next time you close DriveWatch.'
  }).then(r => { if (r.response === 0) autoUpdater.quitAndInstall(); });
});
app.on('window-all-closed', () => app.quit());
