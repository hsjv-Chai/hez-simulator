// Loopback only. Only the self-contained build is addressable, never the source workspace.
import http from 'node:http'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { readFile, realpath, stat } from 'node:fs/promises'
import { extname, sep } from 'node:path'
const root = fileURLToPath(new URL('../dist/', import.meta.url))
const mime = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.glb': 'model/gltf-binary',
  '.webp': 'image/webp',
  '.json': 'application/json',
  '.txt': 'text/plain; charset=utf-8',
}
async function send(req, res, root) {
  res.setHeader('X-Content-Type-Options', 'nosniff')
  res.setHeader('Referrer-Policy', 'no-referrer')
  res.setHeader('Cross-Origin-Resource-Policy', 'same-origin')
  if (!['GET', 'HEAD'].includes(req.method)) return res.writeHead(405).end()
  let name = req.url.split('?', 1)[0]
  if (name === '/') name = '/index.html'
  if (
    !/^\/(?:index\.html|credits\.txt|tour-[a-f0-9]{12}\.js|plaza-[a-f0-9]{12}\/(?:pano\/[a-z]+\/)?[a-z0-9-]+\.(?:webp|glb|json))$/.test(
      name,
    )
  )
    return res.writeHead(404).end()
  const accept = new Map()
  for (const item of (req.headers['accept-encoding'] || '').toLowerCase().split(',')) {
    const [key, q = '1'] = item.trim().split(/\s*;\s*q\s*=\s*/)
    accept.set(key, Number(q))
  }
  try {
    let file, encoding
    if (!/\.(webp|txt)$/.test(name)) {
      const supported = ['br', 'gzip']
        .filter((k) => accept.get(k) > 0)
        .sort((a, b) => accept.get(b) - accept.get(a))
      for (const key of supported) {
        try {
          file = await realpath(root + name + (key === 'br' ? '.br' : '.gz'))
          encoding = key
          break
        } catch (error) {
          if (error.code !== 'ENOENT') throw error
        }
      }
    }
    file ??= await realpath(root + name)
    if (!file.startsWith((await realpath(root)) + sep)) return res.writeHead(404).end()
    const s = await stat(file)
    const etag = '"' + (encoding || 'identity') + '-' + s.size + '-' + Math.trunc(s.mtimeMs) + '"'
    res.setHeader('Vary', 'Accept-Encoding')
    res.setHeader('ETag', etag)
    res.setHeader(
      'Cache-Control',
      name.startsWith('/plaza-') || name.startsWith('/tour-')
        ? 'public, max-age=31536000, immutable'
        : 'no-cache',
    )
    if (req.headers['if-none-match'] === etag) return res.writeHead(304).end()
    res.setHeader('Content-Type', mime[extname(name)])
    if (encoding) res.setHeader('Content-Encoding', encoding)
    res.setHeader('Content-Length', s.size)
    if (req.method === 'HEAD') return res.end()
    res.end(await readFile(file))
  } catch {
    res.writeHead(404).end()
  }
}
export async function serve(port = 0, directory = root) {
  const server = http.createServer((req, res) =>
    send(req, res, directory).catch(() => res.writeHead(500).end()),
  )
  await new Promise((resolve, reject) => server.once('error', reject).listen(port, '127.0.0.1', resolve))
  return {
    url: 'http://127.0.0.1:' + server.address().port + '/',
    close: () => {
      server.close()
      server.closeAllConnections()
    },
  }
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const campus = process.argv.includes('--campus')
  const dir = campus ? fileURLToPath(new URL('../campus/dist/', import.meta.url)) : root
  const { url } = await serve(Number(process.env.PORT || (campus ? 4175 : 4174)), dir)
  console.log(campus ? '全校漫游 · 本机预览' : '校前广场 · 本机预览', url)
  if (process.platform === 'darwin' && process.argv.includes('--open')) {
    const { execFile } = await import('node:child_process')
    execFile('/usr/bin/open', [url], (error) => {
      if (error) console.log('请在浏览器中打开', url)
    })
  }
}
