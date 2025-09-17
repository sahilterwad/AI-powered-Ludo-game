# src/piece.py

class Piece:
    def __init__(self, player_id, piece_id):
        self.player_id = player_id
        self.piece_id = piece_id
        self.position = None  # None means at home
        self.completed = False
        self.completed_order = -1  # Order when piece finished

    def is_in_home(self):
        return self.position is None

    def is_completed(self):
        return self.completed

    def reset_to_home(self):
        self.position = None
        self.completed = False
        self.completed_order = -1

    def complete(self, order=0):
        self.completed = True
        self.completed_order = order
