import pygame
pygame.init()
pygame.mixer.init()

pygame.mixer.Sound("sine.wav").play()
pygame.time.wait(1000)  # 1 saniye bekle
