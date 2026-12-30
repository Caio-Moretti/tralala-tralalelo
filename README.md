# Lá, tralalá, tralaleló

A 3D third-person shooter that runs in the browser, on desktop and on phones. Survive 16 waves of zombies and Tralaleros in a rainy abandoned city with buildings to enter, windows to break, cars to drive and weapons to find. Bosses: Tung Tung Sahur, the giant Tralalero Tralala, Brr Brr Patapim and, in the last wave, Six Seven, a giant who cannot be hurt: hide from the light of its eye until the time runs out.

Play alone, or with up to 3 friends using a 4-letter room code.

Designed by Gabriel. The game lives in `index.html`; Three.js r128 loads from cdnjs.

Run locally with `python3 -m http.server` and open http://localhost:8000.

## Multiplayer

`server/` is a small Cloudflare Worker with one Durable Object per room. It only relays messages. One player (the host) runs the enemies and sends snapshots; every other game shows them, reports hits, and decides alone when its own player is hurt. If the host leaves or freezes, the server picks another player. Players type their own name, cleaned on both sides, and there is no chat.

A second Durable Object keeps the ranking (`POST /rank`): one line per player, finishers first by time, then the farthest wave. Everyone who plays is in it: the first game, in any mode, asks for a name that all players can see, and results go up by themselves from wave 2 on. A name can be taken out in the ranking screen; the next game asks for one again. Times come from the game itself; the server only refuses impossible ones.

```
cd server
npm install
npm run dev      # local server on :8787, used automatically when the game runs on localhost
npm test         # needs the local server running
npm run deploy   # then set SERVER in index.html to the deployed address
```

## 3D models

Every character, weapon and building part is modelled by script in Blender (`models/*.py`) and packed into `models.js`. Rebuild after a change, then raise the `?v=` number in `index.html`:

```bash
blender --background --python models/build.py
```

Fire is a film: `models/fire.py` simulates burning gas in 3D and packs the pictures into `fire.js` (about ten minutes). Raise its own `?v=` after a change:

```bash
blender --background --python models/fire.py
```
