import pygame

pygame.init()

# Ekran boyutları
SIM_WIDTH = 200
GRAPH_WIDTH = 500
HEIGHT = 600
WIDTH = SIM_WIDTH + GRAPH_WIDTH
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Serbest Düşme + Grafik (Duran)")

# Renkler
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (0, 100, 255)

# Fizik parametreleri
gravity = 0.5
damping = 1 # 0.8
floor_y = HEIGHT - 50
threshold = 1

class Ball:
    def __init__(self, x, y, radius, color, velocity):
        self.x = x
        self.y = y
        self.radius = radius
        self.color = color
        self.velocity = velocity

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

ball = Ball(x=SIM_WIDTH // 2, y=100, radius=20, color=RED, velocity=[0, 0])
graph_data = []
max_points = GRAPH_WIDTH
running = True
clock = pygame.time.Clock()

# Grafik dursun mu bayrağı
graph_stopped = False

while running:
    screen.fill(WHITE)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Yer çizgisi
    pygame.draw.line(screen, BLACK, (0, floor_y), (SIM_WIDTH, floor_y), 2)

    # Fizik işlemleri
    ball.apply_gravity(gravity)
    ball.move()
    ball.check_ground_collision()
    ball.draw(screen)

    # Grafik alanı
    graph_origin_x = SIM_WIDTH
    pygame.draw.rect(screen, GRAY, (graph_origin_x, 0, GRAPH_WIDTH, HEIGHT))

    # Grafik güncellemesi durmamışsa veri ekle
    if not graph_stopped:
        graph_data.append(ball.y)
        if len(graph_data) > max_points:
            graph_data.pop(0)

    # Grafik çizimi
    if len(graph_data) > 1:
        for i in range(len(graph_data) - 1):
            x1 = graph_origin_x + i
            x2 = graph_origin_x + i + 1
            y1 = int(graph_data[i])
            y2 = int(graph_data[i + 1])
            pygame.draw.line(screen, BLUE, (x1, y1), (x2, y2), 2)

    # Zıplama bitti mi?
    if ball.velocity[1] == 0:
        graph_stopped = True

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
