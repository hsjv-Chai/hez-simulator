import { launch } from '../../test/launch.mjs'
import { fileURLToPath } from 'node:url'
import { mkdirSync } from 'node:fs'
export const dist = fileURLToPath(new URL('../dist/', import.meta.url))
export const output = fileURLToPath(new URL('../../../.test/campus/qa/', import.meta.url))
mkdirSync(output, { recursive: true })
export const engine = process.argv.includes('--webkit') ? 'webkit' : 'chromium'
export const open = () => launch(engine, dist)

export function watch(page) {
  const errors = [],
    requests = []
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  page.on('pageerror', (e) => errors.push(e.stack || e.message))
  page.on('response', (r) => {
    requests.push(r.url().split('/').at(-1))
    if (r.status() >= 400) errors.push(r.url() + ' ' + r.status())
  })
  return { errors, requests }
}
export async function checkpoint(page) {
  await page.waitForFunction(
    () => document.body.dataset.mode !== 'loading' && document.body.dataset.ready === 'true',
  )
  await page.waitForTimeout(760)
  await page.waitForFunction(
    () => {
      const s = JSON.parse(document.querySelector('#tour').dataset.stream || 'null')
      return s && !s.pending && !s.waiting
    },
    null,
    { timeout: 15000 },
  )
  await page.waitForTimeout(140)
}
