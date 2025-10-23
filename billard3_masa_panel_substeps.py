import pygame
import math

pygame.init()

# Table bounds
table_left, table_top = 50, 50
table_right, table_bottom = 750, 550

# Screen
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bilardo — Adaptive Substeps (anti-tunneling)")

# Colors
WHITE = (255,255,255)
GREEN = (0,128,0)
RED   = (255,0,0)
BLUE  = (0,0,255)
YELLOW= (255,255,0)
PANEL_BG = (30,30,30)
PANEL_BORDER = (180,180,180)

font = pygame.font.SysFont(None, 28)
font_big = pygame.font.SysFont(None, 32)

panel_x = table_right + 10
panel_y = table_top
panel_w = WIDTH - panel_x - 10
panel_h = table_bottom - table_top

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

# Counters
counts_pair = {"S-K":0, "K-M":0, "M-S":0}
pair_state  = {"S-K":False, "K-M":False, "M-S":False}
counts_wall = {"S":0, "K":0, "M":0}
counts_ball = {"S":0, "K":0, "M":0}

def update_pair(key, a, b):
    # Check overlap (contact) only for edge detection of the counter.
    dx = b.x - a.x
    dy = b.y - a.y
    dist = math.hypot(dx, dy)
    R = a.r + b.r
    touching = dist < R
    if touching and not pair_state[key]:
        counts_pair[key] += 1
        counts_ball[a.name] += 1
        counts_ball[b.name] += 1
        pair_state[key] = True
    elif not touching and pair_state[key]:
        pair_state[key] = False

def draw_panel():
    pygame.draw.rect(screen, PANEL_BG, (panel_x, panel_y, panel_w, panel_h))
    pygame.draw.rect(screen, PANEL_BORDER, (panel_x, panel_y, panel_w, panel_h), 2)
    y = panel_y + 16
    screen.blit(font_big.render("Çarpışma Sayıları", True, WHITE), (panel_x + 16, y)); y += 36
    screen.blit(font.render("Çift (S-K, K-M, M-S)", True, WHITE), (panel_x + 16, y)); y += 26
    screen.blit(font.render(f"S-K: {counts_pair['S-K']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"K-M: {counts_pair['K-M']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"M-S: {counts_pair['M-S']}", True, WHITE), (panel_x + 24, y)); y += 32
    screen.blit(font.render("Top-Top (bireysel)", True, WHITE), (panel_x + 16, y)); y += 26
    screen.blit(font.render(f"S: {counts_ball['S']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"K: {counts_ball['K']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"M: {counts_ball['M']}", True, WHITE), (panel_x + 24, y)); y += 32
    screen.blit(font.render("Duvar", True, WHITE), (panel_x + 16, y)); y += 26
    screen.blit(font.render(f"S: {counts_wall['S']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"K: {counts_wall['K']}", True, WHITE), (panel_x + 24, y)); y += 24
    screen.blit(font.render(f"M: {counts_wall['M']}", True, WHITE), (panel_x + 24, y)); y += 24

# Initial state
r = 20
m = 2
# Note: velocities are pixels/second now. You can set 1000 safely.
ballK = Ball(100,100,r,RED, 1000,  1, m,"K")
ballM = Ball(300,200,r,BLUE,-1000, -1, m,"M")
ballS = Ball(200,200,r,YELLOW,  0,  0, m,"S")

clock = pygame.time.Clock()
running = True

def max_speed(balls):
    return max(math.hypot(b.vx, b.vy) for b in balls)

while running:
    # Timing
    ms = clock.tick(60)
    dt = ms / 1000.0  # seconds

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Adaptive substeps to prevent tunneling:
    # ensure displacement per substep <= 0.5 * radius
    vmax = max_speed((ballK,ballM,ballS))
    max_disp = 0.5 * r
    substeps = max(1, int(math.ceil((vmax * dt) / max_disp)))

    h = dt / substeps
    for _ in range(substeps):
        # Drift
        for b in (ballK,ballM,ballS):
            b.x += b.vx * h
            b.y += b.vy * h

        # Walls
        for b in (ballK,ballM,ballS):
            if collide_walls(b):
                counts_wall[b.name] += 1

        # Ball-ball — resolve, then update counters (rising-edge)
        # We resolve first to avoid counting a miss due to overlap correction order
        collide_balls(ballS, ballK)
        collide_balls(ballK, ballM)
        collide_balls(ballM, ballS)

        update_pair("S-K", ballS, ballK)
        update_pair("K-M", ballK, ballM)
        update_pair("M-S", ballM, ballS)

    # Draw
    screen.fill(GREEN)
    pygame.draw.rect(screen, WHITE, (table_left, table_top,
                                     table_right-table_left,
                                     table_bottom-table_top), 5)
    ballK.draw(screen)
    ballM.draw(screen)
    ballS.draw(screen)
    draw_panel()
    pygame.display.flip()

pygame.quit()
