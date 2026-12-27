import { Chess } from 'chess.js'
import sample from './sample.pgn?raw'
import { base, C, range, timer } from './common.js'
// Turned bases and distinct crowns keep the pieces readable from above.
function piece(d, x, y, { type, color }) {
  const white = color === 'w',
    ivory = white ? 0xfff3d7 : 0x253955,
    trim = white ? 0xc68838 : 0x85bbde
  const ring = (size, z, h, c = ivory) => d.shape('disk', x, y, size, size, c, z, h)
  ring(0.73, 0.1, 0.13)
  ring(0.67, 0.18, 0.05, trim)
  ring(0.55, 0.23, 0.08)
  const height = { p: 0.12, r: 0.22, b: 0.32, n: 0.19, q: 0.4, k: 0.43 }[type]
  ring(0.34, 0.27 + height / 2, height)
  const top = 0.3 + height
  ring(0.48, top, 0.08)
  if (type === 'n') {
    const dir = white ? 1 : -1
    d.shape('tile', x, y, 0.29, 0.39, ivory, top + 0.11, 0.27)
    d.shape('tile', x + 0.1 * dir, y, 0.5, 0.25, ivory, top + 0.23, 0.16)
    for (const side of [-1, 1]) d.ball(x - 0.06 * dir, y + side * 0.11, 0.064, trim, top + 0.32)
  } else if (type === 'r' || type === 'q') {
    ring(0.58, top + 0.08, 0.14)
    for (let i = 0; i < 6; i++) {
      const a = (i * Math.PI) / 3
      d.shape(
        'block',
        x + 0.225 * Math.cos(a),
        y + 0.225 * Math.sin(a),
        0.13,
        0.14,
        type === 'q' ? trim : ivory,
        top + 0.18,
        0.13,
        a,
      )
    }
    if (type === 'q') d.ball(x, y, 0.12, ivory, top + 0.23)
  } else if (type === 'k') {
    ring(0.46, top + 0.1, 0.14, trim)
    d.shape('block', x, y, 0.49, 0.13, ivory, top + 0.23, 0.18)
    d.shape('block', x, y, 0.13, 0.53, ivory, top + 0.23, 0.18)
  } else {
    d.ball(x, y, 0.2, ivory, top + 0.14)
    if (type === 'b') d.ball(x, y, 0.095, trim, top + 0.36)
  }
}
const value = { k: 0, q: 900, r: 500, b: 330, n: 320, p: 100 }
function evaluate(board) {
  let score = 0
  for (const row of board.board())
    for (const p of row) if (p) score += (p.color === 'w' ? 1 : -1) * value[p.type]
  return score
}
function minimax(board, depth, alpha, beta) {
  if (board.isCheckmate()) return board.turn() === 'b' ? 100000 : -100000
  if (board.isDraw()) return 0
  if (!depth) return evaluate(board)
  const white = board.turn() === 'w'
  let best = white ? -Infinity : Infinity
  for (const move of board.moves({ verbose: true })) {
    board.move(move)
    const v = minimax(board, depth - 1, alpha, beta)
    board.undo()
    if (white) {
      best = Math.max(best, v)
      alpha = Math.max(alpha, best)
    } else {
      best = Math.min(best, v)
      beta = Math.min(best, best)
    }
    if (alpha >= beta) break
  }
  return best
}
function choose(board, r, engine) {
  const moves = r.shuffle(board.moves({ verbose: true }))
  if (engine === 'random') return moves[0]
  let best = -Infinity,
    choice
  const sign = board.turn() === 'w' ? 1 : -1
  for (const move of moves) {
    board.move(move)
    const v = sign * minimax(board, 1, -Infinity, Infinity)
    board.undo()
    if (v > best) {
      best = v
      choice = move
    }
  }
  return choice
}
const square = (x, y) => 'abcdefgh'[x] + (8 - y)
export function chess(seed, id, engine = 'random') {
  const g = base(8, 8, seed)
  const replay = id === 'chess',
    versus = id === 'chess-autoplay'
  let board = new Chess(),
    moves = [],
    selected = '',
    targets = [],
    last,
    playing = true,
    start
  g.board = board
  function load(text) {
    const parsed = new Chess()
    parsed.loadPgn(text)
    moves = parsed.history({ verbose: true })
    if (!moves.length) throw Error('PGN contains no moves')
    start = moves[0].before
    board = new Chess(start)
    g.board = board
    g.result = ''
    playing = true
    last = null
    g.score = 0
    refresh()
  }
  function refresh() {
    g.score = board.history().length
    g.status =
      (playing ? '' : 'Paused · ') +
      (board.turn() === 'w' ? 'White' : 'Black') +
      (board.inCheck() ? ' in check' : ' to move') +
      (last ? ' · ' + last.san : '')
    if (board.isGameOver())
      g.result = board.isCheckmate() ? (board.turn() === 'w' ? 'Black' : 'White') + ' wins' : 'Draw'
    else if (replay && g.score === moves.length) g.result = 'Replay complete'
  }
  function play(m) {
    last = board.move(m)
    selected = ''
    targets = []
    refresh()
  }
  function step() {
    if (g.result) return
    play(replay ? moves[g.score] : choose(board, g.random, engine))
  }
  if (replay) {
    load(sample)
    g.load = load
  }
  g.buttons = [
    ['ArrowLeft', 'Back'],
    [' ', 'Run / stop'],
    ['ArrowRight', 'Step'],
  ]
  g.press = (k) => {
    if (k === ' ') playing = !playing
    if (k === 'ArrowLeft') {
      playing = false
      board.undo()
      last = board.history({ verbose: true }).at(-1)
      selected = ''
      targets = []
      g.result = ''
    }
    if (k === 'ArrowRight') {
      playing = false
      step()
    }
    refresh()
  }
  g.tap = (x, y) => {
    if (replay) return
    const sq = square(Math.floor(x), Math.floor(y))
    if (targets.includes(sq)) {
      play({ from: selected, to: sq, promotion: 'q' })
      return
    }
    if (board.get(sq)?.color === board.turn()) {
      selected = sq
      targets = board.moves({ square: sq, verbose: true }).map((m) => m.to)
      if (!versus) playing = false
    } else {
      selected = ''
      targets = []
    }
    refresh()
  }
  g.update = timer(0.68, () => {
    if (playing && !selected) step()
  })
  g.paint = (d) => {
    const rows = board.board()
    for (const y of range(8))
      for (const x of range(8)) {
        const p = rows[y][x],
          s = square(x, y)
        const c =
          selected === s
            ? C.gold
            : targets.includes(s)
              ? C.mint
              : s === last?.from || s === last?.to
                ? 0x9acdea
                : (x + y) % 2
                  ? 0x699a95
                  : 0xdce8d0
        d.box(x + 0.5, y + 0.5, 1, 1, c)
        if (p) piece(d, x + 0.5, y + 0.5, p)
        else if (targets.includes(s)) d.dot(x + 0.5, y + 0.5, 0.125, C.ink)
      }
  }
  refresh()
  return g
}
