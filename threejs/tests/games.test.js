import test from 'node:test'
import assert from 'node:assert/strict'
import { games } from '../src/catalog.js'
import { existsSync } from 'node:fs'
import { slide, mergeGame, slider, countSolutions, sudoku, maze } from '../src/puzzles.js'
import { clearLines } from '../src/blocks.js'
import { handValue } from '../src/cards.js'
import { letters, turn, solved, stickers } from '../src/cube.js'
import { evolve } from '../src/sim.js'
import { mines, strategies } from '../src/mines.js'
import { snakes, bricks, asteroid, flight, invaders, pong } from '../src/arcade.js'

test('Each game has a distinct route and cover', () => {
  assert.equal(new Set(games.map((g) => g.id)).size, 26)
  for (const { id } of games) assert.ok(existsSync('public/covers/' + id + '.webp'), id)
})
test('2048 merges pairs once and ignores blocked slides', () => {
  const cells = [2, 2, 4, 4, ...Array(12).fill(0)]
  const left = slide(cells, 2)
  assert.deepEqual(left.cells.slice(0, 4), [4, 8, 0, 0])
  assert.equal(left.gained, 12)
  assert.ok(!slide(left.cells, 2).changed)
  const g = mergeGame(22)
  g.cells = left.cells
  g.press('ArrowLeft')
  assert.deepEqual(g.cells, left.cells)
})
test('Sliding puzzle hints solve every board size', () => {
  for (let n = 3; n <= 10; n++) {
    const g = slider(90, n)
    for (let i = 0; i <= 5 * n * n && !g.result; i++) g.press('h')
    assert.ok(g.result)
    assert.deepEqual(
      g.cells,
      Array.from({ length: n * n }, (_, i) => (i + 1) % (n * n)),
    )
  }
})
test('Sudoku has one solution at each difficulty', () => {
  for (let level = 0; level < 3; level++) {
    const g = sudoku(103, level)
    assert.equal(countSolutions(g.cells), 1)
    for (let i = 0; i < 81 && !g.result; i++) g.press('h')
    assert.ok(g.result)
  }
})
test('Maze autoplay takes the shortest route on each grid', () => {
  for (const hex of [true, false])
    for (let size = 0; size < 3; size++) {
      const g = maze(9, hex, size)
      const distance = parseInt(g.status)
      g.auto = true
      for (let i = 0; i < distance; i++) g.update(0.08)
      assert.equal(g.score, distance)
      assert.ok(g.result)
    }
})
test('Solver strategies share the same safe center opening and terminate', () => {
  let board
  for (const strategy of strategies) {
    const g = mines(71, 'minesweeper-solver', 2, strategy)
    g.press('h')
    const mask = g.cells.map((c) => c.mine)
    assert.equal(mask.filter(Boolean).length, 99)
    assert.equal(g.cells[8 * 30 + 15].count, 0)
    assert.deepEqual(mask, board ?? mask)
    board = mask
    for (let i = 0; i < 480 && !g.result; i++) g.press('h')
    assert.ok(g.result, strategy)
  }
})
test('Cube turns preserve stickers and are reversible', () => {
  const list = stickers()
  assert.equal(list.length, 54)
  for (const face of letters) {
    turn(list, face)
    assert.ok(!solved(list))
    turn(list, face + "'")
    assert.ok(solved(list))
    for (let i = 0; i < 4; i++) turn(list, face)
    assert.ok(solved(list))
  }
})
test('Blackjack aces convert to one as needed', () => {
  assert.equal(handValue([0, 12]), 21)
  assert.equal(handValue([0, 13, 8]), 21)
  assert.equal(handValue([0, 13, 12]), 12)
})
test('Life blinker oscillates', () => {
  const row = Array(25).fill(0)
  row.fill(1, 11, 14)
  const column = evolve(row, 5, 5)
  assert.notDeepEqual(column, row)
  assert.deepEqual(evolve(column, 5, 5), row)
})
test('Tetris clears two lines and keeps remaining blocks', () => {
  const full = Array(10).fill(1),
    empty = Array(10).fill(0),
    top = [1, ...empty.slice(1)]
  assert.deepEqual(clearLines([top, full, full]), [empty, empty, top])
})
for (const game of [snakes, bricks, asteroid, flight, invaders, pong]) {
  test(game.name + ' runs in autoplay with a repeatable seed', () => {
    function run() {
      const g = game(52),
        keys = new Set()
      g.auto = true
      for (let i = 0; i < 3600 && !g.result; i++) g.update(1 / 120, keys)
      return [g.score, g.status, g.result]
    }
    assert.deepEqual(run(), run())
  })
}
