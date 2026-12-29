// Room server for "Lá, tralalá, tralaleló".
// One Durable Object per room. It never simulates the game: it only knows who is
// in the room, who hosts it, and relays small JSON messages between players.
import { DurableObject } from 'cloudflare:workers';

const MAX_PLAYERS = 4;
const MAX_BYTES = 24 * 1024;
const MAX_PER_SECOND = 60;
const FLOOD_PER_SECOND = 200;
const SILENT_MS = 5000; // the game pings every 3 s
const GONE_MS = 15 * 1000;
const GONE_AWAY_MS = 5 * 60 * 1000; // hidden tabs do not ping
const TAKEOVER_MS = 20 * 1000; // how long a newcomer waits for an absent host to hand over the match
const EMPTY_ROOM_MS = 10 * 60 * 1000;
const NAMES = 12; // only older copies of the game still send this number; typed names travel inside the relayed messages and each game cleans the ones it receives
const LETTERS = 'BCDFGJKLMNPRSTVXZ'; // no vowels, so codes never spell a word
const HOST_ONLY = new Set(['s', 'go', 'sync']);
const RELAYED = new Set(['p', ...HOST_ONLY]);

// The ranking: one line per player, whoever finished first by time, then whoever got farthest
const WAVES = 16;
const TOP = 50;
const KEEP = 5000;
const WAVE_SECONDS = 8; // no wave can be cleared faster, so a shorter time is made up
const MAX_SECONDS = 24 * 3600;
// the same cleaning the game does (cleanNick in index.html)
const RUDE=/porra|caralh|merda|bosta|bucet|viad[oa]|fuck|shit|bitch|nigg|cuzao|cuzin|piroca|arromb|estupr|hitler|nazis/,RUDEW=/(^| )(cus?|pau|put[ao]s?|rola|penis|foda|foder|nazi)( |$)/;
const cleanName = (v) => {
  const n = String(v ?? '').slice(0, 60).normalize('NFC').replace(/[^\p{L}\p{M}\p{N} ]/gu, '').replace(/\p{M}/gu, '').replace(/\s+/g, ' ').trim().slice(0, 12).trim();
  const flat = n.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/0/g, 'o').replace(/1/g, 'i').replace(/3/g, 'e').replace(/4/g, 'a');
  return n.replace(/\D/g, '').length > 4 || RUDE.test(flat.replace(/ /g, '')) || RUDEW.test(flat) ? '' : n;
};
const cleanResult = (r) => {
  const wave = r?.wave, secs = Math.round(r?.secs * 10) / 10, won = r?.won === true ? 1 : 0;
  if (!Number.isInteger(wave) || wave < 2 || wave > WAVES || (won && wave !== WAVES)) return null;
  if (!(secs >= (wave - 1 + won) * WAVE_SECONDS && secs <= MAX_SECONDS)) return null;
  return { wave, secs, won, crew: Math.min(MAX_PLAYERS, Math.max(1, r.crew | 0)) };
};

const headers = { 'access-control-allow-origin': '*', 'cache-control': 'no-store' };
const LOCAL = new Set(['127.0.0.1', '::1', 'local']); // only possible in local development
const allowed = async (limiter, request) => {
  const ip = request.headers.get('cf-connecting-ip') || 'local';
  return !limiter || LOCAL.has(ip) || (await limiter.limit({ key: ip })).success;
};
const json = (body, status = 200) => Response.json(body, { status, headers });

