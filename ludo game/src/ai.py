# src/ai.py
class LudoAI:
    def __init__(self, player_id):
        self.player_id = player_id

    def choose_move(self, game_state, dice_value):
        moves = game_state.get_valid_moves(self.player_id, dice_value)
        if not moves:
            return None
        # Simple heuristic: prefer moves that capture or complete piece
        best_move = moves[0]
        best_score = -1
        for piece, target in moves:
            score = 0
            # Check if move completes piece
            path = game_state.board.player_paths.get(self.player_id, [])
            if target == path[-1]:
                score += 1000
            # Check capture potential
            for player in game_state.players:
                if player.player_id != self.player_id:
                    for opp_piece in player.get_pieces():
                        if opp_piece.position == target:
                            score += 500
            if score > best_score:
                best_score = score
                best_move = (piece, target)
        return best_move
