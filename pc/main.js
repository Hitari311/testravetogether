const { app, BrowserWindow, shell, ipcMain, safeStorage, powerSaveBlocker, screen, nativeImage, desktopCapturer } = require('electron');
const http = require('http');
const crypto = require('crypto');
const fs = require('fs');
const { autoUpdater } = require('electron-updater');
const path = require('path');

// The app screen is loaded from here, so updates arrive without reinstalling.
// Change this if your GitHub username or repository name is different, or set
// DW_REMOTE_URL. Start with `--local` (or DW_LOCAL=1) to use the copy built in.
const REMOTE_URL = process.env.DW_REMOTE_URL || 'https://hitari311.github.io/testravetogether/';
const LOCAL_FILE = path.join(__dirname, 'app', 'index.html');
const LOCAL_ONLY = process.env.DW_LOCAL === '1' || process.argv.includes('--local');

const isGoogleLogin = url => /^https:\/\/([\w-]+\.)*(google\.[a-z.]+|youtube\.com)\//i.test(url);

// Let the partner's "play" start the video without a click on this side.
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
// Keep playing at full speed when the window loses focus or is partly covered
// (Chromium otherwise throttles compositing, which froze the video). Timer
// throttling is switched per window instead: off while playing, on otherwise
// (see dw-playing), so a minimized DriveWatch with nothing on saves battery.
app.commandLine.appendSwitch('disable-renderer-backgrounding');
app.commandLine.appendSwitch('disable-backgrounding-occluded-windows');
app.commandLine.appendSwitch('disable-features', 'CalculateNativeWinOcclusion,IntensiveWakeUpThrottling');

let mainWin = null;
// remember where the window was and how big (restored only if that spot is still on a screen)
const WIN_FILE = () => path.join(app.getPath('userData'), 'window.json');
function loadWinState() {
  try {
    const s = JSON.parse(fs.readFileSync(WIN_FILE(), 'utf8'));
    if (!(s.width >= 640 && s.height >= 420)) return null;
    const onScreen = screen.getAllDisplays().some(d => { const a = d.workArea; return s.x < a.x + a.width - 80 && s.x + s.width > a.x + 80 && s.y >= a.y - 20 && s.y < a.y + a.height - 80; });
    return onScreen ? s : { width: s.width, height: s.height, maximized: s.maximized };
  } catch (e) { return null; }
}
function saveWinState(win) {
  try { const b = win.getNormalBounds(); fs.writeFileSync(WIN_FILE(), JSON.stringify({ x: b.x, y: b.y, width: b.width, height: b.height, maximized: win.isMaximized() })); } catch (e) {}
}
function createWindow() {
  const ws = loadWinState() || {};
  const win = mainWin = new BrowserWindow({
    width: ws.width || 1280,
    height: ws.height || 800,
    ...(ws.x != null ? { x: ws.x, y: ws.y } : {}),
    minWidth: 640,
    minHeight: 420,
    title: 'DriveWatch',
    icon: path.join(__dirname, 'icon.png'),
    backgroundColor: '#0e0d14',
    autoHideMenuBar: true,
    webPreferences: {
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
      // keep sync, chat and the connection on time even when the window is minimized or covered
      backgroundThrottling: false,
      // Needed when falling back to the built-in local copy.
      webSecurity: false
    }
  });

  if (ws.maximized) win.maximize();
  win.on('close', () => saveWinState(win));

  // If the online version can't be reached, use the copy built into the app.
  let fellBack = false;
  const fallback = () => { if (!fellBack) { fellBack = true; win.loadFile(LOCAL_FILE); } };
  win.webContents.on('did-fail-load', (e, code, desc, url, isMainFrame) => { if (isMainFrame) fallback(); });
  win.webContents.on('did-navigate', (e, url, httpResponseCode) => { if (httpResponseCode >= 400) fallback(); });

  // the page's process died (out of memory, graphics driver): load it again instead of leaving a black window
  let goneAt = 0;
  win.webContents.on('render-process-gone', (e, d) => {
    if (d && d.reason === 'clean-exit') return;
    const again = Date.now() - goneAt < 20000; goneAt = Date.now();
    setTimeout(() => { if (!win.isDestroyed()) { if (again) { fellBack = false; fallback(); } else win.webContents.reload(); } }, 500);
  });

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

  // The built-in copy runs from file://, which sends no website to Google, so an
  // API key limited to the DriveWatch site would refuse every Drive request (403).
  // Tell Google the request comes from the site, as the online version does.
  win.webContents.session.webRequest.onBeforeSendHeaders({ urls: ['https://www.googleapis.com/*'] }, (details, cb) => {
    const h = details.requestHeaders;
    if (!h.Referer && !h.referer) h.Referer = REMOTE_URL;
    cb({ requestHeaders: h });
  });

  // "Share my screen" in the app: the whole main screen, with the computer's sound (Windows loopback).
  try {
    win.webContents.session.setDisplayMediaRequestHandler((request, callback) => {
      desktopCapturer.getSources({ types: ['screen'] })
        .then(sources => callback(sources[0] ? { video: sources[0], audio: 'loopback' } : {}))
        .catch(() => callback({}));
    });
  } catch (e) {}

  // Always fetch the newest version (unless started with --local).
  win.webContents.session.clearCache()
    .finally(() => (LOCAL_ONLY ? win.loadFile(LOCAL_FILE) : win.loadURL(`${REMOTE_URL}?app=pc&v=${app.getVersion()}`)).catch(() => {}));
}

