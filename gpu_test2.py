import pygame, time
from OpenGL.GL import (
    glGetString, GL_RENDERER, GL_VENDOR, GL_VERSION, GL_SHADING_LANGUAGE_VERSION,
    glClearColor, glClear, GL_COLOR_BUFFER_BIT, glGetIntegerv,
    GL_MAX_TEXTURE_SIZE, GL_MAX_COMBINED_TEXTURE_IMAGE_UNITS
)

pygame.init()
screen = pygame.display.set_mode((640, 480), pygame.OPENGL | pygame.DOUBLEBUF)
pygame.display.set_caption("OpenGL Quick Check")

renderer = (glGetString(GL_RENDERER) or b"").decode(errors="ignore")
vendor   = (glGetString(GL_VENDOR) or b"").decode(errors="ignore")
version  = (glGetString(GL_VERSION) or b"").decode(errors="ignore")
glsl     = (glGetString(GL_SHADING_LANGUAGE_VERSION) or b"").decode(errors="ignore")

print(f"Renderer : {renderer}")
print(f"Vendor   : {vendor}")
print(f"Version  : {version}")
print(f"GLSL     : {glsl}")

# Basit capability bilgisi
max_tex = glGetIntegerv(GL_MAX_TEXTURE_SIZE)
max_units = glGetIntegerv(GL_MAX_COMBINED_TEXTURE_IMAGE_UNITS)
print(f"Max texture size: {max_tex}, Max texture units: {max_units}")

# Yazılım raster uyarısı (örn. Mesa llvmpipe)
if "llvmpipe" in renderer.lower() or "software" in renderer.lower():
    print("Uyarı: Donanım hızlandırma yerine yazılım rasterizer (CPU) kullanılıyor olabilir.")

# Basit FPS sanity check (3 saniye)
clock = pygame.time.Clock()
glClearColor(0.1, 0.12, 0.15, 1.0)
frames = 0
t0 = time.time()
while time.time() - t0 < 3.0:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            t0 = 0  # erken çıkış
            break
    glClear(GL_COLOR_BUFFER_BIT)  # (Sadece ekranı temizliyoruz)
    pygame.display.flip()
    frames += 1
    clock.tick()  # sınırsız

elapsed = max(time.time() - t0, 1e-6)
print(f"Frames: {frames}, Elapsed: {elapsed:.3f}s, ~FPS: {frames/elapsed:.1f}")

pygame.quit()
