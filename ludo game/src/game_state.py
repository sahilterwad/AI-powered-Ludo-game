# src/game_state.py
from .player import Player

class GameState:
    def __init__(self, players, board):
        self.players = players
        self.board = board
        self.current_player_idx = 0
        self.dice_value = None
        self.game_over = False
        self.winner = None
        self.consecutive_sixes = 0
        self.completed_counter = 0  # track finish order for pieces

    def roll_dice(self):
        import random
        self.dice_value = random.randint(1, 6)
        if self.dice_value == 6:
            self.consecutive_sixes += 1
        else:
            self.consecutive_sixes = 0
        # Three consecutive sixes rule: lose turn, no move granted, next player turn
        if self.consecutive_sixes >= 3:
            self.consecutive_sixes = 0
            self.next_turn(force=True)
            return 0
        return self.dice_value

    def get_current_player(self):
        return self.players[self.current_player_idx]

    def get_pieces(self, player_id):
        for player in self.players:
            if player.player_id == player_id:
                return player.get_pieces()
        return []

    def get_valid_moves(self, player_id, dice_value):
        valid_moves = []
        pieces = self.get_pieces(player_id)
        for piece in pieces:
            if self.can_move_piece(piece, dice_value):
                target = self.board.calculate_move(player_id, piece.position, dice_value)
                if target is not None:
                    valid_moves.append((piece, target))
        return valid_moves

    def can_move_piece(self, piece, dice_value):
        if piece.is_completed():
            return False
        if piece.is_in_home():
            if dice_value != 6:
                return False
            start_pos = self.board.get_start_position(piece.player_id)
            # Check if start pos blocked by own piece
            for p in self.get_pieces(piece.player_id):
                if p.position == start_pos and not p.is_in_home() and not p.is_completed():
                    return False
            return True
        target = self.board.calculate_move(piece.player_id, piece.position, dice_value)
        if target is None:
            return False
        # Can't land on own piece unless it is safe cell
        for p in self.get_pieces(piece.player_id):
            if p != piece and p.position == target and not self.board.is_safe_cell(target):
                return False
        return True

    def apply_move(self, player_id, piece, target_position):
        if piece.is_in_home() and target_position == self.board.get_start_position(player_id):
            piece.position = target_position
        else:
            piece.position = target_position
        # Check if piece completed its path
        path = self.board.player_paths.get(player_id, [])
        if target_position == path[-1]:
            piece.complete(self.completed_counter)
            self.completed_counter += 1
            player = self.get_current_player()
            has_won = player.piece_completed()
            if has_won:
                self.game_over = True
                self.winner = player.player_id

        # Capture opponents if not on safe cell
        captured = False
        if not self.board.is_safe_cell(target_position):
            for other_player in self.players:
                if other_player.player_id == player_id:
                    continue
                for opp_piece in other_player.get_pieces():
                    if opp_piece.position == target_position and not opp_piece.is_completed() and not opp_piece.is_in_home():
                        opp_piece.reset_to_home()
                        captured = True
                        self.get_current_player().update_score(10)

        # Determine if player gets another turn
        another_turn = (self.dice_value == 6 or captured or piece.is_in_home())
        if not another_turn:
            self.next_turn()
        return another_turn

    def next_turn(self, force=False):
        # If dice was 6 and not forced, player gets another turn
        if not force and self.dice_value == 6:
            return
        self.current_player_idx = (self.current_player_idx + 1) % len(self.players)
        self.dice_value = None

    def is_game_over(self):
        return self.game_over

    def get_winner(self):
        return self.winner
