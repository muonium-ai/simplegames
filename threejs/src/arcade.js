import { base, C, palette, stars, grid, range, dirs, dpad, arrows, clamp, mod, timer } from './common.js'
const side = [
  ['ArrowLeft', '←'],
  ['ArrowRight', '→'],
]
const axis = (keys) => Number(keys.has('ArrowRight')) - Number(keys.has('ArrowLeft'))
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y)

export function snakes(seed, multi = false, count = 4) {
  const w = multi ? 36 : 24,
    h = multi ? 24 : 16,
    g = base(w, h, seed),
    r = g.random
  const players = range(multi ? count : 1).map((_, i) => {
    const head = multi ? (3 + Math.floor(i / 4) * 8) * w + 4 + (i % 4) * 9 : 8 * w + 8
    return { body: [head, head - 1, head - 2], dir: 0, color: [C.mint, ...palette, C.white][i], alive: true }
  })
  const food = new Set(),
    occupied = () => new Set(players.filter((p) => p.alive).flatMap((p) => p.body))
  function fill() {
    const taken = occupied(),
      free = range(w * h).filter((i) => !taken.has(i) && !food.has(i))
    while (food.size < (multi ? count * 2 : 1) && free.length) food.add(free.splice(r.int(free.length), 1)[0])
    if (!food.size) g.result = 'Board filled!'
  }
  fill()
  let desired = 0
  g.buttons = multi ? [] : dpad
  g.canAuto = !multi
  g.press = (k) => {
    const i = arrows.indexOf(k)
    if (i >= 0 && (i + 2) % 4 !== players[0].dir) desired = i
  }
  g.swipe = (x, y) => g.press(arrows[Math.abs(x) > Math.abs(y) ? (x > 0 ? 0 : 2) : y > 0 ? 1 : 3])
  g.update = timer(
    () => (multi ? 0.115 : Math.max(0.065, 0.155 - g.score * 0.003)),
    () => {
      const blocked = occupied(),
        heads = new Map()
      for (const p of players.filter((s) => s.alive)) {
        const i = p.body[0],
          x = i % w,
          y = Math.floor(i / w)
        const options = dirs.map(([dx, dy]) =>
          x + dx < 0 || x + dx >= w || y + dy < 0 || y + dy >= h ? -1 : i + dx + dy * w,
        )
        if (g.auto || multi) {
          const value = (j) =>
            j < 0 || blocked.has(j)
              ? Infinity
              : Math.min(
                  ...Array.from(
                    food,
                    (f) => Math.abs((j % w) - (f % w)) + Math.abs(Math.floor(j / w) - Math.floor(f / w)),
                  ),
                )
          p.dir = range(4).sort((a, b) => value(options[a]) - value(options[b]))[0]
          desired = p.dir
        } else p.dir = desired
        const next = options[p.dir]
        if (next < 0 || blocked.has(next) || heads.has(next)) {
          p.alive = false
          if (heads.has(next)) heads.get(next).alive = false
          continue
        }
        heads.set(next, p)
      }
      for (const [i, p] of heads)
        if (p.alive) {
          p.body.unshift(i)
          if (food.delete(i)) g.score++
          else p.body.pop()
        }
      const active = players.filter((p) => p.alive)
      if (!active.length) g.result = multi ? 'Race finished' : 'Snake crashed'
      else {
        fill()
        g.status = multi ? active.length + ' of ' + count + ' alive' : 'Length ' + players[0].body.length
      }
    },
  )
  g.paint = (d) => {
    grid(d, w, h, C.ink)
    for (const i of food) d.ball((i % w) + 0.5, Math.floor(i / w) + 0.5, 0.39, C.red)
    for (const p of players)
      if (p.alive)
        p.body.forEach((i, k) => {
          const x = (i % w) + 0.5,
            y = Math.floor(i / w) + 0.5
          d.tile(x, y, 0.95, 0.95, p.color)
          if (!k) {
            const [dx, dy] = dirs[p.dir]
            for (const s of [-1, 1])
              d.dot(x + 0.22 * dx + s * dy * 0.21, y + 0.22 * dy + s * dx * 0.21, 0.087, C.deep)
          }
        })
  }
  return g
}

