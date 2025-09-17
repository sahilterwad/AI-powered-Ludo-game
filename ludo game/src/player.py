# src/player.py
from .piece import Piece

class Player:
    def __init__(self, player_id, is_ai=False):
        self.player_id = player_id
        self.is_ai = is_ai
        self.score = 0
        self.pieces_completed = 0
        self.pieces = [Piece(player_id, i) for i in range(4)]

    def update_score(self, points):
        self.score += points

    def piece_completed(self):
        self.pieces_completed += 1
        self.score += 15  # Bonus points
        return self.pieces_completed == 4  # True if player finished all 4 pieces

    def get_pieces(self):
        return self.pieces