/* ---------- Google sign-in (opens in your real browser, comes back to the app) ---------- */
const SCOPE = 'https://www.googleapis.com/auth/drive.readonly';
const authFile = () => path.join(app.getPath('userData'), 'google-auth.json');
let cached = null; // { token, exp }
const b64url = buf => buf.toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

function loadAuth() {
  try {
    const raw = fs.readFileSync(authFile());
    const text = safeStorage.isEncryptionAvailable() ? safeStorage.decryptString(raw) : raw.toString();
    return JSON.parse(text);
  } catch (e) { return null; }
}
function saveAuth(obj) {
  const text = JSON.stringify(obj);
  fs.writeFileSync(authFile(), safeStorage.isEncryptionAvailable() ? safeStorage.encryptString(text) : text);
}
async function tokenRequest(params) {
  const r = await fetch('https://oauth2.googleapis.com/token', {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: new URLSearchParams(params).toString()
  });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error_description || j.error || ('HTTP ' + r.status));
  return j;
}
async function signIn(clientId, clientSecret) {
  if (!clientId || !clientSecret) throw new Error('Missing client ID or secret');
  const verifier = b64url(crypto.randomBytes(32));
  const challenge = b64url(crypto.createHash('sha256').update(verifier).digest());
  const state = b64url(crypto.randomBytes(16));
  const server = http.createServer();
  await new Promise(res => server.listen(0, '127.0.0.1', res));
  const redirect = `http://127.0.0.1:${server.address().port}`;
  const url = 'https://accounts.google.com/o/oauth2/v2/auth?' + new URLSearchParams({
    client_id: clientId, redirect_uri: redirect, response_type: 'code', scope: SCOPE,
    code_challenge: challenge, code_challenge_method: 'S256', access_type: 'offline', prompt: 'consent', state
  });
  shell.openExternal(url);
  let code;
  try {
    code = await new Promise((res, rej) => {
      const timer = setTimeout(() => rej(new Error('Sign-in timed out')), 5 * 60 * 1000);
      server.on('request', (req, resp) => {
        const u = new URL(req.url, redirect);
        if (u.searchParams.get('state') !== state) { resp.writeHead(404); resp.end(); return; }
        const ok = !!u.searchParams.get('code');
        resp.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
        resp.end(`<body style="font-family:system-ui;background:#0e0d14;color:#eee;text-align:center;padding-top:80px">
          <h2>${ok ? 'DriveWatch is signed in ✔' : 'Sign-in was cancelled'}</h2><p>You can close this tab and go back to DriveWatch.</p></body>`);
        clearTimeout(timer);
        ok ? res(u.searchParams.get('code')) : rej(new Error(u.searchParams.get('error') || 'cancelled'));
      });
    });
  } finally { server.close(); }
  const t = await tokenRequest({ code, client_id: clientId, client_secret: clientSecret, redirect_uri: redirect, grant_type: 'authorization_code', code_verifier: verifier });
  saveAuth({ clientId, clientSecret, refresh: t.refresh_token });
  cached = { token: t.access_token, exp: Date.now() + (t.expires_in || 3600) * 1000 };
  const win = BrowserWindow.getAllWindows()[0];
  if (win) win.focus();
  return cached;
}
async function getToken() {
  if (cached && cached.exp - Date.now() > 10 * 60 * 1000) return cached;
  const a = loadAuth();
  if (!a || !a.refresh) return null;
  try {
    const t = await tokenRequest({ client_id: a.clientId, client_secret: a.clientSecret, refresh_token: a.refresh, grant_type: 'refresh_token' });
    cached = { token: t.access_token, exp: Date.now() + (t.expires_in || 3600) * 1000 };
    return cached;
  } catch (e) {
    if (/invalid_grant|expired or revoked/i.test(e.message)) { try { fs.unlinkSync(authFile()); } catch (x) {} }
    return null;
  }
}
const trusted = e => { const u = (e.senderFrame && e.senderFrame.url) || ''; return u.startsWith(REMOTE_URL) || u.startsWith('file:'); };
ipcMain.handle('dw-signin', async (e, id, secret) => { if (!trusted(e)) throw new Error('not allowed'); return signIn(String(id || '').trim(), String(secret || '').trim()); });
ipcMain.handle('dw-token', async e => (trusted(e) ? getToken() : null));
ipcMain.handle('dw-signout', async e => { if (!trusted(e)) return; cached = null; try { fs.unlinkSync(authFile()); } catch (x) {} });

