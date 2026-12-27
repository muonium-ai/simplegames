const fps = 24
const config = { width: 1920, height: 1080, bitrate: 10_000_000 }

async function encoder(canvas) {
  const { canEncodeVideo, CanvasSource, Output, Mp4OutputFormat, BufferTarget } = await import('mediabunny')
  for (const codec of ['avc', 'vp9']) {
    if (!(await canEncodeVideo(codec, config))) continue
    const output = new Output({
      format: new Mp4OutputFormat({ fastStart: 'in-memory' }),
      target: new BufferTarget(),
    })
    const source = new CanvasSource(canvas, {
      codec,
      bitrate: config.bitrate,
      keyFrameInterval: 2,
      latencyMode: 'realtime',
    })
    output.addVideoTrack(source, { frameRate: fps })
    await output.start()
    return { output, source }
  }
  throw new Error('No compatible video encoder')
}

export function videoControls(canvas, id, resize) {
  const button = document.querySelector('#record'),
    status = document.querySelector('#video-status')
  let current,
    disposed = false,
    url
  function release() {
    if (url) URL.revokeObjectURL(url)
    url = null
  }
  function idle() {
    button.classList.remove('active')
    button.disabled = false
    button.textContent = 'Record MP4'
  }
  function failed(error) {
    console.error(error)
    status.textContent =
      'MP4 recording failed. Use a recent Chrome or Edge on HTTPS or localhost with video encoding enabled.'
    idle()
  }
  async function start() {
    button.blur()
    release()
    status.replaceChildren()
    status.dataset.frames = 0
    button.disabled = true
    button.textContent = 'Preparing…'
    try {
      const session = await encoder(canvas)
      if (disposed) {
        await session.output.cancel()
        return
      }
      current = { ...session, frames: 0, next: 0, pending: null }
      resize()
      button.classList.add('active')
      button.textContent = 'Stop & save'
    } catch (error) {
      failed(error)
    }
  }
  async function stop() {
    const session = current
    if (!session) return
    current = null
    button.disabled = true
    button.textContent = 'Saving…'
    if (!disposed) resize()
    try {
      await session.pending
      if (!session.frames) {
        await session.output.cancel()
        return
      }
      await session.output.finalize()
      url = URL.createObjectURL(new Blob([session.output.target.buffer], { type: 'video/mp4' }))
      const link = document.createElement('a')
      link.href = url
      link.download = id + '-' + Date.now() + '.mp4'
      link.textContent = 'Download MP4 again'
      status.replaceChildren(link)
      link.click()
      if (disposed) setTimeout(release, 60000)
    } catch (error) {
      failed(error)
    } finally {
      idle()
    }
  }
  button.onclick = () => (current ? stop() : start())
  const visibility = () => {
    if (document.hidden && current) stop()
  }
  document.addEventListener('visibilitychange', visibility)
  return {
    get active() {
      return !!current
    },
    // Only step the game when a frame can be accepted. This keeps motion
    // smooth in the file even when a device renders slower than real time.
    elapsed(now, realTime) {
      if (!current) return realTime
      if (current.pending || now + 0.5 < current.next) return null
      current.next = Math.max(now, (current.next || now) + 1000 / fps)
      return 1 / fps
    },
    capture() {
      const s = current
      if (!s) return
      s.pending = s.source
        .add(s.frames / fps, 1 / fps)
        .then(() => {
          s.frames++
          status.dataset.frames = s.frames
          if (current !== s) return
          button.disabled = false
          const seconds = Math.floor(s.frames / fps)
          if (s.frames === 1 || s.frames % fps === 0)
            status.textContent =
              'Recording · ' + Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0')
        })
        .catch(async (error) => {
          if (current !== s) throw error
          current = null
          resize()
          failed(error)
          await s.output.cancel().catch(() => {})
        })
        .finally(() => {
          s.pending = null
        })
    },
    destroy() {
      disposed = true
      document.removeEventListener('visibilitychange', visibility)
      release()
      if (current) stop()
    },
  }
}