export function pong(seed) {
  const g = base(22, 14, seed),
    r = g.random
  let y = [7, 7],
    points = [0, 0],
    x,
    b,
    vx,
    vy,
    delay
  const serve = (s) => {
    x = 11
    b = 7
    vx = 8 * s
    vy = (r() - 0.5) * 10
    delay = 0.55
  }
  serve(1)
  g.canAuto = true
  g.buttons = [
    ['w', 'W ↑'],
    ['s', 'S ↓'],
    ['ArrowUp', '↑'],
    ['ArrowDown', '↓'],
  ]
  g.drag = g.tap = (x, b) => (y[x < 11 ? 0 : 1] = clamp(b, 1.6, 12.4))
  g.update = (dt, k) => {
    for (let i = 0; i < 2; i++) {
      const speed = g.auto
        ? clamp((b - y[i]) * 5, -9, 9)
        : 11 * (Number(k.has(i ? 'ArrowDown' : 's')) - Number(k.has(i ? 'ArrowUp' : 'w')))
      y[i] = clamp(y[i] + speed * dt, 1.6, 12.4)
    }
    if ((delay -= dt) > 0) return
    x += vx * dt
    b += vy * dt
    if (b < 0.3 || b > 13.7) {
      b = clamp(b, 0.3, 13.7)
      vy = -vy
    }
    const i = vx > 0 ? 1 : 0
    if ((i ? x >= 20.47 : x <= 1.53) && Math.abs(b - y[i]) < 1.84 && Math.abs(x - (i ? 21 : 1)) < 0.57) {
      vx = -vx * 1.07
      vx = clamp(vx, -21, 21)
      vy = (b - y[i]) * 6
    }
    if (x < 0 || x > 22) {
      points[1 - i]++
      g.score = Math.max(...points)
      serve(i ? 1 : -1)
      if (g.score === 7) g.result = (i ? 'Left' : 'Right') + ' player wins!'
    }
  }
  g.status = 'First to 7'
  g.paint = (d) => {
    for (let j = 0; j < 14; j++) d.box(11, j + 0.5, 0.07, 0.5, C.slate)
    for (let i = 0; i < 2; i++) {
      d.text(points[i], i ? 13.2 : 8.8, 1.8, 1.65, C.slate, 0)
      d.tile(i ? 21 : 1, y[i], 0.5, 3.2, i ? C.pink : C.mint)
    }
    d.ball(x, b, 0.29, C.white)
  }
  return g
}

