import pygame

def draw_help_overlay(
    surf: pygame.Surface,
    font: pygame.font.Font,
    anchor_rect: pygame.Rect,
    graph_rect: pygame.Rect,
) -> None:
    """
    Küçük bir yardım penceresi çizer.
    İçerik: SPACE start/stop, ENTER kritik faza ilerle & dur, R reset.
    Konum: HUD kutusunun altında/yanında; sığmazsa graph_rect sınırları içinde sola/yukarı kayar.
    """
    if not font or anchor_rect is None:
        return

    title = "Help"
    items = [
        ("SPACE", "Start / Stop"),
        ("ENTER", "Step to next start/middle/end and pause"),
        ("R",     "Reset (buffer & time)"),
    ]

    pad = 8
    line_h = font.get_height() + 4
    title_h = line_h

    content_w = font.size(title)[0]
    for key, text in items:
        content_w = max(content_w, font.size(f"{key}: {text}")[0])

    box_w = content_w + pad*2
    box_h = title_h + len(items)*line_h + pad*2 + 4

    gap = 10
    x = anchor_rect.left
    y = anchor_rect.bottom + gap
    if x + box_w > graph_rect.right:
        x = graph_rect.right - box_w
    if y + box_h > graph_rect.bottom:
        y = max(graph_rect.top, anchor_rect.top - gap - box_h)

    box = pygame.Rect(x, y, box_w, box_h)
    pygame.draw.rect(surf, (252, 252, 252), box)
    pygame.draw.rect(surf, (210, 210, 210), box, 1)

    surf.blit(font.render(title, True, (20, 20, 20)), (x + pad, y + pad))
    yy = y + pad + title_h + 4
    for key, text in items:
        surf.blit(font.render(f"{key}: {text}", True, (35, 35, 35)), (x + pad, yy))
        yy += line_h
