import math
from config import EVENT_CHARS

try:
    import pygame
except ImportError:
    print("\nAVISO: Pygame não encontrado. A visualização gráfica não funcionará.")
    pygame = None

def carregar_cores_pygame(tile_size_w, tile_size_h=None):
    if tile_size_h is None:
        tile_size_h = tile_size_w

    cores = {}
    tile_map_cores = {
        'A': (0,0,255), 'M': (139,69,19), 'F': (0,100,0), 'N': (255,250,250),
        'L': (255,100,0), 'D': (238,213,183), 'R': (128,128,128), '.': (34,139,34),
        'I':(0,255,0), 'Z':(255,0,0)
    }
    for char in EVENT_CHARS: 
        tile_map_cores[char] = (255, 165, 0)

    for key, color in tile_map_cores.items():
        surface = pygame.Surface((int(tile_size_w), int(tile_size_h)))
        surface.fill(color)
        cores[key] = surface

    default_surface = pygame.Surface((int(tile_size_w), int(tile_size_h)))
    default_surface.fill((255,0,255))
    cores['default'] = default_surface

    return cores

def pre_renderizar_mapa_completo_pygame(map_data, poi_coords, path_as_set, window_width, window_height, path_color):
    map_surface = pygame.Surface((window_width, window_height))
    map_surface.fill((0,0,0))

    map_height = len(map_data)
    map_width = len(map_data[0])
    tile_width = window_width / map_width
    tile_height = window_height / map_height

    scaled_colors = carregar_cores_pygame(tile_width, tile_height)

    for y, row in enumerate(map_data):
        for x, char in enumerate(row):
            if char == '#': continue
            tile_color_surface = scaled_colors.get(char, scaled_colors.get('default'))
            pygame.draw.rect(map_surface, tile_color_surface.get_at((0,0)),
                             (x * tile_width, y * tile_height, math.ceil(tile_width), math.ceil(tile_height)))

    path_surface = pygame.Surface((math.ceil(tile_width), math.ceil(tile_height)), pygame.SRCALPHA)
    path_surface.fill(path_color)
    for y, x in path_as_set:
        map_surface.blit(path_surface, (x * tile_width, y * tile_height))

    for char, (y, x) in poi_coords.items():
        if char in scaled_colors:
            pygame.draw.rect(map_surface, scaled_colors[char].get_at((0,0)),
                             (x * tile_width, y * tile_height, math.ceil(tile_width), math.ceil(tile_height)))
    
    return map_surface

def update_camera_pygame(estado_visualizacao):
    player_y, player_x = estado_visualizacao['player_pos']
    tile_size = estado_visualizacao['follow_tile_size']
    window_width = estado_visualizacao['WINDOW_WIDTH']
    window_height = estado_visualizacao['WINDOW_HEIGHT']
    map_pixel_width = estado_visualizacao['map_pixel_width']
    map_pixel_height = estado_visualizacao['map_pixel_height']

    estado_visualizacao['camera_x'] = player_x * tile_size - (window_width / 2)
    estado_visualizacao['camera_y'] = player_y * tile_size - (window_height / 2)
    estado_visualizacao['camera_x'] = max(0, min(estado_visualizacao['camera_x'], map_pixel_width - window_width))
    estado_visualizacao['camera_y'] = max(0, min(estado_visualizacao['camera_y'], map_pixel_height - window_height))

