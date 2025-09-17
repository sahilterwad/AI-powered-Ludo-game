class Rules:
    """
    Implements the standard rules of the Ludo board game.

    In traditional Ludo:
    - Each player has 4 pieces that start in their home (starting area)
    - Pieces can only leave home when a 6 is rolled
    - Pieces move clockwise around the board according to dice rolls
    - Landing on an opponent's piece sends that piece back to its home
    - Safe cells protect pieces from being captured
    - Each player has a colored final path leading to their finish area
    - First player to get all pieces to finish wins
    """

    @staticmethod
    def is_valid_move(player_id, piece, target_position, game_state):
        """
        Check if a move is valid according to the rules of Ludo.

        Args:
            player_id (int): ID of the player making the move (1-4)
            piece: The piece being moved
            target_position (tuple): The (x,y) coordinates of the target position
            game_state: Current state of the game

        Returns:
            bool: True if the move is valid, False otherwise
        """
        # Piece must belong to the player
        if piece.player_id != player_id:
            return False

        # Can't move a completed piece
        if piece.is_completed():
            return False

        # Target position must be valid
        if target_position is None:
            return False

        # If piece is in home, it needs a 6 to move out and can only move to the starting position
        if piece.is_in_home():
            if game_state.current_dice_value != 6:
                return False
            # Check if starting position is free or is a safe cell
            start_pos = game_state.get_start_position(player_id)
            if target_position != start_pos:
                return False

            # Check if starting position is blocked by own piece
            for other_piece in game_state.get_pieces(player_id):
                if not other_piece.is_in_home() and not other_piece.is_completed() and other_piece.position == start_pos:
                    return False
            return True

        # Calculate the valid target position based on dice roll
        valid_targets = game_state.calculate_valid_targets(piece, game_state.current_dice_value)
        if target_position not in valid_targets:
            return False

        # Check if there's a piece of the same player at the target position
        for other_piece in game_state.get_pieces(player_id):
            if (other_piece != piece and
                    not other_piece.is_in_home() and
                    not other_piece.is_completed() and
                    other_piece.position == target_position):
                return False  # Can't land on your own piece

        return True

    @staticmethod
    def can_move(player_id, dice_value, game_state):
        """
        Check if the player has any valid moves with the given dice value.

        Args:
            player_id (int): ID of the player
            dice_value (int): Value of the dice roll (1-6)
            game_state: Current state of the game

        Returns:
            bool: True if the player has at least one valid move, False otherwise
        """
        # Store the current dice value
        game_state.current_dice_value = dice_value

        # Get all pieces for the player
        pieces = game_state.get_pieces(player_id)

        # If dice is 6, check if any piece can move out of home
        if dice_value == 6:
            home_pieces = [p for p in pieces if p.is_in_home()]
            if home_pieces:
                start_pos = game_state.get_start_position(player_id)
                # Check if start position is blocked by own piece
                blocked = any(p.position == start_pos for p in pieces
                              if not p.is_in_home() and not p.is_completed())
                if not blocked:
                    return True

        # Check if any piece on the board can move
        for piece in pieces:
            if piece.is_in_home():
                # Home pieces can only move if dice is 6 (checked above)
                continue

            if piece.is_completed():
                # Completed pieces can't move
                continue

            # Generate possible target positions based on dice value
            valid_targets = game_state.calculate_valid_targets(piece, dice_value)

            # If there are any valid targets, player can move
            if valid_targets:
                return True

        return False

    @staticmethod
    def apply_move(player_id, piece, target_position, game_state):
        """
        Apply a move to the game state and handle consequences.

        Args:
            player_id (int): ID of the player making the move
            piece: The piece being moved
            target_position (tuple): The target position
            game_state: Current state of the game

        Returns:
            bool: True if player gets another turn, False otherwise
        """
        # Check if this is a piece coming out of home
        coming_out_of_home = piece.is_in_home()

        # Move the piece
        if coming_out_of_home:
            piece.in_home = False
        piece.position = target_position

        # Check if this piece has reached the finish line
        if game_state.is_finish_position(player_id, target_position):
            piece.completed = True
            # Check if player has won (all pieces completed)
            if all(p.is_completed() for p in game_state.get_pieces(player_id)):
                game_state.set_winner(player_id)
            return True  # Player gets another turn after finishing a piece

        # Check if landed on opponent's piece
        captured = Rules._check_capture(player_id, target_position, game_state)

        # Determine if player gets another turn
        gets_another_turn = (
                game_state.current_dice_value == 6 or  # Rolled a 6
                coming_out_of_home or  # Just came out of home
                captured or  # Captured an opponent's piece
                game_state.is_star_cell(target_position)  # Landed on a star cell (bonus)
        )

        return gets_another_turn

    @staticmethod
    def _check_capture(player_id, position, game_state):
        """
        Check if a player's piece captures opponent pieces.

        Args:
            player_id (int): ID of the player
            position (tuple): Position to check for opponent pieces
            game_state: Current state of the game

        Returns:
            bool: True if a capture occurred, False otherwise
        """
        # Can't capture on safe cells (stars or colored squares)
        if game_state.is_safe_cell(position):
            return False

        captured = False

        # Check for opponent pieces at this position
        for other_player_id in range(1, game_state.num_players + 1):
            if other_player_id == player_id:
                continue  # Skip current player

            for other_piece in game_state.get_pieces(other_player_id):
                if (not other_piece.is_in_home() and
                        not other_piece.is_completed() and
                        other_piece.position == position):
                    # Send opponent piece back to home
                    other_piece.position = None
                    other_piece.in_home = True
                    other_piece.completed = False
                    captured = True

        return captured

    @staticmethod
    def roll_dice():
        """
        Simulate rolling a dice.

        Returns:
            int: A random number between 1 and 6
        """
        import random
        return random.randint(1, 6)

    @staticmethod
    def get_next_player(current_player, gets_another_turn, num_players):
        """
        Determine which player's turn is next.

        Args:
            current_player (int): ID of the current player
            gets_another_turn (bool): Whether current player gets another turn
            num_players (int): Number of active players in the game

        Returns:
            int: ID of the next player
        """
        if gets_another_turn:
            return current_player

        next_player = current_player + 1
        if next_player > num_players:
            next_player = 1

        return next_player