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
- **Quality:** the picker in the player bar is per person. *Auto* picks by your line, starting around 720p and adjusting itself; exact heights and *Max* are there too.
- **If it still misbehaves:** Settings → **YouTube playback** → *Compatible* switches to a single plain 360p file (least moving parts), or *YouTube's own player* hands the video to YouTube's embed (ads come back).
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

- **Best format:** MP4 with H.264 video and AAC audio plays on every device. MKV files often work too. Files using **H.265/HEVC** video or **AC3/DTS** audio may not play, mainly on PC; convert them with HandBrake (preset “Fast 1080p30”).
- **Online subtitles:** get a free SubDL API key (subdl.com → sign up → Panel → API) and paste it in Settings. Then tap **CC** → **Search online**.
- **Subtitles:** put an `.srt` or `.vtt` file next to the video with the **same name**, for example `Movie.mp4` and `Movie.srt`. They load automatically for both of you, and Arabic `.srt` files in the old Windows encoding are handled.
- **Fullscreen:** use the ⛶ button. Reactions and incoming chat still show on top of the video.
- **YouTube subtitles:** YouTube's own captions aren't part of the raw stream, but you can add subtitles with **CC → Search online** (SubDL) or a Drive subtitle file, same as for a movie.
- **Sound cutting out?** On a current build it shouldn't: sound and picture are one stream. If it does, update the app, and as a last resort use Settings → YouTube playback → *Compatible* or *YouTube's own player*.
- **Can't connect?** The apps connect directly to each other. This works on most Wi-Fi networks, but some mobile-data networks block direct connections. If joining keeps retrying, try Wi-Fi on both sides.
- Keep the host's app open while watching. If the host closes it, she reconnects automatically when the host starts the room again.

## Netflix (experimental)

The **Netflix** tab runs Netflix's own player inside the apps, the way Rave does, and keeps it in sync. Each of you signs into **your own Netflix account** in the app (Netflix only allows sharing an account inside one household).

- **Windows** needs the app's DRM engine to be signed by castLabs (free): install Python, run `pip install castlabs-evs`, then `python -m castlabs_evs.account signup` once. In your GitHub repo add two secrets (Settings → Secrets and variables → Actions): `EVS_ACCOUNT_NAME` and `EVS_PASSWD`. Every build after that is signed automatically.
- **Android** uses the phone's built-in DRM. Netflix may still refuse to play in some apps or devices.
