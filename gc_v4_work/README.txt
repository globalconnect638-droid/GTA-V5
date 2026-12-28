GRAND CITY: STREET LIFE — DYNAMIC WORLD UPDATE
================================================

This package contains the browser game and Python/FastAPI backend.

NEW GRAPHICS / WORLD FEATURES
-----------------------------
1. More detailed city dressing: sidewalks, curbs, trees, benches, road furniture,
   lit buildings, street lamps, traffic, and a detailed player supercar.
2. Procedural PBR-style asphalt maps generated locally at runtime: color, roughness,
   and bump detail. Car paint uses a clear-coated physical material and a live
   environment capture.
3. Real Three.js planar road reflection surfaces on the main road corridors.
   They are enabled for rain and storms to reduce mobile GPU load in dry weather.
4. Emissive windows, neon signs, headlights, street lamps, and Unreal Bloom.
5. Layered transparent fog banks plus distance fog for atmospheric depth. This is
   a lightweight mobile-friendly volumetric-fog approximation, not ray-marched fog.
6. Filmic color grading with contrast, vignette and grain controls.
7. Real local clock synchronization: dawn, daytime, sunset and night follow the player device time and local sunrise/sunset when location is available.
8. Automatic regional season detection: tropical dry/rainy seasons for relevant regions, and hemisphere-aware seasons elsewhere.
9. Christmas-period decorations appear automatically during the local holiday window; seasonal foliage changes with the regional climate season.
10. Live local weather is retrieved from Open-Meteo using device geolocation. Rain and storms can occur in any season; rain particles, wet asphalt, planar reflections, cloud/fog and lightning respond to current conditions. No manual time or weather controls are shown.
11. If location permission is denied, the game uses the device time zone and a broad seasonal fallback. If offline, it uses the last available/local estimate; live weather needs an internet connection.

CONTROLS
--------
Desktop: WASD / arrow keys to move, E to enter or exit the car, Shift to sprint,
Space to jump, G to toggle film grading.
Mobile: on-screen joystick and action buttons.
Online: room list/chat/spectator controls in PLAYERS / CHAT. CANYON RACE starts a three-lap time trial.

RUN THE GAME LOCALLY
--------------------
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. Install dependencies: pip install -r requirements.txt
4. Start server: uvicorn main:app --host 0.0.0.0 --port 8000
5. Open http://127.0.0.1:8000 in your browser.

ONLINE MULTIPLAYER
------------------
Deploy this folder to a public Python host that supports FastAPI WebSockets.
Use HTTPS/WSS in production. Players must open the same deployed URL to share
one city room. Multiplayer is not globally hosted by this ZIP itself.

OFFLINE PLAY
------------
The browser game can run without the Python backend and saves progress locally.
For best offline support, open it once while online from the deployed/local server
so the service worker can cache the game shell and Three.js modules. Device geolocation requires a secure context (HTTPS or localhost). Live weather requires internet; local time and cached gameplay still work offline. Browser
storage policies vary; clearing site data removes local saves/cache.

IMPORTANT TECHNICAL NOTES
------------------------
- Graphics use Three.js/WebGL and load Three.js modules from jsDelivr. The service
  worker attempts to cache successful module requests for later offline use.
- Planar reflections and bloom are GPU-intensive. On older phones, lower browser
  resolution or close other apps for smoother play.
- Fog banks are a lightweight layered-sprite approximation to volumetric fog.
- This is an evolving game prototype, not a finished commercial GTA-scale game.


GRAPHICS UPGRADE — USER REQUESTED 10-POINT PASS
------------------------------------------------
- Detailed supercar hard-surface additions: panel seams, handles, grille, vents,
  lamp housing/rings/lenses, wing, diffuser, exhausts, wheel rotors, calipers,
  tread blocks, mirrors and separate glass/rubber/metal materials.
- Metallic clear-coated paint now uses a procedural fine normal/flake texture.
  The live CubeCamera environment capture hides the car while it renders.
- Planar Reflector road strips render scene reflections and are activated by wet
  weather. They are a corridor/strip implementation, not a full road-wide
  puddle-mask shader with anisotropic blur.
- UnrealBloomPass remains for emissive lights, with a new SSAO pass for ambient
  occlusion and extra contact-shadow sprites under the player and car.
- Added a 12-tap speed-driven screen-space blur pass, with a central lower-screen
  protection mask to reduce blur on the followed car. Wheel groups rotate with
  vehicle speed. This is not a full per-pixel velocity-buffer implementation.
- Existing spring-follow camera, speed-dependent FOV, camera lean, film grade,
  procedural asphalt, rain, layered fog sprites and dynamic local weather remain.
