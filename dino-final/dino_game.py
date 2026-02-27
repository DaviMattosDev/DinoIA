import pygame
import os
import random

pygame.init()

# Constantes da tela
SCREEN_HEIGHT = 600
SCREEN_WIDTH = 1100
DEBUG_HITBOX = False  # True para visualizar hitboxes

# ---- Carrega assets ----
RUNNING = [pygame.image.load(os.path.join("Assets/Dino", "DinoRun1.png")),
           pygame.image.load(os.path.join("Assets/Dino", "DinoRun2.png"))]
JUMPING = pygame.image.load(os.path.join("Assets/Dino", "DinoJump.png"))
DUCKING = [pygame.image.load(os.path.join("Assets/Dino", "DinoDuck1.png")),
           pygame.image.load(os.path.join("Assets/Dino", "DinoDuck2.png"))]

SMALL_CACTUS = [pygame.image.load(os.path.join("Assets/Cactus", "SmallCactus1.png")),
                pygame.image.load(os.path.join("Assets/Cactus", "SmallCactus2.png")),
                pygame.image.load(os.path.join("Assets/Cactus", "SmallCactus3.png"))]
LARGE_CACTUS = [pygame.image.load(os.path.join("Assets/Cactus", "LargeCactus1.png")),
                pygame.image.load(os.path.join("Assets/Cactus", "LargeCactus2.png")),
                pygame.image.load(os.path.join("Assets/Cactus", "LargeCactus3.png"))]
BIRD = [pygame.image.load(os.path.join("Assets/Bird", "Bird1.png")),
        pygame.image.load(os.path.join("Assets/Bird", "Bird2.png"))]

CLOUD = pygame.image.load(os.path.join("Assets/Other", "Cloud.png"))
BG = pygame.image.load(os.path.join("Assets/Other", "Track.png"))

# -----------------------
# Classes do jogo
# -----------------------
class GameObject:
    def __init__(self, image, x, y):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        if DEBUG_HITBOX:  # desenha hitbox vermelha por padrão
            pygame.draw.rect(screen, (255,0,0), self.get_hitbox(), 2)

    def get_hitbox(self, pad_x=0, pad_y=0):
        return pygame.Rect(
            self.rect.x + pad_x,
            self.rect.y + pad_y,
            self.rect.width - 2 * pad_x,
            self.rect.height - 2 * pad_y
        )

# Dino
class Dinosaur(GameObject):
    X_POS = 80
    Y_POS = 310
    Y_POS_DUCK = 340
    JUMP_VEL = 8.5

    def __init__(self):
        super().__init__(RUNNING[0], self.X_POS, self.Y_POS)
        self.state = "run"
        self.step_index = 0
        self.jump_vel = self.JUMP_VEL

    def update(self, userInput):
        if self.state == "duck":
            self.duck()
        elif self.state == "run":
            self.run()
        elif self.state == "jump":
            self.jump()

        if self.step_index >= 10:
            self.step_index = 0

        if userInput.get(pygame.K_UP) and self.state != "jump":
            self.state = "jump"
        elif userInput.get(pygame.K_DOWN) and self.state != "jump":
            self.state = "duck"
        elif not (self.state == "jump" or userInput.get(pygame.K_DOWN)):
            self.state = "run"

    def duck(self):
        self.image = DUCKING[self.step_index // 5]
        self.rect.y = self.Y_POS_DUCK
        self.step_index += 1

    def run(self):
        self.image = RUNNING[self.step_index // 5]
        self.rect.y = self.Y_POS
        self.step_index += 1

    def jump(self):
        self.image = JUMPING
        self.rect.y -= self.jump_vel * 4
        self.jump_vel -= 0.8
        if self.jump_vel < -self.JUMP_VEL:
            self.state = "run"
            self.jump_vel = self.JUMP_VEL

    def get_hitbox(self):
        # Dino mais justo (verde para debug)
        hb = pygame.Rect(
            self.rect.x + 15,
            self.rect.y + 10,
            self.rect.width - 30,
            self.rect.height - 20
        )
        return hb

    def draw(self, screen):
        screen.blit(self.image, self.rect)
        if DEBUG_HITBOX:
            pygame.draw.rect(screen, (0,255,0), self.get_hitbox(), 2)

# Nuvem
class Cloud(GameObject):
    def __init__(self):
        super().__init__(CLOUD, SCREEN_WIDTH + random.randint(800, 1000), random.randint(50, 100))

    def update(self, game_speed):
        self.rect.x -= game_speed
        if self.rect.x < -self.image.get_width():
            self.rect.x = SCREEN_WIDTH + random.randint(2500, 3000)
            self.rect.y = random.randint(50, 100)

# Obstáculos base
class Obstacle(GameObject):
    def __init__(self, images, y):
        self.type = random.randint(0, len(images)-1)
        super().__init__(images[self.type], SCREEN_WIDTH, y)

    def update(self, game_speed, obstacles):
        self.rect.x -= game_speed
        if self.rect.x < -self.rect.width and self in obstacles:
            obstacles.remove(self)

# Cactos pequenos
class SmallCactus(Obstacle):
    def __init__(self):
        super().__init__(SMALL_CACTUS, 325)
    def get_hitbox(self):
        return pygame.Rect(
            self.rect.x + 5,
            self.rect.y + 5,
            self.rect.width - 10,
            self.rect.height - 5
        )

# Cactos grandes
class LargeCactus(Obstacle):
    def __init__(self):
        super().__init__(LARGE_CACTUS, 300)
    def get_hitbox(self):
        return pygame.Rect(
            self.rect.x + 10,
            self.rect.y + 10,
            self.rect.width - 20,
            self.rect.height - 15
        )

# Pássaros
class Bird(Obstacle):
    def __init__(self):
        super().__init__(BIRD, 250)
        self.index = 0
    def draw(self, screen):
        self.image = BIRD[self.index // 5]
        super().draw(screen)
        self.index = (self.index+1) % 10
        if DEBUG_HITBOX:
            pygame.draw.rect(screen, (255,0,0), self.get_hitbox(), 2)
    def get_hitbox(self):
        return pygame.Rect(
            self.rect.x + 20,
            self.rect.y + 15,
            self.rect.width - 40,
            self.rect.height - 25
        )

# Chão (background)
class Background:
    def __init__(self, image):
        self.image = image
        self.width = self.image.get_width()
        self.x_pos = 0
        self.y_pos = 380   # altura do chão

    def update(self, game_speed):
        self.x_pos -= game_speed
        if self.x_pos <= -self.width:
            self.x_pos = 0

    def draw(self, screen):
        screen.blit(self.image, (self.x_pos, self.y_pos))
        screen.blit(self.image, (self.width + self.x_pos, self.y_pos))