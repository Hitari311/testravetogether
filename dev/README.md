# DriveWatch: notes for whoever works on it next

This folder isn't part of the apps. It holds the working notes and the browser tests used to change
`web/index.html` safely. The builds ignore it.

## How the code is laid out

- The whole app is one page: `web/index.html`. The Android app (`android/app/src/main/assets/index.html`)
  and the Windows app (`pc/app/index.html`) carry copies of it. `dev/ship.sh` copies it for you.
- New JS goes in blocks inserted just before `/* ---------- boot ---------- */`. They change behaviour by
  wrapping existing functions, for example `(() => { const o = handle; handle = async d => {...; return o(d); }; })();`.
  Functions are plain declarations, so they can be reassigned like this. Event listeners that were added
  with a function reference keep the old function, so re-add the listener when you wrap one (see the
  library search block).
- New CSS goes after `#likeBtn.on{color:var(--accent)}`. Prefix it with `body ` if a base rule wins.
- No regex lookbehind anywhere: older iPhones fail to parse the whole script.
- Commit messages are one plain line describing the change for the user, with no attribution lines.

## Shipping a change

```
dev/ship.sh "One plain line about the change"
```

It checks that every inline script parses, refuses lookbehind, copies the page into the Android and
Windows folders, pulls, commits and pushes. Then `gh run list -L 4` shows the builds
(`pages.yml` publishes the website; `build.yml` builds Android/Windows/iOS when their folders change).

## Tests (headless Chromium + Playwright)

```
bash dev/setup.sh            # test videos in /tmp/pt and a local server on :8765 (needs ffmpeg + node)
python3 dev/tests/t_smoke.py # any test runs on its own; each copies web/index.html to /tmp/pt first
```

`dev/h.py` is the harness:
- A fake Google Drive answers the API calls (folder `ROOTFOLDER01` → `My Show` → `Season 1` / `Season 2` /
  `Specials`, a `Subs` folder, a per-episode subtitles folder). Drive media redirects to a local test video
  (`H.VID = 'v.mp4' | 'vlong.mp4' | 'v11.mp4' | 'vmute.mp4' | 'vac3.mp4'…`).
- `duo(p, widths, latency=ms)` opens two separate browser contexts (host and guest, separate storage) and
  wires them together through Python instead of PeerJS. Always wait with `d.wait(ms)`, which also carries
  the messages between them. `pg.st()` gives the current video, time, paused, Up next and the last chat
  notes. `errs(h, g)` prints page errors.
- `solo(p)` is a single page for unit-style checks (`s.ev("() => subMap(...)")`).

Useful ones: `t_sync` (play/pause/seek/drift), `t_fuzz` / `t_fuzzlat` (random actions from both sides, with
and without 200 ms latency), `t_upnext` / `t_flows` / `t_unseek` (Up next, queue, cancel, sleep timer),
`t_stall` (slow connection on one side), `t_rejoin` (partner drops and comes back), `t_picks` / `t_queue`
(both acting at the same moment), `t_sweep` (click every button at 1300px and 375px).

## History

### 2026-12-12 (sessions 1–2)
Up next, Skip intro, chat outbox, pause on partner drop, rejoin bar, subtitles (.ass/UTF-16), shortcuts,
Media Session, sync tolerance and delay compensation, double-tap seek, landscape layout, notifications,
library marks, next-season jump, sync status. See the git log for details.

### 2026-12-12/13 (session 3)
- Next episode is looked up, its subtitles fetched and the file woken on Drive during the last 75 s;
  a **Next episode** button shows during the last 40 s (credits); the Up next card has a thumbnail.
- Fixed: Up next was sometimes skipped at the end (two timers raced); jumping back into an episode while
  Up next counts down now keeps you on it; simultaneous different picks no longer deadlock (host wins);
  simultaneous queue adds no longer lose one; unreported stalls (frozen while "playing") count as buffering;
  paused partners settle on the same frame.
- Subtitles: language-tagged names (`.en.srt`, `.ara.srt`, `.English.srt`), `Subs`/`Subtitles` folders
  (loose or one folder per episode, also when the partner starts the video), last-picked language
  preferred, Windows-1252 European files, picker opens in the episode's own subs folder.
- Library: search box everywhere that also searches the whole Drive; mark watched/unwatched affects
  suggestions; mark all earlier episodes watched; samples/trailers ignored for next episode and
  suggestions; Specials/Extras skipped as "next season"; listings reused for 20 s.
