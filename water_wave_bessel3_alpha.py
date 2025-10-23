import pygame
import numpy as np
from scipy.special import j0  # Bessel fonksiyonu
import math

# Ekran ayarları
WIDTH, HEIGHT = 1200, 400
CENTER_X = WIDTH // 2

# exp(-alpha * r) ekspresyonunu kullanarak dalga yayılımını yavaşlatmak için alpha değerini artırabilirsin.
# alpha = 0.01  # yerine
# alpha = 0.02  # veya 0.03 gibi deneyebilirsin
alpha = 0.05

# Dalga parametreleri
A = 100
wavelength = 40
k = 2 * np.pi / wavelength
omega = 0.15
alpha = 0.01
max_r = WIDTH / 2

# Lookup tablosu (Bessel j0 fonksiyonu için)
r_table = np.linspace(0, max_r, 10000)
j0_table = j0(k * r_table)

def bessel_lookup(r):
    return np.interp(r, r_table, j0_table)

# Pygame başlat
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bessel Dalga Kesiti - Tepe/Dip Kontrollü")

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
                print(f"[FLAG] SPACE: Tepe noktasında durma aktif (t = {t})")
            elif event.key == pygame.K_s:
                pause_on_trough = True
                pause_on_peak = False
                print(f"[FLAG] S: Dip noktasında durma aktif (t = {t})")
            elif event.key == pygame.K_a:
                paused = False
                pause_on_peak = False
                pause_on_trough = False
                print(f"[DEVAM] A tuşu: Hareket devam ediyor (t = {t})")

    # Eğer flag aktif ve dalga uygun konuma geldiyse durdur
    if not paused:
        if pause_on_peak and is_peak(t, omega):
            paused = True
            pause_on_peak = False
            print(f"[DURDU] TEPE | t = {t}, cos(ωt) = {math.cos(omega * t):.3f}")
        elif pause_on_trough and is_trough(t, omega):
            paused = True
            pause_on_trough = False
            print(f"[DURDU] DİP | t = {t}, cos(ωt) = {math.cos(omega * t):.3f}")

    screen.fill((10, 10, 40))
    baseline_y = HEIGHT // 2
    points = []

    for x in range(WIDTH):
        r = abs(x - CENTER_X)
        # eta = A * bessel_lookup(r) * math.cos(omega * t)
        eta = A * bessel_lookup(r) * math.cos(omega * t) * math.exp(-alpha * r)
        y = baseline_y - eta
        points.append((x, y))

    pygame.draw.lines(screen, (0, 200, 255), False, points, 2)
    pygame.display.flip()

    if not paused:
        t += 1
    clock.tick(60)

pygame.quit()
