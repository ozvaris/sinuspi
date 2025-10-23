import pygame
import math

# === Ayarlar ===
WIDTH, HEIGHT = 1100, 1500
SIM_WIDTH = 300
FPS = 60
dt = 1 / FPS
pixel_per_meter = 200  # 1 m = 200 px
g = 9.81

# === Başlangıç Parametreleri ===
L = 1.0                    # uzunluk (m)
A = math.radians(30)       # maksimum açı (rad)
omega = math.sqrt(g / L)   # açısal frekans

# === Pygame Başlat ===
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Basit Sarkaç Simülasyonu ve Grafik (on sinus-pi)")
clock = pygame.time.Clock()

# === Renkler ===
WHITE  = (255, 255, 255)
BLACK  = (0, 0, 0)
BLUE   = (50, 50, 255)
GRAY   = (200, 200, 200)
RED    = (255, 0,   0)
GREEN  = (0, 255,   0)
ORANGE = (255, 165, 0)
LIGHT  = (235, 235, 235)
MID    = (160, 160, 160)

# === Grafik Yerleşimi (oransal) ===
GRAPH_H_RATIO = 0.55      # grafiğin ekran yüksekliğine oranı (örn. %55)
GRAPH_MARGIN  = 12        # grafiğin iç ve dış kenar boşlukları
LANE_GAP      = 8         # şeritler arası boşluk

graph_w = WIDTH - SIM_WIDTH - 2 * GRAPH_MARGIN
graph_h = int(HEIGHT * GRAPH_H_RATIO)
graph_top = (HEIGHT - graph_h) // 2
graph_left = SIM_WIDTH + GRAPH_MARGIN
GRAPH_RECT = pygame.Rect(graph_left, graph_top, graph_w, graph_h)

lane_h = (GRAPH_RECT.height - 2 * LANE_GAP) // 3
LANES = [
    pygame.Rect(GRAPH_RECT.left, GRAPH_RECT.top + 0 * (lane_h + LANE_GAP), GRAPH_RECT.width, lane_h),
    pygame.Rect(GRAPH_RECT.left, GRAPH_RECT.top + 1 * (lane_h + LANE_GAP), GRAPH_RECT.width, lane_h),
    pygame.Rect(GRAPH_RECT.left, GRAPH_RECT.top + 2 * (lane_h + LANE_GAP), GRAPH_RECT.width, lane_h),
]

# === Grafik Verileri ===
angle_data, vel_data, acc_data = [], [], []
max_points = GRAPH_RECT.width  # yatay ölçüye göre dinamik sınır

# === Zaman Takibi ===
t = 0

def draw_baseline(surface, rect):
    """Her şeritte 0 referansını gösterir."""
    y0 = rect.centery
    pygame.draw.line(surface, MID, (rect.left, y0), (rect.right, y0), 1)

def draw_series(surface, data, color, rect):
    """Veriyi verilen dikdörtgene oransal sığdırıp çizer (x ve y otomatik ölçek)."""
    n = len(data)
    if n < 2:
        return

    # Simetrik otomatik dikey ölçek (bozulma olmadan normalize)
    m = max(abs(min(data)), abs(max(data)))
    if m < 1e-9:
        m = 1.0
    vmin, vmax = -m, m

    step_x = rect.width / (n - 1)
    scale_y = rect.height / (vmax - vmin)

    pts = []
    for i, v in enumerate(data):
        x = rect.left + int(round(i * step_x))
        y = rect.bottom - int(round((v - vmin) * scale_y))
        pts.append((x, y))

    pygame.draw.lines(surface, color, False, pts, 2)

# === Ana Döngü ===
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(WHITE)

    # === Fizik Hesaplamaları ===
    theta   = A * math.cos(omega * t)
    omega_t = -A * omega * math.sin(omega * t)
    alpha   = -A * omega**2 * math.cos(omega * t)
    t += dt

    # === Sarkaç Konumu ===
    origin = (SIM_WIDTH // 2, 50)
    x = L * math.sin(theta)
    y = L * math.cos(theta)
    px = int(origin[0] + x * pixel_per_meter)
    py = int(origin[1] + y * pixel_per_meter)

    # === Sarkaç Çiz ===
    pygame.draw.line(screen, BLACK, origin, (px, py), 2)
    pygame.draw.circle(screen, BLUE, (px, py), 15)

    # === Grafik Verilerini Güncelle ===
    angle_data.append(theta)
    vel_data.append(omega_t)
    acc_data.append(alpha)
    # genişliğe göre kuyruk kısaltma
    if len(angle_data) > max_points:
        angle_data.pop(0); vel_data.pop(0); acc_data.pop(0)

    # === Grafik Alanını Boya (oransal) ===
    pygame.draw.rect(screen, GRAY, GRAPH_RECT)
    screen.set_clip(GRAPH_RECT)  # çizimleri bu alanla sınırla

    # Her şeridi çiz
    for rect, data, color in [
        (LANES[0], angle_data, RED),
        (LANES[1], vel_data,   GREEN),
        (LANES[2], acc_data,   ORANGE),
    ]:
        pygame.draw.rect(screen, LIGHT, rect)   # şerit arka planı (opsiyonel)
        draw_baseline(screen, rect)
        draw_series(screen, data, color, rect)

    screen.set_clip(None)  # clip'i kaldır

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
