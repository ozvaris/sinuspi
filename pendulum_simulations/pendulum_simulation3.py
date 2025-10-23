import math
from collections import deque
import pygame

# === Modüler çizim yardımcıları ===
from ui.baseline import draw_baseline
from ui.hud import draw_hud
from ui.legend import draw_legend
from ui.help import draw_help_overlay

# ==== Ekran / Sim ayarları ====
WIDTH, HEIGHT = 1100, 900
SIM_WIDTH = 300
FPS = 60
DT = 1 / FPS

# ==== Fizik ====
g = 9.81
L = 1.0
A = math.radians(30)          # genlik (rad)
omega = math.sqrt(g / L)      # doğal açısal frekans (rad/s)
px_per_m = 200

# ==== Pygame ====
pygame.init()
flags = pygame.SCALED | pygame.RESIZABLE
screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
pygame.display.set_caption("Basit Sarkaç Simülasyonu ve Grafik — θ, ω, α, j")
clock = pygame.time.Clock()
try:
    FONT = pygame.font.SysFont(None, 18)
except Exception:
    FONT = None

# ==== Renkler ====
WHITE=(255,255,255); BLACK=(0,0,0); BLUE=(50,50,255)
GRAY=(200,200,200); LIGHT=(235,235,235)
RED=(255,0,0); GREEN=(0,255,0); ORANGE=(255,165,0)
CYAN=(0,180,180)   # jerk rengi

