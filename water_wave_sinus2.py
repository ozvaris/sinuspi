import pygame
import numpy as np
import math

# Ekran boyutu
WIDTH, HEIGHT = 800, 400

# Dalga parametreleri
A = 100
wavelength = 40
k = 2 * math.pi / wavelength
omega = 0.15
alpha = 0.01

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tepe / Dip Noktasında Duran Dalga")

clock = pygame.time.Clock()
running = True
paused = False
pause_on_peak = False
pause_on_trough = False
t = 0

def is_peak(t, omega, threshold=0.999):
    return math.cos(omega * t) > threshold

def is_trough(t, omega, threshold=0.999):
    return math.cos(omega * t) < -threshold

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                pause_on_peak = True
                pause_on_trough = False
                print("[FLAG] SPACE: Tepe noktasında durma aktif")
            elif event.key == pygame.K_s:
                pause_on_trough = True
                pause_on_peak = False
                print("[FLAG] S: Dip noktasında durma aktif")
            elif event.key == pygame.K_a:
                paused = False
                pause_on_peak = False
                pause_on_trough = False
                print("[DEVAM] A tuşu: Hareket devam ediyor")

    # Tepe veya dip koşulu sağlanırsa dur
    if not paused:
        if pause_on_peak and is_peak(t, omega):
            paused = True
            pause_on_peak = False
            print(f"[OTOMATİK DURDU] Tepe noktası | t={t}, cos(ωt)={math.cos(omega * t):.3f}")
        elif pause_on_trough and is_trough(t, omega):
            paused = True
            pause_on_trough = False
            print(f"[OTOMATİK DURDU] Dip noktası | t={t}, cos(ωt)={math.cos(omega * t):.3f}")

    screen.fill((10, 10, 40))
    baseline_y = HEIGHT // 2
    points = []

    for x in range(WIDTH):
        r = abs(x - WIDTH // 2)
        eta = A * math.cos(k * r - omega * t) * math.exp(-alpha * r)
        y = baseline_y - eta
        points.append((x, y))

    pygame.draw.lines(screen, (0, 200, 255), False, points, 2)
    pygame.display.flip()

    if not paused:
        t += 1
    clock.tick(60)

pygame.quit()