- Regional season logic adds West African rainy/dry and northern Harmattan
  seasons; Christmas decoration is enabled during December and early January.
- A Three.js import map was added so the example post-processing modules can
  resolve their `three` dependency in browsers.

LIMITS / VERIFICATION
---------------------
- The fog is layered sprite + distance fog, not a full 24-step ray-marched
  volumetric light-scattering pass.
- The road reflections are planar corridor mirrors, not a puddle-noise material.
- Motion blur is an approximation, not the exact requested previous/current
  matrix velocity buffer; the central mask helps keep the player's car clearer.
- Geolocation and live weather need browser permission and internet. If denied,
  the game falls back to timezone-based seasonal estimates and does not know
  exact local weather.
- Three.js and the Open-Meteo forecast are external services. The service worker
  can cache successful requests but cannot guarantee all first-load resources
  are available offline.
- This project is a browser 3D game prototype, not an AAA commercial GTA-scale
  title. Graphics are enhanced but actual frame rate and visual quality depend
  on device GPU and browser.


CANYON / GRAPHICS UPGRADE
- Added 12 code-authored canyon prop silhouettes with 20,000 seeded InstancedMesh placements:
  canyon wall, rock tower, far butte, boulder, slab, pebble, sage, grass, two cacti,
  telegraph pole and guard rail. The instances are distributed in clustered outer belts.
- Added near/far instance LOD switching at 95 m from the active camera, and split the
  urban asphalt into chunks with a 95 m high/low geometry switch.
- Added local procedural desert color, roughness and normal maps. These are generated
  in-browser; they are not downloaded CC0 2K asset packs. The sky is not a true HDRI.
- Added a four-cascade CSM directional sun, warm low-angle lighting, softer sky fill,
  warm ground bounce, screen-space 40-step aerial haze/shafts, and soft procedural
  tire dust. CSM uses Three.js practical cascade splits, not exact fixed 18/70/260/1400
  split planes. The haze shader is screen-space and does not sample the cascade shadow
  maps at every ray step, so it is an approximation rather than full shadowed volumetrics.
- Teal clear-coated vehicle paint, procedural road wear, a 60-64 degree speed-responsive
  chase camera and a 0–6 before/after wipe slider is included.
- The export helper uses Playwright headless Chromium and ffmpeg. It advances the
  animation clock in fixed 1/240 s substeps and averages 8 captured subframes per output
  frame with ffmpeg's tmix filter. Install ffmpeg and run npm install before exporting.
- This remains a browser-game prototype. Performance of 20,000 shadow-casting instances
  depends heavily on GPU/driver; lower shadow-map size or reduce instance counts on
  mobile hardware if needed. Visual gameplay should be tested in a real browser/GPU.


CROSS-DEVICE PLAYABILITY UPDATE
-------------------------------
- The game is a browser-based WebGL experience and its layout adapts to narrow
  phone screens, tablets, iPads, laptops and desktop displays.
- Touch devices use the on-screen joystick and action buttons. Keyboard controls
  remain available on computers, and standard browser Gamepad API input is read
  when a compatible controller is connected.
- The interface respects mobile safe areas, supports portrait and landscape
  layouts, and recalculates the camera/render size after rotation or resizing.
- Automatic graphics profiles use device memory, CPU core count and touch/screen
  characteristics as hints. Lower-powered mobile devices receive reduced render
  resolution, fewer canyon instances, fewer rain particles, reduced bloom and
  fewer shadow cascades. Balanced and high tiers preserve more visual detail.
- This does not guarantee identical frame rates on every device. WebGL support,
  GPU drivers, browser version and available memory affect performance. Current
  Chrome, Edge, Firefox and Safari versions are recommended. iOS/iPadOS requires
  a recent Safari/WebKit version with WebGL support.
- First launch requires an internet connection to load the Three.js modules from
  jsDelivr. After successful caching, some resources may remain available offline.
  Online multiplayer requires a deployed FastAPI server with WebSocket support.

PUBLIC MULTIPLAYER DEPLOYMENT
-----------------------------
A Render Blueprint file (render.yaml) and phone-friendly deployment guide
(DEPLOY_ON_RENDER.md) are included. The free configuration is intended for
multiplayer testing. Free Render filesystems are ephemeral, so SQLite progress
may be lost after restart/sleep/redeploy. Permanent saves require persistent
storage or a managed database; approve any paid hosting before enabling it.


