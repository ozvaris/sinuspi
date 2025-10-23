import pygame
import numpy as np
from scipy.special import j0  # Bessel fonksiyonu

# Ekran ayarları
WIDTH, HEIGHT = 600, 600
CENTER_X, CENTER_Y = WIDTH // 2, HEIGHT // 2

# Dalga parametreleri
A = 100                # Genlik
wavelength = 40
k = 2 * np.pi / wavelength
omega = 0.15           # Frekans
max_r = np.hypot(WIDTH, HEIGHT) / 2

# Bessel fonksiyonu lookup tablosu
r_table = np.linspace(0, max_r, 10000)
j0_table = j0(k * r_table)

def bessel_lookup(r):
    return np.interp(r, r_table, j0_table)

# Pygame başlat
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gerçekçi Dairesel Su Dalgası (Bessel)")

clock = pygame.time.Clock()
running = True
t = 0

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((0, 0, 0))  # Arka plan

    for y in range(0, HEIGHT, 4):
        for x in range(0, WIDTH, 4):
            dx = x - CENTER_X
            dy = y - CENTER_Y
            r = np.hypot(dx, dy)

            # Lookup tablodan Bessel değeri
            z = A * bessel_lookup(r) * np.cos(omega * t)

            # Renge çevir (tepe noktası parlak)
            shade = int(128 + z * 0.5)
            shade = max(0, min(255, shade))

            color = (shade, shade, 255)
            pygame.draw.rect(screen, color, (x, y, 4, 4))

    pygame.display.flip()
    t += 1
    clock.tick(60)

pygame.quit()
