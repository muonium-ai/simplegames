import { base, C, palette, range, grid, dpad } from './common.js'
const pieces = [
  [
    [0, 0],
    [1, 0],
    [2, 0],
    [3, 0],
  ],
  [
    [0, 0],
    [1, 0],
    [0, 1],
    [1, 1],
  ],
  [
    [1, 0],
    [2, 0],
    [0, 1],
    [1, 1],
  ],
  [
    [0, 0],
    [1, 0],
    [1, 1],
    [2, 1],
  ],
  [
    [0, 0],
    [1, 0],
    [2, 0],
    [1, 1],
  ],
  [
    [0, 0],
    [0, 1],
    [1, 1],
    [2, 1],
  ],
  [
    [2, 0],
    [0, 1],
    [1, 1],
    [2, 1],
  ],
]
function rotate(p) {
  const max = Math.max(...p.map((a) => a[1]))
  return p.map(([x, y]) => [max - y, x])
}
export function clearLines(rows) {
  const left = rows.filter((row) => row.includes(0))
  return [...range(rows.length - left.length).map(() => Array(10).fill(0)), ...left]
}
export function blocks(seed, level = 1) {
  const g = base(10, 20, seed)
  let field = range(20).map(() => Array(10).fill(0)),
    bag = [],
    x,
    y,
    p,
    c,
    lines = 0,
    elapsed = 0
  const fits = (piece, u, v) => piece.every(([i, j]) => field[v + j]?.[u + i] === 0)
  function spawn() {
    if (!bag.length) bag = g.random.shuffle(range(7))
    c = bag.pop()
    p = pieces[c]
    x = 3
    y = 0
    elapsed = 0
    if (!fits(p, x, y)) g.result = 'Stack full'
    g.status = 'Level ' + (level + Math.floor(lines / 10)) + ' · ' + lines + ' rows'
  }
  spawn()
  function place(piece, u, v) {
    const copy = field.map((row) => row.slice())
    for (const [i, j] of piece) copy[j + v][i + u] = palette[c]
    return copy
  }
  function lock() {
    let rows = place(p, x, y)
    let count = rows.filter((row) => !row.includes(0)).length
    g.score += [0, 100, 300, 500, 800][count] * (level + Math.floor(lines / 10))
    lines += count
    field = clearLines(rows)
    spawn()
  }
  function plan() {
    let best = -Infinity,
      choice
    let q = p
    for (let n = 0; n < 4; n++, q = rotate(q)) {
      for (let u = 0; u < 10; u++) {
        if (!fits(q, u, y)) continue
        let v = y
        while (fits(q, u, v + 1)) v++
        const rows = place(q, u, v),
          after = clearLines(rows)
        let penalty = 0,
          prev = null
        for (let j = 0; j < 10; j++) {
          let height = 0
          for (let i = 0; i < 20; i++) {
            if (after[i][j] && !height) height = 20 - i
            if (height && !after[i][j]) penalty += 14
          }
          penalty += height + (prev === null ? 0 : Math.abs(height - prev) * 0.65)
          prev = height
        }
        const val = rows.filter((row) => !row.includes(0)).length * 8 - penalty
        if (val > best) {
          best = val
          choice = [q, u, v]
        }
      }
    }
    if (choice) {
      ;[p, x, y] = choice
      lock()
    }
  }
  g.press = (k) => {
    if (k === 'ArrowDown') {
      if (fits(p, x, y + 1)) {
        y++
        g.score++
      } else lock()
    }
    if (k === 'ArrowUp') {
      const q = rotate(p)
      for (let off of [0, 1, -1, 2, -2])
        if (fits(q, x + off, y)) {
          p = q
          x += off
          break
        }
    }
    if (k === 'ArrowLeft' && fits(p, x - 1, y)) x--
    if (k === 'ArrowRight' && fits(p, x + 1, y)) x++
    if (k === ' ') {
      while (fits(p, x, y + 1)) {
        y++
        g.score += 2
      }
      lock()
    }
  }
  g.canAuto = true
  g.buttons = [...dpad, [' ', 'Drop']]
  g.update = (dt) => {
    elapsed += dt
    if (g.auto) {
      if (elapsed > 0.24) plan()
      return
    }
    if (elapsed > Math.max(0.075, 0.76 * Math.pow(0.85, level - 1 + Math.floor(lines / 10)))) {
      elapsed = 0
      if (fits(p, x, y + 1)) y++
      else lock()
    }
  }
  g.paint = (d) => {
    grid(d, 10, 20, C.ink)
    field.forEach((row, j) =>
      row.forEach((v, i) => {
        if (v) d.tile(i + 0.5, j + 0.5, 0.93, 0.93, v)
      }),
    )
    let ghost = y
    while (fits(p, x, ghost + 1)) ghost++
    for (const [i, j] of p) {
      d.tile(i + x + 0.5, ghost + j + 0.5, 0.9, 0.9, C.slate)
      d.tile(i + x + 0.5, j + y + 0.5, 0.94, 0.94, palette[c], 0.3)
    }
  }
  return g
}
