# DriveWatch

A watch-together app for two people, similar to Rave. It plays videos from **your Google Drive folder** and **YouTube** — on YouTube it pulls the raw video files out of YouTube and plays them in the app's own player, so there are no ads and no interruptions. When one of you plays, pauses, seeks or picks a movie, it happens on both screens. It also has chat and floating emoji reactions.

- **Android app:** `DriveWatch.apk`
- **PC app (Windows):** `DriveWatch.exe` (portable, no install needed)
- Both apps run the same code (`web/index.html`), so they always match.

---

## 1. One-time Google setup (about 5 minutes, host only)

**A. Get a Drive API key**
1. Go to https://console.cloud.google.com/ and create a project (any name).
2. Open **APIs & Services → Library**, search for **Google Drive API**, and click **Enable**.
3. Open **APIs & Services → Credentials → Create credentials → API key**. Copy the key (it starts with `AIza…`).
4. (Recommended) Click the key, then under **API restrictions** choose **Restrict key → Google Drive API**.

**B. Make your movie folder**
1. In Google Drive, create a folder such as `Movies`. Subfolders work too, for example one per show or season.
2. Right-click the folder → **Share** → **General access: Anyone with the link → Viewer**.
3. Copy the folder link.

> Anyone with that exact link could open the folder. It's a long random link, so keep it between the two of you.

## 2. Build the apps (no coding tools needed)

The repo has a GitHub Actions workflow that builds both apps for free:

1. Create a GitHub account and a new **private** repository.
2. Upload everything in this folder, including the hidden `.github` folder. Easiest: on the repo page click **Add file → Upload files** and drag the whole folder in.
3. Open the repo's **Actions** tab and wait for “Build DriveWatch apps” to finish (about 5 minutes).
4. Open the finished run and download **DriveWatch-Android** and **DriveWatch-Windows** under *Artifacts*. They come as zips containing the `.apk` and `.exe`.

**Install**
- **Android:** send `DriveWatch.apk` to the phone and open it. Allow “Install unknown apps” when asked.
- **PC:** run `DriveWatch.exe`. If Windows SmartScreen warns you, click **More info → Run anyway**. The warning appears only because the app isn't code-signed.

<details><summary>Building on your own computer instead</summary>

- PC: install Node.js 22, then `cd pc && npm install && npm run dist`. The installer is written to `pc/dist/DriveWatch-Setup.exe`. `npm start` runs it without building.
- The built app loads the published site first so it can self-update. To make it show **your own** copy instead, either set `REMOTE_URL` in `pc/main.js` to your GitHub Pages address, or start it with `DriveWatch.exe --local` (also `DW_LOCAL=1`).
- Android: open the `android` folder in Android Studio and click Run.
- If you change `web/index.html`, copy it to `pc/app/` and `android/app/src/main/assets/`. The GitHub build does this for you.
</details>

## 3. Watching together

**You (host, the one with the Drive):**
1. Open the app. Enter your name, the API key and the folder link.
2. Tap **Start a room**. You get a 6-letter code. It stays the same every time, so she only needs it once.

**Her:**
1. Open the app and enter just her name. Leave the key and folder empty.
2. Type your code and tap **Join**. Your library appears for her automatically.

Then either of you can pick a movie, play, pause or seek, and the other screen follows. If one person's connection stalls, the other pauses until it catches up.

## 4. YouTube (ad-free)

The **YouTube** tab searches YouTube or takes a pasted link. Instead of embedding YouTube's player, the app asks YouTube for the actual video and audio files (the same way NewPipe and yt-dlp do) and plays them itself. That means no pre-rolls, no mid-rolls, no “up next” screen.

