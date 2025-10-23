import pygame
import numpy as np
import math

# Ekran boyutu
WIDTH, HEIGHT = 600, 600

# Dalga parametreleri
A = 100  # genlik
wavelength = 40
k = 2 * math.pi / wavelength  # dalga sayısı
omega = 0.15  # açısal frekans
alpha = 0.01  # sönüm katsayısı

# Pygame başlat
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dairesel Su Dalgası - Tepe Noktaları")

# Merkez noktası (kuvvetin uygulandığı yer)
cx, cy = WIDTH // 2, HEIGHT // 2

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
            dx = x - cx
            dy = y - cy
            r = math.sqrt(dx*dx + dy*dy)

            # Dalga yüksekliği (yukarıdan görünüm)
            eta = A * math.cos(k * r - omega * t) * math.exp(-alpha * r)

            # Yüksekliğe göre renk tonu
            shade = int(128 + eta * 0.5)
            shade = max(0, min(255, shade))  # 0-255 aralığına sınırla

            color = (shade, shade, 255)  # Mavi tonlar
            pygame.draw.rect(screen, color, (x, y, 4, 4))

    pygame.display.flip()
    t += 1
    clock.tick(60)

pygame.quit()
