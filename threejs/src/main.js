import './style.css'
import { games } from './catalog.js'
let routeVersion = 0
const $ = (s) => document.querySelector(s),
  main = $('#main'),
  tools = $('#tools')
const icons = {
  star: 'M12 3 15 9 22 10 17 15 18 22 12 18.5 6 22 7 15 2 10 9 9Z',
  search: 'M20 20 15 15 M17 10A7 7 0 1 1 3 10A7 7 0 1 1 17 10Z',
  shuffle:
    'M3 6H6Q8 6 9 8L15 17Q16 18 18 18H21M18 15 21 18 18 21M3 18H6Q8 18 9 16L10 14M14 9 15 7Q16 6 18 6H21M18 3 21 6 18 9',
  play: 'M6 3 21 12 6 21Z',
  back: 'M20 12H4M11 5 4 12 11 19',
  pause: 'M8 5V19M16 5V19',
  reset: 'M4 10a8 8 0 1 1 1.3 7M4 4v6h6',
  grid: 'M3 3H10V10H3ZM14 3H21V10H14ZM3 14H10V21H3ZM14 14H21V21H14Z',
  arrow: 'M6 18 18 6M6 6H18V18',
  close: 'M5 5 19 19M19 5 5 19',
}
const icon = (n, size = 20) =>
  '<svg aria-hidden="true" width="' +
  size +
  '" height="' +
  size +
  '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2"><path d="' +
  icons[n] +
  '"/></svg>'
const colors = [
  '#ffdda9',
  '#adcfff',
  '#bbf1db',
  '#e0d1ff',
  '#ffd5cf',
  '#bde7f2',
  '#ffe39e',
  '#cdd2ff',
  '#bbedd3',
  '#ffc5a3',
  '#b6dee9',
  '#f9cedf',
]
const groups = ['All games', 'Arcade', 'Puzzles', 'Strategy', 'Cards', 'Simulation']
let filter = 0,
  query = '',
  savedOnly = false,
  stage,
  session,
  raf,
  scroll = 0
