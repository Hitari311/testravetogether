package com.drivewatch.app;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.IntentFilter;
import android.os.Build;
import android.os.Handler;
import android.os.Looper;
import android.os.Message;
import android.os.Environment;
import android.provider.Settings;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.util.Base64;
import android.webkit.CookieManager;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import androidx.media3.common.AudioAttributes;
import androidx.media3.common.C;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.common.util.UnstableApi;
import androidx.media3.datasource.DefaultHttpDataSource;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.hls.HlsMediaSource;
import androidx.media3.exoplayer.source.MergingMediaSource;
import androidx.media3.exoplayer.source.ProgressiveMediaSource;
import androidx.media3.exoplayer.util.EventLogger;
import androidx.media3.ui.PlayerView;

import java.io.BufferedReader;
import java.io.File;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

@UnstableApi
public class MainActivity extends Activity {
    private boolean askedNotif = false;
    private volatile boolean videoPlaying = false;

    // Leaving the app while a video plays: keep watching in a small floating window
    @Override
    protected void onUserLeaveHint() {
        super.onUserLeaveHint();
        if (videoPlaying && Build.VERSION.SDK_INT >= 26) {
            try {
                enterPictureInPictureMode(new android.app.PictureInPictureParams.Builder()
                        .setAspectRatio(new android.util.Rational(16, 9)).build());
            } catch (Exception ignored) { }
        }
    }

    @Override
    public void onPictureInPictureModeChanged(boolean inPip, android.content.res.Configuration newConfig) {
        super.onPictureInPictureModeChanged(inPip, newConfig);
        if (web != null) web.evaluateJavascript("window.__dwPip&&window.__dwPip(" + inPip + ")", null);
    }
    // The app screen is loaded from here, so updates arrive without reinstalling.
    // Change this if your GitHub username or repository name is different.
    private static final String REMOTE_URL = "https://hitari311.github.io/testravetogether/";
    private static final String LOCAL_URL = "file:///android_asset/index.html";
    // New app versions are published here by GitHub Actions.
    private static final String UPDATE_INFO = "https://github.com/Hitari311/testravetogether/releases/latest/download/version.json";
    private static final String UPDATE_BASE = "https://github.com/Hitari311/testravetogether/releases/latest/download/";
    private long updateDownloadId = -1;
    private boolean usingFallback = false;
    private boolean signingIn = false;

