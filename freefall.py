import pygame

# Pygame başlat
pygame.init()

# Ekran boyutları
WIDTH, HEIGHT = 400, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Serbest Düşme (Zemin Çizgili)")

# Renkler
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)

# Fizik parametreleri
gravity = 0.5
damping = 0.8
floor_y = HEIGHT - 50
threshold = 1

# Ball sınıfı
class Ball:
    def __init__(self, x, y, radius, color, velocity):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.velocity = velocity  # [vx, vy]

    def apply_gravity(self, g):
        self.velocity[1] += g

    def move(self):
        self.y += self.velocity[1]

    def check_ground_collision(self):
        if self.y + self.radius >= floor_y:
            self.y = floor_y - self.radius
            self.velocity[1] = -self.velocity[1] * damping
            if abs(self.velocity[1]) < threshold:
                self.velocity[1] = 0

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

# Top oluştur
ball = Ball(x=WIDTH // 2, y=100, radius=20, color=RED, velocity=[0, 0])

# Ana döngü
running = True
clock = pygame.time.Clock()

while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Yer çizgisi (zemin)
    pygame.draw.line(screen, BLACK, (0, floor_y), (WIDTH, floor_y), 2)

    ball.apply_gravity(gravity)
    ball.move()
    ball.check_ground_collision()
    ball.draw(screen)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