- **How it plays:** the app asks YouTube for the same segmented stream its own player uses and feeds it to the app player over one timeline, so sound and picture stay locked together and the picture quality adapts. Browser tabs use a public mirror instead; the apps are the good experience.
- **Quality:** the picker in the player bar is per person. *Auto* picks by your line, starting at 720p in the Android app (480p elsewhere) and adjusting itself; exact heights and *Max* are there too.
- **Audio tracks:** when a video has several (YouTube's AI dubs, for example), a track menu appears next to the quality menu and the **original/default track is selected automatically** — dubs never win by themselves. Your pick applies to you only, and stays for that video.
- **If it still misbehaves:** Settings → **YouTube playback** → *Compatible* uses a single combined file instead of HD video + separate audio. It now asks several clients and takes the highest combined quality available (720p where YouTube offers it, otherwise 360p), and the app switches to it by itself after the HD links fail, then remembers that for later videos.
- **Fallback:** if a video can't be pulled (age-restricted, live, members-only, or YouTube is blocking), the app quietly switches to YouTube's own player for that video, with a note. Those videos may show ads.
- **Browser version:** a normal browser tab can't talk to YouTube directly, so the page goes through public mirrors. They cap out around 360p and can be slow. For full quality in a browser, deploy your own helper (below); the Android and Windows apps always get the full quality.
- Everything else still syncs: whoever picks, plays or seeks, the other follows, and your partner's stream is pulled separately for their own connection.

### Optional: your own stream helper (free, ~5 minutes)

Only needed if you watch in a browser tab and want better than 360p pictures.

1. Make a free account at https://dash.cloudflare.com → **Workers & Pages → Create → Worker**.
2. Replace the starter code with `worker/worker.js` from this repo, then **Deploy**.
3. Copy the worker address and paste it in DriveWatch **Settings → YouTube stream helper** as `https://your-name.workers.dev/?url=`.
4. Repeat step 3 on her device if she watches in a browser too (the apps have their own direct path and ignore it).

The worker only forwards `youtube.com/youtubei/*` calls, so nothing else is exposed.

## Tips

- **Best format:** MP4 with H.264 video and AAC audio plays on every device. MKV files often work too. Files using **H.265/HEVC** video or **AC3/DTS** audio may not play, mainly on PC; convert them with HandBrake (preset “Fast 1080p30”). If a file plays with no sound (AC3/DTS audio) or a black picture (HEVC), the app says so in chat and tells your partner.
- **Online subtitles:** get a free SubDL API key (subdl.com → sign up → Panel → API) and paste it in Settings. Then tap **CC** → **Search online**.
- **Subtitles:** put an `.srt`, `.vtt` or `.ass` file next to the video with the **same name**, for example `Movie.mp4` and `Movie.srt`. A language tag works too (`Movie.en.srt`, `Movie.ara.srt`, `Movie.English.srt`, `Movie (2019) [Arabic].srt`), episodes match on their code even when the rest of the name differs (`Show.S01E05.srt` for `Show.S01E05.1080p.WEB-GRP.mkv`), and a `Subs` / `Subtitles` folder next to the videos works (loose files, or one folder per episode). Videos started from suggestions, Watch later or chat links find their subtitles too. Subtitles you pick by hand for a video (or turning them off), and the timing you set with G/H, are remembered for the next time. They load automatically for both of you; when there are several languages, the one you picked last time wins (then Arabic, then English). Arabic and European `.srt` files in the old Windows encodings are handled. Arabic lines whose punctuation ended up at the start (an old-tool problem) are put right, and Settings → *Hide sound descriptions* drops “[music]” / “(laughs)” from subtitles made for the hard of hearing.
- **Fullscreen:** use the ⛶ button. Reactions and incoming chat still show on top of the video.
- **YouTube subtitles:** YouTube's own captions aren't part of the raw stream, but you can add subtitles with **CC → Search online** (SubDL) or a Drive subtitle file, same as for a movie.
- **Sound cutting out?** On a current build it shouldn't: sound and picture are one stream. If it does, update the app, and as a last resort use Settings → YouTube playback → *Compatible* or *YouTube's own player*.
- **Can't connect?** The apps connect directly to each other. This works on most Wi-Fi networks, but some mobile-data networks block direct connections. If joining keeps retrying, try Wi-Fi on both sides.
- Keep the host's app open while watching. If the host closes it, she reconnects automatically when the host starts the room again.
- **Series:** when an episode ends, an **Up next** card offers the next video in the same folder (10 seconds, *Play now* / *Cancel*; turn it off in Settings; jumping back into the episode puts it off). During the last 40 seconds a **Next episode** button sits over the video, and the next one is already looked up and warmed up so it starts quickly. ⏭ also jumps to the next episode, and **Skip intro** appears near the start (after you skip the intro once, the other episodes of that show offer the exact same jump). Folders called Specials, Extras, Bonus and the like are skipped when moving to the next season. Settings → **Skip intros by themselves** jumps over a show's intro without a tap once you've skipped it in one episode.
- **Phones:** double-tap the left or right side of the video to jump 10 s; turn the phone sideways to get the video and chat side by side. While the Android app plays in the background, its notification and the lock screen have ⏮ ⏯ ⏭, and headphone buttons work too.
- **Keyboard (PC):** Space/K play-pause, ←/→ 5 s (Shift: 30 s), J back 10 s, ↑/↓ volume, 0–9 jump to 0–90 %, F fullscreen, M mute, C subtitles, L lock, Shift+N next episode, Shift+P previous episode, S skip intro / next episode when that button shows, N night mode, R *What did they say?*, X share the moment, D draw, Ctrl+click point, Shift+G/H second-subtitle timing. On the Up next card, Enter plays now and Esc cancels. They work with the Arabic keyboard layout too. The ⏮ / ⏭ buttons on headphones and media keys change episode.
- **Chat:** 🔎 (under ✨) searches the messages. Times like `12:34` are tappable and take you both there. YouTube and Google Drive video links get a **▶ Watch together** button. Messages written while the connection is down show ⏳ and are sent when you're back together. The tab / window title shows what's playing and how many messages came in while you were away.
- **Library:** opens in the folder you were last in, marks finished episodes with ✓ and started ones with a progress line, and shows Drive shortcuts. The search box also finds videos in every other folder of your Drive. The ↕ button switches between A–Z and newest uploads first. Videos show their length (in the library, search results, suggestions and on the Up next card). Drive folder links in chat open in the library. Right-click / long-press a video to mark it (or all the episodes before it) as watched. After a season's last episode, Up next / ⏭ continue into the next season folder.
- **Sound (just for you):** right-click (PC) or press and hold (phone) the video → **Sound** for a volume boost up to 300 % and **night mode** (quiet voices louder, explosions and music softer); also in Settings. On PC, ↑ at 100 % keeps going into the boost. Works on Drive videos; a small chip next to the volume shows when it's on. While your partner talks on the mic the movie gets quieter for you and their picture glows (Settings → *Lower the movie while your partner talks*). Settings → *Night mode by itself from 11 pm to 7 am* switches it on for the night.
- **Second subtitles:** in the subtitles window, **＋ 2nd** next to a file shows it under the main subtitles, smaller and in yellow, just for you (for example Arabic + English). The language is remembered, so the next episodes get theirs by themselves. **🔎 Find** in the same window searches what's said and jumps you both there. Shift+G / Shift+H move the second subtitles earlier / later, and *🪄 2nd subtitles* lines them up by listening.
- **Seek bar previews:** hover the seek bar (or drag it on a phone) to see that moment of the video.
- **Share a moment:** right-click / press and hold the video → **📸 Share this moment** sends the current picture, with its subtitle line on it, to the chat (or press X). History keeps them under **📌 Your moments**: tap one to go back there together.
- **History** shows how long you've watched together this week, this month and in all, and how many days in a row.
- **Voice notes:** tap 🎤 next to the picture button in the chat to record (up to a minute) and tap again to send; ✕ throws it away. The movie gets quieter while one plays.
- **Point at something:** Ctrl+click the picture (on a phone: press and hold → *Point at something*, then tap) and a ring pops up at that spot on both screens.
- **Ratings:** at the end of a film the chat asks how it was; your stars go to your partner and History shows both.
- **Still watching?** If nobody on either side touched anything for 100 minutes, the next episode waits for a tap (Settings to turn it off).
- **Subtitle timing by listening:** CC → **🪄 Fix timing by listening** listens to the voices for about a minute and lines the subtitles up (Drive videos). **N** turns night mode on and off; on phones, swiping up on the right side past full volume goes on into the boost.
- **On the picture:** pinch out on a phone to fill the screen (pinch in for the whole picture), press **D** (or the player menu → *Draw on the picture*) to draw lines your partner sees, and the player menu's **📺 Episodes** lists the season, handy in fullscreen.
- **More in the player menu:** **R** = *What did they say?* (back 10 s for both, with this video's subtitles on your screen for a moment if yours are off); 🎨 *Picture & fun* also has *Brighter dark scenes*. After pausing, tap ☕ / 🚻 / 📞 / 💬 to tell your partner why. **Settings → 🩺 Check this device** lists what the phone or PC supports, handy to copy when something doesn't work on one device.
- **Sync status:** next to the connection status you see "✓ in sync" or how many seconds apart you are; tap it to snap back together.
- **Notifications:** the Android app notifies you of your partner's messages while it's in the background; the browser version can too (Settings → While watching).
