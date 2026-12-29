// Needs the local server: npm run dev. It writes results, so it never runs against the published one
import test from 'node:test';
import assert from 'node:assert/strict';

const visit = async (body) => {
  const r = await fetch('http://127.0.0.1:8787/rank', { method: 'POST', body: typeof body === 'string' ? body : JSON.stringify(body) });
  return { status: r.status, ...(await r.json()) };
};
const id = () => crypto.randomUUID();

test('finishers by time first, then the farthest wave, then the quickest to it', async () => {
  const [slow, fast, far, near, late] = [id(), id(), id(), id(), id()];
  await visit({ id: near, name: 'Perto', result: { wave: 3, secs: 100 } });
  await visit({ id: slow, name: 'Lento', result: { wave: 16, secs: 3000, won: true } });
  await visit({ id: late, name: 'Tarde', result: { wave: 9, secs: 900 } });
  await visit({ id: far, name: 'Longe', result: { wave: 9, secs: 800 } });
  const r = await visit({ id: fast, name: 'Veloz', result: { wave: 16, secs: 2000, won: true, crew: 3 } });
  const mine = new Map();
  for (const q of [fast, slow, far, late, near]) mine.set(q, (await visit({ id: q })).me.place);
  assert.deepEqual([...mine.values()], [...mine.values()].sort((a, b) => a - b));
  assert.equal(new Set(mine.values()).size, 5);
  assert.deepEqual([r.me.name, r.me.crew, r.me.won], ['Veloz', 3, true]);
  assert.ok(!JSON.stringify(r).includes(slow) && !JSON.stringify(r).includes(fast), 'ids stay secret');
  for (const q of [slow, fast, far, near, late]) await visit({ id: q, drop: true });
});

test('only a better result replaces the old one; a new name does', async () => {
  const me = id();
  await visit({ id: me, name: 'Ana', result: { wave: 5, secs: 300 } });
  assert.equal((await visit({ id: me, name: 'Ana', result: { wave: 4, secs: 100 } })).me.wave, 5);
  assert.equal((await visit({ id: me, name: 'Ana', result: { wave: 5, secs: 400 } })).me.secs, 300);
  assert.equal((await visit({ id: me, name: 'Ana', result: { wave: 5, secs: 250.44 } })).me.secs, 250.4);
  assert.equal((await visit({ id: me, name: 'Bia', result: { wave: 6, secs: 900 } })).me.wave, 6);
  assert.equal((await visit({ id: me, name: 'Caio' })).me.name, 'Caio');
  assert.equal((await visit({ id: me, drop: true })).me, null);
});

test('no name, impossible results and garbage stay out', async () => {
  const me = id();
  for (const [name, result] of [['', { wave: 5, secs: 300 }], ['merda', { wave: 5, secs: 300 }], ['Ana', { wave: 1, secs: 50 }], ['Ana', { wave: 17, secs: 900 }], ['Ana', { wave: 16, secs: 20, won: true }], ['Ana', { wave: 5, secs: 900, won: true }], ['Ana', { wave: 5, secs: null }], ['Ana', { wave: '5', secs: 300 }], ['Ana', null]])
    assert.equal((await visit({ id: me, name, result })).me, null, JSON.stringify([name, result]));
  for (const body of ['', 'null', '[]', '{"id":"x"}', JSON.stringify({ id: me, name: 'x'.repeat(2000) })]) assert.equal((await visit(body)).status, 400);
});
