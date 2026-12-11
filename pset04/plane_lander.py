"""A animation of a plane landing, controlled by the user.

The plane begins in a flying state. The user presses the down arrow key to
start descending. When the plane is close to the ground, the user must
press the up arrow key to raise the nose, otherwise the plane will crash.
After the plane touches the ground, the user presses the down arrow key
to lower the nose. Then they must press the return key to start braking.
The plane will come to a stop. At this point, the user can press the right
arrow key to start the plane again. It will accelerate on the ground until
it is going fast enough, at which point the user presses the up arrow key
to take off. The plane will then rise to a cruising altitude and fly until
the user presses the down arrow key to start descending again.
"""

# Added Things by me (El):
#   Smoother rotation
#   State Indicator text
#   Speed Indicator text
#   Supporting Touch-and-Go landings
#   Added plane image sprite (Shoutout Hawaiian Airlines, gotta rep my home) (Assisted with Claude)
#   Added sky & grass gradient (Assisted with Claude)
#   Added GAME OVER Text
#   Added the ability to restart when you crash (Assisted with Claude)

import math
from dataclasses import dataclass
import pygame
import pygame.freetype

WIDTH, HEIGHT = 1024, 600
GRASS_HEIGHT = 100
GRASS_TOP = HEIGHT - GRASS_HEIGHT
GRASS_RECTANGLE = (0, GRASS_TOP, WIDTH, GRASS_HEIGHT)
GROUND_LEVEL = HEIGHT - (GRASS_HEIGHT // 2)
TREE_SPACING = 173
MAX_PLANE_SPEED = 25
CRUISING_ALTITUDE = 50
SKY_TOP = (105, 180, 255)
SKY_BOTTOM = (165, 245, 255)
GRASS_COLOR_TOP = (155, 185, 70)
GRASS_COLOR_BOTTOM = (105, 165, 55)

def make_gradient(width, height, top_color, bottom_color):
    surface = pygame.Surface((width, height))
    for y in range(height):
        t = y / (height - 1)
        color = tuple(
            round(top + (bottom - top) * t)
            for top, bottom in zip(top_color, bottom_color)
        )
        pygame.draw.line(surface, color, (0, y), (width, y))
    return surface

SKY_SURFACE = make_gradient(WIDTH, GRASS_TOP, SKY_TOP, SKY_BOTTOM)
GRASS_SURFACE = make_gradient(WIDTH, GRASS_HEIGHT, GRASS_COLOR_TOP, GRASS_COLOR_BOTTOM)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))

PLANE_SIZE = (200, 60)
PLANE_IMG = pygame.image.load("plane.png").convert_alpha()
PLANE_IMG = pygame.transform.smoothscale(PLANE_IMG, PLANE_SIZE)
CRASHED_IMG = pygame.image.load("plane_crashed.png").convert_alpha()
CRASHED_IMG = pygame.transform.smoothscale(CRASHED_IMG, PLANE_SIZE)

pygame.display.set_caption("Plane Landing")
clock = pygame.time.Clock()
font = pygame.freetype.SysFont('sans', 20)
big_font = pygame.freetype.SysFont('sans', 72, bold=True)


