# We'll augment the user's latest file (billard3_masa_stat_v1000.py)
# to SHOW, in-panel, the live "artım hızı" (sliding-window rates) and
# the short-term Pearson correlation between wall-hits and ball-ball hits.
#
# - Keeps adaptive substep anti-tunneling logic
# - Adds EventCounter for rates (1/sec)
# - Adds binning over small intervals to compute correlation over last WINDOW seconds
# - Displays: cumulative counts, live rates, R = pair_rate / wall_rate, and ρ (Pearson)
#
# You can tweak WINDOW and BIN to taste.

from collections import deque
import pygame
import math
import time

pygame.init()

# Table bounds
table_left, table_top = 50, 50
table_right, table_bottom = 750, 550

# Screen
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bilardo — Adaptive Substeps + Live Rates & Correlation")

# Colors
WHITE = (255,255,255)
GREEN = (0,128,0)
RED   = (255,0,0)
BLUE  = (0,0,255)
YELLOW= (255,255,0)
PANEL_BG = (30,30,30)
PANEL_BORDER = (180,180,180)

font = pygame.font.SysFont(None, 24)
font_big = pygame.font.SysFont(None, 30)

panel_x = table_right + 10
panel_y = table_top
panel_w = WIDTH - panel_x - 10
panel_h = table_bottom - table_top

# Sliding window for live rates (seconds)
WINDOW = 5.0
# Binning step to estimate correlation over the same window
BIN = 0.5  # seconds

class EventCounter:
    """Collect timestamps and compute sliding-window rate (events/sec)."""
    def __init__(self, window_sec: float):
        self.window = window_sec
        self.ts = deque()  # float timestamps

    def add(self, now: float):
        self.ts.append(now)
        self._prune(now)

    def _prune(self, now: float):
        cutoff = now - self.window
        while self.ts and self.ts[0] < cutoff:
            self.ts.popleft()

    def rate(self, now: float) -> float:
        self._prune(now)
        return (len(self.ts) / self.window) if self.window > 0 else 0.0

class Ball:
    def __init__(self, x, y, r, color, vx, vy, m, name):
        self.x = x
        self.y = y
        self.r = r
        self.color = color
        self.vx = vx  # pixels/sec
        self.vy = vy
        self.m = m
        self.name = name

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.r)

def collide_walls(ball):
    hit = False
    if ball.x - ball.r <= table_left:
        ball.x = table_left + ball.r
        ball.vx = -ball.vx
        hit = True
    elif ball.x + ball.r >= table_right:
        ball.x = table_right - ball.r
        ball.vx = -ball.vx
        hit = True
    if ball.y - ball.r <= table_top:
        ball.y = table_top + ball.r
        ball.vy = -ball.vy
        hit = True
    elif ball.y + ball.r >= table_bottom:
        ball.y = table_bottom - ball.r
        ball.vy = -ball.vy
        hit = True
    return hit

def collide_balls(a, b):
    dx = b.x - a.x
    dy = b.y - a.y
    dist = math.hypot(dx, dy)
    R = a.r + b.r
    if dist == 0:
        # tiny nudge to define a normal
        dist = 1e-9
        dx = 1e-9
        dy = 0.0
    if dist < R:
        nx = dx / dist
        ny = dy / dist
        tx = -ny
        ty = nx

        v1n = a.vx * nx + a.vy * ny
        v1t = a.vx * tx + a.vy * ty
        v2n = b.vx * nx + b.vy * ny
        v2t = b.vx * tx + b.vy * ty

        m1, m2 = a.m, b.m
        v1n_new = (v1n * (m1 - m2) + 2 * m2 * v2n) / (m1 + m2)
        v2n_new = (v2n * (m2 - m1) + 2 * m1 * v1n) / (m1 + m2)

        a.vx = v1n_new * nx + v1t * tx
        a.vy = v1n_new * ny + v1t * ty
        b.vx = v2n_new * nx + v2t * tx
        b.vy = v2n_new * ny + v2t * ty

        # positional correction to remove overlap
        overlap = R - dist
        if overlap > 0:
            a.x -= 0.5 * overlap * nx
            a.y -= 0.5 * overlap * ny
            b.x += 0.5 * overlap * nx
            b.y += 0.5 * overlap * ny
        return True
    return False

