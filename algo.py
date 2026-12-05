import math
import pygame

win_length = 600
win_breath = 600
tile = 256                   # world is cut into 256x256 tiles, made only where the ant goes
max_colors = 21              # empty (row 1) + up to 20 picked colors

PALETTE = [(0, 0, 0), (255, 255, 255), (220, 40, 40), (40, 180, 70), (240, 220, 40),
           (50, 100, 230), (150, 60, 200), (250, 140, 30), (40, 200, 220), (240, 120, 180),
           (120, 20, 20), (20, 90, 40), (20, 30, 110), (0, 128, 128), (128, 128, 0),
           (150, 230, 60), (130, 80, 40), (128, 128, 128), (200, 200, 200), (255, 190, 0),
           (190, 160, 240), (250, 150, 120), (140, 200, 255), (90, 0, 90)]

pygame.init()
win = pygame.display.set_mode((win_length, win_breath))
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)
small = pygame.font.SysFont(None, 22)

# one row per color: palette index, turn on that color, which row it flips to
rules = [{"color": 0, "turn": "R", "next": 1},
         {"color": 1, "turn": "L", "next": 0}]


def text(s, pos, color=(220, 220, 220), f=None):
    win.blit((f or font).render(s, True, color), pos)


def get_tile(tx, ty):
    """Tile image at tile coords, created blank on first use: one pixel per square, pixel = rule row."""
    if (tx, ty) not in tiles:
        s = pygame.Surface((tile, tile), depth=8)
        s.set_palette(colors + [(0, 0, 0)] * (256 - len(colors)))
        tiles[(tx, ty)] = s
    return tiles[(tx, ty)]


def start():
    """Reset the world and the ant for the current rules."""
    global tiles, cells, colors, turn_right, nxt, x, y, dx, dy, steps, paused, zoom, cam_x, cam_y
    colors = [PALETTE[r["color"]] for r in rules]
    turn_right = [r["turn"] == "R" for r in rules]
    nxt = [r["next"] for r in rules]
    tiles = {}
    cells = {}               # square -> rule row; missing = row 0 (empty)  # ponytail: ~1 GB RAM per ~50M steps
    x, y = 0, 0              # ant position in squares
    dx, dy = 0, -1           # head direction: facing up
    steps = 0
    paused = False
    zoom = 10.0              # pixels per square
    cam_x, cam_y = 0.5, 0.5  # square at the center of the window


def add_row():
    rules[-1]["next"] = len(rules)                  # old last row now flips to the new one
    rules.append({"color": (rules[-1]["color"] + 1) % len(PALETTE), "turn": "L", "next": 0})


def remove_row():
    rules.pop()
    for r in rules:
        if r["next"] >= len(rules):
            r["next"] = 0