// Keep the screen awake while something is playing.
let pwr = -1;
ipcMain.handle('dw-playing', (e, on) => {
  if (!trusted(e)) return;
  try { e.sender.setBackgroundThrottling(!on); } catch (x) {}
  if (on && pwr < 0) pwr = powerSaveBlocker.start('prevent-display-sleep');
  else if (!on && pwr >= 0) { powerSaveBlocker.stop(pwr); pwr = -1; }
});

// YouTube stream lookups: the page can't make them itself (YouTube refuses the
// app's origin and doesn't allow cross-origin), so the main process does it.
ipcMain.handle('dw-http', async (e, url, body, headers) => {
  if (!trusted(e)) throw new Error('not allowed');
  const u = new URL(String(url));
  if (u.protocol !== 'https:' || !/^([\w-]+\.)*(youtube\.com)$/i.test(u.hostname)) throw new Error('host not allowed');
  const r = await fetch(url, { method: 'POST', body: String(body), headers: { 'Content-Type': 'application/json', ...(headers || {}) } });
  const text = await r.text();
  if (!r.ok) throw new Error('YouTube said HTTP ' + r.status);
  return text;
});

/* ---------- message pop-ups (bottom-right, gone after ~3 s) and the red count on the taskbar icon ---------- */
let toastWin = null, toastTimer = null;
const esc = s => String(s || '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
function showToast(title, text, avatar) {
  const W = 340, H = 78, area = screen.getPrimaryDisplay().workArea;
  if (!toastWin || toastWin.isDestroyed()) {
    toastWin = new BrowserWindow({
      width: W, height: H, x: area.x + area.width - W - 14, y: area.y + area.height - H - 14,
      frame: false, transparent: true, resizable: false, movable: false, minimizable: false, maximizable: false,
      alwaysOnTop: true, skipTaskbar: true, focusable: false, show: false, hasShadow: false,
      webPreferences: { contextIsolation: true, sandbox: true, javascript: false }
    });
    toastWin.setAlwaysOnTop(true, 'screen-saver');
    toastWin.webContents.on('will-navigate', (e, url) => {
      e.preventDefault();
      if (url.startsWith('dw://open')) { hideToast(); if (mainWin) { if (mainWin.isMinimized()) mainWin.restore(); mainWin.show(); mainWin.focus(); mainWin.webContents.executeJavaScript("(function(){var b=document.querySelector('[data-tab=chat]');if(b)b.click();})()").catch(() => {}); } }
    });
  }
  const av = /^data:image\/(png|jpe?g|webp);base64,[A-Za-z0-9+/=]+$/.test(avatar || '') && avatar.length < 400000 ? avatar : '';
  const html = `<!doctype html><meta charset="utf-8"><style>
    html,body{margin:0;background:transparent;font:14px "Segoe UI",system-ui,sans-serif;color:#eeedf4;overflow:hidden;user-select:none}
    a{display:flex;gap:12px;align-items:center;box-sizing:border-box;width:${W}px;height:${H}px;padding:12px 14px;border-radius:14px;text-decoration:none;color:inherit;
      background:rgba(28,25,40,.97);border:1px solid rgba(255,255,255,.12);animation:in .22s ease-out,out .35s ease-in 2.75s forwards}
    @keyframes in{from{transform:translateX(30px);opacity:0}} @keyframes out{to{transform:translateX(30px);opacity:0}}
    .av{width:44px;height:44px;border-radius:50%;flex:none;background:linear-gradient(135deg,#ff5d8f,#8b6cff) center/cover;display:flex;align-items:center;justify-content:center;font-size:20px}
    .m{min-width:0;flex:1} b{display:block;font-size:13.5px;margin-bottom:2px}
    span.t{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;color:#cfcbe0;font-size:13px;line-height:1.3}
  </style><a href="dw://open"><div class="av" style="${av ? `background-image:url('${av}')` : ''}">${av ? '' : '💬'}</div><div class="m"><b>${esc(title)}</b><span class="t" dir="auto">${esc(text)}</span></div></a>`;
  toastWin.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(html));
  toastWin.showInactive();
  clearTimeout(toastTimer); toastTimer = setTimeout(hideToast, 3200);
}
function hideToast() { clearTimeout(toastTimer); if (toastWin && !toastWin.isDestroyed()) toastWin.hide(); }
ipcMain.handle('dw-notify', (e, title, text, avatar) => {
  if (!trusted(e) || !mainWin || mainWin.isFocused()) return;
  showToast(String(title || '').slice(0, 60), String(text || '').slice(0, 200), String(avatar || ''));
  mainWin.flashFrame(true);
});
ipcMain.handle('dw-badge', (e, count, png) => {
  if (!trusted(e) || !mainWin) return;
  const n = Math.max(0, Math.min(999, Number(count) || 0));
  if (!n) { mainWin.setOverlayIcon(null, ''); mainWin.flashFrame(false); return; }
  if (!/^data:image\/png;base64,[A-Za-z0-9+/=]+$/.test(png || '')) return;
  mainWin.setOverlayIcon(nativeImage.createFromDataURL(png), n === 1 ? '1 new message' : `${n} new messages`);
});

