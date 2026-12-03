from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
HIGHSCORE_FILE = BASE_DIR / "highscore.json"

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
GAME_TITLE = "Labyrinth Escape"

# Цвета (RGB)
COLOR_BG = (18, 20, 28)
COLOR_WALL = (58, 66, 92)
COLOR_PLAYER = (72, 219, 151)
COLOR_ENEMY = (235, 77, 75)
COLOR_COIN = (249, 202, 36)
COLOR_EXIT = (104, 109, 224)
COLOR_TEXT = (240, 242, 248)
COLOR_OVERLAY = (10, 12, 18)

# Игрок и враг
PLAYER_SPEED = 260.0
PLAYER_SIZE = 28
PLAYER_START_HP = 3
ENEMY_SPEED = 145.0
ENEMY_SIZE = 28
COIN_RADIUS = 9
EXIT_SIZE = 40

# Карта уровня: '#' — стена, 'P' — старт игрока, 'E' — враг, 'C' — монета, 'X' — выход
LEVEL_MAP = [
    "########################",
    "#P.....#.......#......X#",
    "#.###..#.#####.#.#####.#",
    "#.#....#.....#.#.....#.#",
    "#.#.####.###.#.#####.#.#",
    "#.#......#...#...#...#.#",
    "#.######.#.#####.#.###.#",
    "#........#.......#.....#",
    "#.####.#####.###.#####.#",
    "#....#.....#...#.....E.#",
    "####.#.###.#.#.#.###.###",
    "#....#...#.#.#.#...#...#",
    "#.######.#.#.#.###.###.#",
    "#C.......#...#.......C.#",
    "########################",
]
TILE_SIZE = 40