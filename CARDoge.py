import os
import random
import sys
import pygame
 

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
 
WIDTH, HEIGHT = 400, 600
FPS = 60
 
LANE_COUNT = 3
ROAD_MARGIN = 60                          # grass width on each side
ROAD_WIDTH = WIDTH - (ROAD_MARGIN * 2)
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT
 
COLOR_GRASS = (34, 139, 34)
COLOR_ROAD = (60, 60, 60)
COLOR_LINE = (255, 255, 255)
COLOR_TEXT = (255, 255, 255)
 
 
def lane_center_x(lane_index):
    """x position of the middle of a lane."""
    return ROAD_MARGIN + LANE_WIDTH * lane_index + LANE_WIDTH // 2
 
 
# CLASS 1: Car (base class)
class Car:
    def __init__(self, image_path, lane, y):
        self.image = pygame.image.load(image_path).convert_alpha()
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        self.lane = lane
        self.x = lane_center_x(lane) - self.width // 2
        self.y = y
 
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)
 
    def draw(self, screen):
        screen.blit(self.image, (self.x, self.y))
 
 
# CLASS 2: PlayerCar (inherits Car)
class PlayerCar(Car):
    def __init__(self):
        image_path = os.path.join(BASE_DIR, "assets", "player_car.png")
        start_lane = LANE_COUNT // 2
        super().__init__(image_path, lane=start_lane, y=HEIGHT - 120)
 
    def switch_lane(self, direction):
        # direction is -1 (left) or +1 (right)
        new_lane = self.lane + direction
        if 0 <= new_lane < LANE_COUNT:
            self.lane = new_lane
            self.x = lane_center_x(self.lane) - self.width // 2
 
 
# CLASS 3: EnemyCar (inherits Car)
class EnemyCar(Car):
    def __init__(self):
        lane = random.randint(0, LANE_COUNT - 1)
        image_path = os.path.join(BASE_DIR, "assets", "enemy_car.png")
        super().__init__(image_path, lane=lane, y=-100)
 
    def move(self):
        self.y += 5
 
    def is_off_screen(self):
        return self.y > HEIGHT
 
 
# CLASS 4: Road
class Road:
    def __init__(self):
        self.dash_y = 0
 
    def update(self):
        self.dash_y = (self.dash_y + 5) % 60
 
    def draw(self, screen):
        screen.fill(COLOR_GRASS)
        road_rect = pygame.Rect(ROAD_MARGIN, 0, ROAD_WIDTH, HEIGHT)
        pygame.draw.rect(screen, COLOR_ROAD, road_rect)
 
        # dashed line between every pair of neighbouring lanes
        for lane_index in range(1, LANE_COUNT):
            line_x = ROAD_MARGIN + lane_index * LANE_WIDTH
            y = self.dash_y - 60
            while y < HEIGHT:
                pygame.draw.rect(screen, COLOR_LINE, (line_x - 3, y, 6, 30))
                y += 60
 
 
# CLASS 5: Scoreboard 
class Scoreboard:
    def __init__(self):
        self.score = 0
        self.font = pygame.font.SysFont(None, 36)
 
    def add_point(self):
        self.score += 1
 
    def draw(self, screen):
        text = self.font.render(f"Score: {self.score}", True, COLOR_TEXT)
        screen.blit(text, (10, 10))
 
 
#CLASS 6: Game
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Car Dodge - RETRO Edition")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 36)
        self.reset()
 
    def reset(self):
        self.road = Road()
        self.player = PlayerCar()
        self.enemies = []
        self.scoreboard = Scoreboard()
        self.spawn_timer = 0
        self.game_over = False
 
    def update(self, just_pressed):
        self.road.update()
 
        if self.game_over:
            return
 
        if just_pressed.get(pygame.K_LEFT):
            self.player.switch_lane(-1)
        if just_pressed.get(pygame.K_RIGHT):
            self.player.switch_lane(1)
 
        self.spawn_timer += 1
        if self.spawn_timer > 45:
            self.enemies.append(EnemyCar())
            self.spawn_timer = 0
 
        for enemy in self.enemies:
            enemy.move()
        self.enemies = [e for e in self.enemies if not e.is_off_screen()]
 
        for enemy in self.enemies:
            if self.player.get_rect().colliderect(enemy.get_rect()):
                self.game_over = True
 
        self.scoreboard.add_point()
 
    def draw(self):
        self.road.draw(self.screen)
        self.player.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        self.scoreboard.draw(self.screen)
 
        if self.game_over:
            text = self.font.render("GAME OVER - Press R", True, COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
 
        pygame.display.flip()
 
    def run(self):
        while True:
            just_pressed = {}
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    just_pressed[event.key] = True
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    if event.key == pygame.K_r and self.game_over:
                        self.reset()
 
            self.update(just_pressed)
            self.draw()
            self.clock.tick(FPS)
 
 
if __name__ == "__main__":
    Game().run()
 