import json
import pygame
from enemy import Enemy
from player import Player
from settings import (
    BASE_DIR,
    BG_COLOR,
    ENEMY_SPAWN_MS,
    HIGHSCORE_FILE,
    INITIAL_ENEMY_SPEED,
    INITIAL_LIVES,
    PLAYER_LIVES_COLOR,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SHOOT_COOLDOWN_MS,
    TEXT_COLOR,
)


class Game:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font_large = pygame.font.SysFont("arial", 48, bold=True)
        self.font_medium = pygame.font.SysFont("arial", 28)
        self.font_small = pygame.font.SysFont("arial", 20)

        self.highscore_path = BASE_DIR / HIGHSCORE_FILE
        self.high_score = self._load_high_score()

        self.state = "MENU"  # MENU, PLAYING, PAUSED, GAME_OVER
        self.score = 0
        self.lives = INITIAL_LIVES
        self.enemy_speed = INITIAL_ENEMY_SPEED
        self.last_spawn_time = 0

        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 24)
        self.player_group = pygame.sprite.GroupSingle(self.player)
        self.bullets_group = pygame.sprite.Group()
        self.enemies_group = pygame.sprite.Group()

    def _load_high_score(self) -> int:
        if not self.highscore_path.exists():
            return 0
        try:
            data = json.loads(self.highscore_path.read_text(encoding="utf-8"))
            return int(data.get("high_score", 0))
        except (OSError, ValueError, TypeError):
            return 0

    def _save_high_score(self) -> None:
        if self.score > self.high_score:
            self.high_score = self.score
        try:
            self.highscore_path.write_text(
                json.dumps({"high_score": self.high_score}, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def start_new_game(self) -> None:
        self.score = 0
        self.lives = INITIAL_LIVES
        self.enemy_speed = INITIAL_ENEMY_SPEED
        self.last_spawn_time = pygame.time.get_ticks()

        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 24)
        self.player_group = pygame.sprite.GroupSingle(self.player)
        self.bullets_group.empty()
        self.enemies_group.empty()
        self.state = "PLAYING"

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if self.state == "MENU":
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.start_new_game()
            elif self.state == "PLAYING":
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = "PAUSED"
            elif self.state == "PAUSED":
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    self.state = "PLAYING"
                elif event.key == pygame.K_r:
                    self.start_new_game()
            elif self.state == "GAME_OVER":
                if event.key in (pygame.K_RETURN, pygame.K_r):
                    self.start_new_game()

    def update(self, current_time_ms: int) -> None:
        if self.state != "PLAYING":
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            self.player.shoot(current_time_ms, self.bullets_group, SHOOT_COOLDOWN_MS)

        # Плавный рост сложности с увеличением счёта
        self.enemy_speed = INITIAL_ENEMY_SPEED + (self.score // 100) * 0.4
        spawn_interval = max(350, ENEMY_SPAWN_MS - (self.score // 150) * 60)

        if current_time_ms - self.last_spawn_time >= spawn_interval:
            self.last_spawn_time = current_time_ms
            self.enemies_group.add(Enemy(self.enemy_speed))

        self.player_group.update(keys)
        self.bullets_group.update()
        self.enemies_group.update()

        # Попадания пуль по врагам
        hits = pygame.sprite.groupcollide(self.enemies_group, self.bullets_group, True, True)
        if hits:
            self.score += len(hits) * 10
            if self.score > self.high_score:
                self.high_score = self.score

        # Враги улетели за нижний край экрана или столкнулись с игроком
        for enemy in list(self.enemies_group):
            if enemy.rect.top > SCREEN_HEIGHT:
                enemy.kill()
                self.lives -= 1
            elif pygame.sprite.collide_rect(enemy, self.player):
                enemy.kill()
                self.lives -= 1

        if self.lives <= 0:
            self.lives = 0
            self._save_high_score()
            self.state = "GAME_OVER"

    def _draw_center_text(self, text: str, font: pygame.font.Font, y: int, color=TEXT_COLOR) -> None:
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(SCREEN_WIDTH // 2, y))
        self.screen.blit(surf, rect)

    def draw(self) -> None:
        self.screen.fill(BG_COLOR)

        if self.state == "MENU":
            self._draw_center_text("2D SHOOTER", self.font_large, SCREEN_HEIGHT // 2 - 90)
            self._draw_center_text(f"Best Score: {self.high_score}", self.font_medium, SCREEN_HEIGHT // 2 - 25)
            self._draw_center_text("A/D or Arrows - Move | Space - Shoot", self.font_small, SCREEN_HEIGHT // 2 + 30)
            self._draw_center_text("Press ENTER or SPACE to Start", self.font_medium, SCREEN_HEIGHT // 2 + 85)
            return

        self.bullets_group.draw(self.screen)
        self.enemies_group.draw(self.screen)
        self.player_group.draw(self.screen)

        # HUD (очки, рекорд, жизни)
        score_surf = self.font_small.render(f"Score: {self.score}", True, TEXT_COLOR)
        best_surf = self.font_small.render(f"Best: {self.high_score}", True, TEXT_COLOR)
        lives_surf = self.font_small.render(f"Lives: {self.lives}", True, PLAYER_LIVES_COLOR)

        self.screen.blit(score_surf, (16, 12))
        self.screen.blit(best_surf, (16, 38))
        self.screen.blit(lives_surf, (SCREEN_WIDTH - lives_surf.get_width() - 16, 12))

        if self.state == "PAUSED":
            self._draw_center_text("PAUSED", self.font_large, SCREEN_HEIGHT // 2 - 30)
            self._draw_center_text("P / ESC - Resume   |   R - Restart", self.font_small, SCREEN_HEIGHT // 2 + 25)
        elif self.state == "GAME_OVER":
            self._draw_center_text("GAME OVER", self.font_large, SCREEN_HEIGHT // 2 - 60)
            self._draw_center_text(f"Score: {self.score}   |   Best: {self.high_score}", self.font_medium, SCREEN_HEIGHT // 2)
            self._draw_center_text("Press ENTER or R to Play Again", self.font_medium, SCREEN_HEIGHT // 2 + 60)