"""Use Kociemba's own turn definitions for both the solver and the flat cube."""
import random

import kociemba
from kociemba.pykociemba.cubiecube import CubieCube, moveCube

FACES = "URFDLB"
SOLVED = "".join(face * 9 for face in FACES)
TURNS = {"": 1, "2": 2, "'": 3}


class Cube:
    def __init__(self, seed=None):
        self.rng = random.Random(seed) if seed is not None else random
        self.state = CubieCube()
        self.move_history = []
        self.current_move = ""

    def notation(self):
        return self.state.toFaceCube().to_String()

    @property
    def faces(self):
        stickers = self.notation()
        return {
            face: [list(stickers[i:i+3]) for i in range(offset, offset+9, 3)]
            for face, offset in zip(FACES, range(0, 54, 9))
        }

    def apply_move(self, move):
        if not move or move[0] not in FACES or move[1:] not in TURNS:
            raise ValueError(f"Invalid move: {move}")
        turn = moveCube[FACES.index(move[0])]
        for _ in range(TURNS[move[1:]]):
            self.state.multiply(turn)
        self.current_move = move
        self.move_history.append(move)

    def scramble(self, moves=20):
        choices = [face + suffix for suffix in ("", "'") for face in "FRUBLD"]
        for _ in range(moves):
            self.apply_move(self.rng.choice(choices))
        return f"Scrambled with {moves} moves"

    def is_solved(self):
        return self.notation() == SOLVED

    def solution(self):
        return [] if self.is_solved() else kociemba.solve(self.notation()).split()
