# DriveWatch

A watch-together app for two people, similar to Rave. It only plays videos from **your Google Drive folder**. When one of you plays, pauses, seeks or picks a movie, it happens on both screens. It also has chat and floating emoji reactions.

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

- PC: install Node.js, then run `cd pc && npm install && npm start` (or `npm run dist` to make the .exe).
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

## Tips

- **Best format:** MP4 with H.264 video and AAC audio plays on every device. MKV files often work too. Files using **H.265/HEVC** video or **AC3/DTS** audio may not play, mainly on PC; convert them with HandBrake (preset “Fast 1080p30”).
- **Online subtitles:** get a free SubDL API key (subdl.com → sign up → Panel → API) and paste it in Settings. Then tap **CC** → **Search online**.
- **Subtitles:** put an `.srt` or `.vtt` file next to the video with the **same name**, for example `Movie.mp4` and `Movie.srt`. They load automatically for both of you, and Arabic `.srt` files in the old Windows encoding are handled.
- **Fullscreen:** use the ⛶ button. Reactions and incoming chat still show on top of the video.
- **Can't connect?** The apps connect directly to each other. This works on most Wi-Fi networks, but some mobile-data networks block direct connections. If joining keeps retrying, try Wi-Fi on both sides.
- Keep the host's app open while watching. If the host closes it, she reconnects automatically when the host starts the room again.
