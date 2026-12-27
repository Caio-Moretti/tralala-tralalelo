// Room server for "Lá, tralalá, tralaleló".
// One Durable Object per room. It never simulates the game: it only knows who is
// in the room, who hosts it, and relays small JSON messages between players.
import { DurableObject } from 'cloudflare:workers';

const MAX_PLAYERS = 4;
const MAX_BYTES = 24 * 1024;
const MAX_PER_SECOND = 60;
const SILENT_MS = 3500;
const EMPTY_ROOM_MS = 10 * 60 * 1000;
const NAMES = 12; // players pick a name by index: no free text ever reaches other players
const LETTERS = 'BCDFGJKLMNPRSTVXZ'; // no vowels, so codes never spell a word
const HOST_ONLY = new Set(['s', 'go', 'sync']);
const RELAYED = new Set(['p', ...HOST_ONLY]);

const headers = { 'access-control-allow-origin': '*', 'cache-control': 'no-store' };
const json = (body, status = 200) => Response.json(body, { status, headers });

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === '/new') {
      const ip = request.headers.get('cf-connecting-ip') || 'local';
      if (env.NEW_ROOMS && !(await env.NEW_ROOMS.limit({ key: ip })).success) return json({ error: 'slow down' }, 429);
      for (let i = 0; i < 6; i++) {
        const code = [...crypto.getRandomValues(new Uint8Array(4))].map((n) => LETTERS[n % LETTERS.length]).join('');
        if (await env.ROOMS.getByName(code).reserve()) return json({ code });
      }
      return json({ error: 'no free code' }, 503);
    }
    const code = pathname.match(/^\/room\/([A-Z]{4})$/)?.[1];
    if (code && request.headers.get('upgrade') === 'websocket') return env.ROOMS.getByName(code).fetch(request);
    return json({ ok: true });
  },
};

export class Room extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.seen = new Map(); // player id -> last message time
    this.rate = new Map(); // player id -> [second, count]
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong'));
  }

  async reserve() {
    if (await this.ctx.storage.get('open')) return false;
    await this.ctx.storage.put('open', true);
    await this.ctx.storage.setAlarm(Date.now() + EMPTY_ROOM_MS);
    return true;
  }

  async alarm() {
    if (this.players().length) return;
    await this.ctx.storage.deleteAll();
  }

  // Sockets keep their player data attached, so it survives hibernation.
  players(except) {
    return this.ctx.getWebSockets()
      .filter((ws) => ws !== except && ws.readyState === 1)
      .map((ws) => ({ ws, ...ws.deserializeAttachment() }))
      .filter((p) => p.id)
      .sort((a, b) => a.id - b.id);
  }

  async fetch(request) {
    const { 0: client, 1: server } = new WebSocketPair();
    const refuse = (code, reason) => {
      server.accept();
      server.close(code, reason);
      return new Response(null, { status: 101, webSocket: client });
    };
    if (!(await this.ctx.storage.get('open'))) return refuse(4004, 'no such room');
    const players = this.players();
    if (players.length >= MAX_PLAYERS) return refuse(4003, 'room is full');

    const id = [1, 2, 3, 4].find((n) => !players.some((p) => p.id === n));
    const name = Math.min(NAMES - 1, Math.max(0, Number(new URL(request.url).searchParams.get('n')) | 0));
    const hosting = !players.some((p) => p.host);
    this.ctx.acceptWebSocket(server);
    server.serializeAttachment({ id, name, away: false, host: hosting });
    this.seen.set(id, Date.now());
    const all = this.players();
    this.send(server, { t: 'hi', id, host: all.find((p) => p.host)?.id, peers: all.filter((p) => p.id !== id).map(({ id, name, away }) => ({ id, name, away })) });
    this.broadcast({ t: 'join', id, name }, server);
    return new Response(null, { status: 101, webSocket: client });
  }

  send(ws, message) {
    try { ws.send(typeof message === 'string' ? message : JSON.stringify(message)); } catch {}
  }

  broadcast(message, except) {
    const text = JSON.stringify(message);
    for (const p of this.players(except)) this.send(p.ws, text);
  }

  update(ws, change) {
    ws.serializeAttachment({ ...ws.deserializeAttachment(), ...change });
  }

  // Keep the current host while it is present; otherwise pick the first active player.
  elect(except) {
    const players = this.players(except);
    const current = players.find((p) => p.host);
    if (!players.length || (current && !current.away)) return;
    const next = players.find((p) => !p.away) || current || players[0];
    if (next.id === current?.id) return;
    if (current) this.update(current.ws, { host: false });
    this.update(next.ws, { host: true });
    this.broadcast({ t: 'host', id: next.id }, except);
  }

  webSocketMessage(ws, data) {
    if (typeof data !== 'string' || data.length > MAX_BYTES) return ws.close(1009, 'too big');
    const me = ws.deserializeAttachment();
    const now = Date.now();
    const second = Math.floor(now / 1000);
    const rate = this.rate.get(me.id);
    if (rate?.[0] === second) { if (++rate[1] > MAX_PER_SECOND) return; } else this.rate.set(me.id, [second, 1]);
    this.seen.set(me.id, now);

    let m;
    try { m = JSON.parse(data); } catch { return; }
    if (!m || typeof m !== 'object') return;

    if (m.t === 'away') {
      const away = !!m.v;
      if (away === me.away) return;
      this.update(ws, { away });
      this.broadcast({ t: 'away', id: me.id, v: away }, ws);
      this.elect();
      return;
    }
    if (m.t === 'silent') {
      // Players report a frozen host; trust it only if the server has not heard from the host either.
      const host = this.players().find((p) => p.host);
      if (host && !host.away && now - (this.seen.get(host.id) || 0) > SILENT_MS) {
        this.update(host.ws, { away: 'silent' });
        this.broadcast({ t: 'away', id: host.id, v: true });
        this.elect();
      }
      return;
    }
    if (me.away === 'silent') {
      // It was only slow or frozen, and is talking again.
      this.update(ws, { away: false });
      this.broadcast({ t: 'away', id: me.id, v: false }, ws);
    }
    if (!RELAYED.has(m.t) || (HOST_ONLY.has(m.t) && !me.host)) return;
    m.f = me.id;
    if (m.to) {
      const target = this.players().find((p) => p.id === m.to);
      if (target) this.send(target.ws, m);
    } else this.broadcast(m, ws);
  }

  async leave(ws) {
    const me = ws.deserializeAttachment();
    if (!me?.id) return;
    this.update(ws, { id: 0, host: false });
    this.seen.delete(me.id);
    this.rate.delete(me.id);
    this.broadcast({ t: 'left', id: me.id }, ws);
    this.elect(ws);
    if (!this.players(ws).length) await this.ctx.storage.setAlarm(Date.now() + EMPTY_ROOM_MS);
  }

  async webSocketClose(ws) {
    try { ws.close(1000, 'bye'); } catch {} // answer the closing handshake, or the player waits forever
    await this.leave(ws);
  }
  async webSocketError(ws) { await this.leave(ws); }
}
