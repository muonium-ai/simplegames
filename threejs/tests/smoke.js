import { browserTest } from './browser.js'
import assert from 'node:assert/strict'
import { mkdir } from 'node:fs/promises'
await mkdir('test-results', { recursive: true })
await browserTest(async (page, url) => {
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
  await page.goto(url)
  await page.waitForSelector('article')
  await page.evaluate(() => Promise.all([...document.images].map((img) => img.decode())))
  const ids = await page.locator('article a').evaluateAll((links) => links.map((a) => a.hash.slice(1)))
  assert.equal(ids.length, 26)
  await page.screenshot({ path: 'test-results/library.png' })
  await page.locator('.favorite').first().click()
  await page.locator('#saved').click()
  assert.equal(await page.locator('article').count(), 1)
  await page.locator('#saved').click()
  await page.fill('#search', 'maze')
  assert.equal(await page.locator('article').count(), 2)
  await page.fill('#search', '')
  for (const id of ids) {
    await page.locator('a[href="#' + id + '"]').click()
    await page.waitForSelector('#mount canvas')
    await page.waitForFunction(() => location.hash.includes('?seed='))
    await page.evaluate(
      () => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))),
    )
    if (id === 'chess-autoplay') {
      await page.waitForFunction(() => Number(document.querySelector('#score').textContent) > 0)
    }
    if (id === 'slidergame') {
      await page.keyboard.press('h')
      assert.equal(await page.textContent('#score'), '1')
      await page.keyboard.press('p')
      await page.keyboard.press('h')
      assert.equal(await page.textContent('#score'), '1')
      await page.keyboard.press('p')
      await page.locator('#reset').click()
      assert.equal(await page.textContent('#score'), '0')
    }
    if (await page.locator('#overlay button').isVisible()) await page.locator('#overlay button').click()
    if (await page.locator('#auto').isVisible()) await page.locator('#auto').click()
    const c = page.locator('canvas')
    await c.click({ force: true })
    await page.keyboard.press('ArrowRight')
    await page.waitForTimeout(70)
    const colors = await c.evaluate((c) => {
      const copy = document.createElement('canvas')
      copy.width = 96
      copy.height = 72
      const ctx = copy.getContext('2d')
      ctx.drawImage(c, 0, 0, 96, 72)
      return new Set(new Uint32Array(ctx.getImageData(0, 0, 96, 72).data.buffer)).size
    })
    await page.screenshot({ path: 'test-results/' + id + '.png' })
    assert.ok(colors > 2, id + ' empty canvas')
    assert.deepEqual(errors, [])
    await page.locator('#reset').click()
    await page.locator('#tools a').click()
    await page.waitForSelector('article')
    console.log('OK', id)
  }
  await page.setViewportSize({ width: 390, height: 844 })
  await page.screenshot({ path: 'test-results/mobile.png' })
  for (const id of ids) {
    await page.goto(url + '#' + id)
    await page.waitForSelector('#mount canvas')
    await page.waitForFunction(() => location.hash.includes('?seed='))
    assert.ok(
      await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      id + ' overflows mobile view',
    )
    if (id === '2048') await page.screenshot({ path: 'test-results/mobile-game.png' })
  }
  assert.deepEqual(errors, [])
  console.log('Mobile layout OK')
})
