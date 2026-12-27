import random
from typing import Dict
from .constants import GAME_SIZE

MILESTONES = (128, 256, 512, 1024, 2048, 4096, 8192, 16384, 32768, 65536)


class Game2048:
    def __init__(self, seed=None):
        self.rng = random.Random(seed) if seed is not None else random
        self.grid = [[0 for _ in range(GAME_SIZE)] for _ in range(GAME_SIZE)]
        self.score = 0
        self.total_moves = 0
        self.highest_tile = 0
        self.max_tile = 2
        self.milestones = dict.fromkeys(MILESTONES, False)
        self.add_new_tile()
        self.add_new_tile()
        self.update_highest_tile()

    def get_state(self) -> Dict:
        return {
            'grid': self.grid,
            'score': self.score,
            'moves': self.total_moves,
            'max_tile': self.max_tile,
            'highest_tile': self.highest_tile,
            'game_over': self.is_game_over(),
            'won': self.has_won()
        }

    def add_new_tile(self) -> None:
        empty_cells = [(i, j) for i in range(GAME_SIZE) 
                      for j in range(GAME_SIZE) if self.grid[i][j] == 0]
        if empty_cells:
            i, j = self.rng.choice(empty_cells)
            self.grid[i][j] = 2 if self.rng.random() < 0.9 else 4

    def update_highest_tile(self) -> None:
        current_max = max(max(row) for row in self.grid)
        if current_max > self.highest_tile:
            self.highest_tile = current_max
            self.max_tile = current_max
            for milestone in sorted(self.milestones.keys()):
                if current_max >= milestone and not self.milestones[milestone]:
                    self.milestones[milestone] = True

    def preview(self, direction):
        """Return the board and score delta without spawning a tile or mutating state."""
        if direction not in ("UP", "DOWN", "LEFT", "RIGHT"):
            raise ValueError(f"Unknown move: {direction}")
        vertical = direction in ("UP", "DOWN")
        reverse = direction in ("RIGHT", "DOWN")
        rows = zip(*self.grid) if vertical else self.grid
        result = []
        score = 0
        for row in rows:
            tiles = [tile for tile in row if tile]
            if reverse:
                tiles.reverse()
            merged = []
            i = 0
            while i < len(tiles):
                tile = tiles[i]
                i += 1
                if i < len(tiles) and tiles[i] == tile:
                    tile *= 2
                    score += tile
                    i += 1
                merged.append(tile)
            merged.extend([0] * (GAME_SIZE - len(merged)))
            result.append(merged[::-1] if reverse else merged)
        if vertical:
            result = [list(row) for row in zip(*result)]
        return result, score

    def pick_move(self):
        for direction in ("DOWN", "LEFT", "RIGHT", "UP"):
            if self.preview(direction)[0] != self.grid:
                return direction
        return None

    def move(self, direction: str) -> bool:
        grid, score = self.preview(direction)
        if grid == self.grid:
            return False
        self.grid = grid
        self.score += score
        self.total_moves += 1
        self.add_new_tile()
        self.update_highest_tile()
        return True

    def metrics(self):
        return {"score": self.score, "moves": self.total_moves, "max_tile": self.max_tile}

    def is_game_over(self) -> bool:
        # Check for empty cells
        if any(0 in row for row in self.grid):
            return False

        # Check for possible merges
        for i in range(GAME_SIZE):
            for j in range(GAME_SIZE-1):
                if self.grid[i][j] == self.grid[i][j+1]:
                    return False
                if self.grid[j][i] == self.grid[j+1][i]:
                    return False
        return True

    def has_won(self) -> bool:
        return self.highest_tile >= 65536