const canvas = document.createElement('canvas')
canvas.setAttribute('aria-label', 'Game board')
const read = (k, f) => {
  try {
    return JSON.parse(localStorage.getItem('simplegames.' + k)) ?? f
  } catch {
    return f
  }
}
const save = (k, v) => {
  try {
    localStorage.setItem('simplegames.' + k, JSON.stringify(v))
  } catch {}
}
const favorites = new Set(read('stars', []))
function star(id) {
  if (favorites.has(id)) favorites.delete(id)
  else favorites.add(id)
  save('stars', [...favorites])
}
function renderLibrary() {
  document.title = 'SimpleGames · Game library'
  tools.innerHTML =
    '<label class="search">' +
    icon('search') +
    '<input id="search" type="search" placeholder="Search games" aria-label="Search games" maxlength="64"></label><button id="saved" class="soft">' +
    icon('star') +
    ' Favorites <span></span></button>'
  main.innerHTML =
    '<div class="title"><h1>Game library</h1><span id="count"></span><button id="random" class="primary">' +
    icon('shuffle') +
    ' Random game</button></div><nav class="filters" aria-label="Categories">' +
    groups
      .map(
        (name, i) => '<button data-filter="' + i + '">' + (!i ? icon('grid', 16) : '') + name + '</button>',
      )
      .join('') +
    '</nav><div class="cards"></div><footer>SimpleGames <span>Built with Three.js</span></footer>'
  $('#search').value = query
  $('#search').oninput = (e) => {
    query = e.target.value
    renderShelf()
  }
  $('#saved').onclick = () => {
    savedOnly = !savedOnly
    renderShelf()
  }
  $('#random').onclick = () => {
    const items = filtered()
    if (items.length) location.hash = items[Math.floor(Math.random() * items.length)].id
  }
  document.querySelectorAll('[data-filter]').forEach(
    (b) =>
      (b.onclick = () => {
        filter = +b.dataset.filter
        renderShelf()
      }),
  )
  renderShelf()
  window.scrollTo(0, scroll)
}
function filtered() {
  return games.filter(
    (g) =>
      (!filter || groups[filter] === g.group) &&
      (!savedOnly || favorites.has(g.id)) &&
      (g.name + ' ' + g.group + ' ' + g.id).toLowerCase().includes(query.trim().toLowerCase()),
  )
}
function renderShelf() {
  const items = filtered()
  $('#count').textContent = items.length
  $('#random').disabled = !items.length
  $('#saved').setAttribute('aria-pressed', savedOnly)
  $('#saved span').textContent = favorites.size
  document
    .querySelectorAll('[data-filter]')
    .forEach((b) => b.setAttribute('aria-pressed', +b.dataset.filter === filter))
  $('.cards').innerHTML =
    items
      .map(
        (g) =>
          '<article><a href="#' +
          g.id +
          '"><div class="cover" style="background-color:' +
          colors[games.indexOf(g) % colors.length] +
          '"><img alt="" src="./covers/' +
          g.id +
          '.webp"></div><div class="caption"><div><h2>' +
          g.name +
          '</h2><small>' +
          g.group +
          '</small></div>' +
          icon('arrow') +
          '</div></a><button class="favorite" data-star="' +
          g.id +
          '" aria-label="Favorite ' +
          g.name +
          '" aria-pressed="' +
          favorites.has(g.id) +
          '">' +
          icon('star', 19) +
          '</button></article>',
      )
      .join('') ||
    '<section class="empty"><h2>No games here yet</h2><p>Change the filters or star a game to save it.</p><button class="primary" id="clear">Show all games</button></section>'
  if ($('#clear'))
    $('#clear').onclick = () => {
      query = ''
      filter = 0
      savedOnly = false
      renderLibrary()
    }
  document.querySelectorAll('[data-star]').forEach(
    (b) =>
      (b.onclick = () => {
        star(b.dataset.star)
        renderShelf()
      }),
  )
}
function openGame(info, { create, settings, Stage }) {
  const id = info.id,
    options = settings[id]
  const params = new URLSearchParams(location.hash.split('?')[1])
  const mode = Number(params.get('mode') || 0)
  const initialMode = options?.[1][mode] ? mode : 0
  let seed = params.has('seed') ? Number(params.get('seed')) >>> 0 : Math.floor(Math.random() * 100000)
  document.title = info.name + ' · SimpleGames'
  tools.innerHTML =
    '<a class="soft" href="#library">' +
    icon('back') +
    ' Library</a><button class="soft" id="savegame" aria-label="Favorite game">' +
    icon('star') +
    '</button>'
  const updateStar = () => $('#savegame').setAttribute('aria-pressed', favorites.has(id))
  $('#savegame').onclick = () => {
    star(id)
    updateStar()
  }
  updateStar()
  main.innerHTML =
    '<div class="title game-title"><h1>' +
    info.name +
    '</h1><span>' +
    info.group +
    '</span><button id="pause" class="soft"></button><button id="reset" class="primary">' +
    icon('reset') +
    ' Restart</button></div>' +
    '<div class="playarea"><section><div id="board"><div id="mount"></div><div id="overlay" hidden><strong></strong><button class="light"></button></div></div><div id="controls"></div></section>' +
    '<aside><div class="stats"><small id="statLabel"></small><strong id="score"></strong><p id="status" aria-live="polite"></p></div><h3>How to play</h3><p>' +
    info.help +
    '</p><div id="options">' +
    (options
      ? '<label>' +
        options[0] +
        '<select>' +
        options[1].map((v, i) => '<option value="' + i + '">' + v + '</option>').join('') +
        '</select></label>'
      : '') +
    (id === 'chess' ? '<label class="file">Open PGN<input type="file" accept=".pgn,.txt"></label>' : '') +
    '<button id="auto" class="soft" hidden>Autoplay</button><label>Seed <input type="number" min="0" max="4294967295" id="seed"></label><button class="soft" id="new">' +
    icon('shuffle') +
    ' New seed</button></div><p class="hint">P pauses · Esc returns to library</p></aside></div>'
  window.scrollTo(0, 0)
  if (options) $('select').value = initialMode
  const mount = $('#mount'),
    board = $('#board'),
    pause = $('#pause'),
    overlay = $('#overlay'),
    auto = $('#auto')
  mount.append(canvas)
  if (!stage) {
    try {
      stage = new Stage(canvas)
    } catch {
      mount.textContent = 'WebGL 2 is unavailable. Enable hardware acceleration and reload this page.'
      return
    }
  }
  const keys = new Set()
  let g, paused, ready, dirty, last, accumulator, anchor, pgn, frameCount
  const interactive = ['snake', 'bricks', 'tetris', 'pong', 'flappybird', 'spaceinvaders', 'asteroid']
  const modeValue = () => Number($('select')?.value || 0)
  const point = (e) => {
    const b = canvas.getBoundingClientRect()
    return [
      Math.max(0, Math.min(g.w - 0.0001, ((e.clientX - b.left) * g.w) / b.width)),
      Math.max(0, Math.min(g.h - 0.0001, ((e.clientY - b.top) * g.h) / b.height)),
    ]
  }
  const measure = () => {
    const scale = Math.min(board.clientWidth / g.w, board.clientHeight / g.h)
    const w = Math.floor(g.w * scale),
      h = Math.floor(g.h * scale)
    canvas.style.width = w + 'px'
    canvas.style.height = h + 'px'
    stage.resize(w, h)
    dirty = true
  }
  function reset() {
    stage.clearModel()
    g = create(id, seed, modeValue())
    if (pgn) g.load(pgn)
    keys.clear()
    anchor = null
    frameCount = 0
    paused = false
    ready = interactive.includes(id)
    dirty = true
    last = performance.now()
    accumulator = 0
    $('#seed').value = seed
    $('#statLabel').textContent =
      {
        blackjack: 'Hand',
        slidergame: 'Moves',
        gameoflife: 'Generation',
        'genetic-car': 'Best distance',
        rubiks: 'Turns',
        'rubiks-3d': 'Turns',
        'grid-maze': 'Steps',
        'hex-maze': 'Steps',
        chess: 'Ply',
        'chess-game': 'Ply',
        'chess-autoplay': 'Ply',
        klondike: 'Home',
        solitaire: 'Home',
        sudoku: 'Correct',
      }[id] || (id.startsWith('mine') ? 'Safe cells' : 'Score')
    auto.hidden = !g.canAuto
    auto.setAttribute('aria-pressed', g.auto)
    const controls = $('#controls')
    controls.replaceChildren()
    g.buttons.forEach(([key, label]) => {
      const b = document.createElement('button')
      b.className = 'soft'
      b.textContent = label
      b.onpointerdown = (e) => {
        e.preventDefault()
        b.setPointerCapture(e.pointerId)
        press(key)
      }
      b.onlostpointercapture = () => keys.delete(key)
      b.onclick = (e) => {
        if (!e.detail) {
          press(key)
          keys.delete(key)
        }
      }
      controls.append(b)
    })
    history.replaceState(null, '', '#' + id + '?seed=' + seed + '&mode=' + modeValue())
    measure()
    sync()
  }
  function sync() {
    $('#score').textContent = g.score
    $('#status').textContent = g.status || 'Seed ' + seed
    const label = g.result || (paused ? 'Paused' : ready ? 'Ready?' : '')
    overlay.hidden = !label
    overlay.querySelector('strong').textContent = label
    overlay.querySelector('button').textContent = g.result ? 'Play again' : paused ? 'Resume' : 'Start game'
    pause.disabled = !!g.result
    const title = paused ? 'Resume' : 'Pause'
    if (pause.textContent.trim() !== title) pause.innerHTML = icon(paused ? 'play' : 'pause') + title
    const buttons = $('#controls').children
    g.buttons.forEach(([, label], i) => {
      if (buttons[i].textContent !== label) buttons[i].textContent = label
    })
    auto.textContent = g.auto ? 'Stop autoplay' : 'Autoplay'
    auto.setAttribute('aria-pressed', g.auto)
  }
  function toggle() {
    if (g.result) return
    if (ready) ready = false
    else paused = !paused
    keys.clear()
    dirty = true
    sync()
  }
  function press(k, shift = false) {
    if (k === 'p') {
      toggle()
      return
    }
    if (paused) return
    if (g.result && !(k === 'ArrowLeft' && g.board)) {
      if (k === ' ' || k === 'Enter') reset()
      return
    }
    ready = false
    keys.add(k)
    g.press?.(k, shift)
    dirty = true
    sync()
  }
  overlay.querySelector('button').onclick = () => {
    if (g.result) reset()
    else {
      toggle()
      if (id === 'bricks' || id === 'flappybird') g.press(' ')
    }
  }
  pause.onclick = toggle
  $('#reset').onclick = reset
  auto.onclick = () => {
    g.auto = !g.auto
    ready = paused = false
    dirty = true
    sync()
  }
  $('#new').onclick = () => {
    seed = Math.floor(Math.random() * 100000)
    reset()
  }
  if (options) $('select').onchange = reset
  $('#seed').onchange = (e) => {
    seed = Number(e.target.value) >>> 0
    reset()
  }
  if (id === 'chess')
    $('input[type=file]').onchange = async (e) => {
      const file = e.target.files[0]
      if (!file) return
      try {
        const text = await file.text()
        if (session?.game() !== g) return
        g.load(text)
        pgn = text
        reset()
      } catch {
        $('#status').textContent = 'Cannot load this PGN. Choose a single valid game.'
      }
    }
  canvas.oncontextmenu = (e) => e.preventDefault()
  canvas.onpointerdown = (e) => {
    if (paused || g.result) return
    ready = false
    canvas.setPointerCapture(e.pointerId)
    anchor = point(e)
    g.tap?.(...anchor, e.button === 2 || e.shiftKey)
    dirty = true
    sync()
  }
  canvas.onpointermove = (e) => {
    if (anchor && !paused && !g.result) {
      g.drag?.(...point(e))
      dirty = true
    }
  }
  canvas.onpointerup = (e) => {
    if (anchor && !paused && !g.result) {
      const [x, y] = point(e),
        dx = x - anchor[0],
        dy = y - anchor[1]
      if (Math.hypot(dx, dy) > 0.2) g.swipe?.(dx, dy)
      g.up?.(x, y)
      dirty = true
      sync()
    }
    anchor = null
  }
  canvas.onpointercancel = () => (anchor = null)
  function animate(now) {
    const elapsed = Math.min(0.1, (now - last) / 1000)
    last = now
    if (!ready && !paused && !g.result) {
      accumulator += elapsed
      while (accumulator >= 1 / 120 && !g.result) {
        g.update?.(1 / 120, keys)
        accumulator -= 1 / 120
        frameCount++
      }
      if (g.update && (!g.canAuto || g.auto || interactive.includes(id))) dirty = true
    }
    if (dirty) {
      stage.begin(g.w, g.h, g.bg)
      g.paint(stage)
      stage.end()
      dirty = false
      if (g.result || frameCount % 8 < 3) sync()
    }
    raf = requestAnimationFrame(animate)
  }
  reset()
  const observer = new ResizeObserver(measure)
  observer.observe(board)
  session = {
    press,
    game: () => g,
    release: (k) => keys.delete(k),
    blur: () => {
      keys.clear()
      if (!ready && !paused && !g.result) toggle()
    },
    destroy() {
      observer.disconnect()
      stage.clearModel()
      canvas.remove()
    },
  }
  raf = requestAnimationFrame(animate)
}
async function route() {
  const version = ++routeVersion
  if (!session) scroll = window.scrollY
  cancelAnimationFrame(raf)
  session?.destroy()
  session = null
  const game = games.find((g) => g.id === location.hash.slice(1).split('?')[0])
  if (!game) return renderLibrary()
  main.textContent = 'Loading ' + game.name + '…'
  tools.replaceChildren()
  try {
    const library = await import('./library.js')
    if (version === routeVersion) openGame(game, library)
  } catch (error) {
    if (version === routeVersion) main.textContent = 'Could not open this game. Reload to try again.'
    console.error(error)
  }
}
window.addEventListener('hashchange', route)
const normalize = (k) => (k.length === 1 ? k.toLowerCase() : k)
window.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && session) {
    location.hash = 'library'
    return
  }
  if (!session || e.ctrlKey || e.metaKey || e.altKey || e.target.matches('input,select')) return
  if (e.target.matches('button,a') && [' ', 'Enter'].includes(e.key) && e.target.matches(':focus-visible'))
    return
  if (e.key === 'Tab') return
  const key = normalize(e.key)
  if ([' ', 'Backspace', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(key)) e.preventDefault()
  if (!e.repeat || key.startsWith('Arrow')) session.press(key, e.shiftKey)
})
window.addEventListener('keyup', (e) => session?.release(normalize(e.key)))
document.addEventListener('visibilitychange', () => {
  if (document.hidden) session?.blur()
})
window.addEventListener('blur', () => session?.blur())
if (!location.search.includes('render-covers')) route()
