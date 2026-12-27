import { base, C, range, timer, palette } from './common.js'

const sizes = [
  [9, 9, 10],
  [16, 16, 40],
  [30, 16, 99],
]
export const strategies = ['Probability', 'Basic', 'Subset', 'CSP', 'Random']

// Only visible clues and player flags enter the inference step.
export function analyze(a, neighbors, remaining, method) {
  const hidden = range(a.length).filter((i) => a[i].state === 0)
  const risk = new Map(),
    rules = []
  const certain = new Map()
  function add(ids, n) {
    if (!ids.length || n < 0 || n > ids.length) return
    if (!n || n === ids.length) for (const i of ids) certain.set(i, n ? 1 : 0)
    const p = n / ids.length
    for (const i of ids) risk.set(i, Math.max(p, risk.get(i) ?? 0))
  }
  a.forEach((cell, i) => {
    if (cell.state !== 1 || cell.mine) return
    const ns = neighbors[i],
      ids = ns.filter((j) => !a[j].state)
    const n = cell.count - ns.filter((j) => a[j].state === 2).length
    if (ids.length) {
      rules.push({ ids, n })
      add(ids, n)
    }
  })
  if (method === 'Subset' || method === 'CSP') {
    for (const x of rules)
      for (const y of rules)
        if (x.ids.length < y.ids.length && x.ids.every((i) => y.ids.includes(i)))
          add(
            y.ids.filter((i) => !x.ids.includes(i)),
            y.n - x.n,
          )
  }
  if (method === 'CSP' && !certain.size) {
    const todo = new Set(risk.keys())
    while (todo.size) {
      const group = [todo.values().next().value],
        constraints = new Set()
      todo.delete(group[0])
      for (let i of group)
        for (const r of rules)
          if (r.ids.includes(i)) {
            constraints.add(r)
            for (const j of r.ids) if (todo.delete(j)) group.push(j)
          }
      // Bound independent components to keep input responsive on dense expert boards.
      if (group.length > 16) continue
      const counts = group.map(() => 0),
        values = new Map()
      let total = 0
      function search(k) {
        if (k === group.length) {
          total++
          group.forEach((i, j) => (counts[j] += values.get(i)))
          return
        }
        const i = group[k]
        for (const bit of [0, 1]) {
          values.set(i, bit)
          let ok = true
          for (const r of constraints) {
            let used = 0,
              unknown = 0
            for (const j of r.ids)
              if (values.has(j)) used += values.get(j)
              else unknown++
            if (used > r.n || used + unknown < r.n) {
              ok = false
              break
            }
          }
          if (ok) search(k + 1)
        }
        values.delete(i)
      }
      search(0)
      if (total)
        group.forEach((i, j) => {
          const p = counts[j] / total
          risk.set(i, p)
          if (p === 0 || p === 1) certain.set(i, p)
        })
    }
  }
  for (const i of hidden) if (!risk.has(i)) risk.set(i, Math.min(1, Math.max(0, remaining / hidden.length)))
  for (const [i, p] of certain) risk.set(i, p)
  return { risk, certain, hidden }
}

export function mines(seed, id, level = 0, method = 'Probability') {
  const [w, h, total] = sizes[level],
    g = base(w, h, seed)
  const a = (g.cells = range(w * h).map(() => ({ state: 0, count: 0, mine: false })))
  const ns = range(a.length).map((i) =>
    range(9).flatMap((k) => {
      const x = (i % w) + (k % 3) - 1,
        y = Math.floor(i / w) + Math.floor(k / 3) - 1
      return k !== 4 && x >= 0 && y >= 0 && x < w && y < h ? [y * w + x] : []
    }),
  )
  let first = true,
    flags = 0,
    flagMode = false
  const show = id === 'minesweeper-probability'
  let data
  function refresh() {
    data = analyze(a, ns, total - flags, method)
    g.status = total - flags + ' mines left · ' + g.score + '/' + (a.length - total) + ' safe'
    if (
      !g.result &&
      (g.score === a.length - total || (flags === total && a.every((c) => c.mine === (c.state === 2))))
    )
      g.result = 'Minefield cleared!'
  }
  refresh()
  function open(i) {
    if (a[i].state || g.result) return
    if (first) {
      const spots = g.random.shuffle(range(a.length).filter((j) => i !== j && !ns[i].includes(j)))
      for (const j of spots.slice(0, total)) {
        a[j].mine = true
        for (const n of ns[j]) a[n].count++
      }
      first = false
    }
    if (a[i].mine) {
      g.result = 'Mine hit'
      a[i].state = 1
      return
    }
    let q = [i]
    while (q.length) {
      const j = q.pop()
      if (a[j].state) continue
      a[j].state = 1
      g.score++
      if (!a[j].count) q.push(...ns[j])
    }
  }
  function act(i, flag) {
    const c = a[i]
    if (!c || g.result) return
    if (flag && c.state !== 1) {
      flags += c.state === 2 ? -1 : 1
      c.state = c.state === 2 ? 0 : 2
    } else if (c.state === 1 && ns[i].filter((j) => a[j].state === 2).length === c.count) {
      for (let j of ns[i]) open(j)
    } else if (!flag) open(i)
    refresh()
  }
  function step() {
    if (first) {
      const mid = Math.floor(h / 2) * w + Math.floor(w / 2)
      if (a[mid].state === 2) act(mid, true)
      act(mid, false)
      return
    }
    const { risk, certain, hidden } = data
    if (!hidden.length) {
      g.auto = false
      return
    }
    if (method === 'Random') act(g.random.pick(hidden), false)
    else if (certain.size) {
      const [i, p] = certain.entries().next().value
      act(i, p === 1)
    } else
      act(
        hidden.reduce((best, i) => (risk.get(i) < risk.get(best) ? i : best)),
        false,
      )
  }
  g.tap = (x, y, right) => act(Math.floor(x) + w * Math.floor(y), right || flagMode)
  g.press = (k) => {
    if (k === 'f') {
      flagMode = !flagMode
      g.buttons[0][1] = flagMode ? 'Flag on' : 'Flag off'
    }
    if (k === 'h') step()
  }
  g.buttons = [
    ['f', 'Flag off'],
    ['h', 'Solver step'],
  ]
  g.canAuto = true
  g.update = timer(0.085, stepIfAuto)
  function stepIfAuto() {
    if (g.auto) step()
  }
  g.paint = (d) =>
    a.forEach((c, i) => {
      const x = (i % w) + 0.5,
        y = Math.floor(i / w) + 0.5,
        reveal = c.state === 1
      d.tile(x, y, 0.94, 0.94, reveal ? C.ink : 0x577493, reveal ? -0.11 : 0)
      if (c.state === 2) {
        d.line(x - 0.17, y - 0.32, x - 0.17, y + 0.32, 0.07, C.white)
        d.shape('triangle', x, y - 0.14, 0.48, 0.51, C.gold, 0.31, 0.05, Math.PI / 2)
      } else if (c.mine && g.result) {
        d.ball(x, y, 0.32, C.red)
        d.dot(x - 0.1, y - 0.09, 0.06, C.white, 0.76)
      } else if (reveal && c.count) d.text(c.count, x, y, 0.63, palette[c.count - 1])
      else if (show && !reveal)
        d.text(Math.round(data.risk.get(i) * 100) + '%', x, y, 0.3, C.white, 0.14, 0.89)
    })
  return g
}
