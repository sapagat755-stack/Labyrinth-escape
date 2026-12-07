import json
import random
import pygame
from enemy import HazardOrb, PickupOrb
from player import SkeletonPlayer
from settings import (
    ACCENT_COLOR,
    BG_COLOR,
    DANGER_COLOR,
    FPS,
    HIGHSCORE_FILE,
    MUTED_TEXT_COLOR,
    PANEL_COLOR,
    PICKUP_SCORE,
    STATE_GAME_OVER,
    STATE_MENU,
    STATE_PAUSED,
    STATE_PLAYING,
    TEXT_COLOR,
    TITLE,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


class Game:
    def __init__(self) -> None:
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()

        self.font_large = pygame.font.SysFont("Arial", 44, bold=True)
        self.font_medium = pygame.font.SysFont("Arial", 24, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18)

        self.highscore = self._load_highscore()
        self.state = STATE_MENU
        self.score = 0
        self.elapsed_time = 0.0
        self.hazard_timer = 0.0

        self.player = SkeletonPlayer()
        self.pickups = pygame.sprite.Group()
        self.hazards = pygame.sprite.Group()
        self._reset_world()

    def _load_highscore(self) -> int:
        if not HIGHSCORE_FILE.exists():
            return 0
        try:
            data = json.loads(HIGHSCORE_FILE.read_text(encoding="utf-8"))
            return int(data.get("highscore", 0))
        except (OSError, ValueError, TypeError):
            return 0

    def _save_highscore(self) -> None:
        try:
            HIGHSCORE_FILE.write_text(
                json.dumps({"highscore": self.highscore}, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass

    def _reset_world(self) -> None:
        self.score = 0
        self.elapsed_time = 0.0
        self.hazard_timer = 0.6
        self.player = SkeletonPlayer()
        self.pickups.empty()
        self.hazards.empty()
        for _ in range(3):
            self.pickups.add(PickupOrb(PICKUP_SCORE))

    def _start_game(self) -> None:
        self._reset_world()
        self.state = STATE_PLAYING

    def _handle_events(self) -> bool:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_p, pygame.K_ESCAPE):
                    if self.state == STATE_PLAYING:
                        self.state = STATE_PAUSED
                    elif self.state == STATE_PAUSED:
                        self.state = STATE_PLAYING
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if self.state in (STATE_MENU, STATE_GAME_OVER):
                        self._start_game()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.state in (STATE_MENU, STATE_GAME_OVER):
                    self._start_game()
        return True

    def _update_playing(self, dt: float) -> None:
        self.elapsed_time += dt
        speed_scale = 1.0 + min(1.8, self.elapsed_time / 25.0)
        spawn_interval = max(0.35, 1.25 - self.elapsed_time * 0.02)

        self.player.update(dt, pygame.mouse.get_pos())
        self.pickups.update(dt)
        self.hazards.update(dt)

        self.hazard_timer -= dt
        if self.hazard_timer <= 0.0:
            self.hazards.add(HazardOrb(speed_scale=speed_scale))
            self.hazard_timer = spawn_interval

        while len(self.pickups) < 3:
            self.pickups.add(PickupOrb(PICKUP_SCORE))

        collected = pygame.sprite.spritecollide(self.player, self.pickups, dokill=True)
        for orb in collected:
            self.score += orb.value
            if self.score > self.highscore:
                self.highscore = self.score

        hits = pygame.sprite.spritecollide(self.player, self.hazards, dokill=True)
        if hits and self.player.take_damage(1):
            if self.player.hp <= 0:
                self._save_highscore()
                self.state = STATE_GAME_OVER

    def _draw_hud(self) -> None:
        pygame.draw.rect(self.screen, PANEL_COLOR, (0, 0, WINDOW_WIDTH, 48))
        pygame.draw.line(self.screen, (45, 52, 68), (0, 48), (WINDOW_WIDTH, 48), 1)

        score_surf = self.font_medium.render(f"Score: {self.score}", True, TEXT_COLOR)
        best_surf = self.font_small.render(f"Best: {self.highscore}", True, MUTED_TEXT_COLOR)
        hp_surf = self.font_medium.render(
            f"HP: {self.player.hp}/{self.player.max_hp}",
            True,
            ACCENT_COLOR if self.player.hp > 1 else DANGER_COLOR,
        )
        hint_surf = self.font_small.render("P / Esc: Pause", True, MUTED_TEXT_COLOR)

        self.screen.blit(score_surf, (18, 10))
        self.screen.blit(best_surf, (175, 14))
        self.screen.blit(hp_surf, (320, 10))
        self.screen.blit(hint_surf, (WINDOW_WIDTH - hint_surf.get_width() - 18, 14))

    def _draw_overlay(self, title: str, subtitle: str, accent: tuple[int, int, int]) -> None:
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 12, 18, 175))
        self.screen.blit(overlay, (0, 0))

        title_surf = self.font_large.render(title, True, accent)
        sub_surf = self.font_small.render(subtitle, True, TEXT_COLOR)
        info_surf = self.font_small.render(
            f"Score: {self.score}   |   High Score: {self.highscore}",
            True,
            MUTED_TEXT_COLOR,
        )

        self.screen.blit(
            title_surf,
            title_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 42)),
        )
        self.screen.blit(
            info_surf,
            info_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 6)),
        )
        self.screen.blit(
            sub_surf,
            sub_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 44)),
        )

    def _draw(self) -> None:
        self.screen.fill(BG_COLOR)
        self.pickups.draw(self.screen)
        self.hazards.draw(self.screen)
        self.player.draw(self.screen)
        self._draw_hud()

        if self.state == STATE_MENU:
            self._draw_overlay(
                TITLE,
                "Move mouse to steer • Collect green orbs • Avoid red hazards • Click or press Enter",
                ACCENT_COLOR,
            )
        elif self.state == STATE_PAUSED:
            self._draw_overlay("PAUSED", "Press P or Esc to resume", TEXT_COLOR)
        elif self.state == STATE_GAME_OVER:
            self._draw_overlay("GAME OVER", "Click or press Enter / Space to play again", DANGER_COLOR)

        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            running = self._handle_events()
            if self.state == STATE_PLAYING:
                self._update_playing(dt)
            self._draw()