import pygame
import math

pygame.init()

# Bilardo masası boyutları ve sınırlar
table_left = 50
table_right = 750
table_top = 50
table_bottom = 550

# Ekran boyutları
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bilardo - Çarpışma Sayaçları (Top-Top çift artış)")

# Renkler
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 128, 0)
YELLOW = (255, 255, 0)
PANEL_BG = (30, 30, 30)
PANEL_BORDER = (180, 180, 180)

font = pygame.font.SysFont(None, 28)
font_big = pygame.font.SysFont(None, 32)

# Sağ panel
panel_x = table_right + 10
panel_y = table_top
panel_w = WIDTH - panel_x - 10
panel_h = table_bottom - table_top

class Ball:
    def __init__(self, x, y, radius, color, velocity, mass, name):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.velocity = velocity
        self.mass = mass
        self.name = name  # 'K', 'M', 'S'

    def move(self):
        self.x += self.velocity[0]
        self.y += self.velocity[1]

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

    def collide_walls(self):
        hit_wall = False
        if self.x - self.radius <= table_left:
            self.x = table_left + self.radius
            self.velocity[0] = -self.velocity[0]
            hit_wall = True
        elif self.x + self.radius >= table_right:
            self.x = table_right - self.radius
            self.velocity[0] = -self.velocity[0]
            hit_wall = True

        if self.y - self.radius <= table_top:
            self.y = table_top + self.radius
            self.velocity[1] = -self.velocity[1]
            hit_wall = True
        elif self.y + self.radius >= table_bottom:
            self.y = table_bottom - self.radius
            self.velocity[1] = -self.velocity[1]
            hit_wall = True

        speed_threshold = 0.1
        if abs(self.velocity[0]) < speed_threshold:
            self.velocity[0] = 0
        if abs(self.velocity[1]) < speed_threshold:
            self.velocity[1] = 0
        return hit_wall

    def is_colliding(self, other):
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.hypot(dx, dy)
        return distance < (self.radius + other.radius)

    def collide(self, other):
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.hypot(dx, dy)
        if distance == 0:
            distance = 0.0001
            dx = 0.0001
            dy = 0.0001
        if distance < self.radius + other.radius:
            nx = dx / distance
            ny = dy / distance
            tx = -ny
            ty = nx
            v1n = self.velocity[0] * nx + self.velocity[1] * ny
            v1t = self.velocity[0] * tx + self.velocity[1] * ty
            v2n = other.velocity[0] * nx + other.velocity[1] * ny
            v2t = other.velocity[0] * tx + other.velocity[1] * ty
            v1n_new = (v1n * (self.mass - other.mass) + 2 * other.mass * v2n) / (self.mass + other.mass)
            v2n_new = (v2n * (other.mass - self.mass) + 2 * self.mass * v1n) / (self.mass + other.mass)
            self.velocity[0] = v1n_new * nx + v1t * tx
            self.velocity[1] = v1n_new * ny + v1t * ty
            other.velocity[0] = v2n_new * nx + v2t * tx
            other.velocity[1] = v2n_new * ny + v2t * ty
            overlap = 0.5 * (self.radius + other.radius - distance + 1)
            self.x -= overlap * nx
            self.y -= overlap * ny
            other.x += overlap * nx
            other.y += overlap * ny

# Başlangıç
x1, y1 = 100, 100
x2, y2 = 300, 200
x3, y3 = 200, 200
vx1, vy1 = 100, 1
vx2, vy2 = -100, -1
vx3, vy3 = 0, 0
mass = 2
radius = 20

ballK = Ball(x1, y1, radius, RED, [vx1, vy1], mass, "K")
ballM = Ball(x2, y2, radius, BLUE, [vx2, vy2], mass, "M")
ballS = Ball(x3, y3, radius, YELLOW, [vx3, vy3], mass, "S")

# Sayaçlar
# Çift (pair) çarpışmaları
counts_pair = {"S-K": 0, "K-M": 0, "M-S": 0}
pair_state = {"S-K": False, "K-M": False, "M-S": False}
# Duvar çarpmaları (tek top)
counts_wall = {"S": 0, "K": 0, "M": 0}
# Top-top bireysel sayaçlar (her çarpışma anında iki top da artar)
counts_ball = {"S": 0, "K": 0, "M": 0}

def update_collision_counter(pair_key, a, b):
    """Top-top çarpışmalarında: hem pair sayacı hem de her iki topun bireysel sayaçları artar."""
    colliding_now = a.is_colliding(b)
    if colliding_now and not pair_state[pair_key]:
        counts_pair[pair_key] += 1
        # Her iki topun bireysel sayaçlarını aynı anda artır
        counts_ball[a.name] += 1
        counts_ball[b.name] += 1
        pair_state[pair_key] = True
    elif not colliding_now and pair_state[pair_key]:
        pair_state[pair_key] = False

    if colliding_now:
        a.collide(b)

def draw_panel():
    pygame.draw.rect(screen, PANEL_BG, (panel_x, panel_y, panel_w, panel_h))
    pygame.draw.rect(screen, PANEL_BORDER, (panel_x, panel_y, panel_w, panel_h), 2)

    y = panel_y + 16
    screen.blit(font_big.render("Çarpışma Sayıları", True, WHITE), (panel_x + 16, y))
    y += 36

    # Çift çarpışmaları
    screen.blit(font.render("Çift (S-K, K-M, M-S)", True, WHITE), (panel_x + 16, y))
    y += 26
    screen.blit(font.render(f"S-K: {counts_pair['S-K']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"K-M: {counts_pair['K-M']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"M-S: {counts_pair['M-S']}", True, WHITE), (panel_x + 24, y)); y += 32

    # Top-top bireysel (her çarpışmada iki top aynı anda artar)
    screen.blit(font.render("Top-Top (bireysel)", True, WHITE), (panel_x + 16, y))
    y += 26
    screen.blit(font.render(f"S: {counts_ball['S']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"K: {counts_ball['K']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"M: {counts_ball['M']}", True, WHITE), (panel_x + 24, y)); y += 32

    # Duvar çarpmaları
    screen.blit(font.render("Duvar", True, WHITE), (panel_x + 16, y))
    y += 26
    screen.blit(font.render(f"S: {counts_wall['S']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"K: {counts_wall['K']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"M: {counts_wall['M']}", True, WHITE), (panel_x + 24, y)); y += 24

clock = pygame.time.Clock()
running = True
while running:
    screen.fill(GREEN)
    pygame.draw.rect(screen, WHITE, (table_left, table_top, table_right-table_left, table_bottom-table_top), 5)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Hareket ve duvar çarpışmaları
    for ball in (ballK, ballM, ballS):
        ball.move()
        if ball.collide_walls():
            counts_wall[ball.name] += 1

    # Top-top çarpışmaları (rising-edge sayımı)
    update_collision_counter("S-K", ballS, ballK)
    update_collision_counter("K-M", ballK, ballM)
    update_collision_counter("M-S", ballM, ballS)

    # Çizim
    # ballK.draw(screen)
    # ballM.draw(screen)
    # ballS.draw(screen)
    draw_panel()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