export function bricks(seed) {
  const g = base(20, 15, seed)
  let x = 10,
    y = 13,
    vx = 5,
    vy = -8,
    pad = 10,
    lives = 3,
    level = 1,
    blocks = [],
    waiting = true
  function setup() {
    const rows = 3 + Math.min(5, Math.floor(level / 3))
    blocks = range(10 * rows)
      .filter((i) => level % 3 !== 0 || (i + Math.floor(i / 10)) % 3 !== 0)
      .map((i) => ({
        x: (i % 10) * 1.9 + 1.45,
        y: 1 + Math.floor(i / 10) * 0.78,
        hp: level > 4 && i % 4 === 0 ? 2 : 1,
        c: palette[(Math.floor(i / 10) + level) % 7],
      }))
  }
  setup()
  g.canAuto = true
  g.buttons = [...side, [' ', 'Launch']]
  g.press = (k) => {
    if (k === ' ') waiting = false
  }
  g.drag = g.tap = (a) => {
    pad = clamp(a, 1.8, 18.2)
    waiting = false
  }
  g.update = (dt, k) => {
    pad = clamp(pad + (g.auto ? clamp((x - pad) * 10, -13, 13) : axis(k) * 13) * dt, 1.8, 18.2)
    g.status = 'Level ' + level + '/25 · ' + lives + ' lives' + (waiting ? ' · Space to serve' : '')
    if (waiting && !g.auto) {
      x = pad
      return
    }
    waiting = false
    const oldY = y
    x += vx * dt
    y += vy * dt
    if (x < 0.25 || x > 19.75) {
      vx = -vx
      x = clamp(x, 0.25, 19.75)
    }
    if (y < 0.25) {
      vy = Math.abs(vy)
      y = 0.25
    }
    if (vy > 0 && oldY <= 13.94 && y >= 13.94 && Math.abs(x - pad) < 2.05) {
      vx = 6 * (x - pad)
      vy = -Math.sqrt(Math.max(39, 100 + level * 4 - vx * vx))
      y = 13.92
    }
    if (y > 15) {
      if (!--lives) g.result = 'Out of lives'
      x = pad
      y = 13
      vx = 5
      vy = -8
      waiting = true
    }
    const i = blocks.findIndex((b) => Math.abs(b.x - x) < 1.12 && Math.abs(b.y - y) < 0.565)
    if (i !== -1) {
      const b = blocks[i]
      if (Math.abs(b.y - oldY) >= 0.565) {
        vy = -vy
        y = oldY
      } else {
        x -= vx * dt
        vx = -vx
      }
      g.score += 10
      if (!--b.hp) blocks.splice(i, 1)
      if (!blocks.length) {
        if (level === 25) g.result = 'All levels cleared!'
        else {
          level++
          setup()
          y = 13
          vy = -9
          waiting = true
        }
      }
    }
  }
  g.paint = (d) => {
    for (const b of blocks) {
      d.tile(b.x, b.y, 1.8, 0.66, b.c)
      if (b.hp > 1) d.dot(b.x, b.y, 0.1, C.white)
    }
    d.tile(pad, 14.45, 3.6, 0.5, C.mint)
    d.ball(waiting ? pad : x, y, 0.25, C.white)
  }
  return g
}

export function flight(seed) {
  const g = base(18, 14, seed),
    r = g.random
  let y = 7,
    vy = 0,
    scroll = 0
  let pipes = [
    { x: 12, mid: 7 },
    { x: 20, mid: 6 },
  ]
  g.canAuto = true
  g.buttons = [[' ', 'Flap']]
  g.tap = () => (vy = -7.6)
  g.press = (k) => {
    if (k === ' ' || k === 'ArrowUp') g.tap()
  }
  g.update = (dt) => {
    const level = Math.min(3, 1 + Math.floor(g.score / 5)),
      gap = 3.02 - level * 0.39
    g.status = 'Level ' + level + ' · ' + g.score + ' gates'
    const pipe = pipes.find((p) => p.x > 2.4)
    if (g.auto && y > pipe.mid + 0.72 && vy > -0.1) g.tap()
    vy += 20 * dt
    y += vy * dt
    scroll += dt * (4.5 + level * 0.74)
    for (const p of pipes) {
      p.x -= dt * (4.5 + level * 0.74)
      if (!p.passed && p.x < 3) {
        g.score++
        p.passed = true
      }
      if (Math.abs(p.x - 4) < 1.36 && Math.abs(p.mid - y) > gap - 0.46) g.result = 'Clipped a pipe'
    }
    if (y < 0.5 || y > 13.15) g.result = 'Flight over'
    if (pipes.at(-1).x < 18) pipes.push({ x: pipes.at(-1).x + 8, mid: 3.8 + r() * 5.5 })
    if (pipes[0].x < -2) pipes.shift()
  }
  g.bg = 0x83dcf0
  g.paint = (d) => {
    const gap = 3.02 - Math.min(3, 1 + Math.floor(g.score / 5)) * 0.39
    for (let i = 0; i < 5; i++) {
      let x = mod(5 * i - scroll * 0.25, 25) - 3
      for (let j = 0; j < 3; j++) d.dot(x + j * 0.7, 1 + (i % 3) * 2, 0.93 - (j % 2) * 0.29, C.white, -0.4)
    }
    for (let p of pipes) {
      let a = p.mid - gap,
        b = p.mid + gap
      d.box(p.x, a / 2, 1.55, a, 0x249c71)
      d.box(p.x, 7 + b / 2, 1.55, 14 - b, 0x249c71)
      for (let [y, s] of [
        [a, -1],
        [b, 1],
      ])
        d.tile(p.x, y + s * 0.32, 1.94, 0.66, C.mint, 0.2)
    }
    d.box(9, 13.85, 18, 0.5, 0xe8cf75, 0.35)
    d.ball(4, y, 0.62, C.gold)
    d.dot(4.2, y - 0.17, 0.135, C.deep, 1.1)
    d.tile(3.5, y + 0.1, 0.65, 0.41, C.orange, 1)
    d.tile(4.6, y + 0.1, 0.43, 0.22, C.red, 1)
  }
  return g
}

