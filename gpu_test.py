import pygame
from OpenGL.GL import glGetString, GL_RENDERER

# Pygame başlat
pygame.init()
pygame.mixer.init()  # Ses sistemini başlat
screen = pygame.display.set_mode((640, 480), pygame.OPENGL | pygame.DOUBLEBUF)
pygame.display.set_caption("OpenGL + Audio Test")

# GPU bilgisini terminale yaz
print("GPU:", glGetString(GL_RENDERER).decode())

# Ses dosyasını yükle (sisteminde varsa çalacak basit bip sesi)
try:
    beep = pygame.mixer.Sound("sine.wav")
    beep.play()
except Exception as e:
    print("Ses çalınamadı:", e)

# Pencereyi açık tutan döngü
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    pygame.display.flip()

pygame.quit()
# Bu kod, OpenGL ve Pygame kullanarak basit bir GPU testi yapar ve ses çalar.