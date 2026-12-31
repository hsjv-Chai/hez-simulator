import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { serve } from '../../tools/server.mjs'

const root = fileURLToPath(new URL('../dist/', import.meta.url))
test('campus requests negotiate precompression and cannot serve the workspace', async (t) => {
  const run = await serve(0, root)
  t.after(run.close)
  const get = (name, headers = {}, method = 'GET') => fetch(run.url + name, { headers, method })
  const response = await get('?view=lake')
  const html = await response.text()
  const base = html.match(/href="\.\/(plaza-[\da-f]{12}\/)cover\.webp/)[1]
  assert.equal(response.headers.get('cache-control'), 'no-cache')
  const etags = new Set()
  for (const [input, expected] of [
    ['br, gzip', 'br'],
    ['gzip, deflate', 'gzip'],
    ['br;q=0.3, gzip;q=0.8', 'gzip'],
    ['gzip; q=0, br; q=0', 'identity'],
    ['identity', 'identity'],
  ]) {
    const headers = { 'accept-encoding': input }
    const path = base + 'core.glb'
    const r = await get(path, headers)
    const tag = r.headers.get('etag')
    etags.add(tag)
    assert.equal(r.status, 200)
    assert.equal(r.headers.get('content-encoding') || 'identity', expected)
    assert.equal(r.headers.get('content-type'), 'model/gltf-binary')
    assert.match(r.headers.get('cache-control'), /immutable/)
    assert.equal(r.headers.get('vary'), 'Accept-Encoding')
    if (expected !== 'identity') assert.ok(Number(r.headers.get('content-length')) < 1450000)
    assert.ok(readFileSync(root + path).equals(Buffer.from(await r.arrayBuffer())))
    assert.equal((await get(path, { ...headers, 'if-none-match': tag })).status, 304)
  }
  assert.equal(etags.size, 3)
  const picture = await get(base + 'plan.webp', { 'accept-encoding': 'br, gzip' }, 'HEAD')
  assert.equal(picture.headers.get('content-type'), 'image/webp')
  assert.equal(picture.headers.get('content-encoding'), null)
  assert.equal((await get('', {}, 'POST')).status, 405)
  for (const path of [
    'package.json',
    'Campus-Interior/scene.blend',
    '.git/config',
    'src/app.js',
    'campus/assets/core.glb',
    base + 'core.glb.br',
    base + 'core.glb.gz',
    base + 'room-aquatic.glb',
    base + 'walk-swim.json',
    base + 'pano/swim/preview.webp',
    base + 'pano/spring/preview.webp',
    base + 'ready.txt',
    'tools/render.py',
    'tools/server.mjs',
    'campus/index.html',
    'dist/index.html',
  ])
    assert.equal((await get(path)).status, 404, path)
})