# Cumulative counters
counts_pair = {"S-K":0, "K-M":0, "M-S":0}
pair_state  = {"S-K":False, "K-M":False, "M-S":False}
counts_wall = {"S":0, "K":0, "M":0}
counts_ball = {"S":0, "K":0, "M":0}

# Live rates (events/s)
rate_wall_total = EventCounter(WINDOW)
rate_pair_total = EventCounter(WINDOW)

# Correlation bin buffers (store last WINDOW seconds of binned counts)
# Each element is (t_bin_center, delta_wall_in_bin, delta_pair_in_bin)
bins = deque()
bin_start_t = None
bin_wall = 0
bin_pair = 0

def pearson_corr(bins_deque):
    """Compute Pearson r over the current bins (ignoring empty-window cases)."""
    if not bins_deque:
        return 0.0
    xs = [w for (_, w, p) in bins_deque]
    ys = [p for (_, w, p) in bins_deque]
    n = len(xs)
    if n < 2:
        return 0.0
    mean_x = sum(xs)/n
    mean_y = sum(ys)/n
    num = sum((x-mean_x)*(y-mean_y) for x,y in zip(xs,ys))
    den_x = math.sqrt(sum((x-mean_x)**2 for x in xs))
    den_y = math.sqrt(sum((y-mean_y)**2 for y in ys))
    if den_x == 0 or den_y == 0:
        return 0.0
    return num/(den_x*den_y)

def update_bins(now, wall_inc, pair_inc):
    """Accumulate increments in current BIN; flush to deque when BIN elapsed; prune to WINDOW."""
    global bin_start_t, bin_wall, bin_pair
    if bin_start_t is None:
        bin_start_t = now
    bin_wall += wall_inc
    bin_pair += pair_inc
    # flush bin if elapsed
    if now - bin_start_t >= BIN:
        tcenter = bin_start_t + BIN*0.5
        bins.append((tcenter, bin_wall, bin_pair))
        bin_start_t = now
        bin_wall = 0
        bin_pair = 0
    # prune old bins
    cutoff = now - WINDOW
    while bins and bins[0][0] < cutoff:
        bins.popleft()

def update_pair(now, key, a, b):
    # edge detection for counting; physics handled elsewhere
    dx = b.x - a.x
    dy = b.y - a.y
    dist = math.hypot(dx, dy)
    R = a.r + b.r
    touching = dist < R
    inc = 0
    if touching and not pair_state[key]:
        counts_pair[key] += 1
        counts_ball[a.name] += 1
        counts_ball[b.name] += 1
        pair_state[key] = True
        rate_pair_total.add(now)
        inc = 1
    elif not touching and pair_state[key]:
        pair_state[key] = False
    return inc  # how many pair events added (0/1)

