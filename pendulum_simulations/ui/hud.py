import pygame
from typing import Optional

def draw_hud(
    surf: pygame.Surface,
    font: pygame.font.Font,
    graph_rect: pygame.Rect,
    N: int,
    ncur: int,
    running: bool,
    dt: float,
    pause_note: Optional[str] = None,
    # NEW: kaç satır yukarı/asağı oynatılacağı (pozitif: yukarı)
    y_offset_lines: int = 0,
) -> pygame.Rect | None:
    if not font:
        return None

    status = "RUNNING" if running else "PAUSED"
    if (not running) and pause_note:
        status = f"PAUSED — {pause_note}"

    lines = [
        f"Status: {status}",
        f"Buffer N: {ncur}/{N}  (~{ncur*dt:0.2f}s)",
        "Help (H)",
    ]

    pad = 6
    line_h = font.get_height() + 2
    content_w = max(font.size(s)[0] for s in lines)
    content_h = len(lines) * line_h

    box_w = content_w + 2 * pad
    box_h = content_h + 2 * pad

    # Eski yerleşimden tam 'y_offset_lines' satır yukarı al
    base_y = max(8, graph_rect.top - box_h - 8)
    y = max(4, base_y - y_offset_lines * line_h)  # NEW
    x = graph_rect.left

    box = pygame.Rect(x, y, box_w, box_h)
    pygame.draw.rect(surf, (245, 245, 245), box)
    pygame.draw.rect(surf, (210, 210, 210), box, 1)

    yy = y + pad
    for s in lines:
        surf.blit(font.render(s, True, (30, 30, 30)), (x + pad, yy))
        yy += line_h

    return box
