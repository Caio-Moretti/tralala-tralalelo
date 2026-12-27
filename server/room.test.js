// Needs the local server: npm run dev
import test from 'node:test';
import assert from 'node:assert/strict';

const BASE = process.env.SERVER || 'http://127.0.0.1:8787';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const LAG = process.env.SERVER ? 800 : 0; // a deployed server is a real network away
const wait = (ms) => sleep(ms + LAG);
const newRoom = async () => (await (await fetch(BASE + '/new')).json()).code;

async function join(code, name = 0, extra = '') {
  const ws = new WebSocket(`${BASE.replace('http', 'ws')}/room/${code}?n=${name}${extra}`);
  const p = { ws, got: [], send: (m) => ws.send(JSON.stringify(m)), last: (t) => p.got.filter((m) => m.t === t).at(-1) };
  p.closed = new Promise((r) => { ws.onclose = (e) => { p.done = true; r(e.code); }; });
  ws.onmessage = (e) => p.got.push(JSON.parse(e.data));
  await Promise.race([p.closed, (async () => { while (!p.done && !p.last('hi')) await sleep(10); })()]);
  return p;
}

test('unknown room is refused', async () => {
  assert.equal(await (await join('ZZZZ')).closed, 4004);
});

test('first player hosts, fifth is refused, ids are unique', async () => {
  const code = await newRoom();
  const all = [];
  for (let i = 0; i < 4; i++) all.push(await join(code, i));
  assert.deepEqual(all.map((p) => p.last('hi').id), [1, 2, 3, 4]);
  assert.ok(all.every((p) => p.last('hi').host === 1));
  assert.deepEqual(all[3].last('hi').peers.map((p) => p.name), [0, 1, 2]);
  assert.equal(await (await join(code)).closed, 4003);
  all.forEach((p) => p.ws.close());
});

test('relay: everyone hears players, only the host can send the world', async () => {
  const code = await newRoom();
  const [a, b, c] = [await join(code), await join(code), await join(code)];
  b.send({ t: 'p', v: 7 });
  b.send({ t: 's', v: 'fake' });
  a.send({ t: 's', v: 'real' });
  a.send({ t: 'sync', to: 3, v: 1 });
  await wait(150);
  assert.deepEqual([a.last('p'), c.last('p')], [{ t: 'p', v: 7, f: 2 }, { t: 'p', v: 7, f: 2 }]);
  assert.equal(b.last('p'), undefined);
  assert.deepEqual(c.got.filter((m) => m.t === 's').map((m) => m.v), ['real']);
  assert.ok(c.last('sync') && !b.last('sync'));
  [a, b, c].forEach((p) => p.ws.close());
});

test('host moves when the host leaves or goes away, and a freed place can be used', async () => {
  const code = await newRoom();
  const [a, b, c] = [await join(code), await join(code), await join(code)];
  a.send({ t: 'away', v: true });
  await wait(120);
  assert.equal(c.last('host').id, 2);
  b.ws.close();
  await wait(200);
  assert.equal(c.last('left').id, 2);
  assert.equal(c.last('host').id, 3);
  const d = await join(code);
  assert.deepEqual([d.last('hi').id, d.last('hi').host], [2, 3]);
  [a, c, d].forEach((p) => p.ws.close());
});

test('a silent host is replaced only after the server also stops hearing from it, and a pinging one is kept', async () => {
  const code = await newRoom();
  const [a, b] = [await join(code), await join(code)];
  const kept = await newRoom();
  const [c, d] = [await join(kept), await join(kept)];
  const ping = setInterval(() => c.ws.send('ping'), 1000);
  c.ws.onmessage = null;
  b.send({ t: 'silent' });
  await wait(100);
  assert.equal(b.last('host'), undefined);
  await wait(5200);
  b.send({ t: 'silent' });
  d.send({ t: 'silent' });
  await wait(150);
  clearInterval(ping);
  assert.equal(d.last('host'), undefined);
  [c, d].forEach((p) => p.ws.close());
  assert.equal(b.last('host').id, 2);
  [a, b].forEach((p) => p.ws.close());
});

test('garbage and floods do not break the room', async () => {
  const code = await newRoom();
  const [a, b] = [await join(code), await join(code)];
  a.ws.send('not json'); a.ws.send('null'); a.send({ t: 'nope' });
  for (let i = 0; i < 150; i++) a.send({ t: 'p', i });
  await wait(300);
  const n = b.got.filter((m) => m.t === 'p').length;
  assert.ok(n > 0 && n <= 120, `relayed ${n}`);
  a.ws.send('x'.repeat(30000));
  assert.equal(await a.closed, 1009);
  b.ws.close();
});

test('a flooder is disconnected and the room gets a new host', async () => {
  const code = await newRoom();
  const [a, b] = [await join(code), await join(code)];
  for (let i = 0; i < 1000; i++) a.send({ t: 'p', i });
  assert.equal(await a.closed, 1008);
  await wait(100);
  assert.equal(b.last('host').id, 2);
  b.ws.close();
});

test('someone who joins while the host is away becomes the host', async () => {
  const code = await newRoom();
  const a = await join(code);
  a.send({ t: 'away', v: true });
  await wait(80);
  const b = await join(code);
  await wait(80);
  assert.equal(b.last('host').id, 2);
  [a, b].forEach((p) => p.ws.close());
});

test('during a match a newcomer hosts only after receiving it', async () => {
  const code = await newRoom();
  const a = await join(code);
  a.send({ t: 'go', l: [] });
  a.send({ t: 'away', v: true });
  await wait(80);
  const b = await join(code);
  await wait(80);
  assert.equal(b.last('host'), undefined);
  b.send({ t: 'sync', to: 1, w: 9 });
  a.send({ t: 'sync', to: 2, w: 6 });
  await wait(80);
  assert.equal(a.last('sync'), undefined);
  assert.equal(b.last('sync').w, 6);
  assert.equal(b.last('host').id, 2);
  [a, b].forEach((p) => p.ws.close());
});

test('a host that reconnects mid-match hosts again even if its old connection lingers', async () => {
  const code = await newRoom();
  const a = await join(code);
  a.send({ t: 'go', l: [] });
  a.send({ t: 'away', v: true });
  await wait(80);
  const b = await join(code, 0, '&in=1');
  await wait(80);
  assert.equal(b.last('host').id, 2);
  [a, b].forEach((p) => p.ws.close());
});

test('a newcomer takes over when the absent host never hands over, and can still receive the match', async () => {
  const code = await newRoom();
  const a = await join(code);
  a.send({ t: 'go', l: [] });
  a.send({ t: 'away', v: true });
  await wait(80);
  const b = await join(code);
  const ping = setInterval(() => b.ws.send('ping'), 3000);
  const parse = b.ws.onmessage;
  b.ws.onmessage = (e) => e.data !== 'pong' && parse(e);
  await wait(21000);
  clearInterval(ping);
  assert.equal(b.last('host').id, 2);
  a.send({ t: 'sync', to: 2, w: 6 });
  await wait(80);
  assert.equal(b.last('sync').w, 6);
  [a, b].forEach((p) => p.ws.close());
});

test('dead connections give their place back', async () => {
  const code = await newRoom();
  const dead = [];
  for (let i = 0; i < 4; i++) dead.push(await join(code));
  await wait(15500);
  const e = await join(code);
  assert.equal(e.last('hi')?.id, 1);
  assert.equal(e.last('hi').peers.length, 0);
  e.ws.close();
});
