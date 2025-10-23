import pygame

def draw_baseline(surf: pygame.Surface, rect: pygame.Rect,
                  color=(160, 160, 160), width: int = 1) -> None:
    """Grafik şeridinin orta çizgisini çizer."""
    pygame.draw.line(surf, color, (rect.left, rect.centery), (rect.right, rect.centery), width)
