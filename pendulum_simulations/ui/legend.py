import math
import pygame
from typing import Optional

def draw_legend(
    surf: pygame.Surface,
    font: pygame.font.Font,
    graph_rect: pygame.Rect,
    ref_rect: pygame.Rect,
    theta: float,
    omega_val: float,   # açısal hız
    alpha: float,       # açısal ivme
    color_theta=(255, 0, 0),
    color_omega=(0, 255, 0),
    color_alpha=(255, 165, 0),
    # opsiyonel: jerk (rad/s^3)
    jerk: Optional[float] = None,
    color_jerk=(0, 180, 180),
) -> None:
    """
    Status kutusunun sağına (yer yoksa soluna) renkli legend + anlık değerler.
    İstenirse jerk (rad/s³) satırını da gösterir.
    """
    if not font or ref_rect is None:
        return

    pad = 6
    line_h = font.get_height() + 2
    lines = [
        ("θ (açı)",         f"{theta:+.3f} rad  ({math.degrees(theta):+.1f}°)", color_theta),
        ("ω (açısal hız)",  f"{omega_val:+.3f} rad/s",                           color_omega),
        ("α (açısal ivme)", f"{alpha:+.3f} rad/s²",                              color_alpha),
    ]
    if jerk is not None:
        lines.append(("j (jerk)", f"{jerk:+.3f} rad/s³",                         color_jerk))

    swatch = 10
    content_w = max(font.size(f"{name}: {val}")[0] for (name, val, _) in lines)
    box_w = pad*2 + swatch + 6 + content_w
    box_h = pad*2 + line_h*len(lines)

    gap = 10
    x_right = ref_rect.right + gap
    if x_right + box_w <= graph_rect.right:
        x = x_right
    else:
        x = max(graph_rect.left, ref_rect.left - gap - box_w)
    y = ref_rect.top

    box = pygame.Rect(x, y, box_w, box_h)
    pygame.draw.rect(surf, (250, 250, 250), box)
    pygame.draw.rect(surf, (210, 210, 210), box, 1)

    yy = y + pad
    xx = x + pad
    for name, val, color in lines:
        pygame.draw.rect(surf, color, (xx, yy + 3, swatch, swatch))
        surf.blit(font.render(f"{name}: {val}", True, (25, 25, 25)), (xx + swatch + 6, yy))
        yy += line_h
