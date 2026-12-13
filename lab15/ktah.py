#Health and random zombie placement assisted with Claude
import pygame
from dataclasses import dataclass
import math
import pygame.freetype
import random

pygame.init()
WIDTH, HEIGHT = 1024, 768
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("K'tah")
clock = pygame.time.Clock()
font = pygame.freetype.SysFont('sans', 100)      # big font: game over
hud_font = pygame.freetype.SysFont('sans', 28)   # small font: health display

# --- Tunable gameplay constants ---
MAX_HEALTH = 100
ZOMBIE_DAMAGE = 20
INVULNERABLE_MS = 1000       # grace period after being hit
PICKUP_HEAL = 25
PICKUP_LIFETIME_MS = 5000
PICKUP_SPAWN_CHANCE = 0.004  # per frame (~ once every 4 seconds at 60 FPS)
MAX_PICKUPS = 2


@dataclass
class Agent:
    x: int
    y: int
    radius: int
    speed: int
    color: tuple

    def draw(self):
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)

    def move_towards(self, target):
        dx = target[0] - self.x
        dy = target[1] - self.y
        distance = math.hypot(dx, dy)
        if distance > 3.0:
            # Allow three pixels of leeway to avoid jittering
            self.x += (dx / distance) * self.speed
            self.y += (dy / distance) * self.speed

    def is_collided_with(self, other):
        distance = math.hypot(self.x - other.x, self.y - other.y)
        return distance < (self.radius + other.radius)


@dataclass
class Player(Agent):
    x: int = WIDTH // 2
    y: int = HEIGHT // 2
    radius: int = 20
    speed: int = 5
    color: tuple = (200, 200, 255)
    health: int = MAX_HEALTH
    invulnerable_until: int = 0

    def teleport(self, pos):
        self.x, self.y = pos

    def is_caught_by_any_of(self, zombies):
        return any(self.is_collided_with(zombie) for zombie in zombies)

    def is_invulnerable(self, now):
        return now < self.invulnerable_until

    def take_hit(self, now):
        self.health = max(0, self.health - ZOMBIE_DAMAGE)
        self.invulnerable_until = now + INVULNERABLE_MS

    def heal(self, amount):
        self.health = min(MAX_HEALTH, self.health + amount)

    def draw(self):
        # Blink while invulnerable so the player can see they were hit
        now = pygame.time.get_ticks()
        if self.is_invulnerable(now) and (now // 100) % 2 == 0:
            color = (255, 120, 120)
        else:
            color = self.color
        pygame.draw.circle(screen, color, (self.x, self.y), self.radius)


@dataclass
class Zombie(Agent):
    speed: int = 2
    radius: int = 20
    color: tuple = (80, 255, 0)


@dataclass
class Pickup(Agent):
    radius: int = 12
    speed: int = 0
    color: tuple = (255, 60, 100)
    spawned_at: int = 0

    def is_expired(self, now):
        return now - self.spawned_at > PICKUP_LIFETIME_MS

    def draw(self):
        now = pygame.time.get_ticks()
        # Blink during the last 1.5 seconds as a warning that it's about to vanish
        if PICKUP_LIFETIME_MS - (now - self.spawned_at) < 1500 and (now // 150) % 2 == 0:
            return
        pygame.draw.circle(screen, self.color, (self.x, self.y), self.radius)
        # White cross
        r = self.radius - 4
        pygame.draw.line(screen, (255, 255, 255), (self.x - r, self.y), (self.x + r, self.y), 3)
        pygame.draw.line(screen, (255, 255, 255), (self.x, self.y - r), (self.x, self.y + r), 3)


player = Player()


def spawn_zombie(min_distance_from_player=200, **overrides):
    """Create a zombie, randomizing anything not given in overrides.

    Any Zombie field (x, y, speed, radius, color) passed as a keyword
    argument is used as-is; the rest are randomized (position avoids the
    player's starting spot).
    """
    if "x" in overrides and "y" in overrides:
        return Zombie(**{"speed": random.uniform(0.8, 2.5), **overrides})

    while True:
        x = overrides.get("x", random.randint(20, WIDTH - 20))
        y = overrides.get("y", random.randint(20, HEIGHT - 20))
        if math.hypot(x - player.x, y - player.y) >= min_distance_from_player:
            params = {"speed": random.uniform(0.8, 2.5), **overrides, "x": x, "y": y}
            return Zombie(**params)


zombies = [
    spawn_zombie(),                                   
    spawn_zombie(speed=2.5, radius=12, color=(30, 200, 30)),         
    spawn_zombie(color=(80, 190, 80), radius=25, speed=1),
    spawn_zombie(speed=1.8, radius=15, color=(140, 220, 80)),          
] + [spawn_zombie() for _ in range(4)]          
pickups = []

frozen = False
UNFREEZE = pygame.USEREVENT + 1
scarecrow = None
REMOVE_SCARECROW = pygame.USEREVENT + 2


def update_pickups(now):
    # Remove expired pickups
    pickups[:] = [p for p in pickups if not p.is_expired(now)]

    # Randomly spawn a new one
    if len(pickups) < MAX_PICKUPS and random.random() < PICKUP_SPAWN_CHANCE:
        pickups.append(Pickup(x=random.randint(30, WIDTH - 30),
                              y=random.randint(60, HEIGHT - 30),
                              spawned_at=now))

    # Collect any the player is touching
    for pickup in pickups[:]:
        if player.is_collided_with(pickup):
            player.heal(PICKUP_HEAL)
            pickups.remove(pickup)


def draw_hud():
    hud_font.render_to(screen, (20, 15), f"Health: {player.health}", (255, 255, 255))
    # Health bar under the text
    bar_w, bar_h = 200, 12
    pygame.draw.rect(screen, (60, 0, 0), (20, 52, bar_w, bar_h))
    fill = int(bar_w * player.health / MAX_HEALTH)
    pygame.draw.rect(screen, (220, 40, 40), (20, 52, fill, bar_h))
    pygame.draw.rect(screen, (255, 255, 255), (20, 52, bar_w, bar_h), 1)


def draw_scene():
    if player.health <= 0:
        font.render_to(screen, (20, 90), "GAME OVER", (255, 0, 0))
        pygame.display.flip()
        return

    now = pygame.time.get_ticks()

    player.move_towards(pygame.mouse.get_pos())

    if not frozen:
        target = scarecrow or (player.x, player.y)
        for zombie in zombies:
            zombie.move_towards(target)

    if player.is_caught_by_any_of(zombies) and not player.is_invulnerable(now):
        player.take_hit(now)

    update_pickups(now)

    screen.fill((0, 100, 0))
    for pickup in pickups:
        pickup.draw()
    player.draw()
    for zombie in zombies:
        zombie.draw()
    if scarecrow is not None:
        pygame.draw.circle(screen, (255, 200, 0), scarecrow, 20)
    draw_hud()

    pygame.display.flip()


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.MOUSEBUTTONDOWN:
            player.teleport(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_f:
                if not frozen:
                    frozen = True
                    pygame.time.set_timer(UNFREEZE, 5000, loops=1)
            elif event.key == pygame.K_s:
                if scarecrow is None:
                    scarecrow = (player.x, player.y)
                    pygame.time.set_timer(REMOVE_SCARECROW, 5000, loops=1)
        elif event.type == UNFREEZE:
            frozen = False
        elif event.type == REMOVE_SCARECROW:
            scarecrow = None
    clock.tick(60)
    draw_scene()