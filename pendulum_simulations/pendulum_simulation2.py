# pendulum_simulation2.py
import pygame, math
from collections import deque

# ==== Ekran / Sim ayarları ====
WIDTH, HEIGHT = 1100, 900
SIM_WIDTH = 300
FPS = 60
DT = 1 / FPS

# ==== Fizik ====
g = 9.81
L = 1.0
A = math.radians(30)
omega = math.sqrt(g / L)
px_per_m = 200

# ==== Pygame ====
pygame.init()
flags = pygame.SCALED | pygame.RESIZABLE
screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
pygame.display.set_caption("Basit Sarkaç Simülasyonu ve Grafik (on sinus-pi)")
clock = pygame.time.Clock()

# Font güvenli başlatma
try:
    FONT = pygame.font.SysFont(None, 18)
except Exception:
    FONT = None  # HUD olmadan devam edeceğiz

# ==== Renkler ====
WHITE=(255,255,255); BLACK=(0,0,0); BLUE=(50,50,255)
GRAY=(200,200,200); LIGHT=(235,235,235); MID=(160,160,160)
RED=(255,0,0); GREEN=(0,255,0); ORANGE=(255,165,0)

# ==== Grafik düzeni (oransal) ====
def compute_layout(w, h):
    GRAPH_H_RATIO = 0.55
    M = 12; GAP = 8
    graph_w = max(100, w - SIM_WIDTH - 2*M)
    graph_h = max(120, int(h * GRAPH_H_RATIO))
    graph_left = SIM_WIDTH + M
    graph_top  = (h - graph_h) // 2
    rect = pygame.Rect(graph_left, graph_top, graph_w, graph_h)
    lane_h = (rect.height - 2*GAP)//3
    lanes = [
        pygame.Rect(rect.left, rect.top + 0*(lane_h+GAP), rect.width, lane_h),
        pygame.Rect(rect.left, rect.top + 1*(lane_h+GAP), rect.width, lane_h),
        pygame.Rect(rect.left, rect.top + 2*(lane_h+GAP), rect.width, lane_h),
    ]
    return rect, lanes

GRAPH_RECT, LANES = compute_layout(WIDTH, HEIGHT)

# ==== Veri tamponları ====
def make_deque(N, old=None):
    N = max(10, int(N))
    d = deque(maxlen=N)
    if old:
        tmp = list(old)[-N:]
        d.extend(tmp)
    return d

max_points = max(10, GRAPH_RECT.width)
angle = make_deque(max_points)
vel   = make_deque(max_points)
acc   = make_deque(max_points)

# ==== Yardımcılar ====
def draw_baseline(surf, r):
    pygame.draw.line(surf, MID, (r.left, r.centery), (r.right, r.centery), 1)

def draw_series(surf, dataq, color, r, N):
    n = len(dataq)
    if n < 2:
        return
    data = list(dataq)
    m = max(abs(min(data)), abs(max(data))) or 1.0
    vmin, vmax = -m, m
    sy = r.height / (vmax - vmin)
    step_x = r.width / (N - 1)       # sabit yatay ölçek
    x0 = r.right - step_x * (n - 1)  # sağa hizala
    pts = []
    x = x0
    for v in data:
        y = r.bottom - int(round((v - vmin) * sy))
        pts.append((int(round(x)), y))
        x += step_x
    pygame.draw.lines(surf, color, False, pts, 2)

def hud(surf, N, ncur, running):
    """Üstteki durum kutusu. Geriye kutu dikdörtgenini döndürür.  # NEW"""
    if not FONT:
        return None

    lines = [
        f"Status: {'RUNNING' if running else 'PAUSED'}",
        f"Buffer N: {ncur}/{N}  (~{ncur*DT:0.2f}s)",
        "SPACE start/stop   -/+: N±20   W: N=width   R: reset",
    ]

    pad = 6
    line_h = FONT.get_height() + 2
    content_w = max(FONT.size(s)[0] for s in lines)
    content_h = len(lines) * line_h

    box_w = content_w + 2 * pad
    box_h = content_h + 2 * pad

    x = GRAPH_RECT.left
    y = max(8, GRAPH_RECT.top - box_h - 8)

    box = pygame.Rect(x, y, box_w, box_h)
    pygame.draw.rect(surf, (245, 245, 245), box)
    pygame.draw.rect(surf, (210, 210, 210), box, 1)

    yy = y + pad
    for s in lines:
        surf.blit(FONT.render(s, True, (30, 30, 30)), (x + pad, yy))
        yy += line_h

    return box  # NEW

