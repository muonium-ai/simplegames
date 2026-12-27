import { base, C, range, clamp, mod, timer, palette } from './common.js'

export function evolve(a, w, h) {
  return a.map((v, i) => {
    let count = 0
    for (let u = -1; u <= 1; u++)
      for (let j = -1; j <= 1; j++)
        if (u || j) count += a[mod(Math.floor(i / w) + j, h) * w + mod((i % w) + u, w)]
    return +(count === 3 || (v && count === 2))
  })
}

export function life(seed) {
  const w = 40,
    h = 26,
    g = base(w, h, seed)
  let a = range(w * h).map(() => +(g.random() < 0.21)),
    live = false,
    brush = 0
  function step() {
    a = evolve(a, w, h)
    g.score++
  }
  function paint(x, y) {
    a[Math.floor(x) + w * Math.floor(y)] = brush
  }
  g.tap = (x, y) => {
    brush = 1 - a[Math.floor(x) + w * Math.floor(y)]
    paint(x, y)
  }
  g.drag = paint
  g.buttons = [
    [' ', 'Run / stop'],
    ['n', 'Step'],
    ['c', 'Clear'],
    ['g', 'Glider'],
    ['b', 'Random'],
  ]
  g.press = (k) => {
    if (k === ' ') live = !live
    if (k === 'n') step()
    if (k === 'c') {
      a.fill(0)
      live = false
      g.score = 0
    }
    if (k === 'b') {
      a = a.map(() => +(g.random() < 0.24))
      g.score = 0
    }
    if (k === 'g') for (const i of [0, w + 1, 2 * w - 1, 2 * w, 2 * w + 1]) a[11 * w + 20 + i] = 1
  }
  const tick = timer(0.14, step)
  g.update = (dt) => {
    if (live) tick(dt)
    g.status = (live ? 'Running' : 'Editing') + ' · ' + a.reduce((s, v) => s + v, 0) + ' cells'
  }
  g.paint = (d) =>
    a.forEach((v, i) =>
      d.shape(
        'block',
        (i % w) + 0.5,
        Math.floor(i / w) + 0.5,
        0.92,
        0.92,
        v ? C.mint : C.ink,
        v ? 0.24 : 0,
        v ? 0.65 : 0.08,
      ),
    )
  return g
}

// Two independent wheel springs apply vertical force and pitch torque to each
// chassis. Selection keeps the furthest driver and breeds the next population.
export function cars(seed) {
  const g = base(26, 15, seed),
    r = g.random,
    phase = r() * 10
  const track = (x) =>
    10 + 1.32 * Math.sin(0.46 * x + phase) + 0.57 * Math.sin(1.4 * x) + 0.24 * Math.cos(2.3 * x)
  let gen = 1,
    age = 0,
    speed = 1,
    cam = 0,
    follow = null,
    pop
  function breed() {
    const best = pop
      ?.slice()
      .sort((a, b) => b.best - a.best)
      .slice(0, 4)
    pop = range(12).map((i) => {
      const dna = best
        ? i === 0
          ? best[0].dna
          : range(5).map((j) => clamp(r.pick(best).dna[j] + (r() - 0.5) * 0.36, 0, 1))
        : range(5).map(() => r())
      const [power, length, rad, spring, balance] = dna
      return {
        dna,
        x: 2,
        y: track(2) - 1.5,
        a: 0,
        v: 0,
        vy: 0,
        spin: 0,
        best: 2,
        color: palette[i % 7],
        power: 7 + power * 12,
        len: 0.56 + length * 0.66,
        rad: 0.24 + rad * 0.27,
        stiff: 36 + spring * 75,
        bias: (balance - 0.5) * 0.55,
      }
    })
    age = 0
    cam = 0
    follow = null
  }
  breed()
  g.buttons = [
    ['t', 'Speed'],
    ['n', 'Next generation'],
    ['b', 'Follow leader'],
  ]
  g.press = (k) => {
    if (k === 't') speed = speed === 4 ? 1 : speed * 2
    if (k === 'n') {
      gen++
      breed()
    }
    if (k === 'b') follow = null
  }
  g.tap = (x, y) =>
    (follow = pop.reduce((a, b) =>
      Math.hypot(a.x - x - cam, a.y - y) < Math.hypot(b.x - x - cam, b.y - y) ? a : b,
    ))
  function step(dt) {
    age += dt
    for (const p of pop) {
      if (p.dead) continue
      let lift = 0,
        torque = 0,
        drive = 0
      for (let s of [-1, 1]) {
        const dx = s * p.len * Math.cos(p.a),
          dy = s * p.len * Math.sin(p.a)
        const ground = track(p.x + dx)
        const compression = p.y + dy + 0.38 + p.rad - ground
        if (compression > 0) {
          const force = Math.max(0, p.stiff * compression + 6 * (p.vy + p.spin * dx))
          const slope = (track(p.x + dx + 0.03) - ground) / 0.03
          lift += force
          torque -= (dx + p.bias) * force
          drive += force * (p.power / 24 + slope * 0.52)
        }
      }
      p.v += dt * (drive - 0.11 * p.v * Math.abs(p.v))
      p.vy += dt * (22 - lift)
      p.spin += dt * (torque / (0.55 + p.len * p.len) - p.spin * 2)
      p.x += p.v * dt
      p.y += p.vy * dt
      p.a += p.spin * dt
      p.best = Math.max(p.best, p.x)
      if (Math.abs(p.a) > 1.78 || p.y > 14) p.dead = true
    }
    const leader = pop.reduce((a, b) => (a.x > b.x ? a : b))
    g.score = Math.max(g.score, Math.floor(leader.x - 2))
    cam = Math.max(0, (follow || leader).x - 8)
    if (age > 14 || pop.every((p) => p.dead)) {
      gen++
      breed()
    }
    g.status = 'Generation ' + gen + ' · ' + speed + '× · ' + (14 - age).toFixed(1) + 's'
  }
  g.update = (dt) => {
    for (let i = 0; i < speed * 2; i++) step(dt / 2)
  }
  g.bg = 0x99dcfa
  g.paint = (d) => {
    d.dot(21, 2.8, 1.42, 0xffe998, -1)
    for (let j = 0; j < 8; j++)
      d.dot(mod(j * 5 - cam * 0.19, 40) - 5, 10, 4 + Math.sin(j) * 1.8, 0x6bb9cc, -0.9)
    for (let i = 0; i < 132; i++) {
      const x = i * 0.2,
        y = track(cam + x)
      d.box(x, (15 + y) / 2, 0.211, 15 - y, 0x395775, -0.6)
      d.line(x, y, x + 0.2, track(cam + x + 0.2), 0.15, C.mint, -0.35)
    }
    pop.forEach((p, i) => {
      let z = i * 0.045
      if (p.x < cam - 2 || p.x > cam + 28) return
      d.tile(p.x - cam, p.y, 2 * p.len + 0.46, 0.49, p.dead ? C.slate : p.color, z, p.a)
      d.tile(p.x - cam + 0.34 * Math.sin(p.a), p.y - 0.34 * Math.cos(p.a), p.len, 0.43, p.color, z, p.a)
      for (const s of [-1, 1]) {
        const x = p.x - cam + s * p.len * Math.cos(p.a),
          y = p.y + s * p.len * Math.sin(p.a) + 0.38
        d.dot(x, y, p.rad, C.deep, z + 0.14)
        d.dot(x, y, p.rad * 0.47, C.white, z + 0.16)
      }
      if (p === follow) d.text('▼', p.x - cam, p.y - 1.4, 0.55, C.ink, z + 0.24)
    })
  }
  return g
}
