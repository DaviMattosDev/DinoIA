import pygame, random, sys, traceback
from dino_game import Dinosaur, SmallCactus, LargeCactus, Bird, Cloud, BG, SCREEN_WIDTH, SCREEN_HEIGHT

# ----------------------
# Utilitários de log
# ----------------------
def log_error(context, error):
    print(f"[ERRO] {context}: {error}")
    traceback.print_exc(file=sys.stdout)

def log_info(msg):
    print(f"[INFO] {msg}")

# ----------------------
# Classe Background
# ----------------------
class Background:
    def __init__(self, image):
        try:
            self.image = image
            self.width = self.image.get_width()
            self.x_pos = 0
            self.y_pos = 380   # altura do chão
        except Exception as e:
            log_error("Inicializando Background", e)

    def update(self, game_speed):
        try:
            self.x_pos -= game_speed
            if self.x_pos <= -self.width:
                self.x_pos = 0
        except Exception as e:
            log_error("Background.update", e)

    def draw(self, screen):
        try:
            screen.blit(self.image, (self.x_pos, self.y_pos))
            screen.blit(self.image, (self.width + self.x_pos, self.y_pos))
        except Exception as e:
            log_error("Background.draw", e)


# ----------------------
# Ambiente RL Dino
# ----------------------
class DinoEnv:
    def __init__(self, render=False, enable_logs=True):
        pygame.init()
        self.render_mode = render
        self.enable_logs = enable_logs
        self.screen = None
        if self.render_mode:
            self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
            pygame.display.set_caption("Dino RL")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font('freesansbold.ttf', 20)
        if self.enable_logs:
            log_info("Ambiente DinoEnv inicializado.")
        self.reset()

    def reset(self):
        """Reinicia o episódio"""
        try:
            self.player = Dinosaur()
            self.cloud = Cloud()
            self.background = Background(BG)
            self.game_speed = 20
            self.points = 0
            self.obstacles = []
            if self.enable_logs:
                log_info("Ambiente resetado com sucesso.")
        except Exception as e:
            log_error("DinoEnv.reset()", e)
        return self.get_state()

    def step(self, action):
        """Executa uma ação (0=run, 1=jump, 2=duck)"""
        try:
            # Entrada do agente (ações)
            keys = {pygame.K_UP: False, pygame.K_DOWN: False}
            if action == 1:
                keys[pygame.K_UP] = True
            elif action == 2:
                keys[pygame.K_DOWN] = True
            self.player.update(keys)

            # Cria obstáculo com alguma probabilidade
            if not self.obstacles and random.random() < 0.6:
                novo = random.choice([SmallCactus, LargeCactus, Bird])()
                self.obstacles.append(novo)

            reward, done = 1, False

            # Atualiza obstáculos
            for obstacle in self.obstacles[:]:
                obstacle.update(self.game_speed, self.obstacles)

                # Colisão
                if self.player.get_hitbox().colliderect(obstacle.get_hitbox()):
                    if self.enable_logs:
                        print(f"[COLISÃO] Dino bateu em {type(obstacle).__name__}")
                        print(f"[RESULTADO] Pontuação final: {self.points}")
                    reward, done = -50, True
                    break

                # Passou obstáculo → bônus
                elif obstacle.rect.x + obstacle.rect.width < self.player.rect.x:
                    reward += 10

            # Atualiza pontuação e velocidade
            self.points += 1
            if self.points % 200 == 0:
                old_speed = self.game_speed
                self.game_speed = min(self.game_speed + 1, 200)
                if self.enable_logs:
                    log_info(f"Pontuação: {self.points} | Velocidade: {old_speed} -> {self.game_speed}")

            # Renderização gráfica
            if self.render_mode:
                self.render()

            return self.get_state(), reward, done

        except Exception as e:
            log_error("DinoEnv.step()", e)
            return self.get_state(), -1, True

    def get_state(self):
        """Retorna o estado do jogo (5 variáveis)"""
        try:
            if self.obstacles:
                o = self.obstacles[0]
                dist = o.rect.x - self.player.rect.x  # distância do obstáculo
                h = o.rect.height                    # altura
                type_id = {"SmallCactus":0, "LargeCactus":1, "Bird":2}[type(o).__name__]
            else:
                dist, h, type_id = 1000, 40, 0

            return (
                dist // 20, 
                h // 20, 
                type_id, 
                self.game_speed // 5, 
                1 if self.player.state == "jump" else 0
            )
        except Exception as e:
            log_error("DinoEnv.get_state()", e)
            return (0,0,0,0,0)

    def render(self):
        """Renderização do jogo"""
        try:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.screen.fill((255, 255, 255))

            # Fundo / chão
            self.background.update(self.game_speed)
            self.background.draw(self.screen)

            # Player
            self.player.draw(self.screen)

            # Obstáculos
            for o in self.obstacles:
                o.draw(self.screen)

            # Nuvem
            self.cloud.update(self.game_speed)
            self.cloud.draw(self.screen)

            # Score
            txt = self.font.render(f"Points: {self.points}", True, (0, 0, 0))
            self.screen.blit(txt, (950, 50))

            pygame.display.update()
            self.clock.tick(60)
        except Exception as e:
            log_error("DinoEnv.render()", e)