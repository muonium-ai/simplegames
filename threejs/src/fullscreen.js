// Keep the same canvas and controls mounted when switching views.
export function fullscreenControls(player, icon) {
  const button = player.querySelector('#fullscreen')
  const tools = player.querySelector('#screen-tools')
  const keys = player.querySelector('#screen-keys')
  const pause = document.querySelector('#pause')
  const auto = document.querySelector('#auto')
  const pauseNext = pause.nextElementSibling
  const autoNext = auto.nextElementSibling
  const active = () => player.classList.contains('expanded')
  function showTools(show) {
    tools.setAttribute('aria-expanded', show)
    player.classList.toggle('show-tools', show)
  }
  function showKeys(show) {
    keys.setAttribute('aria-pressed', show)
    player.classList.toggle('show-keys', show)
  }
  function update(on) {
    player.classList.toggle('expanded', on)
    document.body.classList.toggle('in-game-screen', on)
    button.innerHTML = icon(on ? 'shrink' : 'expand')
    button.title = on ? 'Exit fullscreen' : 'Fullscreen'
    button.setAttribute('aria-label', button.title)
    button.setAttribute('aria-pressed', on)
    showTools(false)
    showKeys(on && matchMedia('(pointer: coarse)').matches)
    if (on) {
      tools.before(auto, pause)
      keys.hidden = !player.querySelector('#controls').childElementCount
    } else {
      pauseNext.before(pause)
      autoNext.before(auto)
    }
  }
  function changed() {
    const on = document.fullscreenElement === player
    if (on !== active()) update(on)
  }
  async function toggle() {
    button.blur()
    if (active()) {
      if (document.fullscreenElement === player) await document.exitFullscreen()
      else update(false)
    } else {
      if (document.fullscreenEnabled && player.requestFullscreen) {
        try {
          await player.requestFullscreen()
          if (player.isConnected && !active()) changed()
          return
        } catch {
          // Embedded browsers may deny native fullscreen. Fill their viewport instead.
        }
      }
      if (player.isConnected) update(true)
    }
  }
  button.onclick = toggle
  tools.onclick = () => showTools(!player.classList.contains('show-tools'))
  keys.onclick = () => showKeys(!player.classList.contains('show-keys'))
  document.addEventListener('fullscreenchange', changed)
  update(false)
  return {
    active,
    toggle,
    destroy() {
      document.removeEventListener('fullscreenchange', changed)
      if (document.fullscreenElement === player) document.exitFullscreen().catch(() => {})
      if (active()) update(false)
    },
  }
}