- Other: "no sound" notice for AC3/DTS audio (and to the partner), tab/window title with what's playing and
  unread count, ▶ Watch together on YouTube/Drive links in chat, Shift+P / media ⏮ previous episode and
  media ⏭ next, "jump to where you stopped" offer for the partner, Skip intros automatically (setting),
  subtitle timing sent to a rejoining partner, compact header for phones held sideways.
- Later in the same session: "black screen" notice for HEVC; Android background notification / lock screen
  ⏮ ⏯ ⏭ and headphone buttons (a MediaSession in `PlaybackService`, passed to `window.__dwMedia`);
  the credits of long films count as finished (`endZone`); S key for Skip intro / Next episode;
  "Skip intros by themselves" setting; Up next is put off when someone jumps back into the episode.
- Session 4 (2026-12-13, continued): heads-up in chat when Drive refuses the next episode; Drive folder links
  in chat open in the library; library order A–Z / newest; the queue is sent to a rejoining partner;
  subtitles: episode-code matching (`epCode`, `S.subDirOf` per video), "Movie (2019) [English].srt",
  videos started without subtitles look them up in their folder; chat edits/deletes update the link buttons
  and tappable times; a notification when your partner joins while the app is in the background.
- Session 5 (2026-12-13 morning): library lengths (`videoMediaMetadata`, `S.vdur`) incl. search results;
  Android Back / PC Esc cancel Up next, Enter plays now; Back cancels your own pending pick; remembered
  subtitle choice per video (`subFor`, incl. "off" → `noAutoSub`) and timing per video+subtitle (`subOffs`);
  Arabic leading punctuation fix; "Hide sound descriptions" setting; partner's pick / Up next dropped when
  they leave; follow-up what's-new note (`seenNews` = 2026-12-13b).

- Session 6 (2026-12-13 night / 14): volume boost up to 300 % and night mode (`SND`: Web Audio on the video; the
  video is only switched to CORS mode when wanted, only hooked up while the AudioContext runs, and loads normally again
  if Drive refuses CORS; once hooked up it stays in CORS mode); second subtitles just for you (`S.sub2`, `sub2Lang`,
  found by language for the next episodes); Subtitles → 🔎 Find; the movie ducks while the partner talks (`DUCK`,
  gives up by itself if their mic always hears noise); seek bar picture previews (a hidden muted copy of the video,
  `__pv`); 📸 share this moment (frame from a hidden CORS copy, subtitle line drawn on); time watched together
  (`togDays`) in History; suggestions treat a show with season folders as one and offer the next season after a
  finished one, and each film in a films folder. Tests: `t_snd`, `t_sub2`, `t_find`, `t_duck`, `t_seekprev`,
  `t_moment`, `t_tog`, `t_sgshow`. Many seeds of the fuzz tests were run; the only mismatches were checkpoints
  landing inside an Up next change-over (not a bug).