@dataclass
class Plane:
    x: int
    y: int
    state: str = "flying"
    speed: int = MAX_PLANE_SPEED
    rotation: int = 0
    color: tuple = (100, 100, 100)

    def draw(self):
        image = CRASHED_IMG if self.state == "crashed" else PLANE_IMG
        rotated = pygame.transform.rotate(image, math.degrees(self.rotation))
        rect = rotated.get_rect(center=(WIDTH // 2, self.y))
        screen.blit(rotated, rect)

    # The states are:
    #
    # "flying"     : the plane is in the air at the cruising altitude,
    #                moving forward. The user can press the down arrow
    #                key to start descending.
    # "descending" : the plane is descending towards the ground, facing
    #                downwards. The user can press the up arrow key to
    #                raise the nose and start landing. If they raise the
    #                nose too early, the plane will start rising again.
    #                If they raise the nose too late, the plane will
    #                crash. Raising it just right will put the plane
    #                in the "landing" state.
    # "landing"    : the plane has just brought the nose up, right above
    #                the ground, and is still going down. When it hits
    #                the ground, it will be in the "touching" state.
    # "touching"   : the plane has just touched the ground, and is
    #                still moving forward with the nose up. The user
    #                can press the down arrow key to lower the nose,
    #                but it will still be moving forward fast.
    # "down"       : the user has just lowered the nose so all wheels
    #                are on the ground and the plane is moving
    #                forward. The user needs to press the Return key
    #                here to start braking.
    # "braking"    : the plane is on the ground, decelerating. When
    #                it comes to a stop, it will be in the "stopped"
    #                state.
    # "stopped"    : the plane has come to a stop on the ground.
    #                In the stopped state, the user can press the right
    #                arrow key to start the plane moving again.
    # "starting"   : the plane is starting to move on the ground, and
    #                the user can press the up arrow key to take off.
    # "rising"     : the plane is rising after touching down. It will
    #                keep rising until it reaches the cruising altitude
    #                in which case it will automatically level off and
    #                return to the "flying" state.
    # "crashed"    : the plane has crashed and is no longer moving.

    def move(self):
        if self.state != "stopped":
            self.x += self.speed % TREE_SPACING
        if self.state == "flying":
            if self.rotation < 0:
                self.rotation += 0.01
                if self.rotation >= 0:
                    self.rotation = 0
            elif self.rotation > 0:
                self.rotation -= 0.01
                if self.rotation <= 0:
                    self.rotation = 0
        elif self.state == "descending":
            self.rotation -= 0.01
            if self.rotation <= -0.2:
                self.rotation = -0.2
            self.y += self.speed * 0.1
            if self.y >= GROUND_LEVEL:
                self.state = "crashed"
                self.color = (255, 0, 0)  # red for crashed
                self.speed = 0
                self.y = GROUND_LEVEL
        elif self.state == "landing":
            self.y += self.speed * 0.1
            if self.y >= GROUND_LEVEL:
                self.state = "touching"
                self.y = GROUND_LEVEL
        elif self.state == "touching":
            pass
        elif self.state == "down":
            self.rotation += 0.01
            if self.rotation >= 0:
                self.rotation = 0
        elif self.state == "braking":
            self.speed -= 0.1
            if self.speed <= 0:
                self.speed = 0
                self.state = "stopped"
        elif self.state == "starting":
            self.y = GROUND_LEVEL
            self.speed += 0.1
            if self.speed >= MAX_PLANE_SPEED:
                self.speed = MAX_PLANE_SPEED
        elif self.state == "rising":
            self.rotation += 0.01
            if self.rotation >= 0.2:
                self.rotation = 0.2
            self.y -= self.speed * 0.1
            if self.y <= CRUISING_ALTITUDE:
                self.y = CRUISING_ALTITUDE
                self.state = "flying"


plane = Plane(0, y=CRUISING_ALTITUDE)


def draw_tree(x, y):
    pygame.draw.rect(screen, (139, 69, 19), (x-5, y-20, 10, 20))
    pygame.draw.polygon(screen, (0, 128, 0), [(x-30, y-20), (x+30, y-20), (x, y-100)])


def draw_scene():
    if plane.state != "stopped":
        screen.blit(SKY_SURFACE, (0, 0))
        screen.blit(GRASS_SURFACE, (0, GRASS_TOP))
        x = -plane.x
        while x < WIDTH:
            draw_tree(x, GRASS_TOP)
            x += TREE_SPACING
        plane.draw()
        plane.move()
        font.render_to(screen, (10, 10), f"Current State: {plane.state}", (0, 0, 0))
        font.render_to(screen, (10, 35), f"Current Speed: {plane.speed * 20:.0f}mph", (0, 0, 0))
        if plane.state == "crashed":
            text_surf, text_rect = big_font.render("GAME OVER", (200, 0, 0))
            text_rect.center = (WIDTH // 2, HEIGHT // 2 - 40)
            screen.blit(text_surf, text_rect)

            sub_surf, sub_rect = font.render("Press R to restart", (0, 0, 0))
            sub_rect.center = (WIDTH // 2, HEIGHT // 2 + 20)
            screen.blit(sub_surf, sub_rect)
    clock.tick(60)
    pygame.display.flip()


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.display.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN and plane.state == "flying":
                plane.state = "descending"
            elif event.key == pygame.K_UP and plane.state == "descending":
                if plane.y < GROUND_LEVEL - 100:
                    plane.state = "rising"
                else:
                    plane.state = "landing"
            elif event.key == pygame.K_DOWN and plane.state == "touching":
                plane.state = "down"
            elif event.key == pygame.K_RETURN and plane.state == "down":
                plane.state = "braking"
            elif event.key == pygame.K_RIGHT and plane.state == "stopped":
                plane.state = "starting"
            elif event.key == pygame.K_UP and (plane.state == "starting" or plane.state == "touching") \
                    and plane.speed == MAX_PLANE_SPEED:
                plane.state = "rising"
            elif event.key == pygame.K_r and plane.state == "crashed":
                plane.x = 0
                plane.y = CRUISING_ALTITUDE
                plane.state = "flying"
                plane.speed = MAX_PLANE_SPEED
                plane.rotation = 0
    draw_scene()
