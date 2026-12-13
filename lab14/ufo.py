from dataclasses import dataclass
import pygame

WIDTH, HEIGHT = 800, 600
SKY_COLOR = (10, 10, 70)
SUN_COLOR = (100, 90, 120)
SUN_POSITION = (WIDTH - 100, 100)
SUN_RADIUS = 150
GRASS_COLOR = (10, 80, 40)
GRASS_HEIGHT = 100
GRASS_TOP = HEIGHT - GRASS_HEIGHT
GRASS_RECTANGLE = (0, GRASS_TOP, WIDTH, GRASS_HEIGHT)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Alien Invasion")
clock = pygame.time.Clock()

@dataclass
class UFO:
    x: int
    y: int
    width: int = 100
    height: int = 30
    color: tuple = (128, 128, 128)
    speed: int = 1

    def draw(self):
        pygame.draw.ellipse(
            screen, self.color, (self.x, self.y, self.width, self.height))
        pygame.draw.ellipse(
            screen, self.color,
            (self.x + self.width//4, self.y-self.height//3, self.width//2, self.height))
   
    def move(self):
        self.x += self.speed
        if self.x > WIDTH:
            self.x = -self.width

ufos = [
    UFO(x=0, y=50, speed=2, color=(128, 128, 30)),
    UFO(x=200, y=100, width=80, height=20, color=(30, 128, 30)),
    UFO(x=400, y=150, width=120, speed=2, color=(128, 30, 128)),
    UFO(x=600, y=200, speed=3, color=(30, 128, 128)),
    UFO(x=800, y=300, width=200, speed=4, color=(90, 100, 200))
    ]

def draw_scene():
    screen.fill(SKY_COLOR)
    pygame.draw.circle(screen, SUN_COLOR, SUN_POSITION, SUN_RADIUS)
    pygame.draw.rect(screen, GRASS_COLOR, GRASS_RECTANGLE)
    for ufo in ufos:
        ufo.draw()
        ufo.move()
    clock.tick(60)
    pygame.display.flip()


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.display.quit()
            raise SystemExit
    draw_scene()