def draw_setup():
    """Draw the rule editor (two columns of 11 rows); return clickable (rect, action(step)) pairs."""
    buttons = []
    win.fill((25, 25, 30))
    text("Set the rules, then Start", (20, 15))
    for col in range(2 if len(rules) > 11 else 1):
        x0 = 10 + col * 295
        for label, dx in (("color", 45), ("turn", 85), ("flips to", 160)):
            text(label, (x0 + dx, 50), (150, 150, 150), small)
    for i, r in enumerate(rules):
        x0, yy = 10 + (i // 11) * 295, 72 + (i % 11) * 36
        text("empty" if i == 0 else str(i + 1), (x0, yy + 7), f=small)
        sw = pygame.Rect(x0 + 50, yy, 28, 28)
        pygame.draw.rect(win, PALETTE[r["color"]], sw)
        pygame.draw.rect(win, (120, 120, 120), sw, 1)
        buttons.append((sw, lambda d, r=r: r.update(color=(r["color"] + d) % len(PALETTE))))
        tb = pygame.Rect(x0 + 85, yy, 55, 28)
        pygame.draw.rect(win, (60, 60, 70), tb)
        text("Left" if r["turn"] == "L" else "Right", (tb.x + 6, yy + 7), f=small)
        buttons.append((tb, lambda d, r=r: r.update(turn="L" if r["turn"] == "R" else "R")))
        text("->", (x0 + 146, yy + 7), f=small)
        nb = pygame.Rect(x0 + 170, yy, 28, 28)
        pygame.draw.rect(win, PALETTE[rules[r["next"]]["color"]], nb)
        pygame.draw.rect(win, (120, 120, 120), nb, 1)
        text("empty" if r["next"] == 0 else str(r["next"] + 1), (x0 + 205, yy + 7), (150, 150, 150), small)
        buttons.append((nb, lambda d, r=r: r.update(next=(r["next"] + d) % len(rules))))
    for label, rect, action, ok in [("+ add", pygame.Rect(20, 480, 110, 40), lambda d: add_row(), len(rules) < max_colors),
                                    ("- remove", pygame.Rect(150, 480, 110, 40), lambda d: remove_row(), len(rules) > 2),
                                    ("Start", pygame.Rect(470, 480, 110, 40), None, True)]:
        pygame.draw.rect(win, (60, 60, 70) if ok else (40, 40, 45), rect)
        text(label, (rect.x + 12, rect.y + 10), (220, 220, 220) if ok else (90, 90, 90))
        if ok:
            buttons.append((rect, action))
    text(f"{len(rules) - 1} of {max_colors - 1} colors. Left click = next, right click = back.", (20, 535), (150, 150, 150), small)
    text("In the sim: Esc = back here.", (20, 558), (150, 150, 150), small)
    return buttons


def to_square(px, py):
    """Screen pixel -> square coordinate (float)."""
    return (px - win_length / 2) / zoom + cam_x, (py - win_breath / 2) / zoom + cam_y


def to_screen(cx, cy):
    """Square coordinate -> screen pixel."""
    return (cx - cam_x) * zoom + win_length / 2, (cy - cam_y) * zoom + win_breath / 2


setup = True
buttons = []
steps_per_frame = 1
frame = 0
run = True
while run:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        elif setup:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                for rect, action in buttons:
                    if rect.collidepoint(event.pos):
                        if action is None:     # Start
                            start()
                            setup = False
                        else:
                            action(1 if event.button == 1 else -1)
                        break
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                setup = True
            elif event.key == pygame.K_SPACE:
                paused = not paused
            elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                steps_per_frame = min(steps_per_frame * 2, 1 << 17)
            elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                steps_per_frame = max(steps_per_frame // 2, 1)
            elif event.key == pygame.K_c:
                cam_x, cam_y = x + 0.5, y + 0.5
        elif event.type == pygame.MOUSEWHEEL:
            before = to_square(*pygame.mouse.get_pos())
            zoom = min(max(zoom * 1.2 ** event.y, 0.1), 40)
            after = to_square(*pygame.mouse.get_pos())
            cam_x += before[0] - after[0]  # keep the square under the mouse in place
            cam_y += before[1] - after[1]
        elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
            cam_x -= event.rel[0] / zoom
            cam_y -= event.rel[1] / zoom

    if setup:
        buttons = draw_setup()
        pygame.display.set_caption("ant rules")
        pygame.display.flip()
        clock.tick(60)
        continue

    keys = pygame.key.get_pressed()
    cam_x += (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * 10 / zoom
    cam_y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * 10 / zoom

    if not paused:
        for _ in range(steps_per_frame):
            c = cells.get((x, y), 0)
            if turn_right[c]:      # 1. turn as this square's color says
                dx, dy = -dy, dx
            else:
                dx, dy = dy, -dx
            n = nxt[c]             # 2. flip this square to its next color
            if n:
                cells[(x, y)] = n
            else:
                cells.pop((x, y), None)
            get_tile(x // tile, y // tile).set_at((x % tile, y % tile), n)
            x += dx                # 3. move forward
            y += dy
            steps += 1

    win.fill(colors[0])

    # visible part of each visible tile, stretched to the window
    left, top = to_square(0, 0)
    right, bottom = to_square(win_length, win_breath)
    l, t, r, b = math.floor(left), math.floor(top), math.ceil(right), math.ceil(bottom)
    for tx in range(l // tile, r // tile + 1):
        for ty in range(t // tile, b // tile + 1):
            if (tx, ty) not in tiles:
                continue
            x0, y0 = max(l, tx * tile), max(t, ty * tile)
            x1, y1 = min(r, tx * tile + tile), min(b, ty * tile + tile)
            w, h = round((x1 - x0) * zoom), round((y1 - y0) * zoom)
            if w > 0 and h > 0:
                part = tiles[(tx, ty)].subsurface((x0 - tx * tile, y0 - ty * tile, x1 - x0, y1 - y0))
                win.blit(pygame.transform.scale(part, (w, h)), to_screen(x0, y0))

    if zoom >= 6:  # grid lines only when squares are big enough to see
        for cx in range(math.floor(left), math.ceil(right) + 1):
            px = to_screen(cx, 0)[0]
            pygame.draw.line(win, (50, 50, 50), (px, 0), (px, win_breath))
        for cy in range(math.floor(top), math.ceil(bottom) + 1):
            py = to_screen(0, cy)[1]
            pygame.draw.line(win, (50, 50, 50), (0, py), (win_length, py))

    ax, ay = to_screen(x, y)
    size = max(zoom, 3)
    pygame.draw.rect(win, (255, 0, 0), (ax, ay, size, size))
    pygame.draw.rect(win, (255, 255, 255), (ax, ay, size, size), 1)  # outline: ant stays visible on red
    if zoom >= 6:
        head = max(zoom * 0.4, 2)
        hx = ax + zoom / 2 + dx * zoom * 0.3 - head / 2
        hy = ay + zoom / 2 + dy * zoom * 0.3 - head / 2
        pygame.draw.rect(win, (255, 255, 0), (hx, hy, head, head))

    pygame.display.flip()
    frame += 1
    if frame % 15 == 0:
        state = "paused" if paused else f"{steps_per_frame} steps/frame"
        rule = "".join(r["turn"] for r in rules)
        pygame.display.set_caption(f"{rule} | steps {steps:,} | {state} | zoom {zoom:.1f}px")
    clock.tick(60)

pygame.quit()