export function invaders(seed) {
  const g = base(22, 16, seed),
    r = g.random
  let aliens = [],
    shots = [],
    x = 11,
    dx = 1,
    cool = 0,
    enemy = 1,
    lives = 3,
    wave = 0
  function setup() {
    wave++
    aliens = range(40).map((i) => ({
      x: 3 + (i % 10) * 1.68,
      y: 1.5 + Math.floor(i / 10) * 1.28,
      c: palette[Math.floor(i / 10) + 1],
    }))
    shots = []
    dx = 1
  }
  setup()
  function shoot() {
    if (cool <= 0) {
      cool = 0.23
      shots.push({ x, y: 14, v: -15 })
    }
  }
  g.buttons = [...side, [' ', 'Fire']]
  g.canAuto = true
  g.press = (k) => {
    if (k === ' ') shoot()
  }
  g.tap = g.drag = (u) => {
    x = clamp(u, 1, 21)
    shoot()
  }
  g.update = (dt, k) => {
    cool -= dt
    enemy -= dt
    const target = aliens.reduce((a, b) => (Math.abs(a.x - x) < Math.abs(b.x - x) ? a : b))
    x = clamp(x + (g.auto ? clamp((target.x + dx * 0.65 - x) * 6, -9, 9) : axis(k) * 10) * dt, 1, 21)
    if (k.has(' ') || g.auto) shoot()
    const speed = 1 + wave * 0.35 + (40 - aliens.length) * 0.065
    for (const a of aliens) a.x += dt * dx * speed
    if (aliens.some((a) => (dx === 1 ? a.x > 21 : a.x < 1))) {
      dx *= -1
      for (const a of aliens) a.y += 0.55
    }
    if (enemy < 0) {
      const a = r.pick(aliens)
      shots.push({ x: a.x, y: a.y, v: 5 + wave })
      enemy = 0.35 + r() * 0.8
    }
    for (const b of shots) {
      b.y += dt * b.v
      if (b.v < 0) {
        const i = aliens.findIndex((a) => Math.abs(a.y - b.y) < 0.52 && Math.abs(a.x - b.x) < 0.65)
        if (i !== -1) {
          aliens.splice(i, 1)
          b.gone = true
          g.score += 10
        }
      } else if (Math.abs(b.y - 14.9) < 0.54 && Math.abs(b.x - x) < 0.93) {
        b.gone = true
        lives--
      }
    }
    shots = shots.filter((b) => !b.gone && b.y > 0 && b.y < 16)
    if (!aliens.length) setup()
    if (!lives || lives < 0 || aliens.some((a) => a.y > 14)) g.result = 'Base overrun'
    g.status = 'Wave ' + wave + ' · ' + lives + ' lives'
  }
  g.paint = (d) => {
    stars(d, 22, 16)
    for (const a of aliens) {
      d.tile(a.x, a.y, 1.18, 0.64, a.c)
      for (let s of [-1, 1]) {
        d.box(a.x + s * 0.26, a.y - 0.03, 0.15, 0.17, C.deep, 0.3)
        d.box(a.x + s * 0.56, a.y + 0.25, 0.18, 0.5, a.c, 0.2)
        d.box(a.x + s * 0.4, a.y - 0.37, 0.17, 0.24, a.c)
      }
    }
    for (const b of shots) d.tile(b.x, b.y, 0.14, 0.6, b.v > 0 ? C.red : C.gold)
    d.tile(x, 15, 1.8, 0.48, C.mint)
    d.tile(x, 14.68, 0.36, 0.62, C.mint)
  }
  return g
}