/* ---------- updates: checked every time the app starts, installed before it opens ----------
   A small window shows the progress; the update installs silently and DriveWatch
   reopens by itself. No internet or GitHub down: the app just opens as it is. */
let splash = null;
function splashHtml() {
  let icon = '';
  try { icon = 'data:image/png;base64,' + fs.readFileSync(path.join(__dirname, 'icon.png')).toString('base64'); } catch (e) {}
  return `<!doctype html><meta charset="utf-8"><style>
    html,body{margin:0;height:100%;background:transparent;font:14px "Segoe UI",system-ui,sans-serif;color:#eeedf4;user-select:none;overflow:hidden}
    .c{box-sizing:border-box;height:100%;border-radius:18px;background:#0e0d14;border:1px solid rgba(255,255,255,.1);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;-webkit-app-region:drag}
    img{width:64px;height:64px;border-radius:16px}
    b{font-size:17px;font-weight:600}
    #t{color:#a9a4bd;font-size:13px;height:17px}
    .bar{width:220px;height:5px;border-radius:5px;background:rgba(255,255,255,.12);overflow:hidden}
    #f{height:100%;width:30%;border-radius:5px;background:linear-gradient(90deg,#ff5d8f,#8b6cff);animation:s 1.1s ease-in-out infinite alternate}
    #f.d{animation:none;transition:width .25s}
    @keyframes s{from{margin-left:0}to{margin-left:70%}}
  </style><div class="c">${icon ? `<img src="${icon}">` : ''}<b>DriveWatch</b><div id="t">Checking for updates…</div><div class="bar"><div id="f"></div></div></div>`;
}
function splashSet(text, pct) {
  if (!splash || splash.isDestroyed()) return;
  const js = `document.getElementById('t').textContent=${JSON.stringify(text)};` +
    (pct == null ? '' : `var f=document.getElementById('f');f.className='d';f.style.width='${Math.max(2, Math.min(100, pct)).toFixed(0)}%';`);
  splash.webContents.executeJavaScript(js).catch(() => {});
}
function updateGate() {
  return new Promise(done => {
    splash = new BrowserWindow({
      width: 340, height: 220, frame: false, transparent: true, resizable: false, maximizable: false, fullscreenable: false,
      center: true, show: false, title: 'DriveWatch', icon: path.join(__dirname, 'icon.png'),
      webPreferences: { contextIsolation: true, sandbox: true }
    });
    splash.loadURL('data:text/html;charset=utf-8,' + encodeURIComponent(splashHtml()));
    splash.once('ready-to-show', () => splash && splash.show());
    let finished = false, watchdog = null;
    const open = () => {
      if (finished) return; finished = true; clearTimeout(watchdog);
      for (const [ev, fn] of handlers) autoUpdater.off(ev, fn);
      done();
    };
    // nothing heard for a while (offline, GitHub slow, download stalled): open the app anyway
    const wait = ms => { clearTimeout(watchdog); watchdog = setTimeout(open, ms); };
    wait(12000);
    autoUpdater.autoDownload = true;
    autoUpdater.autoInstallOnAppQuit = true;
    const mb = n => (n / 1048576).toFixed(0);
    const handlers = [
      ['update-not-available', () => open()],
      ['error', () => open()],
      ['update-available', info => { wait(60000); splashSet(`Updating to ${info.version}…`, 0); }],
      ['download-progress', p => { wait(60000); splashSet(`Updating… ${mb(p.transferred)} of ${mb(p.total)} MB`, p.percent); }],
      ['update-downloaded', () => {
        clearTimeout(watchdog); finished = true;
        splashSet('Installing…', 100);
        // silent install, then DriveWatch starts again on the new version
        setTimeout(() => autoUpdater.quitAndInstall(true, true), 600);
      }]
    ];
    for (const [ev, fn] of handlers) autoUpdater.on(ev, fn);
    autoUpdater.checkForUpdates().catch(open);
  });
}

// one DriveWatch at a time: opening it again just brings the window forward
if (!app.requestSingleInstanceLock()) app.quit();
app.on('second-instance', () => { if (mainWin) { if (mainWin.isMinimized()) mainWin.restore(); mainWin.show(); mainWin.focus(); } });

app.whenReady().then(async () => {
  if (app.isPackaged) await updateGate();
  createWindow();
  if (splash && !splash.isDestroyed()) { const s = splash; splash = null; mainWin.once('ready-to-show', () => s.destroy()); setTimeout(() => { if (!s.isDestroyed()) s.destroy(); }, 4000); }
  mainWin.on('focus', () => { hideToast(); mainWin.flashFrame(false); });
  mainWin.on('closed', () => { if (toastWin && !toastWin.isDestroyed()) toastWin.destroy(); mainWin = null; });
});
app.on('window-all-closed', () => app.quit());