    private WebView web;
    private FrameLayout root;
    private View customView;
    private WebChromeClient.CustomViewCallback customCallback;
    private WebChromeClient chrome;
    private WebView popup;
    private PlayerView playerView;
    private ExoPlayer player;
    private boolean playbackWithCookies = true;
    private String lastVideo, lastAudio;
    private HlsMediaSource.Factory hlsFactory;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            // only while something plays: otherwise it would wake the page twice a second forever
            if (player != null && web != null && player.isPlaying()) emit("pos", player.getCurrentPosition() / 1000.0);
            if (player != null && player.isPlaying()) ui.postDelayed(this, 500);
            else tickOn = false;
        }
    };
    private android.webkit.ValueCallback<Uri[]> fileCb;
    private static final int REQ_FILE = 4711;

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        if (req == REQ_FILE) {
            if (fileCb != null) fileCb.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(res, data));
            fileCb = null;
            return;
        }
        super.onActivityResult(req, res, data);
    }

    private volatile float pendingBright = -1f;
    private volatile boolean brightPosted = false;
    private volatile int volMax = 0, volSent = -1;
    private final java.util.concurrent.ExecutorService volExec = java.util.concurrent.Executors.newSingleThreadExecutor();

    private boolean tickOn = false;
    private void startTick() { if (!tickOn) { tickOn = true; ui.postDelayed(tick, 500); } }
    private PermissionRequest pendingMic;
    private static final int MIC_REQUEST = 7;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        live = this;
        installCrashLog();
        // the screen stays on only while a video plays (the page asks for it, see keepAwake)

        root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#0e0d14"));
        web = new WebView(this);
        // Page freezing (see bgCheck) is app-wide in Android, not per screen: if a frozen
        // screen was closed, the next one would start frozen (page never finishes loading).
        web.resumeTimers();
        web.setBackgroundColor(Color.parseColor("#0e0d14"));
        root.addView(web, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(root);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(true);
        // The app is a local page that talks to Google Drive's API and the sync server.
        s.setAllowFileAccessFromFileURLs(true);
        s.setAllowUniversalAccessFromFileURLs(true);
        // Let the YouTube player use your YouTube sign-in (needed for Premium = no ads).
        CookieManager.getInstance().setAcceptCookie(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);
        // Google refuses to sign in from a WebView ("this browser may not be
        // secure") for the "; wv" marker *and* for old Chrome versions, so we
        // present a current plain-Chrome user agent. Also allow pop-ups for
        // YouTube's own sign-in buttons.
        s.setUserAgentString("Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36");
        s.setSupportMultipleWindows(true);
        s.setJavaScriptCanOpenWindowsAutomatically(true);

        // Lets the page download subtitle files from SubDL (the browser part can't, due to site rules).
        web.addJavascriptInterface(new NativeBridge(), "DWNative");

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri uri = request.getUrl();
                if ("file".equals(uri.getScheme())) return false;
                if ("1".equals(uri.getQueryParameter("browser"))) { openInBrowser(uri); return true; }
                String host = uri.getHost() == null ? "" : uri.getHost();
                if (host.equals(Uri.parse(REMOTE_URL).getHost())) return false;
                // YouTube sign-in happens inside the app; when it lands on YouTube, go back to DriveWatch.
                if (host.contains("google.") || host.endsWith("youtube.com") || host.endsWith("gstatic.com")) {
                    if (host.startsWith("accounts.google.")) signingIn = true;
                    return false;
                }
                try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); } catch (Exception ignored) { }
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                lastUrl = url == null ? "" : url;
                crumb("page loaded " + lastUrl);
                String host = url == null ? "" : String.valueOf(Uri.parse(url).getHost());
                if (host.equals(Uri.parse(REMOTE_URL).getHost())) injectOldStorage();
                // Signed in once YouTube itself has loaded (it saves the login), then return to DriveWatch.
                // accounts.youtube.com shows up mid-redirect and must not count yet.
                if (signingIn && host.endsWith("youtube.com") && !host.startsWith("accounts.")) {
                    signingIn = false;
                    CookieManager.getInstance().flush();
                    Toast.makeText(MainActivity.this, "Signed in to YouTube", Toast.LENGTH_SHORT).show();
                    view.loadUrl(remoteUrl() + "&ytsignedin=1");
                }
            }

            // YouTube video pieces for the page's player: the page asks for
            // <site>/__dwproxy?u=<googlevideo address> and gets the bytes streamed
            // straight from here. (Passing them as text through evaluateJavascript
            // used up the page's memory and crashed it on every seek.)
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest req) {
                Uri u = req.getUrl();
                if ("https".equals(u.getScheme()) && Uri.parse(REMOTE_URL).getHost().equals(u.getHost())
                        && "/__dwdrive".equals(u.getPath())) return driveRelay(u, req);
                if (!"https".equals(u.getScheme()) || !Uri.parse(REMOTE_URL).getHost().equals(u.getHost())
                        || !"/__dwproxy".equals(u.getPath())) return null;
                java.util.Map<String, String> out = new java.util.HashMap<>();
                out.put("Access-Control-Allow-Origin", "*");
                out.put("Cache-Control", "no-store");
                try {
                    String target = u.getQueryParameter("u");
                    Uri t = Uri.parse(target == null ? "" : target);
                    String host = t.getHost() == null ? "" : t.getHost();
                    if (!"https".equals(t.getScheme()) || !(host.endsWith(".googlevideo.com") || host.equals("googlevideo.com")))
                        return new WebResourceResponse("text/plain", "utf-8", 400, "Bad Request", out, new java.io.ByteArrayInputStream(new byte[0]));
                    HttpURLConnection c = (HttpURLConnection) new URL(target).openConnection();
                    c.setInstanceFollowRedirects(true);
                    c.setConnectTimeout(15000);
                    c.setReadTimeout(25000);
                    // Same bare request as httpGet (which YouTube accepted): its links are
                    // tied to the client that asked for them, so no browser identity here.
                    c.setRequestProperty("Accept", "*/*");
                    java.util.Map<String, String> rh = req.getRequestHeaders();
                    if (rh != null) for (java.util.Map.Entry<String, String> e : rh.entrySet())
                        if ("Range".equalsIgnoreCase(e.getKey())) c.setRequestProperty("Range", e.getValue());
                    int code = c.getResponseCode();
                    if (code < 200 || code > 599 || (code >= 300 && code < 400)) code = 502;
                    InputStream in = code < 400 ? c.getInputStream() : c.getErrorStream();
                    if (in == null) in = new java.io.ByteArrayInputStream(new byte[0]);
                    String cr = c.getHeaderField("Content-Range");
                    if (cr != null) out.put("Content-Range", cr);
                    String type = c.getContentType();
                    String mime = type == null ? "application/octet-stream" : type.split(";")[0].trim();
                    String msg = c.getResponseMessage();
                    return new WebResourceResponse(mime, null, code, msg == null || msg.isEmpty() ? "OK" : msg, out, in);
                } catch (Exception e) {
                    return new WebResourceResponse("text/plain", "utf-8", 502, "Bad Gateway", out, new java.io.ByteArrayInputStream(new byte[0]));
                }
            }

            // The page's engine died (out of memory, graphics driver). Without this
            // Android closes the whole app; instead start the screen again.
            @Override
            public boolean onRenderProcessGone(WebView view, android.webkit.RenderProcessGoneDetail detail) {
                boolean crashed = Build.VERSION.SDK_INT >= 26 && detail != null && detail.didCrash();
                if (view != web) { try { view.destroy(); } catch (Exception ignored) { } return true; }
                saveCrash("Page engine " + (crashed ? "crashed" : "was closed by Android (low memory)")
                        + "\nPage: " + lastUrl + "\nLast page messages:\n" + crumbs());
                try { root.removeView(view); } catch (Exception ignored) { }
                try { view.destroy(); } catch (Exception ignored) { }
                if (view == web) {
                    web = null;
                    android.content.SharedPreferences sp = getSharedPreferences(PREFS, MODE_PRIVATE);
                    long last = sp.getLong("renderGoneAt", 0), now = System.currentTimeMillis();
                    sp.edit().putLong("renderGoneAt", now).commit();
                    if (now - last > 30000) {
                        startActivity(new Intent(MainActivity.this, MainActivity.class).putExtra("rendererCrashed", true)
                                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK | Intent.FLAG_ACTIVITY_NO_ANIMATION));
                    } else {
                        Toast.makeText(MainActivity.this, "DriveWatch stopped twice. Open it again.", Toast.LENGTH_LONG).show();
                    }
                    finish();
                }
                return true;
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame() && !signingIn) useFallback();
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse response) {
                if (request.isForMainFrame() && !signingIn && response.getStatusCode() >= 400) useFallback();
            }
        });

        chrome = new WebChromeClient() {
            // <input type="file">: picture buttons in chat, profile picture, gallery
            @Override
            public boolean onShowFileChooser(WebView v, android.webkit.ValueCallback<Uri[]> cb, FileChooserParams params) {
                if (fileCb != null) fileCb.onReceiveValue(null);
                fileCb = cb;
                try {
                    Intent i = params.createIntent();
                    i.addCategory(Intent.CATEGORY_OPENABLE);
                    if (params.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                    startActivityForResult(Intent.createChooser(i, "Choose a picture"), REQ_FILE);
                    return true;
                } catch (Exception e) {
                    fileCb = null;
                    return false;
                }
            }

            // last page messages, added to the crash report
            @Override
            public boolean onConsoleMessage(android.webkit.ConsoleMessage m) {
                if (m != null) crumb(m.messageLevel() + " " + m.message() + " @" + m.lineNumber());
                return false;
            }

            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> {
                    boolean wantsMic = false;
                    for (String r : request.getResources()) {
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) wantsMic = true;
                    }
                    if (!wantsMic) { request.deny(); return; }
                    if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) {
                        request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
                    } else {
                        pendingMic = request;
                        requestPermissions(new String[]{Manifest.permission.RECORD_AUDIO}, MIC_REQUEST);
                    }
                });
            }

            // YouTube's sign-in buttons open a pop-up window. Run it in a second
            // WebView (same cookie jar) and return to the app once it lands back
            // on youtube.com.
            @Override
            public boolean onCreateWindow(WebView view, boolean isDialog, boolean isUserGesture, Message resultMsg) {
                final WebView child = new WebView(MainActivity.this);
                WebSettings cs = child.getSettings();
                cs.setJavaScriptEnabled(true);
                cs.setDomStorageEnabled(true);
                cs.setUserAgentString(view.getSettings().getUserAgentString());
                child.setWebViewClient(new WebViewClient() {
                    @Override
                    public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) {
                        if (popup == v) { try { root.removeView(v); } catch (Exception ignored) { } popup = null; }
                        try { v.destroy(); } catch (Exception ignored) { }
                        return true;
                    }
                    @Override
                    public void onPageFinished(WebView v, String url) {
                        String host = url == null ? "" : String.valueOf(Uri.parse(url).getHost());
                        if (host.endsWith("youtube.com") && !host.startsWith("accounts.")) {
                            CookieManager.getInstance().flush();
                            Toast.makeText(MainActivity.this, "Signed in to YouTube", Toast.LENGTH_SHORT).show();
                            if (popup != null) { root.removeView(popup); popup.destroy(); popup = null; }
                            web.loadUrl(remoteUrl() + "&ytsignedin=1");
                        }
                    }
                });
                popup = child;
                root.addView(popup, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
                WebView.WebViewTransport transport = (WebView.WebViewTransport) resultMsg.obj;
                transport.setWebView(child);
                resultMsg.sendToTarget();
                return true;
            }

            @Override
            public void onShowCustomView(View view, CustomViewCallback callback) {
                if (customView != null) { callback.onCustomViewHidden(); return; }
                customView = view;
                customCallback = callback;
                root.addView(view, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
                setFullscreenUi(true);
                setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
            }

            @Override
            public void onHideCustomView() {
                if (customView == null) return;
                root.removeView(customView);
                customView = null;
                setFullscreenUi(false);
                setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
                if (customCallback != null) customCallback.onCustomViewHidden();
                customCallback = null;
            }
        };
        web.setWebChromeClient(chrome);

        if (savedInstanceState != null) web.restoreState(savedInstanceState);
        else {
            // Always the newest page, but only the page is re-checked (an unchanged page is a
            // tiny "not modified" reply). Wiping the whole cache on every start made the
            // player library, thumbnails and the rest download again each time.
            readOldStorage();
            java.util.Map<String, String> fresh = new java.util.HashMap<>();
            fresh.put("Cache-Control", "no-cache");
            web.loadUrl(startUrl(), fresh);
            showLastCrash();
            checkForUpdate();
        }
    }

    // While your mic is on, keep the sound going to Bluetooth headphones in full quality (the PUBG trick):
    // the mic stays the phone's own and Android is kept out of "call mode", which would move the
    // sound to the phone or switch the headphones to their low-quality call mode.
    private final android.os.Handler routeHandler = new android.os.Handler(android.os.Looper.getMainLooper());
    private boolean keepRoute = false;
    private final Runnable routeTick = new Runnable() {
        @Override public void run() {
            if (!keepRoute) return;
            try {
                android.media.AudioManager am = (android.media.AudioManager) getSystemService(Context.AUDIO_SERVICE);
                if (Build.VERSION.SDK_INT >= 31) am.clearCommunicationDevice();
                if (am.isBluetoothScoOn()) { am.stopBluetoothSco(); am.setBluetoothScoOn(false); }
                if (am.isSpeakerphoneOn()) am.setSpeakerphoneOn(false);
                if (am.getMode() != android.media.AudioManager.MODE_NORMAL) am.setMode(android.media.AudioManager.MODE_NORMAL);
            } catch (Exception ignored) { }
            routeHandler.postDelayed(this, 1500);
        }
    };

    // A Drive video with the host's Google sign-in: the page asks for <site>/__dwdrive?id=<file>&t=<token> and the
    // bytes come from Drive with that token (so Drive's per-file limits for anonymous plays don't apply).
    // The <video> element can't send the token itself.
    private volatile String driveTok = "";
    private WebResourceResponse driveRelay(Uri u, WebResourceRequest req) {
        java.util.Map<String, String> out = new java.util.HashMap<>();
        out.put("Access-Control-Allow-Origin", "*");
        out.put("Cache-Control", "no-store");
        out.put("Accept-Ranges", "bytes");
        try {
            String id = u.getQueryParameter("id"), tok = u.getQueryParameter("t");
            if (!driveTok.isEmpty()) tok = driveTok; // the one in the address may have run out since the video started
            if (id == null || !id.matches("[\\w-]{10,80}") || tok == null || tok.isEmpty())
                return new WebResourceResponse("text/plain", "utf-8", 400, "Bad Request", out, new java.io.ByteArrayInputStream(new byte[0]));
            HttpURLConnection c = (HttpURLConnection) new URL("https://www.googleapis.com/drive/v3/files/" + id + "?alt=media&supportsAllDrives=true").openConnection();
            c.setInstanceFollowRedirects(true);
            c.setConnectTimeout(15000);
            c.setReadTimeout(30000);
            c.setRequestProperty("Authorization", "Bearer " + tok);
            java.util.Map<String, String> rh = req.getRequestHeaders();
            if (rh != null) for (java.util.Map.Entry<String, String> e : rh.entrySet())
                if ("Range".equalsIgnoreCase(e.getKey())) c.setRequestProperty("Range", e.getValue());
            int code = c.getResponseCode();
            if (code < 200 || code > 599 || (code >= 300 && code < 400)) code = 502;
            InputStream in = code < 400 ? c.getInputStream() : c.getErrorStream();
            if (in == null) in = new java.io.ByteArrayInputStream(new byte[0]);
            String cr = c.getHeaderField("Content-Range");
            if (cr != null) out.put("Content-Range", cr);
            String cl = c.getHeaderField("Content-Length");
            if (cl != null) out.put("Content-Length", cl);
            // the WebView skips to the range by itself; Drive already did (see RangeStream)
            long start = 0, total = 0;
            java.util.regex.Matcher m = java.util.regex.Pattern.compile("bytes (\\d+)-\\d+/(\\d+)").matcher(cr == null ? "" : cr);
            if (code == 206 && m.find()) { start = Long.parseLong(m.group(1)); total = Long.parseLong(m.group(2)); }
            in = new RangeStream(in, start, total);
            String type = c.getContentType();
            String mime = type == null ? "application/octet-stream" : type.split(";")[0].trim();
            String msg = c.getResponseMessage();
            return new WebResourceResponse(mime, null, code, msg == null || msg.isEmpty() ? "OK" : msg, out, in);
        } catch (Exception e) {
            return new WebResourceResponse("text/plain", "utf-8", 502, "Bad Gateway", out, new java.io.ByteArrayInputStream(new byte[0]));
        }
    }

    private class NativeBridge {
        @JavascriptInterface
        public boolean driveRelay() { return true; }

        // this build's relay can jump inside a video (older ones couldn't: the page doesn't use theirs)
        @JavascriptInterface
        public boolean relayRanges() { return true; }

        // the page passes on every renewed sign-in, so a video that is already playing keeps working past the hour
        @JavascriptInterface
        public void driveToken(String t) { driveTok = t == null ? "" : t; }

        @JavascriptInterface
        public void keepAwake(final boolean on) {
            videoPlaying = on;
            runOnUiThread(() -> {
                if (on) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            });
        }
        @JavascriptInterface
        public void keepMediaRoute(final boolean on) {
            runOnUiThread(() -> {
                keepRoute = on;
                routeHandler.removeCallbacks(routeTick);
                if (on) { routeHandler.postDelayed(routeTick, 300); }
                else {
                    try { ((android.media.AudioManager) getSystemService(Context.AUDIO_SERVICE)).setMode(android.media.AudioManager.MODE_NORMAL); } catch (Exception ignored) { }
                }
            });
        }
        // keep playing (and stay connected) while the app is in the background
        // a message from your partner while the app is in the background
        @JavascriptInterface
        public void chatNotify(final String title, final String text) {
            runOnUiThread(() -> {
                try {
                    if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return;
                    android.app.NotificationManager nm = (android.app.NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
                    if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel("chat") == null)
                        nm.createNotificationChannel(new android.app.NotificationChannel("chat", "Messages", android.app.NotificationManager.IMPORTANCE_HIGH));
                    Intent open = new Intent(MainActivity.this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT);
                    android.app.PendingIntent pi = android.app.PendingIntent.getActivity(MainActivity.this, 2, open, android.app.PendingIntent.FLAG_UPDATE_CURRENT | android.app.PendingIntent.FLAG_IMMUTABLE);
                    android.app.Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new android.app.Notification.Builder(MainActivity.this, "chat") : new android.app.Notification.Builder(MainActivity.this);
                    String t = title == null ? "DriveWatch" : (title.length() > 60 ? title.substring(0, 60) : title);
                    String x = text == null ? "" : (text.length() > 300 ? text.substring(0, 300) : text);
                    nm.notify(2, b.setContentTitle(t).setContentText(x).setSmallIcon(android.R.drawable.sym_action_chat)
                            .setContentIntent(pi).setAutoCancel(true).build());
                } catch (Exception ignored) { }
            });
        }

        @JavascriptInterface
        public void chatNotifyClear() {
            runOnUiThread(() -> { try { ((android.app.NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE)).cancel(2); } catch (Exception ignored) { } });
        }

        @JavascriptInterface
        public void bgPlay(final boolean on, final String title) {
            bgRunning = on;
            runOnUiThread(() -> {
                Intent i = new Intent(MainActivity.this, PlaybackService.class);
                try {
                    if (on) {
                        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED && !askedNotif) {
                            askedNotif = true;
                            requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 77);
                        }
                        i.putExtra("title", title == null ? "" : title);
                        if (Build.VERSION.SDK_INT >= 26) startForegroundService(i); else startService(i);
                    } else stopService(i);
                } catch (Exception ignored) { }
            });
        }
        @JavascriptInterface
        public void fetchBase64(final String url, final String callbackId) {
            final String id = callbackId == null ? "" : callbackId.replaceAll("[^A-Za-z0-9]", "");
            new Thread(() -> {
                String b64 = null;
                int code = 0;
                try {
                    Uri u = Uri.parse(url);
                    String host = u.getHost() == null ? "" : u.getHost();
                    if ("https".equals(u.getScheme()) && (host.equals("subdl.com") || host.endsWith(".subdl.com"))) {
                        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                        c.setInstanceFollowRedirects(true);
                        c.setConnectTimeout(15000);
                        c.setReadTimeout(20000);
                        c.setRequestProperty("User-Agent", "DriveWatch");
                        code = c.getResponseCode();
                        if (code == 200) {
                            try (InputStream in = c.getInputStream()) {
                                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                                byte[] buf = new byte[16384];
                                int n;
                                while ((n = in.read(buf)) > 0 && bo.size() < 20_000_000) bo.write(buf, 0, n);
                                b64 = Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP);
                            }
                        }
                    }
                } catch (Exception ignored) { }
                final String js = "window.__dwCb&&window.__dwCb['" + id + "']&&window.__dwCb['" + id + "']("
                        + (b64 == null ? "null" : "'" + b64 + "'") + "," + code + ")";
                runJs(js);
            }).start();
        }

        // Swipe gestures on the player: screen brightness (this app's window only,
        // back to normal when you leave) and the phone's media volume. 0..1.
        @JavascriptInterface
        public float getBrightness() {
            float b = getWindow().getAttributes().screenBrightness;
            if (b >= 0) return b;
            try { return Math.min(1f, Settings.System.getInt(getContentResolver(), Settings.System.SCREEN_BRIGHTNESS) / 255f); }
            catch (Exception e) { return 0.5f; }
        }
        // Swipes call these many times a second: never do the slow system work on the
        // page's call (that froze the page and crashed it on a Samsung). Brightness:
        // only the newest value is applied, once per frame. Volume: on its own thread.
        @JavascriptInterface
        public void setBrightness(final float f) {
            pendingBright = f;
            if (brightPosted) return;
            brightPosted = true;
            ui.postDelayed(() -> {
                brightPosted = false;
                float b = pendingBright;
                try {
                    WindowManager.LayoutParams lp = getWindow().getAttributes();
                    float nb = b < 0 ? WindowManager.LayoutParams.BRIGHTNESS_OVERRIDE_NONE : Math.max(0.01f, Math.min(1f, b));
                    if (Math.abs(lp.screenBrightness - nb) < 0.004f) return;
                    lp.screenBrightness = nb;
                    getWindow().setAttributes(lp);
                } catch (Exception ignored) { }
            }, 33);
        }
        @JavascriptInterface
        public float getMediaVolume() {
            try {
                android.media.AudioManager am = (android.media.AudioManager) getSystemService(Context.AUDIO_SERVICE);
                int max = am.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC);
                return max > 0 ? am.getStreamVolume(android.media.AudioManager.STREAM_MUSIC) / (float) max : 0f;
            } catch (Exception e) { return -1f; }
        }
        @JavascriptInterface
        public float setMediaVolume(float f) {
            try {
                final android.media.AudioManager am = (android.media.AudioManager) getSystemService(Context.AUDIO_SERVICE);
                if (volMax <= 0) volMax = am.getStreamMaxVolume(android.media.AudioManager.STREAM_MUSIC);
                final int v = Math.round(Math.max(0f, Math.min(1f, f)) * volMax);
                if (v != volSent) {
                    volSent = v;
                    volExec.execute(() -> {
                        try { if (volSent == v) am.setStreamVolume(android.media.AudioManager.STREAM_MUSIC, v, 0); } catch (Exception ignored) { }
                    });
                }
                return volMax > 0 ? v / (float) volMax : 0f;
            } catch (Exception e) { return -1f; }
        }

        // The page can fetch YouTube video pieces through <site>/__dwproxy (see shouldInterceptRequest).
        @JavascriptInterface
        public boolean hasProxy() { return true; }

        // True when the WebView holds YouTube cookies (the player can use the sign-in).
        @JavascriptInterface
        public boolean hasYouTubeCookies() {
            try {
                String c = CookieManager.getInstance().getCookie("https://www.youtube.com");
                return c != null && (c.contains("LOGIN_INFO") || c.contains("SAPISID") || c.contains("SID"));
            } catch (Exception e) { return false; }
        }

        // Native player control (frames render in the ExoPlayer surface, not the page).
        @JavascriptInterface
        public void playerStart(String url, boolean hls, double pos, float rate, float vol, boolean muted) {
            plStart(url, hls, pos, rate, vol, muted);
        }
        @JavascriptInterface
        public void playerStartSplit(String videoUrl, String audioUrl, double pos, float rate, float vol, boolean muted) {
            plStartSplit(videoUrl, audioUrl, pos, rate, vol, muted);
        }
        @JavascriptInterface
        public void playerPlay() { runOnUiThread(() -> { if (player != null) player.setPlayWhenReady(true); }); }
        @JavascriptInterface
        public void playerPause() { runOnUiThread(() -> { if (player != null) player.setPlayWhenReady(false); }); }
        @JavascriptInterface
        public void playerSeek(double t) { runOnUiThread(() -> { if (player != null) player.seekTo((long) (t * 1000)); }); }
        @JavascriptInterface
        public void playerRate(float r) { runOnUiThread(() -> { if (player != null) player.setPlaybackSpeed(r > 0 ? r : 1f); }); }
        @JavascriptInterface
        public void playerVolume(float v, boolean muted) {
            runOnUiThread(() -> { if (player != null) player.setVolume(muted ? 0f : Math.max(0f, Math.min(1f, v))); });
        }
        @JavascriptInterface
        public void playerStop() { plStop(); }
        @JavascriptInterface
        public void playerBg(boolean on) { plBg(on); }

        // HLS manifests and segments for the built-in player. googlevideo only.
        @JavascriptInterface
        public void httpGet(final String url, final String callbackId) {
            final String id = callbackId == null ? "" : callbackId.replaceAll("[^A-Za-z0-9]", "");
            new Thread(() -> {
                String b64 = null;
                int code = 0;
                try {
                    Uri u = Uri.parse(url);
                    String host = u.getHost() == null ? "" : u.getHost();
                    if ("https".equals(u.getScheme()) && (host.endsWith(".googlevideo.com") || host.equals("googlevideo.com"))) {
                        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                        c.setInstanceFollowRedirects(true);
                        c.setConnectTimeout(15000);
                        c.setReadTimeout(25000);
                        c.setRequestProperty("Accept", "*/*");
                        code = c.getResponseCode();
                        if (code == 200) {
                            try (InputStream in = c.getInputStream()) {
                                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                                byte[] buf = new byte[32768];
                                int n;
                                while ((n = in.read(buf)) > 0 && bo.size() < 12_000_000) bo.write(buf, 0, n);
                                b64 = Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP);
                            }
                        }
                    }
                } catch (Exception ignored) { }
                final String js = "window.__dwCb&&window.__dwCb['" + id + "']&&window.__dwCb['" + id + "']("
                        + (b64 == null ? "null" : "'" + b64 + "'") + "," + code + ")";
                runJs(js);
            }).start();
        }

        // YouTube stream lookups need POST + custom headers, which the web page can't
        // send cross-origin. Only youtube.com is allowed.
        @JavascriptInterface
        public void httpPost(final String url, final String body, final String headersJson, final String callbackId) {
            final String id = callbackId == null ? "" : callbackId.replaceAll("[^A-Za-z0-9]", "");
            new Thread(() -> {
                String b64 = null;
                int code = 0;
                try {
                    Uri u = Uri.parse(url);
                    String host = u.getHost() == null ? "" : u.getHost();
                    if ("https".equals(u.getScheme()) && (host.equals("youtube.com") || host.endsWith(".youtube.com"))) {
                        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
                        c.setRequestMethod("POST");
                        c.setDoOutput(true);
                        c.setInstanceFollowRedirects(true);
                        c.setConnectTimeout(15000);
                        c.setReadTimeout(25000);
                        c.setRequestProperty("Content-Type", "application/json; charset=UTF-8");
                        boolean wantsAuth = false;
                        try {
                            JSONArray arr = new JSONArray(headersJson == null ? "[]" : headersJson);
                            for (int i = 0; i < arr.length(); i++) {
                                JSONArray pair = arr.getJSONArray(i);
                                String key = pair.getString(0), value = pair.getString(1);
                                if (key.equalsIgnoreCase("X-Goog-AuthUser")) wantsAuth = true;
                                if (!key.equalsIgnoreCase("Content-Type")) c.setRequestProperty(key, value);
                            }
                        } catch (Exception ignored) { }
                        // Cookies only for the clients that understand them; a signed-in
                        // header on a client that ignores cookies can upset YouTube.
                        String cookie = CookieManager.getInstance().getCookie("https://www.youtube.com");
                        if (wantsAuth && cookie != null && !cookie.isEmpty()) {
                            for (java.util.Map.Entry<String, String> e : authHeaders().entrySet()) c.setRequestProperty(e.getKey(), e.getValue());
                        }
                        try (OutputStream os = c.getOutputStream()) { os.write(body.getBytes("UTF-8")); }
                        code = c.getResponseCode();
                        if (code == 200) {
                            try (InputStream in = c.getInputStream()) {
                                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                                byte[] buf = new byte[16384];
                                int n;
                                while ((n = in.read(buf)) > 0 && bo.size() < 8_000_000) bo.write(buf, 0, n);
                                b64 = Base64.encodeToString(bo.toByteArray(), Base64.NO_WRAP);
                            }
                        }
                    }
                } catch (Exception ignored) { }
                final String js = "window.__dwCb&&window.__dwCb['" + id + "']&&window.__dwCb['" + id + "']("
                        + (b64 == null ? "null" : "'" + b64 + "'") + "," + code + ")";
                runJs(js);
            }).start();
        }
    }

    // "name=value; other=..." -> value of one cookie
    private static String cookieValue(String header, String name) {
        for (String part : header.split(";")) {
            String p = part.trim();
            if (p.startsWith(name + "=")) return p.substring(name.length() + 1);
        }
        return null;
    }

    private static String sha1(String text) {
        try {
            java.security.MessageDigest md = java.security.MessageDigest.getInstance("SHA-1");
            byte[] bytes = md.digest(text.getBytes("UTF-8"));
            StringBuilder sb = new StringBuilder();
            for (byte b : bytes) sb.append(String.format("%02x", b));
            return sb.toString();
        } catch (Exception e) { return ""; }
    }

    // Media buttons (headphones, lock screen, the background notification) reach the page through here.
    static volatile MainActivity live;
    static void mediaAction(String a) {
        MainActivity m = live;
        if (m == null || a == null || !a.matches("[a-z]{2,8}")) return;
        m.runJs("window.__dwMedia&&window.__dwMedia('" + a + "')");
    }

    // Run script in the page from any thread; does nothing once the page is gone.
    private void runJs(final String js) {
        ui.post(() -> { if (web != null && !isFinishing()) { try { web.evaluateJavascript(js, null); } catch (Exception ignored) { } } });
    }

    // ---- native player (ExoPlayer) : the page drives it, frames render here ----
    private void emit(String evt, Object value) {
        String v = value == null ? "null" : (value instanceof String ? JSONObject.quote((String) value) : value.toString());
        runJs("window.__dwPl&&window.__dwPl(" + JSONObject.quote(evt) + "," + v + ")");
    }

    private void ensurePlayer() {
        if (player != null) return;
        DefaultHttpDataSource.Factory http = new DefaultHttpDataSource.Factory()
                .setUserAgent("Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
                .setAllowCrossProtocolRedirects(true);
        hlsFactory = new HlsMediaSource.Factory(http);
        player = new ExoPlayer.Builder(this).build();
        player.addAnalyticsListener(new EventLogger());
        player.setAudioAttributes(new AudioAttributes.Builder()
                .setUsage(C.USAGE_MEDIA).setContentType(C.AUDIO_CONTENT_TYPE_MOVIE).build(), true);
        player.addListener(new Player.Listener() {
            @Override public void onIsPlayingChanged(boolean playing) { emit("playing", playing ? 1 : 0); if (playing) startTick(); }
            @Override public void onPlayerError(PlaybackException e) {
                // Report the real cause, not a bare number: bot blocks come back
                // as HTTP 403 inside the loader.
                String why = PlaybackException.getErrorCodeName(e.errorCode);
                if (e.getCause() != null && e.getCause().getMessage() != null) why += ": " + e.getCause().getMessage();
                // A signed-in session's media URL can 403 when the cookie/hash is
                // stale; retry the same spot without them before giving up.
                if (e.errorCode == PlaybackException.ERROR_CODE_IO_BAD_HTTP_STATUS && playbackWithCookies && lastVideo != null) {
                    playbackWithCookies = false;
                    double at = player != null ? player.getCurrentPosition() / 1000.0 : 0;
                    float vol = player != null ? player.getVolume() : 1f;
                    plStartSplit(lastVideo, lastAudio, at, player != null ? player.getPlaybackParameters().speed : 1f, vol, vol == 0f);
                    emit("info", "retrying without cookies");
                    return;
                }
                emit("error", why);
            }
            @Override public void onPlaybackStateChanged(int st) {
                if (st == Player.STATE_READY && player != null) emit("dur", player.getDuration() / 1000.0);
                if (st == Player.STATE_ENDED) emit("ended", 1);
            }
        });
        playerView = new PlayerView(this);
        playerView.setUseController(false);
        playerView.setShutterBackgroundColor(Color.TRANSPARENT);
        playerView.setPlayer(player);
        // behind the (transparent) page, so the page's own controls stay usable
        root.addView(playerView, 0, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
    }

    private void plStart(final String url, final boolean hls, final double pos, final float rate, final float vol, final boolean muted) {
        runOnUiThread(() -> {
            ensurePlayer();
            lastVideo = null; lastAudio = null;
            playbackWithCookies = true;
            player.stop();
            player.clearMediaItems();
            // Same headers the page sends: googlevideo can refuse bare requests,
            // and cookies keep the session consistent with the extraction step.
            DefaultHttpDataSource.Factory http = new DefaultHttpDataSource.Factory()
                    .setUserAgent("Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
                    .setAllowCrossProtocolRedirects(true)
                    .setDefaultRequestProperties(buildPlaybackHeaders());
            hlsFactory = new HlsMediaSource.Factory(http);
            MediaItem item = MediaItem.fromUri(url);
            if (hls) player.setMediaSource(hlsFactory.createMediaSource(item));
            else player.setMediaItem(item);
            player.prepare();
            if (pos > 0.1) player.seekTo((long) (pos * 1000));
            player.setPlaybackSpeed(rate > 0 ? rate : 1f);
            player.setVolume(muted ? 0f : vol);
            player.setPlayWhenReady(true);
            emit("ready", 1);
        });
    }

    // Explicit H.264 video + AAC audio merged by ExoPlayer. HLS lets the ABR pick
    // AV1/VP9 renditions, which some phones decode badly (stutter or nothing).
    private void plStartSplit(final String videoUrl, final String audioUrl, final double pos, final float rate, final float vol, final boolean muted) {
        runOnUiThread(() -> {
            ensurePlayer();
            if (videoUrl != null && !videoUrl.equals(lastVideo)) playbackWithCookies = true;
            lastVideo = videoUrl; lastAudio = audioUrl;
            player.stop();
            player.clearMediaItems();
            DefaultHttpDataSource.Factory http = new DefaultHttpDataSource.Factory()
                    .setUserAgent("Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36")
                    .setAllowCrossProtocolRedirects(true)
                    .setDefaultRequestProperties(buildPlaybackHeaders());
            ProgressiveMediaSource.Factory f = new ProgressiveMediaSource.Factory(http);
            if (audioUrl == null || audioUrl.isEmpty()) {
                player.setMediaSource(f.createMediaSource(MediaItem.fromUri(videoUrl)));
            } else {
                player.setMediaSource(new MergingMediaSource(
                        f.createMediaSource(MediaItem.fromUri(videoUrl)),
                        f.createMediaSource(MediaItem.fromUri(audioUrl))));
            }
            player.prepare();
            if (pos > 0.1) player.seekTo((long) (pos * 1000));
            player.setPlaybackSpeed(rate > 0 ? rate : 1f);
            player.setVolume(muted ? 0f : vol);
            player.setPlayWhenReady(true);
            emit("ready", 1);
        });
    }

    private void plStop() {
        runOnUiThread(() -> {
            lastVideo = null; lastAudio = null;
            if (player != null) { player.setPlayWhenReady(false); player.stop(); player.clearMediaItems(); }
            emit("stopped", 1);
        });
    }

    // Headers ExoPlayer needs to fetch googlevideo manifests/segments. Referer
    // and Origin make the request look like it came from the page, and a stale
    // or bare request is exactly what googlevideo 403s.
    // Auth headers for both the API call and the media fetches. googlevideo
    // rejects a signed-in session's media URLs without the matching SAPISIDHASH.
    private java.util.Map<String, String> authHeaders() {
        java.util.Map<String, String> h = new java.util.HashMap<>();
        String cookie = CookieManager.getInstance().getCookie("https://www.youtube.com");
        if (cookie == null || cookie.isEmpty()) return h;
        h.put("Cookie", cookie);
        String sapisid = cookieValue(cookie, "SAPISID");
        if (sapisid == null) sapisid = cookieValue(cookie, "__Secure-3PAPISID");
        if (sapisid != null) {
            long ts = System.currentTimeMillis() / 1000;
            h.put("Authorization", "SAPISIDHASH " + ts + "_" + sha1(ts + " " + sapisid + " https://www.youtube.com"));
            h.put("X-Origin", "https://www.youtube.com");
        }
        return h;
    }

    private java.util.Map<String, String> buildPlaybackHeaders() {
        java.util.Map<String, String> h = new java.util.HashMap<>();
        h.put("Referer", "https://www.youtube.com/");
        h.put("Origin", "https://www.youtube.com");
        if (playbackWithCookies) h.putAll(authHeaders());
        return h;
    }

    private void plBg(final boolean on) {
        runOnUiThread(() -> {
            if (web != null) web.setBackgroundColor(on ? Color.TRANSPARENT : Color.parseColor("#0e0d14"));
            if (playerView != null) playerView.setVisibility(on ? View.VISIBLE : View.GONE);
        });
    }

    @SuppressWarnings("deprecation")
    private String appVersion() {
        try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; }
        catch (Exception e) { return "?"; }
    }

    // The address the app opens. After a page engine crash the page is told, so
    // YouTube stays at 480p for a while.
    private String startUrl() {
        boolean crashed = getIntent() != null && getIntent().getBooleanExtra("rendererCrashed", false);
        return remoteUrl() + (crashed ? "&recovered=1" : "");
    }

    private String remoteUrl() {
        return REMOTE_URL + "?app=android&v=" + appVersion();
    }

    // Open a link in Brave if it's installed, otherwise in the default browser.
    private void openInBrowser(Uri uri) {
        Intent brave = new Intent(Intent.ACTION_VIEW, uri).setPackage("com.brave.browser");
        try { startActivity(brave); return; } catch (Exception ignored) { }
        try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); } catch (Exception ignored) { }
    }

    // Ask GitHub whether a newer version of this app exists, and offer it.
    @SuppressWarnings("deprecation")
    private long updateCheckedAt = 0; // 0 = look again next time the app comes to the front
    private AlertDialog updateDialog;
    private void checkForUpdate() {
        updateCheckedAt = System.currentTimeMillis();
        new Thread(() -> {
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(UPDATE_INFO).openConnection();
                c.setInstanceFollowRedirects(true);
                c.setConnectTimeout(8000);
                c.setReadTimeout(8000);
                if (c.getResponseCode() != 200) return;
                StringBuilder sb = new StringBuilder();
                try (BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream()))) {
                    String line;
                    while ((line = r.readLine()) != null) sb.append(line);
                }
                JSONObject info = new JSONObject(sb.toString());
                int latest = info.getInt("version");
                final String apkUrl = UPDATE_BASE + info.optString("apk", "DriveWatch.apk");
                int current = getPackageManager().getPackageInfo(getPackageName(), 0).versionCode;
                if (latest <= current) return;
                runOnUiThread(() -> {
                    if (isFinishing() || isDestroyed() || (updateDialog != null && updateDialog.isShowing())) return;
                    updateDialog = new AlertDialog.Builder(MainActivity.this)
                            .setTitle("Update available")
                            .setMessage("A new version of DriveWatch (1.0." + latest + ") is ready. Tap Update, then Install.")
                            .setPositiveButton("Update", (d, w) -> downloadAndInstall(apkUrl, latest))
                            .setNegativeButton("Later", null)
                            .show();
                });
            } catch (Exception ignored) { }
        }).start();
    }

    // Download the update into the app's own folder (not your Downloads) and open the installer.
    private void downloadAndInstall(final String url, int version) {
        if (Build.VERSION.SDK_INT >= 26 && !getPackageManager().canRequestPackageInstalls()) {
            Toast.makeText(this, "Allow DriveWatch to install updates, then come back and tap Update", Toast.LENGTH_LONG).show();
            updateCheckedAt = 0; // the question comes up again when you return from that screen
            try { startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getPackageName()))); } catch (Exception ignored) { }
            return;
        }
        try {
            File dir = getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
            if (dir != null) { File[] old = dir.listFiles(); if (old != null) for (File f : old) f.delete(); }
            final DownloadManager dm = (DownloadManager) getSystemService(DOWNLOAD_SERVICE);
            DownloadManager.Request r = new DownloadManager.Request(Uri.parse(url))
                    .setTitle("DriveWatch update")
                    .setDescription("Version 1.0." + version)
                    .setMimeType("application/vnd.android.package-archive")
                    .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE)
                    .setDestinationInExternalFilesDir(this, Environment.DIRECTORY_DOWNLOADS, "DriveWatch-update.apk");
            updateDownloadId = dm.enqueue(r);
            Toast.makeText(this, "Downloading update…", Toast.LENGTH_SHORT).show();
            BroadcastReceiver done = new BroadcastReceiver() {
                @Override
                public void onReceive(Context c, Intent i) {
                    if (i.getLongExtra(DownloadManager.EXTRA_DOWNLOAD_ID, -1) != updateDownloadId) return;
                    try { unregisterReceiver(this); } catch (Exception ignored) { }
                    Uri apk = dm.getUriForDownloadedFile(updateDownloadId);
                    if (apk == null) { openInBrowser(Uri.parse(url)); return; }
                    Intent install = new Intent(Intent.ACTION_VIEW)
                            .setDataAndType(apk, "application/vnd.android.package-archive")
                            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                    try { startActivity(install); } catch (Exception e) { openInBrowser(Uri.parse(url)); }
                }
            };
            IntentFilter filter = new IntentFilter(DownloadManager.ACTION_DOWNLOAD_COMPLETE);
            if (Build.VERSION.SDK_INT >= 33) registerReceiver(done, filter, Context.RECEIVER_EXPORTED);
            else registerReceiver(done, filter);
        } catch (Exception e) {
            openInBrowser(Uri.parse(url));
        }
    }

    // Until 1.0.x the app always ran from file:// (a typo in the address), so names,
    // settings and friends were saved there. Copy them once into the site's storage.
    private static final String PREFS = "dw";
    private void readOldStorage() {
        final android.content.SharedPreferences sp = getSharedPreferences(PREFS, MODE_PRIVATE);
        if (sp.getBoolean("storageMigrated", false) || sp.contains("oldStorage")) return;
        // marked done before trying, so a failure here can't repeat on every start
        sp.edit().putBoolean("storageMigrated", true).commit();
        try {
            final boolean[] done = {false};
            final WebView w = new WebView(this);
            w.getSettings().setJavaScriptEnabled(true);
            w.getSettings().setDomStorageEnabled(true);
            w.getSettings().setAllowFileAccess(true);
            w.setWebViewClient(new WebViewClient() {
                // all page views share one engine: without this, its crash would close the app
                @Override
                public boolean onRenderProcessGone(WebView v, android.webkit.RenderProcessGoneDetail d) {
                    try { v.destroy(); } catch (Exception ignored) { }
                    return true;
                }
                @Override
                public void onPageFinished(WebView v, String url) {
                    if (done[0]) return;
                    done[0] = true;
                    // big items (chat pictures, caches) are left behind; settings are small
                    v.evaluateJavascript("(function(){var o={};for(var i=0;i<localStorage.length;i++){var k=localStorage.key(i),x=localStorage.getItem(k);if(x&&x.length<300000)o[k]=x;}return JSON.stringify(o);})()", value -> {
                        try {
                            String json = new JSONArray("[" + value + "]").getString(0);
                            if (json.length() > 2 && json.length() < 3_000_000) { sp.edit().putString("oldStorage", json).apply(); injectOldStorage(); }
                        } catch (Exception ignored) { }
                        ui.post(() -> { try { w.destroy(); } catch (Exception ignored) { } });
                    });
                }
            });
            w.loadUrl("file:///android_asset/migrate.html");
        } catch (Exception ignored) { }
    }

    private void injectOldStorage() {
        final android.content.SharedPreferences sp = getSharedPreferences(PREFS, MODE_PRIVATE);
        final String json = sp.getString("oldStorage", null);
        if (json == null || web == null) return;
        String url = web.getUrl();
        if (url == null || !Uri.parse(REMOTE_URL).getHost().equals(Uri.parse(url).getHost())) return;
        sp.edit().remove("oldStorage").putBoolean("storageMigrated", true).apply();
        String js = "(function(){try{var o=" + JSONObject.quote(json) + ";o=JSON.parse(o);"
                + "for(var k in o)localStorage.setItem(k,o[k]);return 1;}catch(e){return 0;}})()";
        web.evaluateJavascript(js, v -> { if ("1".equals(v) && web != null) web.reload(); });
    }

    // ---- crash report: saved when the app dies, shown (with Copy) on the next start ----
    private String lastUrl = "";
    private final java.util.ArrayDeque<String> crumbs = new java.util.ArrayDeque<>();
    private void crumb(String s) {
        if (s == null) return;
        if (s.length() > 300) s = s.substring(0, 300);
        synchronized (crumbs) {
            crumbs.addLast(new java.text.SimpleDateFormat("HH:mm:ss", java.util.Locale.US).format(new java.util.Date()) + " " + s);
            while (crumbs.size() > 25) crumbs.removeFirst();
        }
    }
    private String crumbs() {
        synchronized (crumbs) { return android.text.TextUtils.join("\n", crumbs); }
    }

    private void installCrashLog() {
        final Thread.UncaughtExceptionHandler prev = Thread.getDefaultUncaughtExceptionHandler();
        if (prev != null && prev.getClass().getName().startsWith(getClass().getName())) return;
        Thread.setDefaultUncaughtExceptionHandler((t, e) -> {
            java.io.StringWriter sw = new java.io.StringWriter();
            e.printStackTrace(new java.io.PrintWriter(sw));
            saveCrash(sw.toString() + "\nLast page messages:\n" + crumbs());
            if (prev != null) prev.uncaughtException(t, e);
        });
    }

    private void saveCrash(String text) {
        try {
            String s = "DriveWatch " + appVersion() + " · Android " + Build.VERSION.RELEASE + " · " + Build.MANUFACTURER + " " + Build.MODEL + "\n" + text;
            getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString("lastCrash", s.length() > 9000 ? s.substring(0, 9000) : s).commit();
        } catch (Exception ignored) { }
    }

    private void showLastCrash() {
        final android.content.SharedPreferences sp = getSharedPreferences(PREFS, MODE_PRIVATE);
        final String c = sp.getString("lastCrash", null);
        if (c == null) return;
        sp.edit().remove("lastCrash").apply();
        try {
            new AlertDialog.Builder(this)
                    .setTitle("DriveWatch closed last time")
                    .setMessage("Send this to whoever set up DriveWatch so it can be fixed:\n\n" + c)
                    .setPositiveButton("Copy", (d, w) -> {
                        android.content.ClipboardManager cm = (android.content.ClipboardManager) getSystemService(CLIPBOARD_SERVICE);
                        if (cm != null) cm.setPrimaryClip(android.content.ClipData.newPlainText("DriveWatch crash", c));
                        Toast.makeText(this, "Copied", Toast.LENGTH_SHORT).show();
                    })
                    .setNegativeButton("Close", null)
                    .show();
        } catch (Exception ignored) { }
    }

    // If the online version can't be reached, use the copy built into the app.
    // It is loaded under the site's own address (not file://): a file:// page sends no
    // website to Google, so an API key limited to the site answers every Drive request
    // with 403, and its settings would live apart from the online version's.
    private void useFallback() {
        if (usingFallback) return;
        usingFallback = true;
        if (web == null) return;
        web.post(() -> {
            if (web == null) return;
            try (InputStream in = getAssets().open("index.html")) {
                ByteArrayOutputStream bo = new ByteArrayOutputStream();
                byte[] buf = new byte[65536];
                int n;
                while ((n = in.read(buf)) > 0) bo.write(buf, 0, n);
                web.loadDataWithBaseURL(remoteUrl() + "&offline=1", bo.toString("UTF-8"), "text/html", "UTF-8", null);
            } catch (Exception e) {
                web.loadUrl(LOCAL_URL);
            }
        });
    }

    @SuppressWarnings("deprecation")
    private void setFullscreenUi(boolean on) {
        View decor = getWindow().getDecorView();
        if (on) {
            decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                    | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN);
        } else {
            decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_VISIBLE);
        }
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] results) {
        super.onRequestPermissionsResult(requestCode, permissions, results);
        if (requestCode == MIC_REQUEST && pendingMic != null) {
            if (results.length > 0 && results[0] == PackageManager.PERMISSION_GRANTED) {
                pendingMic.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
            } else {
                pendingMic.deny();
            }
            pendingMic = null;
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        if (web != null) web.saveState(outState);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (popup != null) { root.removeView(popup); popup.destroy(); popup = null; return; }
        if (customView != null) { chrome.onHideCustomView(); return; }
        if (web == null) { super.onBackPressed(); return; }
        // let the page close its own pop-ups first; in a room, go to the background instead of quitting
        web.evaluateJavascript("window.__dwBack?window.__dwBack():'no'", v -> {
            String r = v == null ? "" : v.replace("\"", "");
            if (isFinishing() || isDestroyed()) return;
            if (r.equals("handled")) return;
            if (r.equals("room")) { moveTaskToBack(true); return; }
            if (web != null && web.canGoBack()) { web.goBack(); return; }
            finish();
        });
    }

    // ---- background: when nothing is playing, the mic is off and background play
    // isn't running, pause the page after a while (its timers and connections
    // otherwise keep the phone busy for as long as the app stays in recents) ----
    private boolean pagePaused = false;
    private volatile boolean bgRunning = false;
    private long leftAt = 0;
    private final Runnable bgCheck = () -> {
        if (web == null || pagePaused || bgRunning || isFinishing() || isDestroyed()) return;
        web.evaluateJavascript("window.__dwBusy?window.__dwBusy():'busy'", v -> {
            String s = v == null ? "" : v.replace("\"", "");
            if (web == null || pagePaused || bgRunning || isPipMode() || isFinishing() || isDestroyed()) return;
            if (s.equals("idle") || (s.equals("room") && System.currentTimeMillis() - leftAt >= 10 * 60_000L)) {
                pagePaused = true;
                web.onPause();
                web.pauseTimers();
            } else {
                ui.postDelayed(this.bgCheckRef(), 60_000);
            }
        });
    };
    private Runnable bgCheckRef() { return bgCheck; }
    private boolean isPipMode() { return Build.VERSION.SDK_INT >= 24 && isInPictureInPictureMode(); }

    @Override
    protected void onStop() {
        super.onStop();
        leftAt = System.currentTimeMillis();
        ui.removeCallbacks(bgCheck);
        ui.postDelayed(bgCheck, 60_000);
    }

    @Override
    protected void onStart() {
        super.onStart();
        ui.removeCallbacks(bgCheck);
        // phones keep the app open for days: look for a new version when it comes back too (not in the middle of a film)
        if (web != null && System.currentTimeMillis() - updateCheckedAt > (updateCheckedAt == 0 ? 0 : 3 * 3600_000L))
            web.evaluateJavascript("window.__dwBusy?window.__dwBusy():'idle'", v -> { if (web != null && (updateCheckedAt == 0 || !"\"busy\"".equals(v))) checkForUpdate(); });
        // running the built-in copy (the site couldn't be reached earlier): try the site
        // again when coming back, unless something is playing or you're in a room
        if (usingFallback && web != null) {
            web.evaluateJavascript("window.__dwBusy?window.__dwBusy():'busy'", v -> {
                if (web == null || !usingFallback || !"\"idle\"".equals(v)) return;
                usingFallback = false;
                java.util.Map<String, String> fresh = new java.util.HashMap<>();
                fresh.put("Cache-Control", "no-cache");
                web.loadUrl(startUrl(), fresh);
            });
        }
        if (pagePaused && web != null) {
            pagePaused = false;
            web.resumeTimers();
            web.onResume();
        }
    }

    @Override
    protected void onDestroy() {
        if (live == this) live = null;
        try { stopService(new Intent(this, PlaybackService.class)); } catch (Exception ignored) { }
        ui.removeCallbacksAndMessages(null);
        if (player != null) { player.release(); player = null; }
        if (fileCb != null) { fileCb.onReceiveValue(null); fileCb = null; }
        if (web != null) { try { web.resumeTimers(); } catch (Exception ignored) { } web.destroy(); }
        super.onDestroy();
    }
}
