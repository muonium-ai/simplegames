import { browserTest } from './browser.js'
import { games } from '../src/catalog.js'
import { mkdir } from 'node:fs/promises'
import { execFileSync } from 'node:child_process'
import assert from 'node:assert/strict'
await mkdir('test-results', { recursive: true })
await browserTest(async (page, url) => {
  const ids = process.argv.slice(2)
  const errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    if (m.type() === 'error') {
      errors.push(m.text())
      console.error(m.text())
    }
  })
  for (const id of ids.length ? ids : games.map((g) => g.id)) {
    await page.goto(url + '#' + id)
    await page.waitForFunction(() => location.hash.includes('?seed='))
    if (await page.locator('#overlay button').isVisible()) await page.locator('#overlay button').click()
    if (
      (await page.locator('#auto').isVisible()) &&
      (await page.locator('#auto').getAttribute('aria-pressed')) === 'false'
    )
      await page.locator('#auto').click()
    if (id === '2048') {
      await page.click('#fullscreen')
      await page.click('#screen-tools')
    }
    await page.click('#record')
    await page.waitForFunction(() => document.querySelector('#video-status').textContent.length > 0)
    assert.deepEqual(errors, [])
    if (id === 'rubiks-3d') await page.getByRole('button', { name: 'Solve', exact: true }).click()
    else {
      await page.click('[data-mode=orbit]')
      await page.locator('#orbit').fill('60')
      await page.locator('#tilt').fill('40')
    }
    if (id === '2048') {
      await page.click('#fullscreen')
      await page.waitForSelector('#player:not(.expanded)')
    }
    await page.waitForFunction(() => Number(document.querySelector('#video-status').dataset.frames) >= 24)
    const [file] = await Promise.all([page.waitForEvent('download'), page.click('#record')])
    const path = 'test-results/' + id + '.mp4'
    await file.saveAs(path)
    const {
      streams: [stream],
    } = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-of', 'json', path]))
    assert.equal(stream.width, 1920)
    assert.equal(stream.height, 1080)
    assert.equal(stream.avg_frame_rate, '24/1')
    assert.equal(stream.r_frame_rate, '24/1')
    assert.ok(+stream.nb_frames >= 24)
    // Check the decoded picture actually changes, even on software WebGL.
    const frames = execFileSync(
      'ffmpeg',
      [
        '-v',
        'error',
        '-i',
        path,
        '-vf',
        'scale=480:270,mpdecimate',
        '-fps_mode',
        'vfr',
        '-f',
        'framemd5',
        '-',
      ],
      { encoding: 'utf8' },
    )
    const distinct = frames.split('\n').filter((line) => line.startsWith('0,')).length
    assert.ok(distinct >= (id === 'rubiks-3d' ? 12 : 2), id + ' frozen video')
    assert.deepEqual(errors, [])
    console.log(id, stream.codec_name, stream.nb_frames, 'frames')
  }
})
