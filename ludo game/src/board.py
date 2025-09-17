# src/board.py

class Board:
    def __init__(self):
        # Define start positions per player
        self.start_positions = {
            1: (6, 14),  # Red
            2: (14, 8),  # Blue
            3: (8, 0),   # Green
            4: (0, 6),   # Yellow
        }
        # Safe cells (stars and starting squares)
        self.safe_cells = [
            (6,14), (14,8), (8,0), (0,6),
            (2,6), (6,2), (8,2), (12,6),
            (6,8), (2,8), (8,12), (12,8),
        ]
        self.player_paths = self._create_player_paths()

    def _create_player_paths(self):
        # Simplified path for demo; ideally, you build the full 52 squares plus home stretch
        path = [
            (6,14),(6,13),(6,12),(6,11),(6,10),(6,9),(5,8),(4,8),
            (3,8),(2,8),(1,8),(0,8),(0,7),(0,6),(1,6),(2,6),
            (3,6),(4,6),(5,6),(6,6),(6,5),(6,4),(6,3),(6,2),
            (6,1),(6,0),(7,0),(8,0),(8,1),(8,2),(8,3),(8,4),
            (8,5),(8,6),(9,6),(10,6),(11,6),(12,6),(13,6),(14,6),
            (14,7),(14,8),(13,8),(12,8),(11,8),(10,8),(9,8),(8,8),
            (8,9),(8,10),(8,11),(8,12),(8,13),(8,14)
        ]
        return {1: path, 2: path, 3: path, 4: path}  # Same path for all 4 in this demo

    def get_start_position(self, player_id):
        return self.start_positions.get(player_id)

    def is_safe_cell(self, position):
        return position in self.safe_cells

    def calculate_move(self, player_id, current_position, steps):
        path = self.player_paths.get(player_id, [])
        if current_position is None:
            # Only allow moving out of home with a 6
            if steps == 6:
                return self.get_start_position(player_id)
            else:
                return None
        try:
            index = path.index(current_position)
        except ValueError:
            return None
        new_index = index + steps
        if new_index >= len(path):
            return None
        return path[new_index]
