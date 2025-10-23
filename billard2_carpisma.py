import pygame
import math

# Pygame başlatma
pygame.init()

# Ekran boyutları
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Renkler
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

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

    def collide(self, other):
        # İki top arasındaki mesafeyi hesapla
        dx = other.x - self.x
        dy = other.y - self.y
        distance = math.sqrt(dx**2 + dy**2)

        if distance < self.radius + other.radius:  # Çarpışma kontrolü
            # Çarpışma doğrultusunda hızları hesapla
            nx = dx / distance
            ny = dy / distance
            tx = -ny
            ty = nx

            # Skaler hız bileşenlerini hesapla
            v1n = self.velocity[0] * nx + self.velocity[1] * ny
            v1t = self.velocity[0] * tx + self.velocity[1] * ty
            v2n = other.velocity[0] * nx + other.velocity[1] * ny
            v2t = other.velocity[0] * tx + other.velocity[1] * ty

            # Çarpışmadan sonra normal hız bileşenlerini güncelle
            v1n_new = (v1n * (self.mass - other.mass) + 2 * other.mass * v2n) / (self.mass + other.mass)
            v2n_new = (v2n * (other.mass - self.mass) + 2 * self.mass * v1n) / (self.mass + other.mass)

            # Çarpışma sonrası hızları güncelle
            self.velocity[0] = v1n_new * nx + v1t * tx
            self.velocity[1] = v1n_new * ny + v1t * ty
            other.velocity[0] = v2n_new * nx + v2t * tx
            other.velocity[1] = v2n_new * ny + v2t * ty

            # Çarpışma sonrası topları ayır (iç içe geçmeyi önlemek için)
            overlap = 0.5 * (self.radius + other.radius - distance + 1)
            self.x -= overlap * nx
            self.y -= overlap * ny
            other.x += overlap * nx
            other.y += overlap * ny

# Kullanıcıdan başlangıç koordinatları, hız ve diğer değerleri alalım
# x1, y1 = map(int, input("Top 1 için başlangıç koordinatlarını girin (x y): ").split())
# x2, y2 = map(int, input("Top 2 için başlangıç koordinatlarını girin (x y): ").split())

# vx1, vy1 = map(int, input("Top 1 için başlangıç hızlarını girin (vx vy): ").split())
# vx2, vy2 = map(int, input("Top 2 için başlangıç hızlarını girin (vx vy): ").split())

x1, y1 = 100, 100  # Örnek başlangıç koordinatları
x2, y2 = 300, 200  # Örnek başlangıç koordinatları
x3, y3 = 200, 200
vx1, vy1 = 5, 1  # Örnek başlangıç hızları
vx2, vy2 = -5, -1  # Örnek başlangıç hızları    
vx3, vy3 = 0, 0  # Örnek başlangıç hızları

# Topların kütlesi ve yarıçapı sabitlenmiş, isterseniz bunları da kullanıcıdan alabilirsiniz
mass1, mass2, mass3 = 2, 2, 2
radius1, radius2 = 20, 20, 20

# İki top oluştur
ball1 = Ball(x1, y1, radius1, RED, [vx1, vy1], mass1)
ball2 = Ball(x2, y2, radius2, BLUE, [vx2, vy2], mass2)
ball3 = Ball(x3, y3, radius2, BLUE, [vx3, vy3], mass2)

# Ana döngü
running = True
while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Topları hareket ettir
    ball1.move()
    ball2.move()
    ball3.move()

    # Çarpışma kontrolü
    ball1.collide(ball2)
    ball2.collide(ball3)
    ball1.collide(ball3)

    # Topları ekrana çiz
    ball1.draw(screen)
    ball2.draw(screen)
    ball3.draw(screen)

    # Ekranı güncelle
    pygame.display.flip()
    pygame.time.delay(30)

pygame.quit()
