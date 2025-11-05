import pygame
import random

# Параметры экрана
WIDTH, HEIGHT = 300, 600
GRID_SIZE = 30
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BACKGROUND = (30, 30, 50)  # Темно-синий цвет фона
GRID_COLOR = (80, 80, 100)  # Серый цвет для сетки
PLACED_BLOCK_COLOR = (180, 180, 200)  # Цвет застывших фигур

# Фигуры
SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 1], [1, 1]],
    [[1, 1, 0], [0, 1, 1]],
    [[0, 1, 1], [1, 1, 0]],
    [[1, 1, 1], [0, 1, 0]],
    [[1, 1, 1], [1, 0, 0]],
    [[1, 1, 1], [0, 0, 1]],
]

# Цвета для фигур
COLORS = [
    (255, 0, 0),
    (0, 255, 0),
    (0, 0, 255),
    (255, 255, 0),
    (255, 0, 255),
    (0, 255, 255),
    (128, 128, 128),
]

# Настройки игры
FPS = 30
FALL_DELAY = 12  # Фигура падает раз в N кадров


def draw_grid(surface):
    """Рисует сетку на поверхности."""
    for x in range(0, WIDTH, GRID_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, GRID_SIZE):
        pygame.draw.line(surface, GRID_COLOR, (0, y), (WIDTH, y))


def draw_shape(surface, shape, color, x, y):
    """Рисует фигуру на поверхности."""
    offset_x = x * GRID_SIZE
    offset_y = y * GRID_SIZE
    for i, row in enumerate(shape):
        for j, cell in enumerate(row):
            if cell:
                rect_x = offset_x + j * GRID_SIZE
                rect_y = offset_y + i * GRID_SIZE
                pygame.draw.rect(
                    surface,
                    color,
                    (rect_x, rect_y, GRID_SIZE - 1, GRID_SIZE - 1),
                )


def draw_placed_blocks(surface, grid):
    """Рисует уже упавшие фигуры из сетки."""
    for i, row in enumerate(grid):
        for j, cell in enumerate(row):
            if cell:
                rect_x = j * GRID_SIZE
                rect_y = i * GRID_SIZE
                pygame.draw.rect(
                    surface,
                    PLACED_BLOCK_COLOR,
                    (rect_x, rect_y, GRID_SIZE - 1, GRID_SIZE - 1),
                )


def check_collision(grid, shape, x, y):
    """Проверяет столкновение фигуры с границами или другими блоками."""
    for i, row in enumerate(shape):
        for j, cell in enumerate(row):
            if cell:
                grid_y = y + i
                grid_x = x + j
                if (
                    grid_y < 0
                    or grid_y >= GRID_HEIGHT
                    or grid_x < 0
                    or grid_x >= GRID_WIDTH
                    or grid[grid_y][grid_x]
                ):
                    return True
    return False


def place_shape(grid, shape, x, y):
    """Размещает фигуру в сетке."""
    for i, row in enumerate(shape):
        for j, cell in enumerate(row):
            if cell:
                grid[y + i][x + j] = 1


def rotate_shape(shape):
    """Поворачивает фигуру на 90 градусов по часовой стрелке."""
    return [list(row[::-1]) for row in zip(*shape)]


def clear_full_lines(grid):
    """Удаляет полностью заполненные линии."""
    lines_cleared = 0
    i = 0
    while i < GRID_HEIGHT:
        if all(cell == 1 for cell in grid[i]):
            del grid[i]
            grid.insert(0, [0] * GRID_WIDTH)
            lines_cleared += 1
        else:
            i += 1
    return lines_cleared


def get_new_piece():
    """Возвращает случайную фигуру и её цвет."""
    shape = random.choice(SHAPES)
    color = random.choice(COLORS)
    return shape, color


def spawn_piece(shape):
    """Возвращает начальную позицию для новой фигуры."""
    x = GRID_WIDTH // 2 - len(shape[0]) // 2
    y = 0
    return x, y


def handle_input(event, grid, current_shape, current_x, current_y):
    """Обрабатывает пользовательский ввод."""
    if event.key == pygame.K_ESCAPE:
        return None, current_shape, current_x, current_y, True

    if event.key == pygame.K_LEFT:
        if not check_collision(grid, current_shape, current_x - 1, current_y):
            current_x -= 1
    elif event.key == pygame.K_RIGHT:
        if not check_collision(grid, current_shape, current_x + 1, current_y):
            current_x += 1
    elif event.key == pygame.K_DOWN:
        if not check_collision(
            grid, current_shape, current_x, current_y + 1
        ) and current_y < GRID_HEIGHT - len(current_shape):
            current_y += 1
    elif event.key == pygame.K_UP:
        rotated_shape = rotate_shape(current_shape)
        if not check_collision(grid, rotated_shape, current_x, current_y):
            current_shape = rotated_shape

    return None, current_shape, current_x, current_y, False


def update_game_state(
    grid, current_shape, current_color, current_x, current_y, fall_counter
):
    """Обновляет состояние игры (падение фигуры, создание новой)."""
    fall_counter += 1
    should_quit = False

    if fall_counter >= FALL_DELAY:
        fall_counter = 0
        if not check_collision(
            grid, current_shape, current_x, current_y + 1
        ) and current_y < GRID_HEIGHT - len(current_shape):
            current_y += 1
        else:
            # Фигура достигла дна или столкнулась
            place_shape(grid, current_shape, current_x, current_y)
            clear_full_lines(grid)

            # Создаём новую фигуру
            current_shape, current_color = get_new_piece()
            current_x, current_y = spawn_piece(current_shape)

            # Проверяем, можно ли разместить новую фигуру
            if check_collision(grid, current_shape, current_x, current_y):
                should_quit = True  # Игра окончена

    return (
        current_shape,
        current_color,
        current_x,
        current_y,
        fall_counter,
        should_quit,
    )


def main():
    """Основная функция игры."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()

    # Инициализация игры
    grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    current_shape, current_color = get_new_piece()
    current_x, current_y = spawn_piece(current_shape)
    fall_counter = 0
    running = True

    while running:
        screen.fill(BACKGROUND)
        draw_grid(screen)

        # Обработка событий
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                (
                    _,
                    current_shape,
                    current_x,
                    current_y,
                    should_quit,
                ) = handle_input(
                    event, grid, current_shape, current_x, current_y
                )
                if should_quit:
                    running = False

        # Обновление состояния игры
        (
            current_shape,
            current_color,
            current_x,
            current_y,
            fall_counter,
            game_over,
        ) = update_game_state(
            grid,
            current_shape,
            current_color,
            current_x,
            current_y,
            fall_counter,
        )
        if game_over:
            running = False

        # Отрисовка
        draw_placed_blocks(screen, grid)
        draw_shape(screen, current_shape, current_color, current_x, current_y)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
