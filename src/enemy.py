import random
import pygame
from settings import COLOR_ENEMY, ENEMY_SIZE, ENEMY_SPEED


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int, speed: float = ENEMY_SPEED) -> None:
        super().__init__()
        self.image = pygame.Surface((ENEMY_SIZE, ENEMY_SIZE))
        self.image.fill(COLOR_ENEMY)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)
        self.speed = speed
        self.dir_x, self.dir_y = self._pick_direction()
        self.change_timer = 0.8

    def _pick_direction(self) -> tuple[float, float]:
        directions = [(1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0)]
        return random.choice(directions)

    def update(self, dt: float, walls: pygame.sprite.Group) -> None:
        self.change_timer -= dt
        if self.change_timer <= 0:
            self.dir_x, self.dir_y = self._pick_direction()
            self.change_timer = random.uniform(0.6, 1.4)

        self.pos_x += self.dir_x * self.speed * dt
        self.rect.x = round(self.pos_x)
        hit_x = pygame.sprite.spritecollide(self, walls, False)
        if hit_x:
            for wall in hit_x:
                if self.dir_x > 0:
                    self.rect.right = wall.rect.left
                elif self.dir_x < 0:
                    self.rect.left = wall.rect.right
            self.pos_x = float(self.rect.x)
            self.dir_x, self.dir_y = self._pick_direction()

        self.pos_y += self.dir_y * self.speed * dt
        self.rect.y = round(self.pos_y)
        hit_y = pygame.sprite.spritecollide(self, walls, False)
        if hit_y:
            for wall in hit_y:
                if self.dir_y > 0:
                    self.rect.bottom = wall.rect.top
                elif self.dir_y < 0:
                    self.rect.top = wall.rect.bottom
            self.pos_y = float(self.rect.y)
            self.dir_x, self.dir_y = self._pick_direction()