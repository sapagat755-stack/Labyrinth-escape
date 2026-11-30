import random
import pygame
from settings import ENEMY_COLOR, ENEMY_HEIGHT, ENEMY_WIDTH, SCREEN_HEIGHT, SCREEN_WIDTH


class Enemy(pygame.sprite.Sprite):
    def __init__(self, speed: float) -> None:
        super().__init__()
        self.image = pygame.Surface((ENEMY_WIDTH, ENEMY_HEIGHT))
        self.image.fill(ENEMY_COLOR)
        x = random.randint(ENEMY_WIDTH // 2, SCREEN_WIDTH - ENEMY_WIDTH // 2)
        self.rect = self.image.get_rect(midbottom=(x, 0))
        self.speed = speed

    def update(self) -> None:
        self.rect.y += self.speeds