# ==== Grafik düzeni ====
def compute_layout(w, h):
    """
    4 şerit: θ, ω, α, j (jerk)
    """
    GRAPH_H_RATIO = 0.68
    M = 12; GAP = 8
    graph_w = max(100, w - SIM_WIDTH - 2*M)
    graph_h = max(160, int(h * GRAPH_H_RATIO))
    graph_left = SIM_WIDTH + M
    graph_top  = (h - graph_h) // 2
    rect = pygame.Rect(graph_left, graph_top, graph_w, graph_h)

    lane_h = (rect.height - 3*GAP)//4
    lanes = [
        pygame.Rect(rect.left, rect.top + 0*(lane_h+GAP), rect.width, lane_h),  # θ
        pygame.Rect(rect.left, rect.top + 1*(lane_h+GAP), rect.width, lane_h),  # ω
        pygame.Rect(rect.left, rect.top + 2*(lane_h+GAP), rect.width, lane_h),  # α
        pygame.Rect(rect.left, rect.top + 3*(lane_h+GAP), rect.width, lane_h),  # j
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
angle = make_deque(max_points)   # θ
vel   = make_deque(max_points)   # ω
acc   = make_deque(max_points)   # α
jerkq = make_deque(max_points)   # j

# ==== Seri çizimi ====
def draw_series(surf, dataq, color, r, N):
    n = len(dataq)
    if n < 2:
        return
    data = list(dataq)
    m = max(abs(min(data)), abs(max(data))) or 1.0
    vmin, vmax = -m, m
    sy = r.height / (vmax - vmin)
    step_x = r.width / (N - 1)
    x0 = r.right - step_x * (n - 1)
    pts = []
    x = x0
    for v in data:
        y = r.bottom - int(round((v - vmin) * sy))
        pts.append((int(round(x)), y))
        x += step_x
    pygame.draw.lines(surf, color, False, pts, 2)

# ==== ENTER adımlama durumları ====
step_active = False
target_phi = 0.0
target_label = None
pause_note = None
phi_eps = 1e-4
SNAP_EPS = 0.01

def current_phi(t: float) -> float:
    return omega * t  # unwrapped faz

def next_milestone_after(phi: float, eps: float = phi_eps) -> tuple[float, str]:
    """
    φ'den SONRAKİ kritik faz (π/2 adımlı) ve etiketi: start/middle/end
    """
    step = math.pi / 2
    k = int(math.floor((phi + eps) / step)) + 1
    phi_target = k * step
    kind = k % 4
    if kind == 0:   label = "start"
    elif kind == 1: label = "middle"
    elif kind == 2: label = "end"
    else:           label = "middle"
    return phi_target, label

# ==== Sim durumu ====
run = False
t = 0.0
origin = (SIM_WIDTH//2, 50)
show_help = False

# ==== Ana döngü ====
alive = True
while alive:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            alive = False
        elif e.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = e.w, e.h
            GRAPH_RECT, LANES = compute_layout(WIDTH, HEIGHT)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_SPACE:
                run = not run
                if run:
                    pause_note = None
                step_active = False
            elif e.key in (pygame.K_MINUS, pygame.K_KP_MINUS, pygame.K_PAGEDOWN):
                max_points = max(10, max_points-20)
                angle=make_deque(max_points, angle); vel=make_deque(max_points, vel)
                acc=make_deque(max_points, acc);   jerkq=make_deque(max_points, jerkq)
            elif e.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS, pygame.K_PAGEUP):
                max_points += 20
                angle=make_deque(max_points, angle); vel=make_deque(max_points, vel)
                acc=make_deque(max_points, acc);   jerkq=make_deque(max_points, jerkq)
            elif e.key == pygame.K_w:
                max_points = max(10, GRAPH_RECT.width)
                angle=make_deque(max_points, angle); vel=make_deque(max_points, vel)
                acc=make_deque(max_points, acc);   jerkq=make_deque(max_points, jerkq)
            elif e.key == pygame.K_r:
                # Reset
                angle=make_deque(max_points); vel=make_deque(max_points)
                acc=make_deque(max_points); jerkq=make_deque(max_points)
                t=0.0; run=False; step_active=False; pause_note=None
            elif e.key == pygame.K_RETURN:
                # ENTER: sıradaki kritik faza koş ve dur
                phi = current_phi(t)
                target_phi, target_label = next_milestone_after(phi, phi_eps)
                step_active = True
                run = True
                show_help = False
            elif e.key == pygame.K_h:
                show_help = not show_help

    if run:
        # Bir sonraki karede hedefi geçiyor muyuz? Geçiyorsak tam hedefe snap edeceğiz.
        next_phi = omega * (t + DT)

        if step_active and (next_phi >= target_phi - SNAP_EPS):
            # >>> Tam hedefe OTURT (snap) <<<
            t = target_phi / omega
            th = A * math.cos(omega*t)
            om = -A * omega * math.sin(omega*t)
            al = -A * omega**2 * math.cos(omega*t)
            j  = +A * omega**3 * math.sin(omega*t)

            # Tam hedef örneğini buffer'a yaz
            angle.append(th); vel.append(om); acc.append(al); jerkq.append(j)

            # Ve orada dur
            run = False
            step_active = False
            pause_note = target_label
        else:
            # Normal adım
            th = A * math.cos(omega*t)
            om = -A * omega * math.sin(omega*t)
            al = -A * omega**2 * math.cos(omega*t)
            j  = +A * omega**3 * math.sin(omega*t)

            angle.append(th); vel.append(om); acc.append(al); jerkq.append(j)
            t += DT
    else:
        # duraklı iken gösterim (aynen kalsın)
        th = angle[-1] if len(angle) else A
        om = vel[-1]   if len(vel)   else 0.0
        al = acc[-1]   if len(acc)   else -A * omega**2
        j  = jerkq[-1] if len(jerkq) else +A * omega**3 * math.sin(omega*t)

    # tamponları sadece çalışırken güncelle
    if run:
        angle.append(th); vel.append(om); acc.append(al); jerkq.append(j)

    # --- Çizim ---
    screen.set_clip(None)
    screen.fill(WHITE)

    # Sarkaç
    x = L*math.sin(th); y = L*math.cos(th)
    px = int(origin[0] + x*px_per_m)
    py = int(origin[1] + y*px_per_m)
    pygame.draw.line(screen, BLACK, origin, (px,py), 2)
    pygame.draw.circle(screen, BLUE, (px,py), 12)

    # Grafik alanı
    pygame.draw.rect(screen, GRAY, GRAPH_RECT)
    screen.set_clip(GRAPH_RECT)
    for rect, data, color in (
        (LANES[0], angle, RED),     # θ
        (LANES[1], vel,   GREEN),   # ω
        (LANES[2], acc,   ORANGE),  # α
        (LANES[3], jerkq, CYAN),    # j
    ):
        pygame.draw.rect(screen, LIGHT, rect)
        draw_baseline(screen, rect)
        draw_series(screen, data, color, rect, max_points)
    screen.set_clip(None)

    # HUD + Legend + Help
    hud_rect = draw_hud(
        screen, FONT, GRAPH_RECT,
        max_points, len(angle), run, DT, pause_note,
        y_offset_lines=1,           # NEW: iki kutucuğu bir satır yukarı al
    )
    if hud_rect:
        draw_legend(
            screen, FONT, GRAPH_RECT, hud_rect,
            th, om, al,
            RED, GREEN, ORANGE,
            jerk=j, color_jerk=CYAN
        )
        if show_help:
            draw_help_overlay(screen, FONT, hud_rect, GRAPH_RECT)

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
