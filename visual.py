import pygame as pg

if getattr(pg, "__name__", None) != "pygame":
    print("ERRO: 'pg' não é o módulo pygame. Recebi:", pg)
    print("Dica: verifique nomes de arquivos, __pycache__ e imports.")
    exit(1)

# tamanho de cada célula (ajuste se quiser)
TILE = 5

# mapa de cores por caractere (complete/ajuste se quiser)
COLORS = {
    '.': (220, 220, 220),  # piso leve
    'R': (255, 200, 120),
    'D': (200, 170, 110),
    'F': (180, 140, 120),
    'L': (160, 160, 80),
    'N': (150, 180, 120),
    'A': (140, 170, 200),
    'M': (120, 130, 160),
    '#': (0, 0, 0),        # bloqueado (se usar)
    # eventos e marcadores conhecidos
    'i': (0, 120, 255),
    'I': (0, 120, 255),
    'Z': (255, 0, 100),
    '0': (90, 90, 90), '1': (90, 90, 90), '2': (90, 90, 90), '3': (90, 90, 90),
    '4': (90, 90, 90), '5': (90, 90, 90), '6': (90, 90, 90), '7': (90, 90, 90),
    '8': (90, 90, 90), '9': (90, 90, 90),
    'B': (90, 90, 90), 'C': (90, 90, 90), 'E': (90, 90, 90),
    'G': (90, 90, 90), 'H': (90, 90, 90), 'J': (90, 90, 90),
}

def color_of(ch: str) -> tuple[int,int,int]:
    # cor padrão para caracteres não mapeados
    return COLORS.get(ch, (200, 200, 200))

def render_grid_surface(grid):
    h, w = len(grid), len(grid[0])
    surf = pg.Surface((w * TILE, h * TILE))
    # desenha o terreno
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            pg.draw.rect(
                surf,
                color_of(ch),
                (x * TILE, y * TILE, TILE, TILE)
            )
    return surf

def render_path_overlay(path, start, goal, size):
    # overlay semi-transparente para o caminho
    overlay = pg.Surface(size, pg.SRCALPHA)
    # pinta o caminho com semitransparência
    for (x, y) in path:
        if (x, y) != start and (x, y) != goal:
            pg.draw.rect(
                overlay,
                (255, 0, 0, 150),           # vermelho semi-transparente
                (x * TILE, y * TILE, TILE, TILE)
            )
    # destaca start/goal
    sx, sy = start; gx, gy = goal
    pg.draw.rect(overlay, (0, 120, 255, 255), (sx*TILE, sy*TILE, TILE, TILE))  # start
    pg.draw.rect(overlay, (255, 0, 100, 255), (gx*TILE, gy*TILE, TILE, TILE))  # goal
    return overlay

def show(grid, path, start, goal):
    pg.init()
    h, w = len(grid), len(grid[0])
    size = (w * TILE, h * TILE)
    screen = pg.display.set_mode(size)
    pg.display.set_caption("Mapa + Caminho (A*)")

    base = render_grid_surface(grid)
    overlay = render_path_overlay(path, start, goal, size)

    clock = pg.time.Clock()
    running = True
    while running:
        for e in pg.event.get():
            if e.type == pg.QUIT:
                running = False
            elif e.type == pg.KEYDOWN and e.key in (pg.K_ESCAPE, pg.K_q):
                running = False

        screen.blit(base, (0, 0))
        screen.blit(overlay, (0, 0))
        pg.display.flip()
        clock.tick(60)

    pg.quit()
