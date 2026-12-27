import { chromium, webkit } from 'playwright-core'
import { existsSync, readdirSync, mkdirSync } from 'node:fs'
import { homedir } from 'node:os'
import { fileURLToPath } from 'node:url'
import { serve } from '../tools/server.mjs'
export const out = fileURLToPath(new URL('../../.test/plaza/qa/', import.meta.url))
mkdirSync(out, { recursive: true })
const cache = homedir() + '/Library/Caches/ms-playwright/'
const cached = (prefix) =>
  existsSync(cache)
    ? readdirSync(cache)
        .filter((name) => name.startsWith(prefix + '-'))
        .sort()
        .reverse()
    : []
const shell =
  process.platform === 'darwin'
    ? cached('chromium_headless_shell').map(
        (name) => cache + name + '/chrome-headless-shell-mac-arm64/chrome-headless-shell',
      )
    : []
const executable = [
  process.env.CHROMIUM,
  ...shell,
  chromium.executablePath(),
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/chromium',
  '/usr/bin/google-chrome',
].find((p) => p && existsSync(p))
const wk = [
  process.env.WEBKIT,
  webkit.executablePath(),
  ...cached('webkit').map((name) => cache + name + '/pw_run.sh'),
].find((p) => p && existsSync(p))
export async function launch(engine = 'chromium', directory) {
  const server = await serve(0, directory)
  try {
    const browser =
      engine === 'webkit'
        ? await webkit.launch({ executablePath: wk, headless: true })
        : await chromium.launch({
            executablePath: executable,
            headless: true,
            args: [
              '--disable-background-networking',
              '--no-first-run',
              '--enable-webgl',
              ...(process.env.SOFTWARE
                ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']
                : process.platform === 'darwin'
                  ? ['--use-angle=metal']
                  : []),
            ],
          })
    return {
      browser,
      url: server.url,
      async close() {
        await browser.close()
        server.close()
      },
    }
  } catch (e) {
    server.close()
    throw e
  }
}
