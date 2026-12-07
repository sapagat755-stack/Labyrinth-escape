import sys
from pathlib import Path
import pygame

SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from game import Game  # noqa: E402


def main() -> None:
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass
    game = Game()
    game.run()
    pygame.quit()


if __name__ == "__main__":
    main()