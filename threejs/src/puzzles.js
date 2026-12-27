import { base, C, range, timer, dirs, arrows, dpad } from './common.js'

export function slide(cells, dir) {
  const out = Array(16).fill(0)
  let gained = 0
  for (let row = 0; row < 4; row++) {
    const indices = range(4).map((i) => (dir % 2 ? row + i * 4 : row * 4 + i))
    if (dir < 2) indices.reverse()
    const values = indices.map((i) => cells[i]).filter(Boolean)
    let k = 0
    for (let i = 0; i < values.length; i++) {
      let n = values[i]
      if (n === values[i + 1]) {
        n *= 2
        i++
        gained += n
      }
      out[indices[k++]] = n
    }
  }
  return { cells: out, gained, changed: out.some((n, i) => cells[i] !== n) }
}

export function mergeGame(seed) {
  const g = base(4, 4, seed)
  g.cells = Array(16).fill(0)
  function spawn() {
    const i = g.random.pick(range(16).filter((i) => !g.cells[i]))
    g.cells[i] = g.random() < 0.9 ? 2 : 4
  }
  spawn()
  spawn()
  let moves = 0,
    passed = false
  g.buttons = dpad
  function move(dir) {
    const m = slide(g.cells, dir)
    if (!m.changed) return
    g.cells = m.cells
    g.score += m.gained
    moves++
    spawn()
    const top = Math.max(...g.cells)
    if (top >= 2048) passed = true
    g.status = (passed ? '2048 reached · ' : '') + moves + ' moves · Best tile ' + top
    if (!dirs.some((_, i) => slide(g.cells, i).changed)) g.result = passed ? '2048 reached!' : 'No moves left'
  }
  g.press = (k) => {
    if (arrows.includes(k)) move(arrows.indexOf(k))
  }
  g.swipe = (x, y) => move(Math.abs(x) > Math.abs(y) ? (x > 0 ? 0 : 2) : y > 0 ? 1 : 3)
  g.update = timer(0.14, () => {
    if (g.auto) {
      let best = -Infinity,
        pick
      for (let i = 0; i < 4; i++) {
        const m = slide(g.cells, i)
        if (!m.changed) continue
        const value =
          m.gained +
          m.cells.filter((n) => !n).length * 30 +
          m.cells.reduce((s, n, j) => s + n * (Math.floor(j / 4) + (j % 4)) * 0.15, 0)
        if (value > best) {
          pick = i
          best = value
        }
      }
      if (pick !== undefined) move(pick)
    }
  })
  g.canAuto = true
  g.paint = (d) =>
    g.cells.forEach((n, i) => {
      let x = (i % 4) + 0.5,
        y = Math.floor(i / 4) + 0.5
      const colors = [
        C.base,
        0xd7e4ee,
        0xffdaa5,
        C.gold,
        C.orange,
        C.red,
        C.pink,
        C.purple,
        C.blue,
        C.cyan,
        C.mint,
        0xe5ff71,
      ]
      d.tile(x, y, 0.92, 0.92, colors[Math.min(11, n ? Math.log2(n) : 0)])
      if (n) d.text(n, x, y, n > 999 ? 0.32 : n > 99 ? 0.39 : 0.52, C.deep, 0.14, 0.85)
    })
  return g
}

export function slider(seed, n = 4) {
  const g = base(n, n, seed),
    a = (g.cells = range(n * n).map((i) => (i + 1) % (n * n)))
  let empty = a.length - 1,
    trail = [],
    moves = 0
  function near(i) {
    return range(a.length).filter(
      (j) => Math.abs((i % n) - (j % n)) + Math.abs(Math.floor(i / n) - Math.floor(j / n)) === 1,
    )
  }
  function swap(i, play) {
    if (!near(empty).includes(i)) return
    const prev = empty
    ;[a[empty], a[i]] = [a[i], a[empty]]
    empty = i
    if (trail.at(-1) === i) trail.pop()
    else trail.push(prev)
    if (play) {
      moves++
      g.score = moves
      g.status = moves + ' moves'
      if (a.every((v, j) => v === (j + 1) % a.length)) g.result = 'Puzzle solved!'
    }
  }
  for (let i = 0; i < n * n * 5; i++)
    swap(g.random.pick(near(empty).filter((j) => j !== trail.at(-1))), false)
  if (a.every((v, i) => v === (i + 1) % a.length)) swap(near(empty)[0], false)
  g.tap = (x, y) => swap(Math.floor(x) + n * Math.floor(y), true)
  g.press = (k) => {
    const dir = arrows.indexOf(k)
    if (dir >= 0) {
      const [dx, dy] = dirs[dir]
      swap(empty + dx + n * dy, true)
    } else if (k === 'h') swap(trail.at(-1), true)
  }
  g.buttons = [...dpad, ['h', 'Hint']]
  g.update = timer(0.09, () => {
    if (g.auto) g.press('h')
  })
  g.canAuto = true
  g.paint = (d) =>
    a.forEach((v, i) => {
      if (!v) return
      const x = (i % n) + 0.5,
        y = Math.floor(i / n) + 0.5
      d.tile(x, y, 0.91, 0.91, v === i + 1 ? C.mint : C.blue)
      d.text(v, x, y, 0.44, C.white)
    })
  return g
}

