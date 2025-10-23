import pygame
import math
import threading

# Pygame başlatma
pygame.init()

# Bilardo masası boyutları ve sınırlar
table_left = 50
table_right = 750
table_top = 50
table_bottom = 550

# Ekran boyutları (bilardo masası sınırlarına göre)
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Renkler
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 128, 0)

# Top sınıfı
class Ball:
    def __init__(self, x, y, radius, color, velocity, mass):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.velocity = velocity
        self.mass = mass

    def move(self):
        self.x += self.velocity[0]
        self.y += self.velocity[1]

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

    def collide_walls(self):
        # Kenarlara çarptığında yansıma
        if self.x - self.radius <= table_left:
            self.x = table_left + self.radius
            self.velocity[0] = -self.velocity[0]
        elif self.x + self.radius >= table_right:
            self.x = table_right - self.radius
            self.velocity[0] = -self.velocity[0]

        if self.y - self.radius <= table_top:
            self.y = table_top + self.radius
            self.velocity[1] = -self.velocity[1]
        elif self.y + self.radius >= table_bottom:
            self.y = table_bottom - self.radius
            self.velocity[1] = -self.velocity[1]

    def collide(self, other):
        # İki top arasındaki mesafeyi hesapla
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.sqrt(dx**2 + dy**2)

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

# Topları hareket ettiren bir fonksiyon
def move_ball(ball):
    while True:
        ball.move()
        ball.collide_walls()

# Kullanıcıdan başlangıç koordinatları, hız ve diğer değerleri alalım
# x1, y1 = map(int, input("Top 1 için başlangıç koordinatlarını girin (x y): ").split())
# x2, y2 = map(int, input("Top 2 için başlangıç koordinatlarını girin (x y): ").split())

# vx1, vy1 = map(int, input("Top 1 için başlangıç hızlarını girin (vx vy): ").split())
# vx2, vy2 = map(int, input("Top 2 için başlangıç hızlarını girin (vx vy): ").split())

x1, y1 = 100, 100  # Örnek başlangıç koordinatları
x2, y2 = 300, 200  # Örnek başlangıç koordinatları
vx1, vy1 = 2, 1  # Örnek başlangıç hızları
vx2, vy2 = -2, -1  # Örnek başlangıç hızları

mass1, mass2 = 2, 2
radius1, radius2 = 20, 20

ball1 = Ball(x1, y1, radius1, RED, [vx1, vy1], mass1)
ball2 = Ball(x2, y2, radius2, BLUE, [vx2, vy2], mass2)

# Thread başlatma
thread1 = threading.Thread(target=move_ball, args=(ball1,))
thread2 = threading.Thread(target=move_ball, args=(ball2,))

thread1.start()
thread2.start()

# Ana döngü
running = True
while running:
    screen.fill(GREEN)
    pygame.draw.rect(screen, WHITE, (table_left, table_top, table_right - table_left, table_bottom - table_top), 5)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Topların birbirine çarpışma kontrolü
    ball1.collide(ball2)

    # Topları ekrana çiz
    ball1.draw(screen)
    ball2.draw(screen)

    pygame.display.flip()
    pygame.time.delay(30)

pygame.quit()
