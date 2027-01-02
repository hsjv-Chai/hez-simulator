// Run against a draft build. Each cover is a frame of the actual optional
// model, seen from its first authored camera, at directory-card aspect.
import { writeFileSync } from 'node:fs'
import { open, watch } from '../test/setup.mjs'
import catalog from '../assets/studies.json' with { type: 'json' }

const run = await open()
try {
  const page = await run.browser.newPage({ viewport: { width: 1190, height: 740 }, reducedMotion: 'reduce' })
  const { errors } = watch(page)
  await page.goto(run.url + '?study=' + catalog[0].id)
  await page.locator('#studyCanvas').waitFor()
  await page.addStyleTag({ content: '#studyCanvas{width:616px;height:392px}' })
  for (const { id } of catalog) {
    await page.locator('[data-study="' + id + '"]').click()
    await page.locator('#studyCanvas[data-rendered="' + id + '"]').waitFor()
    await page.waitForFunction(
      () =>
        document.querySelector('#studyCanvas').dataset.loading === '0' &&
        document.getElementById('studyFinish').getAttribute('aria-pressed') === 'true',
    )
    const webp = await page.evaluate(async () => {
      document.getElementById('studyReset').click()
      await new Promise(requestAnimationFrame)
      const canvas = document.createElement('canvas')
      canvas.width = 231
      canvas.height = 147
      const ctx = canvas.getContext('2d')
      ctx.fillStyle = '#d3e1e6'
      ctx.fillRect(0, 0, canvas.width, canvas.height)
      ctx.imageSmoothingQuality = 'high'
      ctx.drawImage(document.getElementById('studyCanvas'), 0, 0, canvas.width, canvas.height)
      return canvas.toDataURL('image/webp', 0.85)
    })
    if (!webp.startsWith('data:image/webp;base64,') || webp.length < 1250) throw Error(id + ' cover is empty')
    writeFileSync(
      new URL('../assets/study-' + id + '.webp', import.meta.url),
      Buffer.from(webp.split(',')[1], 'base64'),
    )
    console.log(id)
  }
  if (errors.length) throw Error(errors.join('\n'))
} finally {
  await run.close()
}
