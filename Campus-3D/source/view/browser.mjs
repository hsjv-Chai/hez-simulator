import { chromium, webkit } from 'playwright-core'
import { existsSync, readdirSync, mkdirSync } from 'node:fs'
import { homedir, tmpdir } from 'node:os'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
export const dir = process.env.CAMPUS_QA || resolve(tmpdir(), 'hez-3d-tests')
mkdirSync(dir, { recursive: true })
const mac = homedir() + '/Library/Caches/ms-playwright/'
const executable = [
  process.env.CHROMIUM,
  ...(existsSync(mac)
    ? readdirSync(mac)
        .filter((k) => k.startsWith('chromium_headless_shell-'))
        .map((k) => mac + k + '/chrome-headless-shell-mac-arm64/chrome-headless-shell')
    : []),
  chromium.executablePath(),
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/chromium',
  '/usr/bin/google-chrome',
].find((f) => f && existsSync(f))
export async function launch(w = 1420, h = 920, isMobile = false, engine = process.env.ENGINE || 'chromium') {
  const browser =
    engine === 'webkit'
      ? await webkit.launch({ headless: true })
      : await chromium.launch({
          executablePath: executable,
          headless: true,
          args: [
            '--enable-webgl',
            ...(process.env.SOFTWARE
              ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader']
              : process.platform === 'darwin'
                ? ['--use-angle=metal']
                : []),
            '--no-first-run',
            '--disable-background-networking',
          ],
        })
  const page = await browser.newPage({
    viewport: { width: w, height: h },
    offline: true,
    isMobile,
    hasTouch: isMobile,
    deviceScaleFactor: 1,
  })
  const errors = [],
    network = []
  page.on('request', (r) => {
    if (/^https?:/i.test(r.url())) network.push(r.url())
  })
  page.on('pageerror', (e) => {
    errors.push(e.message)
    console.error(e)
  })
  page.on('console', (m) => {
    if (m.type() === 'error') {
      errors.push(m.text())
      console.log(m.text())
    } else if (!m.text().includes('GPU stall')) console.log(m.text().slice(0, 350))
  })
  const open = async (f = '校园模型.html', hash = '') => page.goto(pathToFileURL(resolve(f)).href + hash)
  const shot = async (name, delay = 220) => {
    await page.waitForTimeout(delay)
    await page.screenshot({ path: resolve(dir, name + '.jpg'), quality: 90, timeout: 30000 })
  }
  return { browser, page, errors, network, open, shot }
}
