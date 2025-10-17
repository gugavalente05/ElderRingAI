import sys, os
from search import find_path, compute_distance_matrix
from runes import allocate_runes_greedy
from viz import animate_agent, TILE_SIZE
from math import inf
import time

MAP_FILE = 'mapa_t1_instancia.txt'

EVENT_DIFFICULTY = {
    '1': 55, '2': 60, '3': 65, '4': 70, '5': 75,
    '6': 90, '7': 95, '8': 120, '9': 125, '0': 130,
    'B': 135, 'C': 150, 'D': 150, 'E': 155, 'G': 160, 'H': 170, 'J': 180
}

RUNE_DATA = {
    "Godrick": {"power": 1.6, "uses": 5},
    "Radahn":  {"power": 1.4, "uses": 5},
    "Morgott": {"power": 1.3, "uses": 5},
    "Malenia": {"power": 1.2, "uses": 5},
    "Rykard":  {"power": 1.0, "uses": 5},
}

# Ordem fixa de eventos
GOALS = [['1'], ['2'], ['3'], ['4'], ['5'], ['6'], ['7'], ['8'], ['9'],
         ['B'], ['C'], ['D'], ['E'], ['G'], ['H'], ['J']]

def load_map(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        data = [list(line.rstrip('\n')) for line in f]
    return data

def find_all_coords(map_data, chars):
    coords = {}
    upper_chars = {c.upper() for c in chars}
    for y, row in enumerate(map_data):
        for x, cell in enumerate(row):
            if cell in chars:
                coords[cell] = (y, x)
            elif cell.upper() in upper_chars and cell.upper() in chars:
                coords[cell.upper()] = (y, x)
    return coords

def build_full_path_segments(map_data, poi_coords, order):
    full_coords = []
    total_travel_cost = 0.0
    for i in range(len(order)-1):
        a, b = order[i], order[i+1]
        path, cost = find_path(map_data, poi_coords[a], poi_coords[b])
        if path is None:
            print(f"Aviso: sem caminho entre {a} -> {b}")
            continue
        if full_coords and path and full_coords[-1] == path[0]:
            full_coords.extend(path[1:])
        else:
            full_coords.extend(path)
        total_travel_cost += cost
    return full_coords, total_travel_cost

def main():
    if not os.path.exists(MAP_FILE):
        print(f"Arquivo de mapa '{MAP_FILE}' não encontrado.")
        return

    map_data = load_map(MAP_FILE)
    poi_list = ['I', 'Z'] + [g[0] for g in GOALS]
    poi_coords = find_all_coords(map_data, poi_list)

    if 'I' not in poi_coords or 'Z' not in poi_coords:
        print("Origem (I) ou destino (Z) não encontrados no mapa.")
        return

    # Cria a ordem completa de visita
    order = ['I'] + [g[0] for g in GOALS if g[0] in poi_coords] + ['Z']

    print("Ordem fixa de eventos definida:")
    print(" -> ".join(order))

    # Calcula o caminho total na ordem fixa
    print("\nCalculando caminhos com A*...")
    full_coords, travel_cost = build_full_path_segments(map_data, poi_coords, order)

    # Calcula tempo total dos eventos com as runas
    event_order = [g[0] for g in GOALS if g[0] in EVENT_DIFFICULTY]
    event_time, event_allocations, runes_remaining = allocate_runes_greedy(event_order, EVENT_DIFFICULTY, RUNE_DATA)
    total_time = travel_cost + event_time

    print(f"\nCusto deslocamento: {travel_cost:.2f} min")
    print(f"Tempo eventos: {event_time:.2f} min")
    print(f"Tempo total estimado: {total_time:.2f} min\n")

    # Visualização animada em tempo real
    rows, cols = len(map_data), len(map_data[0])
    screen_size = (cols * TILE_SIZE, rows * TILE_SIZE)
    print("Iniciando visualização em tempo real...\n")

    # Mostra detalhes de cada evento em tempo real
    for ev in event_order:
        info = event_allocations.get(ev)
        if not info:
            continue
        print(f"🗺️  Evento {ev} iniciado...")
        time.sleep(0.5)

        # Mostra runas usadas neste evento
        print(f"  Runas usadas: {', '.join(info['alloc'])}")
        print(f"  Dificuldade: {EVENT_DIFFICULTY[ev]} | Tempo gasto: {info['time']:.2f} min")

        # Mostra runas restantes
        print("-- Runas restantes após o evento:")
        for rune, data in runes_remaining.items():
            print(f"   {rune}: usos = {data['uses']}, poder = {data['power']}")

        print("-" * 50)
        time.sleep(0.5)

    # Exibe o caminho final animado
    animate_agent(None, map_data, full_coords, screen_size, travel_cost, event_time)

    print("\n🏁 Jornada concluída com sucesso!")

if __name__ == "__main__":
    main()
