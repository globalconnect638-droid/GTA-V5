# Grand City V5 — deploy from an Android phone (free tier)

This package is ready for the owner-authorized GitHub + Render deployment steps.
No hosting account, repository, or public URL can be created on your behalf from this ZIP.

## A. Put the game source in GitHub

1. Open https://github.com/ and sign in.
2. Create a **public** repository named `grand-city-street-life`.
3. Upload the *contents* of this folder to the repository root. Do not upload only the ZIP.
4. Confirm these files are visible at the repository root: `render.yaml`, `Dockerfile`,
   `main.py`, `index.html`, `requirements.txt`, and `android/`.
5. Open the repository's **Actions** tab and enable GitHub Actions if prompted.

## B. Deploy the online game on Render Free

1. Open https://dashboard.render.com/ and sign in with the GitHub account that owns the repo.
2. Choose **New + → Blueprint** and connect/select `grand-city-street-life`.
3. Review the Blueprint and confirm the service plan says **Free**. Do not select a paid plan.
4. Deploy. Wait until Render reports the service is live.
5. Copy the public HTTPS service URL, for example `https://grand-city-street-life.onrender.com`.
6. Open `https://YOUR-URL/api/health`. Continue only when the response includes
   `"status":"online"` and `"multiplayer":"ready"`.
7. Open the root URL on two devices. Join the same four-character room or General City.

## C. Build the Android APK

1. In GitHub, open **Actions → Build Grand City Android APK → Run workflow**.
2. Paste the Render HTTPS URL into `game_url` (include `https://`, no trailing slash).
3. Start the workflow and wait for the green success check.
4. Open the completed run → **Artifacts** → download
   `grand-city-street-life-android-apk`.
5. Extract the downloaded artifact ZIP and install `app-debug.apk` on Android 7 or newer.
6. If Android blocks installation, allow installation from the browser/file manager used to
   open the APK, then retry. Only install APKs from your own trusted repository/workflow.

## Free-tier limitations

- Render Free services can sleep when idle; the first request after sleep may take time.
- Free instance storage is ephemeral. SQLite progress/room metadata may be lost after a
  restart or redeploy. Do not treat it as permanent account storage.
- Live WebSocket sessions reset when the server restarts. The initial architecture is one
  server instance; multi-instance production needs shared pub/sub and durable storage.
- Multiplayer requires the hosted URL and an internet connection. Offline play is local
  browser gameplay with local storage; online rooms cannot work offline.
- The APK is a WebView container for the hosted Three.js game, not a separately compiled
  native 3D engine. A signed Play Store release requires separate signing and QA.

## What is and is not finished

Included: playable browser-game source, backend endpoints, WebSocket room multiplayer,
responsive controls, PWA assets, Android wrapper source, and cloud APK workflow.

Not yet included: a deployed public server, compiled APK binary, GTA-scale content/physics,
authoritative synchronized vehicle physics, hardened anti-cheat, permanent player accounts,
voice chat, or production-grade moderation. The game must be tested on actual devices.
