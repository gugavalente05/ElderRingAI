# viz.py
# Funções de visualização com pygame — exibe o mapa, caminho e anima o agente em tempo real.
import pygame
import time
from math import inf

TILE_SIZE = 5
FPS = 60

COLORS = {
    '#': (20, 20, 20),
    'M': (139, 69, 19),
    'A': (0, 0, 200),
    'N': (173, 216, 230),
    'L': (255, 99, 71),
    'D': (210, 180, 140),
    'R': (169, 169, 169),
    'F': (34, 139, 34),
    '.': (245, 245, 245),
    'I': (0, 255, 0),
    'Z': (255, 0, 0),
}

AGENT_COLOR = (255, 215, 0)
PATH_COLOR = (255, 200, 80)
VISITED_COLOR = (200, 200, 255)
TEXT_COLOR = (0, 0, 0)

def draw_map(screen, map_data):
    for y, row in enumerate(map_data):
        for x, ch in enumerate(row):
            color = COLORS.get(ch, (255,255,255))
            rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(screen, color, rect)

def draw_path(screen, path_coords):
    for (y, x) in path_coords:
        rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
        pygame.draw.rect(screen, PATH_COLOR, rect)

def draw_agent(screen, pos):
    y, x = pos
    rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    pygame.draw.rect(screen, AGENT_COLOR, rect)

def animate_agent(screen, map_data, full_path, screen_size, total_travel_cost, total_event_time):
    """
    full_path: list of coordinates (y,x) that agent will traverse in order
    Shows step-by-step movement and updates some text with current costs.
    """
    pygame.init()
    clock = pygame.time.Clock()
    font = pygame.font.SysFont('Arial', 14)

    screen = pygame.display.set_mode(screen_size)
    pygame.display.set_caption("A* - Simulação em tempo real")

    visited = set()
    current_cost = 0.0
    last_pos = None

    running = True
    idx = 0
    while running:
        clock.tick(FPS)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False

        draw_map(screen, map_data)

        # draw already visited as lighter color
        visited_list = list(visited)
        for (y,x) in visited_list:
            rect = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(screen, VISITED_COLOR, rect)

        # draw remaining full path (path ahead) in path color
        if idx < len(full_path):
            draw_path(screen, full_path[idx:])

        if idx < len(full_path):
            pos = full_path[idx]
            # compute incremental cost from last pos
            if last_pos is None:
                last_pos = pos
            else:
                # cost for entering this tile
                current_cost += get_cost_for_tile(map_data, pos)
                last_pos = pos

            visited.add(pos)
            draw_agent(screen, pos)
            idx += 1
        else:
            # arrived — keep agent on final pos
            if full_path:
                draw_agent(screen, full_path[-1])

        # draw text info
        text_lines = [
            f"Custo deslocamento (estimado): {total_travel_cost:.2f} min",
            f"Tempo eventos (após alocação): {total_event_time:.2f} min",
            f"Custo parcial percorrido: {current_cost:.2f} min",
            "Fechar janela para encerrar."
        ]
        for i, line in enumerate(text_lines):
            surf = font.render(line, True, TEXT_COLOR)
            screen.blit(surf, (5, 5 + 16 * i))

        pygame.display.flip()

    pygame.quit()

def get_cost_for_tile(map_data, pos):
    y,x = pos
    ch = map_data[y][x]
    # fallback cost: 1
    return {
        'M':50,'A':20,'N':15,'L':15,'F':10,'D':8,'R':5,'.':1
    }.get(ch, 1)
