package com.drivewatch.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.content.pm.ServiceInfo;
import android.graphics.drawable.Icon;
import android.media.MediaMetadata;
import android.media.session.MediaSession;
import android.media.session.PlaybackState;
import android.net.wifi.WifiManager;
import android.os.Build;
import android.os.IBinder;
import android.os.PowerManager;

// Keeps DriveWatch (and the sync connection) running while it plays in the background.
// It also offers ⏮ ⏯ ⏭ on the notification / lock screen and answers headphone buttons
// (a media session); each press is passed to the page, which plays/pauses for both of you.
public class PlaybackService extends Service {
    private static final String CH = "playback";
    private static final String ACT = "com.drivewatch.app.MEDIA";
    private PowerManager.WakeLock wake;
    private WifiManager.WifiLock wifi;
    private MediaSession session;
    private BroadcastReceiver buttons;

    @Override public IBinder onBind(Intent i) { return null; }

    private PendingIntent button(String what, int code) {
        Intent i = new Intent(ACT).setPackage(getPackageName()).putExtra("a", what);
        return PendingIntent.getBroadcast(this, code, i, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }

    private void setUpMedia(String title) {
        try {
            if (buttons == null) {
                buttons = new BroadcastReceiver() {
                    @Override public void onReceive(Context c, Intent i) { MainActivity.mediaAction(i.getStringExtra("a")); }
                };
                IntentFilter f = new IntentFilter(ACT);
                if (Build.VERSION.SDK_INT >= 33) registerReceiver(buttons, f, Context.RECEIVER_NOT_EXPORTED);
                else registerReceiver(buttons, f);
            }
            if (session == null) {
                session = new MediaSession(this, "DriveWatch");
                session.setCallback(new MediaSession.Callback() {
                    @Override public void onPlay() { MainActivity.mediaAction("play"); }
                    @Override public void onPause() { MainActivity.mediaAction("toggle"); }
                    @Override public void onSkipToNext() { MainActivity.mediaAction("next"); }
                    @Override public void onSkipToPrevious() { MainActivity.mediaAction("prev"); }
                });
                if (Build.VERSION.SDK_INT < 26) {
                    session.setFlags(MediaSession.FLAG_HANDLES_MEDIA_BUTTONS | MediaSession.FLAG_HANDLES_TRANSPORT_CONTROLS);
                }
                // the page knows whether it's playing; here it always counts as playing, so a
                // headphone press arrives as "pause", which the page treats as play/pause
                session.setPlaybackState(new PlaybackState.Builder()
                        .setActions(PlaybackState.ACTION_PLAY | PlaybackState.ACTION_PAUSE | PlaybackState.ACTION_PLAY_PAUSE
                                | PlaybackState.ACTION_SKIP_TO_NEXT | PlaybackState.ACTION_SKIP_TO_PREVIOUS)
                        .setState(PlaybackState.STATE_PLAYING, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 1f)
                        .build());
                session.setActive(true);
            }
            session.setMetadata(new MediaMetadata.Builder()
                    .putString(MediaMetadata.METADATA_KEY_TITLE, title)
                    .putString(MediaMetadata.METADATA_KEY_ARTIST, "DriveWatch")
                    .build());
        } catch (Exception e) {
            session = null;
        }
    }

    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        String title = intent != null && intent.getStringExtra("title") != null ? intent.getStringExtra("title") : "Watching together";
        if (title.length() > 120) title = title.substring(0, 120);
        NotificationManager nm = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26 && nm.getNotificationChannel(CH) == null) {
            NotificationChannel c = new NotificationChannel(CH, "Playing in the background", NotificationManager.IMPORTANCE_LOW);
            c.setShowBadge(false);
            nm.createNotificationChannel(c);
        }
        setUpMedia(title);
        Intent open = new Intent(this, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_REORDER_TO_FRONT);
        PendingIntent pi = PendingIntent.getActivity(this, 0, open, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(this, CH) : new Notification.Builder(this);
        b.setContentTitle("DriveWatch")
                .setContentText(title)
                .setSmallIcon(android.R.drawable.ic_media_play)
                .setContentIntent(pi)
                .setOngoing(true);
        try {
            b.addAction(new Notification.Action.Builder(Icon.createWithResource(this, android.R.drawable.ic_media_previous), "Previous", button("prev", 11)).build());
            b.addAction(new Notification.Action.Builder(Icon.createWithResource(this, android.R.drawable.ic_media_pause), "Play / pause", button("toggle", 12)).build());
            b.addAction(new Notification.Action.Builder(Icon.createWithResource(this, android.R.drawable.ic_media_next), "Next", button("next", 13)).build());
            Notification.MediaStyle style = new Notification.MediaStyle().setShowActionsInCompactView(0, 1, 2);
            if (session != null) style.setMediaSession(session.getSessionToken());
            b.setStyle(style);
        } catch (Exception ignored) { }
        Notification n = b.build();
        // Android can refuse (app already in the background, missing permission). Not
        // calling startForeground at all would crash the app, so stop quietly instead.
        try {
            if (Build.VERSION.SDK_INT >= 29) startForeground(1, n, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK);
            else startForeground(1, n);
        } catch (Exception e) {
            stopSelf();
            return START_NOT_STICKY;
        }
        try {
        if (wake == null) {
            wake = ((PowerManager) getSystemService(Context.POWER_SERVICE)).newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "drivewatch:playback");
            wake.setReferenceCounted(false);
            wake.acquire(6 * 60 * 60 * 1000L);
        }
        if (wifi == null) {
            wifi = ((WifiManager) getApplicationContext().getSystemService(Context.WIFI_SERVICE)).createWifiLock(WifiManager.WIFI_MODE_FULL, "drivewatch:playback");
            wifi.setReferenceCounted(false);
            wifi.acquire();
        }
        } catch (Exception ignored) { }
        return START_NOT_STICKY;
    }

    @Override
    public void onDestroy() {
        try { if (wake != null && wake.isHeld()) wake.release(); } catch (Exception ignored) { }
        try { if (wifi != null && wifi.isHeld()) wifi.release(); } catch (Exception ignored) { }
        try { if (buttons != null) unregisterReceiver(buttons); } catch (Exception ignored) { }
        try { if (session != null) { session.setActive(false); session.release(); } } catch (Exception ignored) { }
        wake = null; wifi = null; buttons = null; session = null;
        super.onDestroy();
    }
}