export function asteroid(seed) {
  const g = base(22, 16, seed),
    r = g.random
  let ship = { x: 11, y: 8, vx: 0, vy: 0, a: -Math.PI / 2 },
    rocks = [],
    shots = [],
    lives = 3,
    shield = 2,
    cool = 0,
    wave = 0
  function spawn(x, y, size) {
    let a = r() * Math.PI * 2,
      s = (1 + r() * 1.5) / size
    rocks.push({ x, y, size, vx: s * Math.cos(a), vy: s * Math.sin(a), a, spin: r() - 0.5 })
  }
  function start() {
    wave++
    for (let i = 0; i < Math.min(10, 3 + wave); i++) spawn(i % 2 ? 1 : 21, r() * 16, 1.18)
  }
  start()
  function shoot() {
    if (cool > 0) return
    cool = 0.19
    shots.push({
      ...ship,
      vx: Math.cos(ship.a) * 14 + ship.vx,
      vy: Math.sin(ship.a) * 14 + ship.vy,
      life: 1.15,
    })
  }
  g.canAuto = true
  g.buttons = [...side, ['ArrowUp', 'Thrust'], [' ', 'Fire']]
  g.press = (k) => {
    if (k === ' ') shoot()
  }
  g.tap = (x, y) => {
    ship.a = Math.atan2(y - ship.y, x - ship.x)
    shoot()
  }
  g.update = (dt, k) => {
    cool -= dt
    shield -= dt
    if (g.auto) {
      let t = rocks.reduce((a, b) => (dist(a, ship) < dist(b, ship) ? a : b))
      const lead = dist(t, ship) / 14
      ship.a = Math.atan2(t.y - ship.y + t.vy * lead, t.x - ship.x + t.vx * lead)
      shoot()
    } else ship.a += axis(k) * dt * 4
    if (k.has('ArrowUp')) {
      ship.vx += Math.cos(ship.a) * dt * 8
      ship.vy += Math.sin(ship.a) * dt * 8
    }
    ship.vx *= Math.exp(-dt * 0.42)
    ship.vy *= Math.exp(-dt * 0.42)
    if (k.has(' ')) shoot()
    for (const o of [ship, ...rocks, ...shots]) {
      o.x = mod(o.x + dt * o.vx, 22)
      o.y = mod(o.y + dt * o.vy, 16)
    }
    for (const b of shots) {
      b.life -= dt
      const i = rocks.findIndex((a) => dist(a, b) < a.size + 0.1)
      if (i >= 0) {
        const [a] = rocks.splice(i, 1)
        b.life = 0
        g.score += 25
        if (a.size > 0.55) for (let j = 0; j < 2; j++) spawn(a.x, a.y, a.size * 0.58)
      }
    }
    shots = shots.filter((b) => b.life > 0)
    for (let a of rocks) {
      a.a += dt * a.spin
      if (shield <= 0 && dist(a, ship) < a.size + 0.4) {
        if (!--lives) g.result = 'Ship destroyed'
        shield = 2
        Object.assign(ship, { x: 11, y: 8, vx: 0, vy: 0 })
      }
    }
    if (!rocks.length) start()
    g.status = 'Wave ' + wave + ' · ' + lives + ' lives'
  }
  g.paint = (d) => {
    stars(d, 22, 16)
    for (const a of rocks) {
      d.shape('hex', a.x, a.y, 2 * a.size, 2 * a.size, C.orange, 0, 0.2, a.a)
      d.shape('hex', a.x, a.y, 1.8 * a.size, 1.82 * a.size, C.ink, 0.1, 0.2, a.a)
      d.dot(a.x + a.size * 0.2, a.y - 0.22 * a.size, 0.19 * a.size, C.slate)
    }
    for (const s of shots) d.dot(s.x, s.y, 0.12, C.gold)
    d.shape(
      'triangle',
      ship.x,
      ship.y,
      1.1,
      1.6,
      shield > 0 ? C.cyan : C.white,
      0.45,
      0.1,
      ship.a + Math.PI / 2,
    )
    d.dot(ship.x, ship.y, 0.16, C.blue, 0.6)
  }
  return g
}