# === NEW: Grafikteki renk-açıklama ve ANLIK DEĞER kutusu ======================
def legend_box(surf, ref_rect, th, om, al):
    """Status kutusunun SAĞINDA küçük bir legend + değer kutusu çizer."""
    if not FONT:
        return
    pad = 6
    line_h = FONT.get_height() + 2

    # Metinler (renk + açıklama + değer)
    lines = [
        ("θ (açı)",      f"{th:+.3f} rad  ({math.degrees(th):+.1f}°)", RED),
        ("ω (açısal hız)", f"{om:+.3f} rad/s",                         GREEN),
        ("α (açısal ivme)", f"{al:+.3f} rad/s²",                       ORANGE),
    ]

    # Genişlik hesabı: renk karesi (10px) + 6px boşluk + metin
    swatch = 10
    content_w = 0
    for name, val, _ in lines:
        text = f"{name}: {val}"
        content_w = max(content_w, FONT.size(text)[0])
    box_w = pad*2 + swatch + 6 + content_w
    box_h = pad*2 + line_h*len(lines)

    # Konum: Status kutusunun sağı; sığmazsa soluna yasla
    gap = 10
    x_right = ref_rect.right + gap
    if x_right + box_w <= GRAPH_RECT.right:
        x = x_right
    else:
        x = max(GRAPH_RECT.left, ref_rect.left - gap - box_w)
    y = ref_rect.top

    box = pygame.Rect(x, y, box_w, box_h)
    pygame.draw.rect(surf, (250, 250, 250), box)
    pygame.draw.rect(surf, (210, 210, 210), box, 1)

    yy = y + pad
    xx = x + pad
    for name, val, color in lines:
        # renk karesi
        pygame.draw.rect(surf, color, (xx, yy + 3, swatch, swatch))
        text = f"{name}: {val}"
        surf.blit(FONT.render(text, True, (25, 25, 25)), (xx + swatch + 6, yy))
        yy += line_h
# ============================================================================

# ==== Sim durumu ====
run = False
t = 0.0
origin = (SIM_WIDTH//2, 50)

# ==== Ana döngü ====
alive = True
while alive:
    # --- Olaylar ---
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            alive = False
        elif e.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = e.w, e.h
            GRAPH_RECT, LANES = compute_layout(WIDTH, HEIGHT)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_SPACE:
                run = not run
            elif e.key in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_PAGEDOWN):
                max_points = max(10, max_points-20)
                angle=make_deque(max_points, angle); vel=make_deque(max_points, vel); acc=make_deque(max_points, acc)
            elif e.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_PAGEUP):
                max_points += 20
                angle=make_deque(max_points, angle); vel=make_deque(max_points, vel); acc=make_deque(max_points, acc)
            elif e.key == pygame.K_w:
                max_points = max(10, GRAPH_RECT.width)
                angle=make_deque(max_points, angle); vel=make_deque(max_points, vel); acc=make_deque(max_points, acc)
            elif e.key == pygame.K_r:
                angle=make_deque(max_points); vel=make_deque(max_points); acc=make_deque(max_points); t=0.0

    # --- Çizim (defansif) ---
    screen.set_clip(None)
    screen.fill(WHITE)

    # --- Fizik ---
    if run:
        th = A * math.cos(omega*t)
        om = -A * omega * math.sin(omega*t)
        al = -A * omega**2 * math.cos(omega*t)
        t += DT
        angle.append(th); vel.append(om); acc.append(al)
    else:
        # NEW: Duraklamada da gösterim için anlık om/α değerleri
        th = angle[-1] if len(angle) else A
        om = vel[-1] if len(vel) else 0.0
        al = acc[-1] if len(acc) else -A * omega**2

    # --- Sarkaç ---
    x = L*math.sin(th); y = L*math.cos(th)
    px = int(origin[0] + x*px_per_m)
    py = int(origin[1] + y*px_per_m)
    pygame.draw.line(screen, BLACK, origin, (px,py), 2)
    pygame.draw.circle(screen, BLUE, (px,py), 12)

    # --- Grafik alanı ---
    pygame.draw.rect(screen, GRAY, GRAPH_RECT)
    screen.set_clip(GRAPH_RECT)
    for rect, data, color in ((LANES[0], angle, RED),(LANES[1], vel, GREEN),(LANES[2], acc, ORANGE)):
        pygame.draw.rect(screen, LIGHT, rect)
        draw_baseline(screen, rect)
        draw_series(screen, data, color, rect, max_points)
    screen.set_clip(None)

    # --- HUD + Legend ---
    hud_rect = hud(screen, max_points, len(angle), run)  # NEW: rect al
    if hud_rect:                                         # NEW
        legend_box(screen, hud_rect, th, om, al)         # NEW

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