function candidates(a, i) {
  const x = i % 9,
    y = Math.floor(i / 9),
    used = new Set()
  for (let k = 0; k < 9; k++) {
    used.add(a[9 * y + k])
    used.add(a[9 * k + x])
    used.add(a[27 * Math.floor(y / 3) + 3 * Math.floor(x / 3) + 9 * Math.floor(k / 3) + (k % 3)])
  }
  return range(9)
    .map((n) => n + 1)
    .filter((n) => !used.has(n))
}
export function countSolutions(a, limit = 2) {
  let pos = -1,
    opts
  for (let i = 0; i < 81; i++)
    if (!a[i]) {
      const c = candidates(a, i)
      if (!c.length) return 0
      if (pos < 0 || c.length < opts.length) {
        pos = i
        opts = c
      }
    }
  if (pos === -1) return 1
  let n = 0
  for (let v of opts) {
    a[pos] = v
    n += countSolutions(a, limit - n)
    a[pos] = 0
    if (n >= limit) break
  }
  return n
}
export function sudoku(seed, level = 1) {
  const g = base(9, 9, seed),
    shuffle = g.random.shuffle
  const order = () => shuffle(range(3)).flatMap((b) => shuffle(range(3)).map((i) => b * 3 + i))
  const nums = shuffle(range(9)).map((n) => n + 1),
    cols = order()
  const answer = order().flatMap((y) => cols.map((x) => nums[(y * 3 + Math.floor(y / 3) + x) % 9]))
  const a = (g.cells = [...answer])
  let left = [35, 45, 53][level]
  for (const i of shuffle(range(81))) {
    a[i] = 0
    if (countSolutions(a) !== 1) a[i] = answer[i]
    else if (!--left) break
  }
  const fixed = a.map(Boolean)
  let cursor = a.indexOf(0)
  function set(i, n) {
    if (fixed[i]) return
    a[i] = n
    g.score = a.filter((v, k) => !fixed[k] && v === answer[k]).length
    const wrong = a.filter((v, k) => v && v !== answer[k]).length
    g.status = wrong ? wrong + ' incorrect' : a.filter((n) => !n).length + ' empty'
    if (a.every((v, k) => v === answer[k])) g.result = 'Sudoku solved!'
  }
  g.tap = (x, y) => (cursor = Math.floor(y) * 9 + Math.floor(x))
  g.press = (k) => {
    if (arrows.includes(k)) {
      const [dx, dy] = dirs[arrows.indexOf(k)]
      cursor = (cursor + dx + dy * 9 + 81) % 81
    }
    if (/^[0-9]$/.test(k) || k === 'Backspace' || k === 'Delete') set(cursor, +k || 0)
    if (k === 'h') {
      let i = !a[cursor] || a[cursor] !== answer[cursor] ? cursor : a.findIndex((v, k) => v !== answer[k])
      if (i >= 0) {
        cursor = i
        set(i, answer[i])
      }
    }
  }
  g.buttons = [
    ...nums
      .slice()
      .sort()
      .map((n) => [String(n), String(n)]),
    ['0', 'Clear'],
    ['h', 'Hint'],
  ]
  g.canAuto = true
  g.update = timer(0.13, () => {
    if (!g.auto) return
    const pending = range(81).filter((i) => a[i] !== answer[i])
    if (!pending.length) return
    const wrong = pending.find((i) => a[i])
    const i = wrong ?? pending.sort((u, v) => candidates(a, u).length - candidates(a, v).length)[0]
    cursor = i
    set(i, answer[i])
  })
  g.paint = (d) =>
    a.forEach((v, i) => {
      const x = i % 9,
        y = Math.floor(i / 9),
        sel = i === cursor
      const neighbor = x === cursor % 9 || y === Math.floor(cursor / 9)
      const gap = 0.052
      d.box(x + 0.5, y + 0.5, 0.97, 0.97, sel ? C.gold : neighbor ? 0xb9e6ff : 0xe8f0f4)
      if (v) d.text(v, x + 0.5, y + 0.5, 0.6, fixed[i] ? C.ink : v === answer[i] ? 0x08765d : 0xce2440)
      if (i < 9 && i % 3 === 0 && i) {
        d.box(i, 4.5, gap * 2, 9, C.deep, 0.12)
        d.box(4.5, i, 9, gap * 2, C.deep, 0.12)
      }
    })
  return g
}

