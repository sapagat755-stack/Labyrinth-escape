import json
import pygame
from enemy import Enemy
from player import Player
from settings import (
    COLOR_BG,
    COLOR_COIN,
    COLOR_EXIT,
    COLOR_OVERLAY,
    COLOR_TEXT,
    COLOR_WALL,
    COIN_RADIUS,
    EXIT_SIZE,
    HIGHSCORE_FILE,
    LEVEL_MAP,
    PLAYER_START_HP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    TILE_SIZE,
)


class Wall(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, size: int) -> None:
        super().__init__()
        self.image = pygame.Surface((size, size))
        self.image.fill(COLOR_WALL)
        self.rect = self.image.get_rect(topleft=(x, y))


class Coin(pygame.sprite.Sprite):
    def __init__(self, center_x: int, center_y: int) -> None:
        super().__init__()
        diameter = COIN_RADIUS * 2
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        pygame.draw.circle(self.image, COLOR_COIN, (COIN_RADIUS, COIN_RADIUS), COIN_RADIUS)
        self.rect = self.image.get_rect(center=(center_x, center_y))


class Game:
    def __init__(self) -> None:
        self.font = pygame.font.SysFont("arial", 22, bold=True)
        self.big_font = pygame.font.SysFont("arial", 42, bold=True)
        self.state = "MENU"  # MENU, PLAYING, PAUSED, GAME_OVER, WIN
        self.high_score = self._load_highscore()
        self.reset_level()

    def _load_highscore(self) -> int:
        if not HIGHSCORE_FILE.exists():
            return 0
        try:
            data = json.loads(HIGHSCORE_FILE.read_text(encoding="utf-8"))
            return int(data.get("high_score", 0))
        except (OSError, ValueError, TypeError):
            return 0

    def _save_highscore(self) -> None:
        if self.score > self.high_score:
            self.high_score = self.score
        try:
            HIGHSCORE_FILE.write_text(
                json.dumps({"high_score": self.high_score}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def reset_level(self) -> None:
        self.walls = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.coins = pygame.sprite.Group()
        self.player_group = pygame.sprite.GroupSingle()
        self.exit_rect = pygame.Rect(0, 0, EXIT_SIZE, EXIT_SIZE)

        player_start = (TILE_SIZE, TILE_SIZE)
        for row_idx, row in enumerate(LEVEL_MAP):
            for col_idx, cell in enumerate(row):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE
                if cell == "#":
                    self.walls.add(Wall(x, y, TILE_SIZE))
                elif cell == "P":
                    player_start = (x + 6, y + 6)
                elif cell == "E":
                    self.enemies.add(Enemy(x + 6, y + 6))
                elif cell == "C":
                    self.coins.add(Coin(x + TILE_SIZE // 2, y + TILE_SIZE // 2))
                elif cell == "X":
                    self.exit_rect = pygame.Rect(
                        x + (TILE_SIZE - EXIT_SIZE) // 2,
                        y + (TILE_SIZE - EXIT_SIZE) // 2,
                        EXIT_SIZE,
                        EXIT_SIZE,
                    )

        player = Player(*player_start)
        self.player_group.add(player)
        self.hp = PLAYER_START_HP
        self.score = 0
        self.invulnerable_timer = 0.0

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type != pygame.KEYDOWN:
            return

        if self.state == "MENU":
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.reset_level()
                self.state = "PLAYING"
        elif self.state == "PLAYING":
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state = "PAUSED"
        elif self.state == "PAUSED":
            if event.key in (pygame.K_p, pygame.K_ESCAPE):
                self.state = "PLAYING"
            elif event.key == pygame.K_r:
                self.reset_level()
                self.state = "PLAYING"
        elif self.state in ("GAME_OVER", "WIN"):
            if event.key in (pygame.K_r, pygame.K_RETURN, pygame.K_SPACE):
                self.reset_level()
                self.state = "PLAYING"

    def update(self, dt: float) -> None:
        if self.state != "PLAYING":
            return

        player = self.player_group.sprite
        if player is None:
            return

        if self.invulnerable_timer > 0:
            self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

        player.update(dt, self.walls)
        self.enemies.update(dt, self.walls)

        collected = pygame.sprite.spritecollide(player, self.coins, True)
        if collected:
            self.score += 100 * len(collected)

        if self.invulnerable_timer <= 0:
            if pygame.sprite.spritecollide(player, self.enemies, False):
                self.hp -= 1
                self.invulnerable_timer = 1.2
                if self.hp <= 0:
                    self._save_highscore()
                    self.state = "GAME_OVER"
                    return

        if player.rect.colliderect(self.exit_rect):
            self.score += 250
            self._save_highscore()
            self.state = "WIN"

    def _draw_center_box(self, surface: pygame.Surface, title: str, subtitle: str) -> None:
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((*COLOR_OVERLAY, 185))
        surface.blit(overlay, (0, 0))

        title_surf = self.big_font.render(title, True, COLOR_TEXT)
        sub_surf = self.font.render(subtitle, True, COLOR_TEXT)

        surface.blit(
            title_surf,
            title_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 28)),
        )
        surface.blit(
            sub_surf,
            sub_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 24)),
        )

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(COLOR_BG)
        self.walls.draw(surface)
        pygame.draw.rect(surface, COLOR_EXIT, self.exit_rect, border_radius=6)
        self.coins.draw(surface)
        self.enemies.draw(surface)

        player = self.player_group.sprite
        if player is not None:
            if self.invulnerable_timer <= 0 or int(self.invulnerable_timer * 10) % 2 == 0:
                surface.blit(player.image, player.rect)

        hud_text = (
            f"HP: {self.hp}   |   Score: {self.score}   |   "
            f"High Score: {self.high_score}   |   P: Pause"
        )
        hud_surf = self.font.render(hud_text, True, COLOR_TEXT)
        surface.blit(hud_surf, (16, 8))

        if self.state == "MENU":
            self._draw_center_box(
                surface,
                "LABYRINTH ESCAPE",
                "WASD / Arrows — move | Collect coins & reach purple exit | Enter to start",
            )
        elif self.state == "PAUSED":
            self._draw_center_box(
                surface,
                "PAUSED",
                "P / Esc — resume   |   R — restart",
            )
        elif self.state == "GAME_OVER":
            self._draw_center_box(
                surface,
                "GAME OVER",
                f"Score: {self.score} | Best: {self.high_score} | Press R or Enter to retry",
            )
        elif self.state == "WIN":
            self._draw_center_box(
                surface,
                "ESCAPED!",
                f"Score: {self.score} | Best: {self.high_score} | Press R or Enter to play again",
            )