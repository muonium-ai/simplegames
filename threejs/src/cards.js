import { base, C, range } from './common.js'
const suits = ['♣', '♦', '♠', '♥'],
  ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
const rank = (i) => (i % 13) + 1,
  suit = (i) => Math.floor(i / 13),
  red = (i) => suit(i) % 2
function card(d, i, x, y, z = 0, up = true, active = false) {
  const c = red(i) ? 0xd3314d : C.deep
  d.shape('tile', x, y, 1.78, 2.46, active ? C.gold : C.white, z, 0.05)
  if (!up) {
    d.shape('tile', x, y, 1.61, 2.29, C.blue, z + 0.03, 0.01)
    d.text('◆', x, y, 0.69, C.white, z + 0.04)
    return
  }
  d.text(ranks[i % 13] + suits[suit(i)], x - 0.41, y - 0.93, 0.36, c, z + 0.035, 0.82)
  d.text(suits[suit(i)], x, y + 0.15, 0.96, c, z + 0.036)
}
export function handValue(a) {
  let sum = 0,
    aces = 0
  for (const i of a) {
    sum += rank(i) === 1 ? 11 : Math.min(rank(i), 10)
    if (rank(i) === 1) aces++
  }
  while (sum > 21 && aces) {
    sum -= 10
    aces--
  }
  return sum
}
export function blackjack(seed) {
  const g = base(15, 9, seed),
    deck = g.random.shuffle(range(52))
  const hand = () => [deck.pop(), deck.pop()]
  const player = hand(),
    dealer = hand()
  g.bg = 0x086050
  g.buttons = [
    ['h', 'Hit'],
    ['s', 'Stand'],
  ]
  function finish() {
    const a = handValue(player),
      b = handValue(dealer)
    g.result =
      a > 21
        ? 'Bust'
        : b > 21
          ? 'Dealer busts!'
          : a === b
            ? player.length === 2 && dealer.length !== 2
              ? 'Blackjack!'
              : dealer.length === 2 && player.length !== 2
                ? 'Dealer blackjack'
                : 'Push'
            : a > b
              ? a === 21 && player.length === 2
                ? 'Blackjack!'
                : 'You win!'
              : 'Dealer wins'
    g.score = a
    g.status = 'Dealer ' + b + ' · You ' + a
  }
  if (handValue(player) === 21 || handValue(dealer) === 21) finish()
  else g.status = 'Your hand · ' + handValue(player)
  g.press = (k) => {
    if (k === 'h') {
      player.push(deck.pop())
      g.status = 'Your hand · ' + handValue(player)
      if (handValue(player) > 21) {
        finish()
        return
      }
    }
    if (k === 's' || handValue(player) === 21) {
      while (handValue(dealer) < 17) dealer.push(deck.pop())
      finish()
    }
  }
  g.paint = (d) => {
    for (const [y, list, title] of [
      [2.27, dealer, 'DEALER'],
      [6.98, player, 'YOU'],
    ]) {
      let dx = Math.min(2.05, 12 / list.length)
      d.text(title, 7.5, y - 1.64, 0.43, C.white)
      list.forEach((v, j) =>
        card(
          d,
          v,
          7.5 + (j - (list.length - 1) / 2) * dx,
          y,
          j * 0.07,
          list === player || j !== 1 || !!g.result,
        ),
      )
    }
    d.text('BLACKJACK    •    21', 7.5, 4.5, 0.48, C.mint)
  }
  return g
}
export function solitaire(seed, draw = 1) {
  const g = base(15, 14, seed),
    stock = g.random.shuffle(range(52)),
    waste = [],
    home = range(4).map(() => [])
  const piles = range(7).map((i) => range(i + 1).map(() => stock.pop())),
    covered = range(7)
  g.bg = 0x075848
  let selected = null,
    down = null,
    undo = []
  function locations() {
    const list = [
      { stack: stock, x: 1.5, y: 1.62, type: 'stock' },
      { stack: waste, x: 3.5, y: 1.62, type: 'waste' },
    ]
    home.forEach((stack, i) => list.push({ stack, x: 7.5 + 2 * i, y: 1.62, type: 'home' }))
    piles.forEach((stack, i) =>
      list.push({
        stack,
        x: 1.5 + 2 * i,
        y: 4.55,
        type: 'pile',
        col: i,
        dy: Math.min(0.61, 8 / Math.max(1, stack.length - 1)),
      }),
    )
    return list
  }
  const snapshot = () => undo.push([stock, waste, ...home, ...piles, covered].map((a) => a.slice()))
  function refresh() {
    g.score = home.reduce((s, p) => s + p.length, 0)
    g.status = stock.length + ' in stock · ' + g.score + '/52 home'
    if (g.score === 52) g.result = 'All suits complete!'
  }
  function deal() {
    if (stock.length || waste.length) snapshot()
    if (stock.length) {
      for (let j = 0; j < draw && stock.length; j++) waste.push(stock.pop())
    } else while (waste.length) stock.push(waste.pop())
    selected = null
    refresh()
  }
  function canMove(src, to) {
    if (!src || src.stack === to.stack) return false
    const value = src.stack[src.idx],
      top = to.stack.at(-1)
    if (to.type === 'home')
      return (
        src.idx === src.stack.length - 1 &&
        (top === undefined ? rank(value) === 1 : suit(top) === suit(value) && rank(value) === rank(top) + 1)
      )
    if (to.type === 'pile')
      return top === undefined ? rank(value) === 13 : red(value) !== red(top) && rank(value) === rank(top) - 1
    return false
  }
  function move(to) {
    if (!canMove(selected, to)) return false
    snapshot()
    const { stack, idx, col } = selected
    to.stack.push(...stack.splice(idx))
    if (col !== undefined && covered[col] && covered[col] === stack.length) covered[col]--
    selected = null
    refresh()
    return true
  }
  function hit(x, y) {
    const dest = locations().find(
      (p) =>
        Math.abs(p.x - x) < 0.97 &&
        y >= p.y - 1.28 &&
        y <= p.y + 1.28 + (p.dy || 0) * Math.max(0, p.stack.length - 1),
    )
    if (!dest) return
    dest.idx = dest.dy
      ? Math.min(dest.stack.length - 1, Math.floor((y - dest.y + 1.23) / dest.dy))
      : dest.stack.length - 1
    return dest
  }
  g.tap = (x, y) => {
    const p = hit(x, y)
    down = null
    if (!p) {
      selected = null
      return
    }
    if (p.type === 'stock') {
      deal()
      return
    }
    if (move(p)) return
    if (selected?.stack === p.stack && selected.idx === p.idx) {
      selected = null
      return
    }
    selected = p.idx >= (covered[p.col] || 0) ? p : null
    if (selected) down = p
  }
  g.up = (x, y) => {
    const p = hit(x, y)
    if (down && p && p.stack !== down.stack) move(p)
    down = null
  }
  g.buttons = [
    ['d', 'Deal'],
    ['a', 'To home'],
    ['u', 'Undo'],
  ]
  g.press = (k) => {
    if (k === 'd') deal()
    if (k === 'u' && undo.length) {
      const states = undo.pop()
      ;[stock, waste, ...home, ...piles, covered].forEach((p, i) => p.splice(0, p.length, ...states[i]))
      selected = null
      refresh()
    }
    if (k === 'a') {
      const loc = locations()
      for (const p of loc.filter((p) => ['pile', 'waste'].includes(p.type) && p.stack.length)) {
        selected = { ...p, idx: p.stack.length - 1 }
        if (loc.some((dest) => dest.type === 'home' && move(dest))) return
      }
      selected = null
    }
  }
  g.paint = (d) => {
    for (const p of locations()) {
      const { stack, x, y, type, col, dy } = p
      d.tile(x, y, 1.86, 2.55, 0x074439, -0.42)
      if (!stack.length) {
        d.text(
          type === 'stock' ? '↻' : type === 'home' ? 'A' : type === 'pile' ? 'K' : '',
          x,
          y,
          0.57,
          0x54978b,
          -0.16,
        )
        continue
      }
      for (let i = dy ? 0 : stack.length - 1; i < stack.length; i++) {
        card(
          d,
          stack[i],
          x,
          y + (dy || 0) * i,
          dy ? 0.07 * i : 0,
          type !== 'stock' && !(i < covered[col]),
          selected?.stack === stack && i >= selected.idx,
        )
      }
    }
  }
  refresh()
  return g
}
