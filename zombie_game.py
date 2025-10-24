import pygame
import random
import sys
import time

# Initialize pygame
pygame.init()

# Full screen settings
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Zombie Game")

# Colors
WHITE = (255, 255, 255)
RED = (200, 0, 0)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 200, 0)

# Load images
background = pygame.image.load("images/background.png")
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

# Optional main loading page background
loading_bg = pygame.image.load("images/loading.png")  # Provide your image
loading_bg = pygame.transform.scale(loading_bg, (WIDTH, HEIGHT))

# Bigger plant and zombie images
plant_img = pygame.image.load("images/plant.png")
plant_img = pygame.transform.scale(plant_img, (80, 80))   # bigger plant

zombie_img = pygame.image.load("images/zombie.png")
zombie_img = pygame.transform.scale(zombie_img, (100, 100))  # bigger zombie

sun_img = pygame.image.load("images/sun.png")
sun_img = pygame.transform.scale(sun_img, (40, 40))

# Fonts
font = pygame.font.SysFont("comicsans", 40)

# Game variables
clock = pygame.time.Clock()
score = 0
game_over = False
available_plants = 5  # Start with 5 plants
plants = []
zombies = []
bullets = []
suns = []

zombie_speed = 2
bullet_speed = 7
bullet_width, bullet_height = 10, 5
sun_spawn_chance = 2
sun_lifetime = 3  # seconds

# Classes
class Plant:
    def __init__(self, x, y):
        self.rect = plant_img.get_rect(topleft=(x, y))
        self.bullets_left = 10

    def shoot(self):
        if self.bullets_left > 0:
            bullets.append(Bullet(self.rect.right, self.rect.centery))
            self.bullets_left -= 1

    def draw(self):
        screen.blit(plant_img, self.rect)

class Zombie:
    def __init__(self):
        self.rect = zombie_img.get_rect(topleft=(WIDTH, random.randint(50, HEIGHT - 50)))

    def move(self):
        self.rect.x -= zombie_speed
        global game_over
        if self.rect.x < 0:
            game_over = True

    def draw(self):
        screen.blit(zombie_img, self.rect)

class Bullet:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, bullet_width, bullet_height)

    def move(self):
        self.rect.x += bullet_speed

    def draw(self):
        pygame.draw.rect(screen, RED, self.rect)

class Sun:
    def __init__(self):
        self.rect = pygame.Rect(random.randint(50, WIDTH - 50), random.randint(50, HEIGHT - 50), 40, 40)
        self.spawn_time = time.time()

    def draw(self):
        if sun_img:
            screen.blit(sun_img, self.rect)
        else:
            pygame.draw.circle(screen, YELLOW, self.rect.center, 20)

# Show text
def show_text(text, x, y, color=BLACK):
    label = font.render(text, True, color)
    screen.blit(label, (x, y))

# Display starting/loading page
def show_loading_page():
    screen.blit(loading_bg, (0, 0))
    show_text("Press SPACE to Start", WIDTH // 2 - 180, HEIGHT // 2, BLACK)
    pygame.display.update()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    waiting = False

# Show loading page first
show_loading_page()

# Main game loop
while True:
    screen.blit(background, (0, 0))

    if game_over:
        show_text("GAME OVER!", WIDTH//2 - 120, HEIGHT//2 - 30, BLACK)
        show_text(f"Final Score: {score}", WIDTH//2 - 140, HEIGHT//2 + 30, BLACK)
        pygame.display.update()
        pygame.time.delay(3000)
        pygame.quit()
        sys.exit()

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos

            # Check suns clicked (+1 plant per sun)
            for sun in suns[:]:
                if sun.rect.collidepoint(x, y):
                    available_plants += 1
                    suns.remove(sun)
                    break
            else:
                if available_plants > 0:
                    plant = Plant(x, y)
                    plants.append(plant)
                    available_plants -= 1

    # Spawn zombies randomly
    if random.randint(1, 100) < 2:
        zombies.append(Zombie())

    # Spawn suns randomly
    if random.randint(1, 100) < sun_spawn_chance:
        suns.append(Sun())

    # Draw suns and remove if older than 3 seconds
    for sun in suns[:]:
        if time.time() - sun.spawn_time > sun_lifetime:
            suns.remove(sun)
        else:
            sun.draw()

    # Draw plants
    for plant in plants[:]:
        plant.draw()
        plant.shoot()
        if plant.bullets_left <= 0:
            plants.remove(plant)

    # Move and draw zombies
    for zombie in zombies[:]:
        zombie.move()
        zombie.draw()

        for bullet in bullets[:]:
            if zombie.rect.colliderect(bullet.rect):
                zombies.remove(zombie)
                bullets.remove(bullet)
                score += 10
                break

    # Move and draw bullets
    for bullet in bullets[:]:
        bullet.move()
        bullet.draw()
        if bullet.rect.x > WIDTH:
            bullets.remove(bullet)

    # Show remaining plants
    show_text(f"Plants: {available_plants}", 10, 10, BLACK)

    # Show score
    show_text(f"Score: {score}", WIDTH - 200, 10, BLACK)

    pygame.display.update()
    clock.tick(30)
