GRAND CITY: STREET LIFE — PUBLIC MULTIPLAYER TEST DEPLOYMENT
===========================================================

This project is configured for a free Render Web Service. Render supports
FastAPI WebSockets, so players opening the same public game URL can join the
same live City room.

IMPORTANT FREE-HOSTING LIMITS
----------------------------
- Render Free services sleep after 15 minutes without inbound HTTP traffic or
  WebSocket messages. The next player may wait about a minute for wake-up.
- Free services have an ephemeral filesystem. SQLite saves can be lost when
  the service restarts, redeploys or sleeps. Treat this as a multiplayer TEST
  deployment, not permanent player-account storage.
- One service instance is configured. The game's live multiplayer room state
  is held in server memory and is intended for this single-instance setup.
- Do not add a payment method or select a paid plan unless you deliberately
  decide to pay for hosting.

DEPLOY FROM AN ANDROID PHONE OR COMPUTER
---------------------------------------
1. Extract this ZIP.
2. Create or sign in to a GitHub account: https://github.com/
3. Create a new PUBLIC repository named grand-city-street-life.
4. Upload all files and folders from this extracted project into the repository
   root. Make sure render.yaml, Dockerfile, main.py, index.html and requirements.txt
   are at the top level (not inside an extra nested folder).
5. Open https://dashboard.render.com/ and sign in.
6. Choose New +, then Blueprint.
7. Connect GitHub if asked, select the grand-city-street-life repository, and
   deploy the Blueprint. Confirm the service plan is Free.
8. Wait for the deployment to finish. Render will show a URL similar to
   https://grand-city-street-life.onrender.com .
9. Open that URL on a phone, tablet, iPad and laptop. On the start screen choose
   ONLINE MULTIPLAYER, enter a player name, then choose PLAY NOW.
10. Open the same URL on a second device/browser and repeat. Both should enter
    the shared City room. If the free service has slept, wait for it to wake.

VERIFY THE SERVER
-----------------
Open https://YOUR-SERVICE.onrender.com/api/health . It should return JSON with
"status":"online" and "multiplayer":"ready".

PERSISTENT SAVES LATER
----------------------
For permanent server-side saves, use a host/database with persistent storage.
On a paid Render service, attach a persistent disk mounted at /var/data and set
DATABASE_PATH=/var/data/grand_city.db in the service environment. The app now
supports DATABASE_PATH. This is optional and can cost money; do not enable it
unless you approve the price first.

TROUBLESHOOTING
---------------
- If the site does not load, inspect the Render deployment logs.
- If online mode says SERVER NOT FOUND, open /api/health first and confirm the
  service is awake and healthy.
- Both players must use the exact same deployed URL and City room.
- This is a browser WebGL game. Use a current Chrome, Edge, Firefox or Safari.
  On iPhone/iPad, use a recent iOS/iPadOS Safari version.

## Room-code multiplayer
The start screen now supports four-character room codes. Create a private room
to share its code with friends, create a public room to list it under Public
Rooms, or use Join General City for the shared open lobby. The current room
capacity is 12 players. All players must open the same deployed game URL.

Room directory metadata and room host keys are stored in SQLite and can survive
a restart only when the same persistent database file is retained. Live WebSocket
sessions and player positions remain in server memory and reset on restart. Use a
single instance for initial testing; production scaling requires Redis/shared
pub-sub and persistent room management.


LATEST SOCIAL / RACE FEATURES
-----------------------------
- Four-character room codes, private/public rooms and a general city lobby.
- In-game live player list, room text chat, share invitations, avatar colours, and host removal controls.
- Watch another player's camera view with the WATCH button; use STOP WATCHING to return.
- Three-lap Canyon Time Trial with eight checkpoints per lap. This is a local time trial, not yet a synchronized server-run tournament.
- State and chat messages have basic rate limits. This is not a complete anti-cheat or account security system.
