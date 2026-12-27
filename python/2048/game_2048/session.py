"""Session state shared by both Flask front ends."""
import uuid

from .game import Game2048


class ServerGame(Game2048):
    def __init__(self):
        self.reset()

    def reset(self):
        super().__init__()
        self.game_id = str(uuid.uuid4())

    reset_game = reset

    @property
    def game_over(self):
        return self.is_game_over()

    @property
    def game_won(self):
        return self.has_won()

    def get_state_dict(self, include_max=True):
        state = {
            "game_id": self.game_id,
            "state": self.grid,
            "score": self.score,
            "total_moves": self.total_moves,
            "status": "won" if self.game_won else "over" if self.game_over else "ongoing",
        }
        if include_max:
            state["max_tile"] = self.max_tile
        return state
