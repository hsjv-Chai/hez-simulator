import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { serve } from '../tools/server.mjs'

test('the loopback preview only serves the visitor build and negotiates Brotli and cache reuse', async (t) => {
  const preview = await serve()
  t.after(preview.close)
  const get = (path, headers = {}, method = 'GET') => fetch(preview.url + path, { headers, method })
  assert.equal(new URL(preview.url).hostname, '127.0.0.1')
  const entry = await get('')
  const html = await entry.text()
  assert.equal(entry.status, 200)
  assert.equal(entry.headers.get('cache-control'), 'no-cache')
  assert.doesNotMatch(html, /__(?:STYLE|BUNDLE|ASSETS)__/)
  const prefix = html.match(/\.\/(plaza-[a-f\d]{12}\/)cover\.webp/)[1]
  const url = prefix + 'plaza.glb'
  const original = readFileSync(new URL('../assets/plaza.glb', import.meta.url))
  for (const [encoding, compressed] of [
    ['identity', false],
    ['gzip, br', true],
    ['br;q=0', false],
  ]) {
    const headers = { 'accept-encoding': encoding }
    const response = await get(url, headers)
    assert.equal(response.status, 200)
    assert.equal(response.headers.get('content-type'), 'model/gltf-binary')
    assert.equal(response.headers.get('content-encoding'), compressed ? 'br' : null)
    assert.match(response.headers.get('cache-control'), /immutable/)
    assert.equal(response.headers.get('vary'), 'Accept-Encoding')
    assert.equal(Number(response.headers.get('content-length')) < original.length, compressed)
    assert.deepEqual(Buffer.from(await response.arrayBuffer()), original)
    const tag = response.headers.get('etag')
    assert.ok(tag)
    assert.equal((await get(url, { ...headers, 'if-none-match': tag })).status, 304)
  }
  for (const path of [
    '.git/config',
    'campus-viewer/index.html',
    'Campus-LeafCards/demo/campus.html',
    'package.json',
    'tools/server.mjs',
    'src/app.js',
    'dist/index.html',
    'plaza.glb',
    prefix + 'campus.glb',
    prefix + 'ready.txt',
    prefix + 'pano/garden/preview.webp',
    prefix + '%2e%2e%2f.git%2fconfig',
  ]) {
    assert.equal((await get(path)).status, 404, path)
  }
  assert.equal((await get('', {}, 'POST')).status, 405)
  assert.equal((await get(prefix + 'pano/spring/0-1.webp', {}, 'HEAD')).status, 200)
})