def draw_panel(now):
    pygame.draw.rect(screen, PANEL_BG, (panel_x, panel_y, panel_w, panel_h))
    pygame.draw.rect(screen, PANEL_BORDER, (panel_x, panel_y, panel_w, panel_h), 2)

    def txt(s, x, y): screen.blit(font.render(s, True, WHITE), (x, y))

    y = panel_y + 10
    screen.blit(font_big.render("Sayaç + Hız + Korelasyon", True, WHITE), (panel_x + 12, y)); y += 28

    # Pair
    txt("Çift (kümülatif)", panel_x + 12, y); y += 20
    txt(f"S-K: {counts_pair['S-K']:5d}", panel_x + 24, y); y += 18
    txt(f"K-M: {counts_pair['K-M']:5d}", panel_x + 24, y); y += 18
    txt(f"M-S: {counts_pair['M-S']:5d}", panel_x + 24, y); y += 20

    # Individual ball-ball cumulative
    txt("Top-Top bireysel (kümülatif)", panel_x + 12, y); y += 20
    txt(f"S: {counts_ball['S']:5d}  K: {counts_ball['K']:5d}  M: {counts_ball['M']:5d}", panel_x + 24, y); y += 24

    # Walls
    txt("Duvar (kümülatif)", panel_x + 12, y); y += 20
    txt(f"S: {counts_wall['S']:5d}", panel_x + 24, y); y += 18
    txt(f"K: {counts_wall['K']:5d}", panel_x + 24, y); y += 18
    txt(f"M: {counts_wall['M']:5d}", panel_x + 24, y); y += 22

    # Live rates
    wall_rate = rate_wall_total.rate(now)
    pair_rate = rate_pair_total.rate(now)
    txt(f"Duvar 1/sn: {wall_rate:7.3f}", panel_x + 12, y); y += 18
    txt(f"Top-Top 1/sn: {pair_rate:7.3f}", panel_x + 12, y); y += 18
    R = (pair_rate / wall_rate) if wall_rate > 0 else 0.0
    txt(f"Oran R = Top-Top / Duvar: {R:7.3f}", panel_x + 12, y); y += 18

    # Correlation
    rho = pearson_corr(bins)
    txt(f"Korelasyon ρ (son {WINDOW:.0f} sn): {rho: .3f}", panel_x + 12, y); y += 18
    txt(f"Pencere {WINDOW:.0f}s, Bin {BIN:.1f}s", panel_x + 12, y); y += 18

# Initial state
r = 20
m = 2
# You can push velocities high; adaptive substeps prevents tunneling
ballK = Ball(100,100,r,RED,  1000,   1, m,"K")
ballM = Ball(300,200,r,BLUE, -1000, - 1, m,"M")
ballS = Ball(200,200,r,YELLOW,   0,   0, m,"S")

clock = pygame.time.Clock()
running = True

def max_speed(balls):
    return max(math.hypot(b.vx, b.vy) for b in balls)

t0 = time.time()

while running:
    # Timing
    ms = clock.tick(60)
    dt = ms / 1000.0  # seconds
    now = time.time() - t0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Adaptive substeps to prevent tunneling
    vmax = max_speed((ballK,ballM,ballS))
    max_disp = 0.5 * r
    substeps = max(1, int(math.ceil((vmax * dt) / max_disp)))
    h = dt / substeps

    # Track increments to send to bins (in this full frame)
    inc_wall_frame = 0
    inc_pair_frame = 0

    for _ in range(substeps):
        # Drift
        for b in (ballK,ballM,ballS):
            b.x += b.vx * h
            b.y += b.vy * h

        # Walls
        for b in (ballK,ballM,ballS):
            if collide_walls(b):
                counts_wall[b.name] += 1
                rate_wall_total.add(now)
                inc_wall_frame += 1

        # Ball-ball physics first, then edge-detect counters
        collide_balls(ballS, ballK)
        collide_balls(ballK, ballM)
        collide_balls(ballM, ballS)

        inc_pair_frame += update_pair(now, "S-K", ballS, ballK)
        inc_pair_frame += update_pair(now, "K-M", ballK, ballM)
        inc_pair_frame += update_pair(now, "M-S", ballM, ballS)

    # Update bins for correlation (counts accrued in this frame)
    update_bins(now, inc_wall_frame, inc_pair_frame)

    # Draw
    screen.fill(GREEN)
    pygame.draw.rect(screen, WHITE, (table_left, table_top,
                                     table_right-table_left,
                                     table_bottom-table_top), 5)
    ballK.draw(screen)
    ballM.draw(screen)
    ballS.draw(screen)
    draw_panel(now)
    pygame.display.flip()

pygame.quit()