import { browserTest } from './browser.js'
import { writeFile } from 'node:fs/promises'
await browserTest(async (page, url) => {
  await page.goto(url + '?render-covers')
  const ids = await page.evaluate(async () => (await import('/src/catalog.js')).games.map((g) => g.id))
  for (const id of ids) {
    const data = await page.evaluate(async (id) => (await import('/src/covers.js')).cover(id), id)
    await writeFile('public/covers/' + id + '.webp', Buffer.from(data.split(',')[1], 'base64'))
  }
  console.log('Rendered', ids.length, 'covers')
})
