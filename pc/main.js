const { app, BrowserWindow, shell } = require('electron');
const path = require('path');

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
      // The app is a local file talking to Google Drive's API; this lets it make those requests.
      webSecurity: false
    }
  });
  win.loadFile(path.join(__dirname, 'app', 'index.html'));
  win.webContents.setWindowOpenHandler(({ url }) => { shell.openExternal(url); return { action: 'deny' }; });
}

app.whenReady().then(createWindow);
app.on('window-all-closed', () => app.quit());
