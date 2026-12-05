package com.drivewatch.app;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.app.DownloadManager;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.IntentFilter;
import android.os.Build;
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

import java.io.BufferedReader;
import java.io.File;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

public class MainActivity extends Activity {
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
    // Netflix panel: Netflix's own player, signed into your own account
    private WebView nf;
    private View nfCustom;
    private WebChromeClient.CustomViewCallback nfCustomCb;
    private String nfScript = "";
    private static final String NF_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";
    private FrameLayout root;
    private View customView;
    private WebChromeClient.CustomViewCallback customCallback;
    private WebChromeClient chrome;
    private PermissionRequest pendingMic;
    private static final int MIC_REQUEST = 7;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#0e0d14"));
        web = new WebView(this);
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
                String host = url == null ? "" : String.valueOf(Uri.parse(url).getHost());
                // Signed in once YouTube itself has loaded (it saves the login), then return to DriveWatch.
                if (signingIn && host.endsWith("youtube.com")) {
                    signingIn = false;
                    CookieManager.getInstance().flush();
                    Toast.makeText(MainActivity.this, "Signed in to YouTube", Toast.LENGTH_SHORT).show();
                    view.loadUrl(REMOTE_URL + "?app=android&v=" + appVersion() + "&ytsignedin=1");
                }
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
            web.clearCache(true); // always fetch the newest version
            web.loadUrl(REMOTE_URL + "?app=android&v=" + appVersion());
            checkForUpdate();
        }
    }

    private static boolean isNetflix(Uri u) {
        String h = u.getHost() == null ? "" : u.getHost();
        return "https".equals(u.getScheme()) && (h.equals("netflix.com") || h.endsWith(".netflix.com"));
    }

    private void nfInject() {
        if (nf != null && nfScript.length() > 0) nf.evaluateJavascript(nfScript, null);
    }

    @SuppressWarnings("SetJavaScriptEnabled")
    private void ensureNf() {
        if (nf != null) return;
        nf = new WebView(this);
        nf.setBackgroundColor(Color.BLACK);
        WebSettings s = nf.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setUserAgentString(NF_UA); // Netflix only offers its web player to desktop browsers
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        CookieManager.getInstance().setAcceptThirdPartyCookies(nf, true);
        nf.addJavascriptInterface(new Object() {
            @JavascriptInterface
            public void post(String state) {
                if (state == null) return;
                final String js = "window.__dwnfState && window.__dwnfState(" + JSONObject.quote(state.length() > 4000 ? state.substring(0, 4000) : state) + ")";
                web.post(() -> web.evaluateJavascript(js, null));
            }
        }, "DWNF");
        nf.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri u = request.getUrl();
                String h = u.getHost() == null ? "" : u.getHost();
                if (isNetflix(u) || h.endsWith("nflxext.com") || h.endsWith("nflximg.net") || h.endsWith("nflxvideo.net") || h.endsWith("netflix.net")) return false;
                openInBrowser(u);
                return true;
            }
            @Override
            public void onPageFinished(WebView view, String url) { nfInject(); }
        });
        nf.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(final PermissionRequest request) {
                runOnUiThread(() -> {
                    for (String r : request.getResources()) {
                        if (PermissionRequest.RESOURCE_PROTECTED_MEDIA_ID.equals(r)) { // DRM for Netflix
                            request.grant(new String[]{PermissionRequest.RESOURCE_PROTECTED_MEDIA_ID});
                            return;
                        }
                    }
                    request.deny();
                });
            }
            @Override
            public void onShowCustomView(View view, CustomViewCallback callback) {
                if (nfCustom != null) { callback.onCustomViewHidden(); return; }
                nfCustom = view; nfCustomCb = callback;
                root.addView(view, new FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
                setFullscreenUi(true);
                setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
            }
            @Override
            public void onHideCustomView() {
                if (nfCustom == null) return;
                root.removeView(nfCustom); nfCustom = null;
                setFullscreenUi(false);
                setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED);
                if (nfCustomCb != null) nfCustomCb.onCustomViewHidden();
                nfCustomCb = null;
            }
        });
        nf.setVisibility(View.GONE);
        root.addView(nf, new FrameLayout.LayoutParams(1, 1));
        new android.os.Handler(getMainLooper()).postDelayed(new Runnable() {
            @Override public void run() { nfInject(); if (nf != null) new android.os.Handler(getMainLooper()).postDelayed(this, 5000); }
        }, 5000);
    }

    private class NativeBridge {
        @JavascriptInterface
        public void netflixOpen(final String url, final String script) {
            final Uri u = Uri.parse(url == null ? "" : url);
            if (!isNetflix(u)) return;
            runOnUiThread(() -> {
                nfScript = script == null ? "" : (script.length() > 30000 ? script.substring(0, 30000) : script);
                ensureNf();
                nf.loadUrl(u.toString());
                nf.setVisibility(View.VISIBLE);
            });
        }

        // x/y/w/h are in the page's CSS pixels
        @JavascriptInterface
        public void netflixBounds(final double x, final double y, final double w, final double h, final boolean visible) {
            runOnUiThread(() -> {
                if (nf == null) return;
                float d = getResources().getDisplayMetrics().density;
                FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(Math.max(1, (int) Math.round(w * d)), Math.max(1, (int) Math.round(h * d)));
                lp.leftMargin = (int) Math.round(x * d);
                lp.topMargin = (int) Math.round(y * d);
                nf.setLayoutParams(lp);
                nf.setVisibility(visible ? View.VISIBLE : View.GONE);
            });
        }

        @JavascriptInterface
        public void netflixCmd(final String json) {
            runOnUiThread(() -> {
                if (nf == null || json == null) return;
                try { new JSONObject(json); } catch (Exception e) { return; } // only plain data
                nf.evaluateJavascript("window.__dwnfCmd && window.__dwnfCmd(" + json + ")", null);
            });
        }

        @JavascriptInterface
        public void netflixClose() {
            runOnUiThread(() -> {
                if (nf == null) return;
                nf.evaluateJavascript("window.__dwnfCmd && window.__dwnfCmd({play:false})", null);
                nf.setVisibility(View.GONE);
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
                web.post(() -> web.evaluateJavascript(js, null));
            }).start();
        }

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
                web.post(() -> web.evaluateJavascript(js, null));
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
                        try {
                            JSONArray arr = new JSONArray(headersJson == null ? "[]" : headersJson);
                            for (int i = 0; i < arr.length(); i++) {
                                JSONArray pair = arr.getJSONArray(i);
                                String key = pair.getString(0), value = pair.getString(1);
                                if (!key.equalsIgnoreCase("Content-Type")) c.setRequestProperty(key, value);
                            }
                        } catch (Exception ignored) { }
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
                web.post(() -> web.evaluateJavascript(js, null));
            }).start();
        }
    }

    @SuppressWarnings("deprecation")
    private String appVersion() {
        try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; }
        catch (Exception e) { return "?"; }
    }

    // Open a link in Brave if it's installed, otherwise in the default browser.
    private void openInBrowser(Uri uri) {
        Intent brave = new Intent(Intent.ACTION_VIEW, uri).setPackage("com.brave.browser");
        try { startActivity(brave); return; } catch (Exception ignored) { }
        try { startActivity(new Intent(Intent.ACTION_VIEW, uri)); } catch (Exception ignored) { }
    }

    // Ask GitHub whether a newer version of this app exists, and offer it.
    @SuppressWarnings("deprecation")
    private void checkForUpdate() {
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
                    if (isFinishing()) return;
                    new AlertDialog.Builder(MainActivity.this)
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
            Toast.makeText(this, "Allow DriveWatch to install updates, then tap Update again", Toast.LENGTH_LONG).show();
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

    // If the online version can't be reached, use the copy built into the app.
    private void useFallback() {
        if (usingFallback) return;
        usingFallback = true;
        web.post(() -> web.loadUrl(LOCAL_URL));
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
        web.saveState(outState);
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() {
        if (customView != null) { chrome.onHideCustomView(); return; }
        if (nfCustom != null && nf != null) { nf.evaluateJavascript("document.exitFullscreen && document.exitFullscreen()", null); return; }
        if (web.canGoBack()) { web.goBack(); return; }
        super.onBackPressed();
    }

    @Override
    protected void onDestroy() {
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
