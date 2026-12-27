import { mergeGame, slider, sudoku, maze } from './puzzles.js'
import { mines, strategies } from './mines.js'
import { snakes, bricks, asteroid, flight, invaders, pong } from './arcade.js'
import { blocks } from './blocks.js'
import { cars, life } from './sim.js'
import { solitaire, blackjack } from './cards.js'
import { chess } from './chess.js'
import { cube } from './cube.js'

const sizes = ['Small', 'Medium', 'Large']
export const settings = {
  slidergame: ['Size', ['3 × 3', '4 × 4', '5 × 5', '6 × 6', '7 × 7', '8 × 8', '9 × 9', '10 × 10']],
  sudoku: ['Difficulty', ['Easy', 'Medium', 'Hard']],
  tetris: ['Start level', Array.from({ length: 9 }, (_, i) => String(i + 1))],
  'grid-maze': ['Size', sizes],
  'hex-maze': ['Size', sizes],
  'multi-snake': ['Racers', ['4 snakes', '10 snakes']],
  'chess-game': ['Players', ['Random', 'Minimax']],
  'chess-autoplay': ['Players', ['Random', 'Minimax']],
  minesweeper: ['Difficulty', ['Beginner', 'Intermediate', 'Expert']],
  'minesweeper-solver': ['Strategy', strategies],
  'minesweeper-probability': ['Difficulty', ['Beginner', 'Intermediate', 'Expert']],
}
export function create(id, seed = 42, mode = 0) {
  switch (id) {
    case '2048':
      return mergeGame(seed)
    case 'slidergame':
      return slider(seed, mode + 3)
    case 'sudoku':
      return sudoku(seed, mode)
    case 'grid-maze':
    case 'hex-maze':
      return maze(seed, id === 'hex-maze', mode)
    case 'tetris':
      return blocks(seed, mode + 1)
    case 'bricks':
      return bricks(seed)
    case 'flappybird':
      return flight(seed)
    case 'pong':
      return pong(seed)
    case 'asteroid':
      return asteroid(seed)
    case 'spaceinvaders':
      return invaders(seed)
    case 'snake':
    case 'multi-snake':
      return snakes(seed, id === 'multi-snake', mode ? 10 : 4)
    case 'gameoflife':
      return life(seed)
    case 'genetic-car':
      return cars(seed)
    case 'blackjack':
      return blackjack(seed)
    case 'klondike':
    case 'solitaire':
      return solitaire(seed, id === 'klondike' ? 1 : 3)
    case 'chess':
    case 'chess-game':
    case 'chess-autoplay':
      return chess(seed, id, mode ? 'minimax' : 'random')
    case 'rubiks':
    case 'rubiks-3d':
      return cube(seed, id === 'rubiks-3d')
    case 'minesweeper':
    case 'minesweeper-probability':
    case 'minesweeper-solver': {
      const bot = id === 'minesweeper-solver'
      const g = mines(seed, id, bot ? 2 : mode, bot ? strategies[mode] : 'Probability')
      g.auto = bot
      return g
    }
    default:
      throw Error('Unknown game ' + id)
  }
}

export { Stage } from './stage.js'