ROOM-CODE MULTIPLAYER (NEW)
---------------------------
1. Select ONLINE MULTIPLAYER on the start screen.
2. Choose PRIVATE ROOM to create a friends-only room, or PUBLIC ROOM to
   make a room discoverable in the public-room list.
3. Share the four-character code (for example QJDP or 8K2M) with friends.
   Friends open the same deployed game URL, select ONLINE MULTIPLAYER,
   enter the code, press JOIN, then PLAY NOW.
4. PUBLIC ROOMS lists currently created public rooms. JOIN GENERAL CITY
   places players in the shared general city.
5. Room capacity is currently 12 players. Codes use letters and numbers
   while excluding visually confusing characters.

Room directory and live multiplayer state are currently held in server memory.
A server restart clears active rooms and their codes. For a multi-instance or
production deployment, use a shared Redis room directory/pub-sub service and
add moderation, abuse protection and durable room ownership.


SOCIAL MULTIPLAYER UPGRADE (v3)
- Room directory is stored in SQLite, so created room codes survive an ordinary process restart when the same persistent database is retained.
- Live room roster and chat are available from the in-game PLAYERS / CHAT panel.
- Players can select an avatar colour; other players see the selected colour and display name.
- The room creator can remove players from their room using the host key stored locally on the creator's device.
- Share invite works with the device share sheet where supported, with clipboard/prompt fallback.
- General City remains available as a shared public room.
- Mobile, tablet, iPad and desktop layouts use responsive controls and automatic graphics quality.

LIMITATIONS / NEXT ENGINEERING STEPS
- This is a small browser-based multiplayer prototype, not a GTA-scale game. It currently synchronizes player positions and cars as basic player markers; it does not yet provide authoritative physics, anti-cheat, voice chat, a full friends/account service, or cross-instance room synchronization.
- Room directory persistence requires a persistent database volume. In-memory live connections reset when the server restarts.
- Use HTTPS hosting for secure WebSockets and clipboard/share functionality.


SOCIAL + COMPETITION UPGRADE (v3)
--------------------------------
- Four-character room codes remain available for private and public rooms. The room directory and host keys are stored in SQLite, so codes survive an ordinary server restart if the same persistent database is retained.
- A room supports up to 12 connected players. General City is a shared public room.
- In-game PLAYERS / CHAT panel shows the live roster and supports text chat. Chat messages are limited to 120 characters and throttled server-side.
- Players can choose an avatar colour; other connected players see the colour and display name.
- Room creators can remove a player from their room using the private host key returned at room creation. The host key is stored in browser local storage on the host device.
- WATCH lets a player follow another connected player's camera view; STOP WATCHING returns to the player's own view.
- CANYON RACE is a three-lap local time trial with eight checkpoints per lap and an in-game cash reward. It is not yet a server-authoritative, synchronized multiplayer tournament.
- Room invitations use the device share sheet where available, with copy/prompt fallback.

MULTIPLAYER SECURITY / SCALE LIMITS
-----------------------------------
- The server bounds player coordinates, caps room size, rate-limits state/chat messages, and checks a secret host key for room kicks. This is basic abuse resistance, not a complete anti-cheat system. A determined modified client can still falsify movement or game rewards because physics and rewards are not fully server-authoritative.
- The room directory persists in SQLite, but live WebSocket sessions and player positions are in memory and reset on process restart. A single server instance is expected; multiple server instances need shared Redis/WebSocket coordination.
- There is no full account login, cross-device friends list, voice chat, report/moderation dashboard, or global tournament ranking yet.
- For public deployment use HTTPS/WSS and a persistent database disk. A free host that sleeps or deletes local files is not suitable for reliable persistent multiplayer.

GRAND CITY V4 — LIVING CITY + ANDROID APP SOURCE
------------------------------------------------
- Added 8/16/30 lightweight sidewalk pedestrians depending on the device graphics tier.
  They walk simple sidewalk waypoint loops around the central city blocks. This is
  ambient local NPC behaviour, not advanced crowd simulation.
- Added PWA manifest and install icons for supported browsers.
- Added a native Android WebView app project in android/ and a GitHub Actions
  workflow at .github/workflows/build-android-apk.yml. See ANDROID_APP_BUILD.md.
- The Android app connects to the same deployed HTTPS game/server URL as browsers.
  It asks for the server URL on first launch and stores it on that device.
- Android APK compilation was not run in this workspace: Android SDK/build-tools
  and Gradle are not installed. The included GitHub Actions workflow builds a
  test/debug APK in GitHub's hosted Android environment after the game is deployed.
- iPhone/iPad use the hosted web app through Safari; Android APK files do not run
  on iOS/iPadOS.
