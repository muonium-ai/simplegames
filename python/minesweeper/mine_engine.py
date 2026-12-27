"""Minesweeper board rules and solver interface. No display or file I/O."""
from dataclasses import dataclass
from enum import Enum
import importlib
import random


class CellState(Enum):
    HIDDEN = 0
    REVEALED = 1
    FLAGGED = 2


@dataclass
class Cell:
    is_mine: bool = False
    state: CellState = CellState.HIDDEN
    neighbor_mines: int = 0
    probability: float = 0.0
    was_clicked: bool = False


SOLVERS = ("random_solver", "basic_solver", "subset_solver", "csp_solver")


class Board:
    def __init__(self, width=30, height=16, mines=99, seed=None):
        self.reset_board(width, height, mines, seed)

    def reset_board(self, width, height, mines, seed=None):
        if min(width, height, mines) < 1 or mines > width * height - min(3, width) * min(3, height):
            raise ValueError("Board must leave room for a safe first reveal")
        self.GRID_WIDTH, self.GRID_HEIGHT = width, height
        self.mine_count = self.mines_remaining = mines
        self.grid = [[Cell() for _ in range(width)] for _ in range(height)]
        self.seed = random.randrange(10000) if seed is None else int(seed)
        self.rng = random.Random(self.seed)
        self.game_over = self.victory = False
        self.first_click = True
        self.used_hint_or_quickplay = False
        self.points = self.hints_used = self.total_moves = 0

    def contains(self, x, y):
        return 0 <= x < self.GRID_WIDTH and 0 <= y < self.GRID_HEIGHT

    def get_adjacent_cells(self, x, y):
        return [(nx, ny) for nx in range(x - 1, x + 2) for ny in range(y - 1, y + 2)
                if (nx, ny) != (x, y) and self.contains(nx, ny)]

    def place_mines(self, x, y):
        if not self.first_click:
            return
        safe = {(x, y), *self.get_adjacent_cells(x, y)}
        positions = [(i, j) for i in range(self.GRID_WIDTH) for j in range(self.GRID_HEIGHT)
                     if (i, j) not in safe]
        for i, j in self.rng.sample(positions, self.mine_count):
            self.grid[j][i].is_mine = True
            for nx, ny in self.get_adjacent_cells(i, j):
                self.grid[ny][nx].neighbor_mines += 1
        self.first_click = False

    def reveal_cell(self, x, y):
        if self.game_over or not self.contains(x, y) or self.grid[y][x].state != CellState.HIDDEN:
            return
        if self.first_click:
            self.place_mines(x, y)
        self.total_moves += 1
        if self.grid[y][x].is_mine:
            self.handle_game_over((x, y))
            return
        # Iterative flood fill also works for large empty regions.
        pending = [(x, y)]
        while pending:
            i, j = pending.pop()
            cell = self.grid[j][i]
            if cell.state != CellState.HIDDEN:
                continue
            cell.state = CellState.REVEALED
            if not self.used_hint_or_quickplay:
                self.points += cell.neighbor_mines or 1
            if not cell.neighbor_mines:
                pending.extend(self.get_adjacent_cells(i, j))

    def toggle_flag(self, x, y):
        cell = self.grid[y][x]
        if cell.state == CellState.HIDDEN:
            cell.state = CellState.FLAGGED
            self.mines_remaining -= 1
        elif cell.state == CellState.FLAGGED:
            cell.state = CellState.HIDDEN
            self.mines_remaining += 1
        else:
            return
        self.total_moves += 1

    def play(self, x, y, action="reveal"):
        if self.game_over or not self.contains(x, y):
            return
        if action == "flag":
            self.toggle_flag(x, y)
        elif action == "reveal":
            self.reveal_cell(x, y)
        elif action == "chord":
            self.chord(x, y)
        else:
            raise ValueError(f"Unknown action: {action}")
        self.check_victory()
        self.update_probabilities()

    def chord(self, x, y):
        cell = self.grid[y][x]
        if self.first_click or cell.state != CellState.REVEALED or cell.is_mine:
            return
        near = self.get_adjacent_cells(x, y)
        flags = sum(self.grid[j][i].state == CellState.FLAGGED for i, j in near)
        hidden = [(i, j) for i, j in near if self.grid[j][i].state == CellState.HIDDEN]
        if cell.neighbor_mines == flags + len(hidden):
            for i, j in hidden:
                self.toggle_flag(i, j)
        elif cell.neighbor_mines == flags:
            for i, j in hidden:
                self.reveal_cell(i, j)
                if self.game_over:
                    break

    def hint(self):
        candidates = [(x, y) for y, row in enumerate(self.grid) for x, cell in enumerate(row)
                      if cell.state == CellState.HIDDEN and not cell.is_mine]
        if candidates and not self.game_over:
            self.used_hint_or_quickplay = True
            self.hints_used += 1
            self.play(*self.rng.choice(candidates))

    def quick_start(self):
        if not self.first_click or self.game_over:
            return
        self.used_hint_or_quickplay = True
        self.place_mines(self.rng.randrange(self.GRID_WIDTH), self.rng.randrange(self.GRID_HEIGHT))
        safe = [(x, y) for y, row in enumerate(self.grid) for x, c in enumerate(row) if not c.is_mine]
        for x, y in self.rng.sample(safe, min(5, len(safe))):
            self.reveal_cell(x, y)
        self.check_victory()
        self.update_probabilities()

    def solve_it(self):
        if self.game_over:
            return
        if self.first_click:
            self.place_mines(self.GRID_WIDTH // 2, self.GRID_HEIGHT // 2)
        for row in self.grid:
            for cell in row:
                cell.state = CellState.FLAGGED if cell.is_mine else CellState.REVEALED
        self.mines_remaining = 0
        self.game_over = True

    def handle_game_over(self, clicked_pos):
        self.game_over = True
        x, y = clicked_pos
        self.grid[y][x].was_clicked = True
        for row in self.grid:
            for cell in row:
                if cell.is_mine and cell.state != CellState.FLAGGED:
                    cell.state = CellState.REVEALED

    def _all_safe_revealed(self):
        return all(c.is_mine or c.state == CellState.REVEALED for row in self.grid for c in row)

    def check_victory(self):
        if not self.game_over and not self.first_click:
            all_flagged = self.mines_remaining == 0 and all(
                c.is_mine == (c.state == CellState.FLAGGED) for row in self.grid for c in row
            )
            if all_flagged or self._all_safe_revealed():
                self.handle_victory()
        return self.victory

    def handle_victory(self):
        self.game_over = self.victory = True

    def count_hidden(self):
        return sum(c.state == CellState.HIDDEN for row in self.grid for c in row)

    def metrics(self):
        return {
            "seed": self.seed,
            "moves": self.total_moves,
            "flagged": self.mine_count - self.mines_remaining,
            "mines": self.mine_count,
            "opened": sum(c.state == CellState.REVEALED and not c.is_mine for row in self.grid for c in row),
            "safe": self.GRID_WIDTH * self.GRID_HEIGHT - self.mine_count,
        }

    def update_probabilities(self):
        """Only probability boards need to refresh estimates after actions."""

    def load_solver(self, name):
        if name not in SOLVERS:
            raise ValueError(f"Unknown solver {name!r}. Choose from {', '.join(SOLVERS)}")
        package = f"{__package__}." if __package__ else ""
        return importlib.import_module(f"{package}solvers.{name}").Solver(self)


class ProbabilityBoard(Board):
    def _deduce_certain_moves(self):
        """Scan every revealed numbered cell and derive certain mines / safes
        directly from its local constraint. Returns (mines_set, safes_set)
        of (x, y) tuples. This bypasses update_probabilities, which uses max()
        when refining and therefore loses 'this cell is definitely safe'
        (local_prob = 0) constraints under the base probability."""
        certain_mines = set()
        certain_safes = set()
        for y in range(self.GRID_HEIGHT):
            for x in range(self.GRID_WIDTH):
                cell = self.grid[y][x]
                if cell.state != CellState.REVEALED or cell.neighbor_mines <= 0:
                    continue
                hidden_neighbors = []
                flagged = 0
                for ax, ay in self.get_adjacent_cells(x, y):
                    n = self.grid[ay][ax]
                    if n.state == CellState.FLAGGED:
                        flagged += 1
                    elif n.state == CellState.HIDDEN:
                        hidden_neighbors.append((ax, ay))
                if not hidden_neighbors:
                    continue
                remaining = cell.neighbor_mines - flagged
                if remaining == 0:
                    certain_safes.update(hidden_neighbors)
                elif remaining == len(hidden_neighbors):
                    certain_mines.update(hidden_neighbors)
        return certain_mines, certain_safes

    def autoplay_step(self):
        """Play one turn of the probability solver. Returns True if a move
        was made. Drains all certain deductions per tick, then falls back to
        a lowest-probability guess only when no deduction is available."""
        if self.game_over or self.victory:
            return False

        # First move: start near the center so the mine-free 3x3 around the
        # seed opens up a sizable flood-filled region to build inference from.
        if self.first_click:
            sx = self.GRID_WIDTH // 2
            sy = self.GRID_HEIGHT // 2
            self.play(sx, sy)
            return True

        # Drain all certain deductions this tick — they're free moves.
        moved_any = False
        while True:
            certain_mines, certain_safes = self._deduce_certain_moves()
            if not certain_mines and not certain_safes:
                break
            for x, y in certain_mines:
                cell = self.grid[y][x]
                if cell.state == CellState.HIDDEN:
                    self.toggle_flag(x, y)
                    moved_any = True
            for x, y in certain_safes:
                cell = self.grid[y][x]
                if cell.state != CellState.HIDDEN:
                    continue
                if cell.is_mine:
                    # Should never happen if deduction is sound.
                    self.handle_game_over((x, y))
                    return True
                self.reveal_cell(x, y)
                moved_any = True
        if moved_any:
            self.check_victory()
            self.update_probabilities()
            return True

        # No deduction available — take the lowest-probability guess. Prefer
        # frontier cells (touching a revealed number); fall back to the
        # generic base probability for fully-disconnected hidden regions.
        self.update_probabilities()
        frontier_best = (1.1, None)
        interior_best = (1.1, None)
        for y in range(self.GRID_HEIGHT):
            for x in range(self.GRID_WIDTH):
                cell = self.grid[y][x]
                if cell.state != CellState.HIDDEN:
                    continue
                p = cell.probability
                on_frontier = any(
                    self.grid[ay][ax].state == CellState.REVEALED
                    and self.grid[ay][ax].neighbor_mines > 0
                    for ax, ay in self.get_adjacent_cells(x, y)
                )
                if on_frontier:
                    if p < frontier_best[0]:
                        frontier_best = (p, (x, y))
                elif p < interior_best[0]:
                    interior_best = (p, (x, y))

        target = frontier_best[1] or interior_best[1]
        if target is None:
            return False
        self.play(*target)
        return True

    def calculate_mine_probability(self):
        """Calculate base probability for all unopened cells"""
        unopened_cells = self.count_hidden()
        if unopened_cells == 0:
            return 0
        return self.mines_remaining / unopened_cells

    def update_probabilities(self):
        """Update mine probabilities for all cells"""
        # Set base probability for all hidden cells
        base_prob = self.calculate_mine_probability()
        for y in range(self.GRID_HEIGHT):
            for x in range(self.GRID_WIDTH):
                cell = self.grid[y][x]
                if cell.state == CellState.HIDDEN:
                    cell.probability = base_prob

        # Refine probabilities based on revealed numbers
        for y in range(self.GRID_HEIGHT):
            for x in range(self.GRID_WIDTH):
                cell = self.grid[y][x]
                if cell.state == CellState.REVEALED and cell.neighbor_mines > 0:
                    adjacent_coords = self.get_adjacent_cells(x, y)
                    hidden_adjacent = [(ax, ay) for ax, ay in adjacent_coords
                                     if self.grid[ay][ax].state == CellState.HIDDEN]

                    if hidden_adjacent:
                        # Calculate local probability based on remaining mines
                        remaining_adjacent_mines = cell.neighbor_mines - sum(
                            1 for ax, ay in adjacent_coords
                            if self.grid[ay][ax].state == CellState.FLAGGED
                        )
                        local_prob = remaining_adjacent_mines / len(hidden_adjacent)

                        # Update probabilities of adjacent cells
                        for ax, ay in hidden_adjacent:
                            self.grid[ay][ax].probability = max(
                                self.grid[ay][ax].probability,
                                local_prob
                            )
