import pygame
from settings import COLOR_PLAYER, PLAYER_SIZE, PLAYER_SPEED, SCREEN_HEIGHT, SCREEN_WIDTH


class Player(pygame.sprite.Sprite):
    def __init__(self, x: int, y: int) -> None:
        super().__init__()
        self.image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE))
        self.image.fill(COLOR_PLAYER)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

    def update(self, dt: float, walls: pygame.sprite.Group) -> None:
        keys = pygame.key.get_pressed()
        dx = 0.0
        dy = 0.0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += 1.0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= 1.0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += 1.0

        if dx != 0.0 and dy != 0.0:
            inv_sqrt2 = 0.70710678
            dx *= inv_sqrt2
            dy *= inv_sqrt2

        self.pos_x += dx * PLAYER_SPEED * dt
        self.rect.x = round(self.pos_x)
        for wall in pygame.sprite.spritecollide(self, walls, False):
            if dx > 0:
                self.rect.right = wall.rect.left
            elif dx < 0:
                self.rect.left = wall.rect.right
            self.pos_x = float(self.rect.x)

        self.pos_y += dy * PLAYER_SPEED * dt
        self.rect.y = round(self.pos_y)
        for wall in pygame.sprite.spritecollide(self, walls, False):
            if dy > 0:
                self.rect.bottom = wall.rect.top
            elif dy < 0:
                self.rect.top = wall.rect.bottom
            self.pos_y = float(self.rect.y)

        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)