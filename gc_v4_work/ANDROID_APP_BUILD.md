# Grand City: Street Life — Android app build

## What this package contains

- The browser game and FastAPI/WebSocket multiplayer server.
- A native Android WebView application project (`android/`).
- A GitHub Actions workflow that builds an installable **debug APK** and uploads it as a workflow artifact.
- A PWA manifest and icons for browser installation on compatible devices.

The Android app is a lightweight native launcher/container for the same hosted game. It is not a separate 3D engine port. It uses Android System WebView to render the Three.js game, so game updates on the server reach both Android app users and browser users.

## Required before the APK can connect

Deploy this project's FastAPI server to a public HTTPS host that supports WebSockets. The included Render guide is `DEPLOY_ON_RENDER.md`. The app asks for the deployed HTTPS address the first time it opens and remembers it. Do not enter a private/local address if friends need to connect over the internet.

The Android wrapper requires Android 7.0 (API 24) or newer and a working Android System WebView. The game itself needs WebGL. The app requests location permission only if the game asks for local weather/location; declining it leaves the game playable with timezone-based fallback.

## Build an APK using GitHub Actions (no Android SDK needed on your phone)

1. Create a GitHub repository and upload the contents of this project (not the ZIP file itself).
2. Open the repository's **Actions** tab and enable Actions if prompted.
3. Select **Build Grand City Android APK** from the workflow list.
4. Tap **Run workflow**.
5. Enter the public HTTPS URL of your deployed Grand City server, such as `https://your-service.onrender.com`.
6. Run the workflow and wait for the green check mark.
7. Open the completed workflow run, find **Artifacts**, and download `grand-city-street-life-android-apk`.
8. Extract the artifact ZIP and install `app-debug.apk` on your Android phone. Android may ask you to allow installation from the browser or file manager you used.

The workflow produces a debug APK for testing. A Play Store release requires a separately signed release build and store compliance work. Never share a debug APK as a trusted public release.

## Build locally

Install Android Studio with Android SDK Platform 35 and JDK 17, then run from the `android/` directory:

```bash
gradle assembleDebug -PGAME_URL=https://your-service.onrender.com
```

Output:

```text
android/app/build/outputs/apk/debug/app-debug.apk
```

## Device support

- Android: install the APK.
- iPhone/iPad: open the hosted HTTPS game in Safari and use Share → Add to Home Screen where available. An Android APK cannot be installed on iOS.
- Android tablets, Windows/macOS/Linux laptops and desktop: open the same hosted HTTPS URL in a modern browser.

## Honest limitations

- This environment did not have Android SDK/build-tools or Gradle installed, so it could not compile or test an APK binary here. The GitHub Actions workflow is included to perform that build in a hosted Android build environment.
- Multiplayer works only after deployment to a reachable HTTPS/WSS server. A ZIP file alone cannot make friends connect across the internet.
- This remains an evolving indie game prototype, not a finished commercial open-world title. Real-device performance testing, backend hardening, abuse prevention, account security, and signed release packaging remain necessary.