def desenhar_camera_seguindo_pygame(screen, map_data, poi_coords, path_as_set, estado_visualizacao):
    screen.fill((0,0,0))
    update_camera_pygame(estado_visualizacao)

    camera_x = estado_visualizacao['camera_x']
    camera_y = estado_visualizacao['camera_y']
    tile_size = estado_visualizacao['follow_tile_size']
    window_width = estado_visualizacao['WINDOW_WIDTH']
    window_height = estado_visualizacao['WINDOW_HEIGHT']
    map_height = estado_visualizacao['map_height']
    map_width = estado_visualizacao['map_width']
    follow_colors = estado_visualizacao['follow_colors']
    path_color = estado_visualizacao['path_color']
    player_pos = estado_visualizacao['player_pos']
    player_color = estado_visualizacao['player_color']

    start_col = int(camera_x // tile_size)
    end_col = int((camera_x + window_width) // tile_size) + 1
    start_row = int(camera_y // tile_size)
    end_row = int((camera_y + window_height) // tile_size) + 1

    path_surface = pygame.Surface((tile_size, tile_size), pygame.SRCALPHA)
    path_surface.fill(path_color)

    for y in range(max(0, start_row), min(map_height, end_row)):
        for x in range(max(0, start_col), min(map_width, end_col)):
            char = map_data[y][x]
            draw_x = (x * tile_size) - camera_x
            draw_y = (y * tile_size) - camera_y

            if char == '#':
                continue
            else:
                tile_color_surface = follow_colors.get(char, follow_colors['default'])
                screen.blit(tile_color_surface, (draw_x, draw_y))

            if (y,x) in path_as_set:
                screen.blit(path_surface, (draw_x, draw_y))

    for char, (py_coord, px_coord) in poi_coords.items():
        if char in follow_colors:
            draw_x = (px_coord * tile_size) - camera_x
            draw_y = (py_coord * tile_size) - camera_y
            if 0 <= draw_x < window_width and 0 <= draw_y < window_height:
                screen.blit(follow_colors[char], (draw_x, draw_y))
    
    if player_pos:
        py, px = player_pos
        draw_x_center = (px * tile_size) - camera_x + tile_size / 2
        draw_y_center = (py * tile_size) - camera_y + tile_size / 2
        pygame.draw.circle(screen, player_color, (draw_x_center, draw_y_center), int(tile_size / 2))

def desenhar_visao_mapa_completo_pygame(screen, full_map_surface):
    screen.fill((0,0,0))
    screen.blit(full_map_surface, (0, 0))

def executar_visualizacao(map_data, full_path_coords, poi_coords):
    if not pygame:
        return

    estado_visualizacao = {
        'map_height': len(map_data),
        'map_width': len(map_data[0]),
        'WINDOW_WIDTH': 800,
        'WINDOW_HEIGHT': 800,
        'follow_tile_size': 8,
        'path_color': pygame.Color(255, 255, 0, 100),
        'player_color': pygame.Color(255, 0, 0),
        'player_pos': full_path_coords[0] if full_path_coords else (0,0),
        'current_path_index': 0,
        'animation_speed_ms': 1,
        'last_update_time': 0,
        'camera_x': 0,
        'camera_y': 0,
        'animation_complete': False,
        'full_map_surface': None,
        'follow_colors': None,
        'path_as_set': set(full_path_coords)
    }
    estado_visualizacao['map_pixel_width'] = estado_visualizacao['map_width'] * estado_visualizacao['follow_tile_size']
    estado_visualizacao['map_pixel_height'] = estado_visualizacao['map_height'] * estado_visualizacao['follow_tile_size']

    pygame.init()
    screen = pygame.display.set_mode((estado_visualizacao['WINDOW_WIDTH'], estado_visualizacao['WINDOW_HEIGHT']))
    pygame.display.set_caption("Visualizador de Rota - Animação")

    estado_visualizacao['follow_colors'] = carregar_cores_pygame(estado_visualizacao['follow_tile_size'])
    estado_visualizacao['full_map_surface'] = pre_renderizar_mapa_completo_pygame(
        map_data, poi_coords, estado_visualizacao['path_as_set'],
        estado_visualizacao['WINDOW_WIDTH'], estado_visualizacao['WINDOW_HEIGHT'], estado_visualizacao['path_color']
    )
    estado_visualizacao['last_update_time'] = pygame.time.get_ticks()
    update_camera_pygame(estado_visualizacao)

    print("\n[ VISUALIZAÇÃO GRÁFICA ]")
    print("Iniciando janela do Pygame...")
    print("A animação será exibida, seguida pelo mapa completo.")
    print("Pressione 'ESC' ou feche a janela para sair.")
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        if not estado_visualizacao['animation_complete']:
            current_time = pygame.time.get_ticks()
            if current_time - estado_visualizacao['last_update_time'] > estado_visualizacao['animation_speed_ms']:
                estado_visualizacao['last_update_time'] = current_time
                if estado_visualizacao['current_path_index'] < len(full_path_coords) - 1:
                    estado_visualizacao['current_path_index'] += 1
                    estado_visualizacao['player_pos'] = full_path_coords[estado_visualizacao['current_path_index']]
                else:
                    estado_visualizacao['animation_complete'] = True
                    pygame.display.set_caption("Visualizador de Rota - Mapa Completo (ESC para Sair)")
        
        if not estado_visualizacao['animation_complete']:
            desenhar_camera_seguindo_pygame(screen, map_data, poi_coords, estado_visualizacao['path_as_set'], estado_visualizacao)
        else:
            desenhar_visao_mapa_completo_pygame(screen, estado_visualizacao['full_map_surface'])
        
        pygame.display.flip()
        pygame.time.Clock().tick(60)

    pygame.quit()
    print("Janela de visualização fechada.")