export default {
  async fetch(request, env) {
    const { pathname } = new URL(request.url);
    if (pathname === '/new') {
      if (!(await allowed(env.NEW_ROOMS, request))) return json({ error: 'slow down' }, 429);
      for (let i = 0; i < 6; i++) {
        const code = [...crypto.getRandomValues(new Uint8Array(4))].map((n) => LETTERS[n % LETTERS.length]).join('');
        if (await env.ROOMS.getByName(code).reserve()) return json({ code });
      }
      return json({ error: 'no free code' }, 503);
    }
    if (pathname === '/rank' && request.method === 'POST') {
      if (!(await allowed(env.RANKS, request))) return json({ error: 'slow down' }, 429);
      const text = await request.text();
      let m;
      try { m = text.length < 1000 && JSON.parse(text); } catch {}
      // the id is a secret only that player's browser knows: it never goes into an address or an answer
      if (!m || typeof m.id !== 'string' || !/^[\w-]{16,40}$/.test(m.id)) return json({ error: 'bad request' }, 400);
      return json(await env.BOARD.getByName('world').visit({ id: m.id, name: cleanName(m.name), drop: m.drop === true, result: cleanResult(m.result) }));
    }
    const code = pathname.match(/^\/room\/([A-Z]{4})$/)?.[1];
    if (code && request.headers.get('upgrade') === 'websocket') {
      if (!(await allowed(env.JOINS, request))) return json({ error: 'slow down' }, 429);
      return env.ROOMS.getByName(code).fetch(request);
    }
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
    await this.sweep();
    if (this.waiting()) {
      // Nobody handed the match over: let the people who are here run the room.
      for (const p of this.players()) if (!p.away) this.update(p.ws, { in: true });
      this.elect();
    }
    // Occupied: look again later, in case a socket vanishes without a close event.
    if (this.players().length) await this.ctx.storage.setAlarm(Date.now() + EMPTY_ROOM_MS);
    else await this.ctx.storage.deleteAll();
  }

  // Sockets keep their player data attached, so it survives hibernation.
  players(except) {
    return this.ctx.getWebSockets()
      .filter((ws) => ws !== except && ws.readyState === 1)
      .map((ws) => ({ ws, ...ws.deserializeAttachment() }))
      .filter((p) => p.id)
      .sort((a, b) => a.id - b.id);
  }

  // Last sign of life: a message, an auto-answered ping, or joining. Works after hibernation too.
  lastSeen(p) {
    return Math.max(this.seen.get(p.id) || 0, this.ctx.getWebSocketAutoResponseTimestamp(p.ws)?.getTime() || 0, p.at || 0);
  }

  // Closing only starts a handshake the other side may never answer, so free the place right away.
  async kick(ws, code, reason) {
    try { ws.close(code, reason); } catch {}
    await this.leave(ws);
  }

  async sweep() {
    this.swept = Date.now();
    for (const p of this.players()) {
      if (this.swept - this.lastSeen(p) > (p.away === true ? GONE_AWAY_MS : GONE_MS)) await this.kick(p.ws, 4000, 'gone');
    }
  }

  async fetch(request) {
    const { 0: client, 1: server } = new WebSocketPair();
    const refuse = (code, reason) => {
      server.accept();
      server.close(code, reason);
      return new Response(null, { status: 101, webSocket: client });
    };
    if (!(await this.ctx.storage.get('open'))) return refuse(4004, 'no such room');
    await this.sweep();
    const players = this.players();
    if (players.length >= MAX_PLAYERS) return refuse(4003, 'room is full');

    const id = [1, 2, 3, 4].find((n) => !players.some((p) => p.id === n));
    const query = new URL(request.url).searchParams;
    const name = Math.min(NAMES - 1, Math.max(0, Number(query.get('n')) | 0));
    const hosting = !players.some((p) => p.host);
    this.ctx.acceptWebSocket(server);
    server.serializeAttachment({ id, name, away: false, host: hosting, at: Date.now(), in: query.get('in') === '1' }); // in: reconnecting mid-match
    this.seen.set(id, Date.now());
    const all = this.players();
    this.send(server, { t: 'hi', id, host: all.find((p) => p.host)?.id, peers: all.filter((p) => p.id !== id).map(({ id, name, away }) => ({ id, name, away })) });
    this.broadcast({ t: 'join', id, name }, server);
    this.elect(); // the host may be away: someone who is here should run the game
    if (this.waiting()) await this.ctx.storage.setAlarm(Date.now() + TAKEOVER_MS);
    return new Response(null, { status: 101, webSocket: client });
  }

  send(ws, message) {
    try { ws.send(typeof message === 'string' ? message : JSON.stringify(message)); } catch {}
  }

  broadcast(message, except) {
    const text = JSON.stringify(message);
    for (const p of this.players(except)) this.send(p.ws, text);
  }

  // Someone is here, but the host is away and nobody present has the match.
  waiting() {
    const players = this.players();
    return !!players.find((p) => p.host)?.away && players.some((p) => !p.away);
  }

  update(ws, change) {
    ws.serializeAttachment({ ...ws.deserializeAttachment(), ...change });
  }

  // Keep the current host while it is present; otherwise pick the first active player.
  // During a match only players who already have it (`in`) can host: a newcomer would restart it.
  elect(except) {
    const everyone = this.players(except);
    const players = everyone.some((p) => p.in) ? everyone.filter((p) => p.in) : everyone;
    const current = players.find((p) => p.host);
    if (!players.length || (current && !current.away)) return;
    const next = players.find((p) => !p.away) || current || players[0];
    if (next.id === current?.id) return;
    if (current) this.update(current.ws, { host: false });
    this.update(next.ws, { host: true });
    this.broadcast({ t: 'host', id: next.id }, except);
  }

  async webSocketMessage(ws, data) {
    const me = ws.deserializeAttachment();
    if (!me?.id) return;
    if (typeof data !== 'string' || data.length > MAX_BYTES) return this.kick(ws, 1009, 'too big');
    const now = Date.now();
    const second = Math.floor(now / 1000);
    const rate = this.rate.get(me.id);
    if (rate?.[0] === second) {
      if (++rate[1] > FLOOD_PER_SECOND) return this.kick(ws, 1008, 'flood');
      if (rate[1] > MAX_PER_SECOND) return;
    } else this.rate.set(me.id, [second, 1]);
    this.seen.set(me.id, now);
    if (now - (this.swept || 0) > 5000) await this.sweep();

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
      if (host && !host.away && now - this.lastSeen(host) > SILENT_MS) {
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
    if (!RELAYED.has(m.t)) return;
    if (me.host && HOST_ONLY.has(m.t) && !me.in) {
      this.update(ws, { in: true });
      me.in = true;
    }
    // A host that has just been replaced may still have to hand the match to a newcomer.
    if (m.t === 'sync' ? !(me.in && m.to) : HOST_ONLY.has(m.t) && !me.host) return;
    if (m.t === 'go') for (const p of this.players()) this.update(p.ws, { in: true });
    m.f = me.id;
    if (m.to) {
      const target = this.players().find((p) => p.id === m.to);
      if (!target) return;
      this.send(target.ws, m);
      if (m.t === 'sync' && !target.in) {
        this.update(target.ws, { in: true });
        this.elect();
      }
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

const ORDER = 'won DESC, wave DESC, secs ASC, at ASC';

export class Board extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sql = ctx.storage.sql;
    this.sql.exec('CREATE TABLE IF NOT EXISTS best (id TEXT PRIMARY KEY, name TEXT NOT NULL, won INTEGER NOT NULL, wave INTEGER NOT NULL, secs REAL NOT NULL, crew INTEGER NOT NULL, at INTEGER NOT NULL)');
  }

  // Look at the ranking and, on the same visit, leave a result, a new name, or the ranking itself
  visit({ id, name, drop, result }) {
    if (drop) this.sql.exec('DELETE FROM best WHERE id = ?', id);
    else if (name) {
      this.sql.exec('UPDATE best SET name = ? WHERE id = ?', name, id);
      if (result) {
        const { won, wave, secs, crew } = result;
        this.sql.exec(`INSERT INTO best VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT (id) DO UPDATE SET won = excluded.won, wave = excluded.wave, secs = excluded.secs, crew = excluded.crew, at = excluded.at
          WHERE (excluded.won, excluded.wave, -excluded.secs) > (won, wave, -secs)`, id, name, won, wave, secs, crew, Date.now());
        if (this.sql.exec('SELECT count(*) AS n FROM best').one().n > KEEP) this.sql.exec(`DELETE FROM best WHERE id IN (SELECT id FROM best ORDER BY ${ORDER} LIMIT -1 OFFSET ${KEEP})`);
      }
    }
    const row = ({ id: who, name, won, wave, secs, crew }, place) => ({ place, name, won: !!won, wave, secs, crew, me: who === id });
    const top = this.sql.exec(`SELECT * FROM best ORDER BY ${ORDER} LIMIT ${TOP}`).toArray().map((q, i) => row(q, i + 1));
    const mine = this.sql.exec(`SELECT * FROM (SELECT *, row_number() OVER (ORDER BY ${ORDER}) AS place FROM best) WHERE id = ?`, id).toArray()[0];
    return { top, me: mine ? row(mine, mine.place) : null };
  }
}