export function maze(seed, hex = false, size = 1) {
  const n = [9, 13, 19][size],
    radius = [4, 6, 8][size]
  const steps = hex
    ? [
        [1, 0],
        [0, 1],
        [-1, 1],
        [-1, 0],
        [0, -1],
        [1, -1],
      ]
    : dirs
  const keys = hex ? ['e', 'w', 'a', 'q', 'd', 's'] : arrows
  const g = base(hex ? Math.sqrt(3) * (radius * 2 + 1) + 0.2 : n, hex ? radius * 3 + 2.2 : n, seed)
  const all = new Map()
  for (let y = hex ? -radius : 0; y < (hex ? radius + 1 : n); y++)
    for (let x = hex ? -radius : 0; x < (hex ? radius + 1 : n); x++) {
      if (hex && Math.abs(x + y) > radius) continue
      all.set([x, y].join(), {
        x,
        y,
        px: hex ? g.w / 2 + Math.sqrt(3) * (x + y / 2) : x + 0.5,
        py: hex ? g.h / 2 + 1.5 * y : y + 0.5,
        edges: new Map(),
      })
    }
  const cells = [...all.values()],
    stack = [cells[0]]
  cells[0].seen = true
  while (stack.length) {
    const cur = stack.at(-1)
    const options = steps
      .map(([x, y], i) => [all.get([cur.x + x, cur.y + y].join()), i])
      .filter(([c]) => c && !c.seen)
    if (!options.length) {
      stack.pop()
      continue
    }
    const [next, i] = g.random.pick(options)
    cur.edges.set(i, next)
    next.edges.set((i + steps.length / 2) % steps.length, cur)
    next.seen = true
    stack.push(next)
  }
  const target = cells.at(-1),
    queue = [target]
  target.dist = 0
  for (const c of queue)
    for (const next of c.edges.values())
      if (next.dist == null) {
        next.dist = c.dist + 1
        next.parent = c
        queue.push(next)
      }
  let player = cells[0]
  const trail = new Set([player])
  g.status = player.dist + ' steps to goal'
  function move(c) {
    if (!c) return
    player = c
    trail.add(c)
    g.score++
    g.status = c.dist + ' steps to goal'
    if (c === target) g.result = 'Maze complete!'
  }
  g.press = (k) => move(player.edges.get(keys.indexOf(k)))
  g.tap = (x, y) => {
    for (const c of player.edges.values()) if (Math.hypot(x - c.px, y - c.py) < (hex ? 0.9 : 0.55)) move(c)
  }
  g.buttons = hex ? keys.map((k) => [k, k.toUpperCase()]) : dpad
  g.canAuto = true
  g.update = timer(0.075, () => {
    if (g.auto) move(player.parent)
  })
  g.paint = (d) => {
    for (const c of cells) {
      const x = c.px,
        y = c.py
      if (trail.has(c)) d.dot(x, y, 0.115, C.mint)
      for (let i = 0; i < steps.length; i++)
        if (!c.edges.has(i)) {
          const point = (a) => [
            x + Math.cos(a) * (hex ? 1 : Math.SQRT1_2),
            y + Math.sin(a) * (hex ? 1 : Math.SQRT1_2),
          ]
          const a = (Math.PI * 2) / steps.length
          d.wall(...point(a * (i - 0.5)), ...point(a * (i + 0.5)), hex ? 0.085 : 0.066, C.cyan)
        }
    }
    d.tile(target.px, target.py, 0.54, 0.54, C.gold)
    d.ball(player.px, player.py, hex ? 0.44 : 0.32, C.mint)
  }
  return g
}
