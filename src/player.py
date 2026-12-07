import math
import pygame
from settings import (
    BONE_COLOR,
    DANGER_COLOR,
    HEAD_RADIUS,
    INITIAL_HP,
    INVULNERABILITY_DURATION,
    JOINT_COLOR,
    LEG_LENGTH_1,
    LEG_LENGTH_2,
    SPINE_BASE_RADIUS,
    SPINE_COUNT,
    SPINE_MIN_RADIUS,
    SPINE_SPACING,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


class Leg:
    def __init__(
        self,
        spine_index: int,
        side: int,
        len1: float = LEG_LENGTH_1,
        len2: float = LEG_LENGTH_2,
    ) -> None:
        self.spine_index = spine_index
        self.side = side
        self.len1 = len1
        self.len2 = len2
        self.max_reach = (len1 + len2) * 0.92
        self.step_distance = 34.0
        self.step_duration = 0.14

        self.root = pygame.Vector2(WINDOW_WIDTH * 0.5, WINDOW_HEIGHT * 0.5)
        self.foot = pygame.Vector2(WINDOW_WIDTH * 0.5 + side * 26.0, WINDOW_HEIGHT * 0.5 + 18.0)
        self.step_start = self.foot.copy()
        self.step_target = self.foot.copy()
        self.stepping = False
        self.step_timer = 0.0

    def _ideal_foot(self, spine_pts: list[pygame.Vector2], heading: pygame.Vector2) -> pygame.Vector2:
        root = spine_pts[self.spine_index]
        perp = pygame.Vector2(-heading.y, heading.x) * self.side
        lateral = perp * 28.0
        forward_bias = heading * (6.0 if self.spine_index < SPINE_COUNT // 2 else -4.0)
        ideal = root + lateral + forward_bias
        offset = ideal - root
        if offset.length() > self.max_reach and offset.length() > 0:
            ideal = root + offset.normalize() * self.max_reach
        return ideal

    def update(self, dt: float, spine_pts: list[pygame.Vector2], heading: pygame.Vector2) -> None:
        self.root = spine_pts[self.spine_index].copy()
        ideal = self._ideal_foot(spine_pts, heading)

        if not self.stepping and self.foot.distance_to(ideal) > self.step_distance:
            self.stepping = True
            self.step_timer = 0.0
            self.step_start = self.foot.copy()
            self.step_target = ideal + heading * 10.0

        if self.stepping:
            self.step_timer += dt
            t = min(1.0, self.step_timer / self.step_duration)
            smooth_t = t * t * (3.0 - 2.0 * t)
            lift = math.sin(math.pi * t) * 10.0
            perp = pygame.Vector2(-heading.y, heading.x) * self.side
            self.foot = self.step_start.lerp(self.step_target, smooth_t) + perp * (lift * 0.25)
            if t >= 1.0:
                self.foot = self.step_target.copy()
                self.stepping = False

    def _solve_knee(self) -> pygame.Vector2:
        to_foot = self.foot - self.root
        dist = max(4.0, min(self.len1 + self.len2 - 0.5, to_foot.length()))
        direction = to_foot.normalize() if to_foot.length_squared() > 0 else pygame.Vector2(1, 0)

        cos_angle = (self.len1 * self.len1 + dist * dist - self.len2 * self.len2) / (
            2.0 * self.len1 * dist
        )
        cos_angle = max(-1.0, min(1.0, cos_angle))
        angle = math.acos(cos_angle) * self.side
        knee_dir = direction.rotate_rad(angle)
        return self.root + knee_dir * self.len1

    def draw(self, surface: pygame.Surface, color: tuple[int, int, int]) -> None:
        knee = self._solve_knee()
        pygame.draw.line(surface, color, self.root, knee, 3)
        pygame.draw.line(surface, color, knee, self.foot, 2)
        pygame.draw.circle(surface, JOINT_COLOR, (int(knee.x), int(knee.y)), 3)
        pygame.draw.circle(surface, color, (int(self.foot.x), int(self.foot.y)), 4)


class SkeletonPlayer(pygame.sprite.Sprite):
    def __init__(self) -> None:
        super().__init__()
        self.hp = INITIAL_HP
        self.max_hp = INITIAL_HP
        self.invuln_timer = 0.0

        start_pos = pygame.Vector2(WINDOW_WIDTH * 0.5, WINDOW_HEIGHT * 0.5)
        self.spine: list[pygame.Vector2] = [
            start_pos - pygame.Vector2(0, i * SPINE_SPACING) for i in range(SPINE_COUNT)
        ]
        self.heading = pygame.Vector2(0, 1)
        self.speed = 340.0

        self.legs: list[Leg] = [
            Leg(spine_index=3, side=-1),
            Leg(spine_index=3, side=1),
            Leg(spine_index=9, side=-1),
            Leg(spine_index=9, side=1),
        ]

        self.radius = HEAD_RADIUS
        self.rect = pygame.Rect(0, 0, self.radius * 2, self.radius * 2)
        self.rect.center = (int(self.spine[0].x), int(self.spine[0].y))

    @property
    def is_invulnerable(self) -> bool:
        return self.invuln_timer > 0.0

    def take_damage(self, amount: int = 1) -> bool:
        if self.is_invulnerable or self.hp <= 0:
            return False
        self.hp = max(0, self.hp - amount)
        self.invuln_timer = INVULNERABILITY_DURATION
        return True

    def update(self, dt: float, mouse_pos: tuple[int, int]) -> None:
        if self.invuln_timer > 0.0:
            self.invuln_timer = max(0.0, self.invuln_timer - dt)

        target = pygame.Vector2(
            max(24.0, min(WINDOW_WIDTH - 24.0, float(mouse_pos[0]))),
            max(68.0, min(WINDOW_HEIGHT - 24.0, float(mouse_pos[1]))),
        )
        head = self.spine[0]
        to_target = target - head
        dist = to_target.length()

        if dist > 2.0:
            direction = to_target / dist
            self.heading = self.heading.lerp(direction, min(1.0, dt * 14.0))
            if self.heading.length_squared() > 0:
                self.heading.normalize_ip()
            step = min(dist, self.speed * dt)
            self.spine[0] = head + direction * step

        for i in range(1, SPINE_COUNT):
            prev = self.spine[i - 1]
            curr = self.spine[i]
            delta = curr - prev
            if delta.length_squared() > 0:
                self.spine[i] = prev + delta.normalize() * SPINE_SPACING
            else:
                self.spine[i] = prev - self.heading * SPINE_SPACING

        for leg in self.legs:
            leg.update(dt, self.spine, self.heading)

        self.rect.center = (int(self.spine[0].x), int(self.spine[0].y))

    def draw(self, surface: pygame.Surface) -> None:
        if self.is_invulnerable and int(self.invuln_timer * 16) % 2 == 0:
            bone_col = DANGER_COLOR
        else:
            bone_col = BONE_COLOR

        for leg in self.legs:
            leg.draw(surface, bone_col)

        for i in range(len(self.spine) - 1):
            pygame.draw.line(surface, bone_col, self.spine[i], self.spine[i + 1], 4)

        for i, pt in enumerate(self.spine):
            ratio = i / max(1, SPINE_COUNT - 1)
            r = max(2, int(SPINE_BASE_RADIUS * (1.0 - ratio) + SPINE_MIN_RADIUS * ratio))
            pygame.draw.circle(surface, bone_col, (int(pt.x), int(pt.y)), r)
            if 2 <= i <= 7 and i % 2 == 0:
                tangent = self.spine[i - 1] - pt
                if tangent.length_squared() > 0:
                    perp = pygame.Vector2(-tangent.y, tangent.x).normalize()
                    rib_span = 11.0 * (1.0 - ratio * 0.5)
                    left_rib = pt + perp * rib_span + tangent.normalize() * 3.0
                    right_rib = pt - perp * rib_span + tangent.normalize() * 3.0
                    pygame.draw.line(surface, bone_col, pt, left_rib, 2)
                    pygame.draw.line(surface, bone_col, pt, right_rib, 2)

        head = self.spine[0]
        pygame.draw.circle(surface, bone_col, (int(head.x), int(head.y)), HEAD_RADIUS)
        eye_offset = self.heading * 5.0
        perp = pygame.Vector2(-self.heading.y, self.heading.x) * 4.5
        for eye_pos in (head + eye_offset + perp, head + eye_offset - perp):
            pygame.draw.circle(surface, (20, 24, 32), (int(eye_pos.x), int(eye_pos.y)), 3)