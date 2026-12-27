import { chromium } from 'playwright-core'
import { createServer } from 'vite'
import { existsSync } from 'node:fs'
export async function browserTest(fn) {
  const executablePath = [
    process.env.CHROME_PATH,
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
  ].find((p) => p && existsSync(p))
  const server = await createServer({ server: { host: '127.0.0.1', port: 5188 }, logLevel: 'error' })
  await server.listen()
  let browser
  try {
    browser = await chromium.launch({
      executablePath,
      headless: true,
      args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader'],
    })
    const page = await browser.newPage({ viewport: { width: 1440, height: 980 } })
    page.on('pageerror', (e) => console.error(e))
    await fn(page, server.resolvedUrls.local[0])
  } finally {
    await browser?.close()
    await server.close()
  }
}
