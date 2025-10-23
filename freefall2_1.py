import pygame
from collections import deque

pygame.init()
W, H = 700, 600
SIM_W = 220               # sol panel (simülasyon) genişliği
GRAPH_W = W - SIM_W       # sağ panel (grafik) genişliği
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Serbest Düşüş + Grafik (canlı)")

WHITE, GREY, BLACK, RED, BLUE = (255,255,255), (200,200,200), (0,0,0), (220,30,30), (30,90,255)

g = 0.5
damping = 0.8
floor_y = H - 50
threshold = 0.1           # çok küçük zıplamaları sönümleme eşiği

class Ball:
    def __init__(self, x, y, r, color):
        self.x, self.y, self.r, self.color = x, y, r, color
        self.vy = 0.0
    def update(self):
        self.vy += g
        self.y  += self.vy
        if self.y + self.r >= floor_y:
            self.y = floor_y - self.r
            self.vy = -self.vy * damping
            if abs(self.vy) < threshold:
                self.vy = 0.0
    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.r)

# veri: zaman (frame sayısı) ve yükseklik
y_history = deque(maxlen=GRAPH_W)  # grafikte 1 piksel = 1 örnek
ball = Ball(x=SIM_W//2, y=120, r=18, color=RED)
clock = pygame.time.Clock()
running = True

def draw_graph_area():
    pygame.draw.rect(screen, GREY, (SIM_W, 0, GRAPH_W, H))
    # eksen (taban çizgisi)
    pygame.draw.line(screen, BLACK, (SIM_W, floor_y), (W, floor_y), 2)

def plot_series(values, color=BLUE):
    if len(values) < 2: return
    # y (piksel) -> grafikte ters eksen: 0 üst, H alt
    pts = []
    for i, ypix in enumerate(values):
        # ekranın sağ paneline kaydır
        pts.append((SIM_W + i, int(ypix)))
    pygame.draw.lines(screen, color, False, pts, 2)

while running:
    for e in pygame.event.get():
        if e.type == pygame.QUIT: running = False

    # panel arkaplanları
    screen.fill(WHITE, (0, 0, SIM_W, H))   # sol: simülasyon
    draw_graph_area()                      # sağ: grafik

    # zemin çizgisi (sol panel)
    pygame.draw.line(screen, BLACK, (0, floor_y), (SIM_W, floor_y), 2)

    # fizik + çizim
    ball.update()
    ball.draw(screen)

    # --- GRAFİK VERİ GÜNCELLEME (HER KARE) ---
    # y-ekseni için doğrudan topun ekran piksel y'sini kullanıyoruz.
    # İstersen ters çevirmek istersen: graph_y = floor_y - (floor_y - ball.y)
    graph_y = ball.y
    y_history.append(graph_y)

    # seri çiz
    plot_series(list(y_history))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