- Session 6, continued (2026-12-14): 🎤 voice notes (`VN`, `chataud`, played from blob: URLs because the page's
  CSP has no `data:` for media; on narrow chat bars the mic takes the send button's place while nothing is typed);
  press-and-hold menu on every phone (`S.lpUntil`; the long-press is cancelled from a document-level touchmove
  because the swipe handler stops moves reaching the player); 👆 point (`point`, measured on the picture, not the
  black bars); ⭐ film ratings (`ratings`, `rate`, films ≥ `S.rateMinDur`); 😴 Still watching? (`act` / `stillq`,
  `S.stillMs`, `cfg.still`); 🪄 Fix timing by listening (`AS`, `asSolve`: correlates speech-band energy with the
  cue windows over ±15 s; `SND.forced` hooks the sound at normal volume, and at normal volume the limiter is
  skipped); swipe up past full volume → boost; online subtitles as 2nd; N = night mode. Tests: `t_vnote`,
  `t_hold`, `t_point`, `t_rate`, `t_still`, `t_autosync` (makes its own tone-burst video), `t_swipeboost`,
  `t_sub2online` (fake SubDL). `setup.sh` now also makes `vhevc.mp4`. Full suite run: all pass.
  Later the same day: pinch out/in to fill the screen (`#stage.fill`, not remembered; `picRect` follows it);
  player menu → 📺 Episodes; ✏️ draw on the picture (`DR`, `draw` messages, a canvas over the video that only
  takes pointer events while drawing; D / Esc); the phone's Back also closes the player menu and stops
  drawing / pointing / recording; long menus scroll (`#vmenu` max-height; scrolling inside it no longer closes it);
  star ratings in the library. Tests: `t_fill`, `t_eps`, `t_draw`, `t_backx`; `t_autosync` also checks speech over
  music with loud effects. Note: "Seen" under messages already existed (search before adding chat features).
  Then: R = What did they say? (`S.tmpSub`, `subsOfVideo`); second subtitles recognise untagged files by their
  text (`textLang`); 🌗 brighter dark scenes (`#stage.lift`); 🩺 Check this device (`deviceReport`); why the pause
  (`brb`); favourites in History; seek previews off on mobile data; ratings queued while offline; the player
  menu groups its picture/fun items under "Picture & fun…" (done on the built menu, see the last openVmenu
  wrapper; tests open it before clicking those items). Tests: `t_wdts`, `t_lift`, `t_diag`, `t_brb`.
  Last: the second subtitles have their own timing (`S.sub2Off`, reset per file; Shift+G/H; 🪄 "2nd subtitles"
  runs the listening fix on them); `pickSubFile` counts an untagged file beside tagged ones as English.
  Full suite run after the pause-reasons change: all pass (HEVC included).
  Also: X = share the moment; Settings → night mode by itself 11 pm–7 am (`cfg.autoNight`, `autoNightSkip` /
  `autoNightBy`); Android headphone / lock-screen buttons count as activity for Still watching?; 🔎 chat search; 📌 moments in History (`moments`, `goMoment`, `S.momentSeek`). Tests: `t_autonight`, `t_chatfind`.

- 2026-12-18: Skip intro taken out on request (`introPlan()` returns null, the "Skip intros by themselves" setting is
  gone, `t_autointro` removed). A 403 from Drive on a video that was already playing (it happened right after a Skip
  intro jump) is now treated as Drive briefly holding back: retried after 3 / 8 / 15 / 30 s, and if it keeps refusing
  the message says the sharing is fine instead of "won't share". Test: `t_drive403`.

- 2026-12-18 (later): the Android app now streams Drive videos with the host's Google sign-in too: the page asks
  `<site>/__dwdrive?id=…&t=<token>` and `MainActivity.driveRelay` fetches from Drive with the token (newer builds
  only: `DWNative.driveRelay()`; older builds keep the API key). `probeDrive` asks for 2 bytes, and a download
  refused unreadably while Drive's API still answers counts as a Drive limit, not "can't reach Drive".

- 2026-12-18 (evening): relay fallback (a video from `/__dwdrive` that won't play reloads from the plain link, once per
  video, `S.noRelay`, `S.relayErr`; 🩺 shows "Drive with sign-in (relay)": on / old app build / not signed in /
  failed). Decode errors (code 3) mid-video reload at the spot, then step 1 / 3 / 6 / 12 / 25 s past the damaged bit for
  both (`S.decodeHits`). Not yet tried on a phone: whether Android's WebView plays video through the relay.
  Tests: `t_relay`, `t_decode`.

- 2026-12-18 (night): 📡 stream to the partner (`SH`, `shareStart('video'|'screen')`, a PeerJS call with
  metadata.kind 'screen'; the watcher's own player is emptied and its play/pause/seek messages are held back, its
  ⏪⏯⏩ send `sctl`; `pc/main.js` has a display-media handler for "Share my screen"). Not yet tried between two real
  devices. Film ratings now travel as `stars` (they had taken over the playback-speed message `rate`). Pictures and
  windows opened in full screen move into the full-screen element. Locked player: no subtitle lift on mouse moves,
  Space/K/J/arrows/digits do nothing. Tests: `t_share`, `t_fspop`, `t_lockkeys`.

- 2026-12-19: 📡 Stream button in the top bar (`#shareTopBtn`). Staying connected through drops (block "staying
  connected through drops and packet loss"): both sides send `hb` every 3 s; a link with no data for 15 s (90 s when
  the partner's app is in the background) is closed and rebuilt; a dead PeerJS peer is recreated (host keeps its
  room code, `S.reviving` stops "room code taken" from throwing it out); offline/online events, backoff 2–30 s.
  Test `t_netreal` uses real PeerJS through a local PeerServer (needs `npm install peer@1 peerjs@1.5.4 express` in
  /tmp/ps): frozen link, guest offline 20 s, server down 15 s, host offline 20 s — all heal by themselves.
- 2026-12-19 (evening): the video itself comes back after a drop (block "the video comes back by itself after the
  internet does", `vrReload`): on `online` / a rebuilt room link, a stuck or failed player reloads at the same spot;
  a playing video whose time hasn't moved for 12 s with nothing buffered reloads too. Offline errors no longer burn
  Drive retries; older retry timers give up if the video was reloaded since (`src0` / `mine` checks). The
  "Still loading" note hides once the video plays, and its Retry keeps the spot. Test: `t_vreload`.

- 2026-12-26: partner "rate limited" ~30 min into films. The host's Google token lasts an hour, was looked at only every
  30 min and was fixed in the relay address, so it could die mid-film; the Android fallback then stayed on the anonymous
  link (`S.noRelay`) for the session. Now: checked every 4 min, `needauth` / `auth` messages and `freshAuth()` fetch a new
  one before any retry, `sw.js` renews on 401, relay errors in a video that had played go back through the relay
  (`S.relayWorked`), `DWNative.driveToken` keeps the native relay current. `authLost()` tells the host when Google has
  ended the sign-in (7 days while the OAuth app is in "Testing"). Only the host's sign-in is shared. The "holding this
  video back" note shows the status and signed in / not signed in. Not yet tried on real devices.
  Tests: `t_authlong`, `node dev/tests/t_sw.js`.

- 2026-12-31: Android relay fixed. The WebView skips to the start of a range by itself in intercepted bodies (chromium
  `input_stream_reader.cc`), so every jump / mid-film join through `/__dwdrive` failed; `RangeStream` hands it what it
  expects. The page uses the relay only on builds with `DWNative.relayRanges()`; older ones use the plain link and are
  told to update. Test: `dev/tests/java/RangeStreamTest.java`.
  Stream: subtitles go along (`scue` messages with the lines on the host's screen, `streamSubs`), or the watcher's own
  ones follow the film; full screen uses the whole player; volume works on the stream. When Drive refuses a video twice,
  that side sends `needstream` and the other side's computer streams it by itself (`askStream` / `autoStream`, not again
  after a manual stop: `SH.noAuto`). Test over real WebRTC: `t_streamreal` (needs /tmp/ps like `t_netreal`).

- 2026-12-31 (morning, one-hour bug hunt). Stream: sits under the normal controls and cards (`#shareView` right after
  `#ytWrap`, `#stage.sv` = video mode; `P.time/paused/duration` follow the streamer's clock from `scue`; play, seek and speed
  go out as `sctl`), stereo (`sdpMovie`), sent again after a drop or an app restart (`again` / `resend`), also for files
  the other device can't decode (`askStream(file, 'format')`), Up next works when the room's owner is the one watching
  (`vidEnded`). Sign-in: 401s renew or drop the token (`S.authDead`, the `fetch` wrapper), a host's token is forgotten on
  leaving, "sign-in ended" only after 4 failed renewals. Sync: a failed / reloading player sends no `sync`; another
  device taking the room tells the first one (`denied: replaced`) instead of a tug of war; resuming after a drop depends
  on `S.handAt`. Subtitles refused by Drive come from the partner (`needsub` / `subgive`, `S.subTextId`). Android looks for
  updates when it comes back to the front (every 3 h); Windows reloads the page if its process dies.
  Tests over real WebRTC (need /tmp/ps): `t_streamreal`, `t_streamrev`, `t_streamlife`, `t_streamsound`, `t_voicestream`,
  `t_netfix`, `t_fuzzstream [seed] [steps] [refuse]`; plus `t_needsub`. `t_autosync` needs about 4.5 minutes.

- 2027-01-01: phones: a tap no longer plays/pauses. It shows `#midCtl` (−10 / ⏸ / +10, `#stage.mid`), which goes away with
  the bar (`wake`, `midHide`) or by tapping beside it, stays while paused, and sits left of the chat in full screen. On
  touch the bar also hides after one of its buttons was used (sticky `:hover`). YouTube's own player gets taps only while
  the buttons are up or it is paused (`#stage.tch.run`). Mouse clicks are unchanged. Tests: `t_midctl`, `t_midyt`.

- 2027-01-01 (evening): ↻ refresh button (`.lib-ref`) next to the folder name in the library and the subtitles window. It
  empties the 20 s folder memo and expires the whole-library list (`S.forgetFolders`), then loads the folder again and
  says what changed. Test: `t_refresh`.

## Ideas not done yet
- Real-device checks: Android back button, notifications, Windows window state, the new Next episode
  button and header on a real phone in landscape.
- Check the new Android notification buttons and headphone buttons on a real phone (built, not yet tried on a device).
- Volume boost / night mode: try on a real Android phone (in the background too) and on iPhone. If the sound ever goes
  silent with it on, the AudioContext is suspended there: `__snd.ctx.state` in the console tells.
- The 📸 moment and seek previews load a second copy of the video: check they feel OK on mobile data.
