import pygame
from .game_state import GameState
from .board import Board
from .player import Player
from .ai import LudoAI

WIDTH, HEIGHT = 600, 600
CELL = WIDTH // 15

RED    = (230, 53, 53)
GREEN  = (61, 196, 78)
YELLOW = (253, 211, 49)
BLUE   = (86, 151, 255)
WHITE  = (255, 255, 255)
BLACK  = (20, 20, 20)
SAFE   = (243, 228, 85)
HOME_BASE = {
    1: (CELL * 1.5, CELL * 1.5),     # Red
    2: (CELL * 13.5, CELL * 1.5),    # Blue
    3: (CELL * 1.5, CELL * 13.5),    # Green
    4: (CELL * 13.5, CELL * 13.5),   # Yellow
}
PIECE_OFFSETS = [
    (-0.7, -0.7), (0.7, -0.7),
    (-0.7, 0.7),  (0.7, 0.7)
]
PIECE_RADIUS = int(CELL * 0.36)

# Classic Ludo safe zone (star) locations relative to grid
SAFE_CELLS = [
    (1,6), (6,1),  # Red
    (8,0), (13,6), # Green
    (6,8), (0,8),  # Blue
    (8,13),(8,14), # Yellow
]

def draw_star(surface, color, center, radius):
    points = []
    for i in range(5):
        angle = i * 144 * 3.1416 / 180
        x = center[0] + radius * 0.95 * pygame.math.cos(angle)
        y = center[1] + radius * 0.95 * pygame.math.sin(angle)
        points.append((x, y))
    pygame.draw.polygon(surface, color, points)

class LudoGUI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Ludo AI vs Player")
        self.clock = pygame.time.Clock()
        self.board = Board()
        self.players = [Player(1, False), Player(2, True)]
        self.game = GameState(self.players, self.board)
        self.ai = LudoAI(2)
        self.font = pygame.font.SysFont('Arial', 20, bold=True)
        self.message = "Player 1's turn: Roll dice."

    def draw_board(self):
        self.screen.fill(WHITE)

        # Home bases
        pygame.draw.rect(self.screen, RED,    (0, 0, CELL*6, CELL*6))
        pygame.draw.rect(self.screen, GREEN,  (0, CELL*9, CELL*6, CELL*6))
        pygame.draw.rect(self.screen, BLUE,   (CELL*9, 0, CELL*6, CELL*6))
        pygame.draw.rect(self.screen, YELLOW, (CELL*9, CELL*9, CELL*6, CELL*6))

        # Ludo path background (white cross)
        pygame.draw.rect(self.screen, WHITE, (CELL*6, 0, CELL*3, CELL*15))
        pygame.draw.rect(self.screen, WHITE, (0, CELL*6, CELL*15, CELL*3))

        # Home path stripes for each player
        pygame.draw.rect(self.screen, RED,    (CELL*6, CELL*1, CELL, CELL*5))
        pygame.draw.rect(self.screen, BLUE,   (CELL*9, CELL*6, CELL*5, CELL))
        pygame.draw.rect(self.screen, GREEN,  (CELL*6, CELL*9, CELL, CELL*5))
        pygame.draw.rect(self.screen, YELLOW, (CELL*1, CELL*8, CELL*5, CELL))

        # Draw safe star cells
        for (gx, gy) in SAFE_CELLS:
            cx, cy = int(gx*CELL + CELL/2), int(gy*CELL + CELL/2)
            draw_star(self.screen, SAFE, (cx, cy), CELL*0.23)
            pygame.draw.circle(self.screen, BLACK, (cx, cy), int(CELL*0.24), 2)

        # Central star (four colored triangles)
        center = (CELL*6, CELL*6, CELL*3, CELL*3)
        pygame.draw.polygon(self.screen, RED,    [(CELL*6,CELL*6), (CELL*7.5,CELL*7.5), (CELL*6,CELL*9)])
        pygame.draw.polygon(self.screen, GREEN,  [(CELL*6,CELL*9), (CELL*7.5,CELL*7.5), (CELL*9,CELL*9)])
        pygame.draw.polygon(self.screen, BLUE,   [(CELL*6,CELL*6), (CELL*9,CELL*6), (CELL*7.5,CELL*7.5)])
        pygame.draw.polygon(self.screen, YELLOW, [(CELL*9,CELL*6), (CELL*7.5,CELL*7.5), (CELL*9,CELL*9)])

        # Bold outlines
        for rect in [(0,0,CELL*6,CELL*6), (CELL*9,0,CELL*6,CELL*6),
                     (0,CELL*9,CELL*6,CELL*6), (CELL*9,CELL*9,CELL*6,CELL*6), (CELL*6,CELL*6,CELL*3,CELL*3)]:
            pygame.draw.rect(self.screen, BLACK, rect, 4)
            
        # Bold grid
        for i in range(16):
            lw = 2 if i in (0, 6, 9, 15) else 1
            pygame.draw.line(self.screen, BLACK, (CELL*i, 0), (CELL*i, HEIGHT), lw)
            pygame.draw.line(self.screen, BLACK, (0, CELL*i), (WIDTH, CELL*i), lw)

    def draw_pieces(self):
        color_for = {1: RED, 2: BLUE, 3: GREEN, 4: YELLOW}
        for player in self.players:
            base_pos = HOME_BASE.get(player.player_id)
            color = color_for.get(player.player_id, BLACK)
            for i, piece in enumerate(player.pieces):
                if piece.is_in_home():
                    dx, dy = PIECE_OFFSETS[i]
                    px = base_pos[0] + dx * CELL * 1.35
                    py = base_pos[1] + dy * CELL * 1.35
                    pygame.draw.circle(self.screen, color, (int(px), int(py)), PIECE_RADIUS)
                    pygame.draw.circle(self.screen, BLACK, (int(px), int(py)), PIECE_RADIUS, 3)
                else:
                    # TODO: Place on the path based on piece.position (add Board-to-pixel conversion)
                    pass

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if self.game.dice_value is None and self.game.get_current_player().player_id == 1:
                        if event.key == pygame.K_r:
                            dice_roll = self.game.roll_dice()
                            self.message = f"Dice rolled: {dice_roll}"
                    elif self.game.get_current_player().player_id == 1 and self.game.dice_value is not None:
                        if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]:
                            piece_idx = event.key - pygame.K_1
                            piece = self.players[0].pieces[piece_idx]
                            valid_moves = self.game.get_valid_moves(1, self.game.dice_value)
                            for p, t in valid_moves:
                                if p == piece:
                                    another = self.game.apply_move(1, p, t)
                                    self.message = f"Moved piece {piece_idx + 1}"
                                    if self.game.is_game_over():
                                        self.message = f"Player {self.game.get_winner()} wins!"
                                    break

            if self.game.get_current_player().player_id == 2 and not self.game.is_game_over():
                if self.game.dice_value is None:
                    self.game.roll_dice()
                    pygame.time.wait(500)
                else:
                    move = self.ai.choose_move(self.game, self.game.dice_value)
                    if move:
                        piece, target = move
                        another = self.game.apply_move(2, piece, target)
                        self.message = "AI moved a piece."
                    else:
                        self.game.next_turn()
                        self.message = "AI skipped turn"
                    pygame.time.wait(500)

            self.draw_board()
            self.draw_pieces()

            text = self.font.render(self.message, True, (0, 0, 0))
            self.screen.blit(text, (22, 14))
            player_turn = self.font.render(f"Current Player: {self.game.get_current_player().player_id}", True, (0,0,200))
            self.screen.blit(player_turn, (22, 40))

            pygame.display.flip()
            self.clock.tick(30)

        pygame.quit()
