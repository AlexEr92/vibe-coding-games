import pygame
import sys

# Constants
WIDTH, HEIGHT = 600, 600
BOARD_SIZE = 3
CELL_SIZE = WIDTH // BOARD_SIZE
LINE_WIDTH = 8
WIN_LINE_WIDTH = 8
FONT_SIZE = 80
SPACE = 45
DRAW_COLOR = (100, 100, 100)

# Colors
BG_COLOR = (255, 255, 255)
LINE_COLOR = (0, 0, 0)
X_COLOR = (255, 0, 0)
O_COLOR = (0, 0, 255)


class Game:
    def __init__(self):
        self.board = [
            ["" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)
        ]
        self.current_player = "X"
        self.game_over = False
        self.winner_text = ""
        self.winner = None

    def draw_grid(self, screen):
        """Draw the game grid"""
        screen.fill(BG_COLOR)
        for i in range(1, BOARD_SIZE):
            # Horizontal lines
            pygame.draw.line(
                screen,
                LINE_COLOR,
                (0, i * CELL_SIZE),
                (WIDTH, i * CELL_SIZE),
                LINE_WIDTH,
            )
            # Vertical lines
            pygame.draw.line(
                screen,
                LINE_COLOR,
                (i * CELL_SIZE, 0),
                (i * CELL_SIZE, HEIGHT),
                LINE_WIDTH,
            )

    def draw_board(self, screen):
        """Draw all symbols on the board"""
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                if self.board[row][col] != "":
                    self.draw_symbol(screen, row, col, self.board[row][col])

    def draw_symbol(self, screen, row, col, symbol):
        """Draw X or O at the given position"""
        if symbol == "X":
            pygame.draw.line(
                screen,
                X_COLOR,
                (col * CELL_SIZE + SPACE, row * CELL_SIZE + SPACE),
                (
                    col * CELL_SIZE + CELL_SIZE - SPACE,
                    row * CELL_SIZE + CELL_SIZE - SPACE,
                ),
                WIN_LINE_WIDTH,
            )
            pygame.draw.line(
                screen,
                X_COLOR,
                (col * CELL_SIZE + CELL_SIZE - SPACE, row * CELL_SIZE + SPACE),
                (col * CELL_SIZE + SPACE, row * CELL_SIZE + CELL_SIZE - SPACE),
                WIN_LINE_WIDTH,
            )
        elif symbol == "O":
            center_x = col * CELL_SIZE + CELL_SIZE // 2
            center_y = row * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(
                screen,
                O_COLOR,
                (center_x, center_y),
                CELL_SIZE // 2 - SPACE,
                WIN_LINE_WIDTH,
            )

    def check_winner(self):
        """Check if there's a winner and return the winner symbol or None"""
        # Check rows
        for row in range(BOARD_SIZE):
            if all(cell == "X" for cell in self.board[row]):
                return "X"
            if all(cell == "O" for cell in self.board[row]):
                return "O"

        # Check columns
        for col in range(BOARD_SIZE):
            if all(self.board[row][col] == "X" for row in range(BOARD_SIZE)):
                return "X"
            if all(self.board[row][col] == "O" for row in range(BOARD_SIZE)):
                return "O"

        # Check main diagonal
        if all(self.board[i][i] == "X" for i in range(BOARD_SIZE)):
            return "X"
        if all(self.board[i][i] == "O" for i in range(BOARD_SIZE)):
            return "O"

        # Check anti-diagonal
        if all(
            self.board[i][BOARD_SIZE - 1 - i] == "X"
            for i in range(BOARD_SIZE)
        ):
            return "X"
        if all(
            self.board[i][BOARD_SIZE - 1 - i] == "O"
            for i in range(BOARD_SIZE)
        ):
            return "O"

        return None

    def is_board_full(self):
        """Check if all cells on the board are filled"""
        return all(cell != "" for row in self.board for cell in row)

    def make_move(self, row, col):
        """Make a move at the given position"""
        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return False
        if self.board[row][col] != "":
            return False

        self.board[row][col] = self.current_player

        winner = self.check_winner()
        if winner:
            self.game_over = True
            self.winner = winner
            self.winner_text = f"{winner} Wins!"
        elif self.is_board_full():
            self.game_over = True
            self.winner = None
            self.winner_text = "It's a Draw!"
        else:
            self.current_player = "O" if self.current_player == "X" else "X"

        return True

    def handle_mouse_click(self, x, y):
        """Handle mouse click event"""
        if self.game_over:
            return

        row, col = y // CELL_SIZE, x // CELL_SIZE
        self.make_move(row, col)

    def handle_keydown(self, key):
        """Handle keydown event"""
        if key == pygame.K_ESCAPE:
            return "quit"
        elif key == pygame.K_SPACE or key == pygame.K_r:
            self.reset_game()
            return "reset"
        return None

    def draw_game_over_text(self, screen, font):
        """Draw game over text with appropriate color"""
        if not self.game_over:
            return

        if self.winner == "X":
            text_color = X_COLOR
        elif self.winner == "O":
            text_color = O_COLOR
        else:  # Draw
            text_color = DRAW_COLOR

        text = font.render(self.winner_text, True, text_color)
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(text, text_rect)

    def reset_game(self):
        """Reset the game state"""
        self.board = [
            ["" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)
        ]
        self.current_player = "X"
        self.game_over = False
        self.winner_text = ""
        self.winner = None

    def handle_event(self, event):
        """Handle a single event"""
        if event.type == pygame.QUIT:
            return "quit"

        if event.type == pygame.KEYDOWN:
            return self.handle_keydown(event.key)

        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = pygame.mouse.get_pos()
            self.handle_mouse_click(x, y)

        return None

    def run(self, screen, clock, font):
        """Main game loop"""
        while True:
            self.draw_grid(screen)
            self.draw_board(screen)
            self.draw_game_over_text(screen, font)

            for event in pygame.event.get():
                result = self.handle_event(event)
                if result == "quit":
                    pygame.quit()
                    sys.exit()

            pygame.display.update()
            clock.tick(60)


def main():
    pygame.init()
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tic Tac Toe")
    font = pygame.font.SysFont("comicsans", FONT_SIZE)

    game = Game()
    game.run(screen, clock, font)


if __name__ == "__main__":
    main()
