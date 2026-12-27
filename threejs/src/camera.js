// The board lies in XY. Spin around its normal, tilt around the camera's
// horizontal axis, then roll around the lens axis.
export const defaultView = { orbit: 0, tilt: 30, roll: 0, zoom: 100, x: 0, y: 0 }

export function frameCamera(camera, view, w, h, aspect, cube) {
  const rad = Math.PI / 180
  camera.rotation.set(0, 0, view.orbit * rad)
  camera.rotateX(view.tilt * rad)
  camera.rotateZ(view.roll * rad)
  camera.position.set(0, 0, 80).applyQuaternion(camera.quaternion)
  camera.position.x += w / 2
  camera.position.y -= h / 2
  camera.updateMatrixWorld()
  // Project the board's two edges onto screen axes to fit rectangular games
  // even when the long edge is rotated into portrait orientation.
  const m = camera.matrixWorld.elements
  const pad = Math.min(w, h) * 0.13 + 0.24
  const extent = (i) =>
    cube ? 9.6 : Math.abs(m[i]) * w + Math.abs(m[i + 1]) * h + pad + Math.abs(m[i + 2]) * 1.4
  const half = (Math.max(extent(4), extent(0) / aspect) * 50) / view.zoom
  const x = -2 * half * aspect * view.x,
    y = 2 * half * view.y
  Object.assign(camera, {
    left: x - half * aspect,
    right: x + half * aspect,
    top: y + half,
    bottom: y - half,
  })
  camera.updateProjectionMatrix()
}

const sliders = [
  ['orbit', 'Orbit', -180, 180],
  ['tilt', 'Tilt', -180, 180],
  ['roll', 'Roll', -180, 180],
  ['zoom', 'Zoom', 25, 400],
]
export const cameraPanel = `
<div class="camera-panel">
 <div class="view-row">
 <div class="modes" role="group" aria-label="Board interaction">
 <button data-mode="play">Play</button><button data-mode="orbit">Orbit</button><button data-mode="pan">Pan</button>
 </div>
 <button id="home-view" class="soft">Reset view</button>
 </div>
 <div id="view-fields" hidden>
 ${sliders.map(([key, name, min, max]) => `<label>${name}<input type="range" min="${min}" max="${max}" id="${key}"><output for="${key}"></output></label>`).join('')}
 <p>Drag to orbit or pan. Pinch or scroll to zoom. Select Play to control the game.</p>
 </div>
</div>`

const angle = (n) => ((((n + 180) % 360) + 360) % 360) - 180
const clamp = (v, min, max) => Math.max(min, Math.min(max, v))
export function cameraControls(canvas, stage, redraw) {
  const panel = document.querySelector('.camera-panel')
  const buttons = panel.querySelectorAll('[data-mode]')
  const view = (stage.viewState = { ...defaultView })
  const contacts = new Map()
  const fields = sliders.map(([key]) => {
    const input = panel.querySelector('#' + key)
    input.oninput = () => {
      view[key] = Number(input.value)
      refresh()
    }
    input.onpointerup = () => input.blur()
    return { key, input }
  })
  let mode = 'play',
    gesture
  function refresh() {
    for (const { key, input } of fields) {
      input.value = Math.round(view[key])
      input.nextElementSibling.value = input.value + (key === 'zoom' ? '%' : '°')
    }
    redraw()
  }
  function choose(next) {
    mode = next
    for (const b of buttons) b.setAttribute('aria-pressed', b.dataset.mode === mode)
    panel.querySelector('#view-fields').hidden = mode === 'play'
    canvas.style.cursor = mode === 'play' ? 'crosshair' : 'grab'
  }
  for (const b of buttons)
    b.onclick = () => {
      choose(b.dataset.mode)
      b.blur()
    }
  panel.querySelector('#home-view').onclick = () => {
    Object.assign(view, defaultView)
    refresh()
  }
  function pan(dx, dy) {
    view.x = clamp(view.x + dx / canvas.clientWidth, -1, 1)
    view.y = clamp(view.y + dy / canvas.clientHeight, -1, 1)
  }
  function zoom(factor) {
    view.zoom = clamp(view.zoom * factor, 25, 400)
  }
  canvas.onwheel = (e) => {
    if (mode === 'play' && !e.altKey) return
    e.preventDefault()
    zoom(Math.exp(-e.deltaY * (e.deltaMode ? 0.035 : 0.0015)))
    refresh()
  }
  choose('play')
  refresh()
  return {
    down(e) {
      if (!contacts.size) {
        gesture = e.altKey ? 'orbit' : mode
        if (gesture === 'play') return false
        if (e.shiftKey || e.button !== 0) gesture = 'pan'
      }
      canvas.setPointerCapture(e.pointerId)
      contacts.set(e.pointerId, e)
      canvas.style.cursor = 'grabbing'
      return true
    },
    move(e) {
      const prev = contacts.get(e.pointerId)
      if (!prev) return false
      const dx = e.clientX - prev.clientX,
        dy = e.clientY - prev.clientY
      contacts.set(e.pointerId, e)
      if (contacts.size === 2) {
        const other = [...contacts.values()].find((p) => p.pointerId !== e.pointerId)
        const distance = (p) => Math.hypot(p.clientX - other.clientX, p.clientY - other.clientY)
        if (distance(prev) > 1) zoom(distance(e) / distance(prev))
        pan(dx / 2, dy / 2)
      } else if (gesture === 'pan') pan(dx, dy)
      else {
        view.orbit = angle(view.orbit - (dx * 360) / canvas.clientWidth)
        view.tilt = angle(view.tilt + (dy * 180) / canvas.clientHeight)
      }
      refresh()
      return true
    },
    up(e) {
      if (!contacts.delete(e.pointerId)) return false
      if (!contacts.size) canvas.style.cursor = mode === 'play' ? 'crosshair' : 'grab'
      return true
    },
    destroy() {
      canvas.onwheel = null
      contacts.clear()
    },
  }
}
