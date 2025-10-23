import os
os.environ['SDL_AUDIODRIVER'] = 'dummy'

import pygame
import math
# Basit bir bilardo oyunu örneği

# Pygame başlatma
pygame.init()

# Ekran boyutları
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))

# Renkler
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)

# Top özellikleri
class Ball:
    def __init__(self, x, y, radius, color, velocity):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.velocity = velocity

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
            # Hızları değiştir (basit elastik çarpışma)
            self.velocity[0], other.velocity[0] = other.velocity[0], self.velocity[0]
            self.velocity[1], other.velocity[1] = other.velocity[1], self.velocity[1]

# İki top oluştur
ball1 = Ball(200, 300, 20, RED, [2, 1])
ball2 = Ball(600, 300, 20, BLUE, [-2, -1])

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

    # Çarpışma kontrolü
    ball1.collide(ball2)

    # Topları ekrana çiz
    ball1.draw(screen)
    ball2.draw(screen)

    # Ekranı güncelle
    pygame.display.flip()
    pygame.time.delay(30)

pygame.quit()
