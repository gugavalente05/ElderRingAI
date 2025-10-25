# main.py
import os
import mapa
import caminho
import runas
import visual

# --- ordem gulosa dos eventos por menor custo A* (reduz custo do caminho) ---
def ordenar_waypoints_guloso(grid, start, eventos):
    restantes = [(k, eventos[k]) for k in "1234567890BCEGHJ" if k in eventos]
    atual = start
    ordem = []
    while restantes:
        melhor_i, melhor_c = None, 10**18
        for i, (_, coord) in enumerate(restantes):
            _, c = caminho.astar(grid, atual, coord)
            if c is not None and c < melhor_c:
                melhor_i, melhor_c = i, c
        lab, coord = restantes.pop(melhor_i)
        ordem.append(coord)
        atual = coord
    return ordem


BASE = os.path.dirname(os.path.abspath(__file__))
grid, (w, h), start, goal, eventos = mapa.load_map(os.path.join(BASE, "mapa_elder.txt"))

# --- monta sequência de destinos (guloso -> goal) ---
destinos = ordenar_waypoints_guloso(grid, start, eventos) + [goal]

# --- percorre cada trecho com A* ---
origem = start
caminho_total = []
custo_terreno = 0
for destino in destinos:
    path, cost = caminho.astar(grid, origem, destino)
    if path is None:
        raise SystemExit(f"Sem caminho entre {origem} e {destino}")
    if caminho_total and path and caminho_total[-1] == path[0]:
        path = path[1:]
    caminho_total += path
    custo_terreno += cost
    origem = destino    

    print(f"Tamanho do grid: {w}x{h}")
    print(f"Passos no caminho: {len(caminho_total)}  |  Custo terreno total: {custo_terreno}")

    # --- dificuldades oficiais (Tabela do PDF) ---
    dificuldade_map = {
        '1': 55,  '2': 60,  '3': 65,  '4': 70,
        '5': 75,  '6': 90,  '7': 95,  '8': 120,
        '9': 125, '0': 130, 'B': 135, 'C': 150,
        'E': 155, 'G': 160, 'H': 170, 'J': 180,
    }

    # --- vetor de dificuldades (na ordem dos eventos presentes) ---
    labels, diffs = runas.build_difficulties(dificuldade_map, eventos)

    # --- GA das runas ---
    best_mask, best_fit, sum_times = runas.genetico(diffs, n_pop=200, n_gen=300, seed=42)
    runas.exibir(labels, best_mask, sum_times)

    print(f"\nCusto terreno (A*): {custo_terreno}")
    print(f"Soma tempos eventos: {sum_times:.4f}")
    print(f"Custo total combinado: {custo_terreno + sum_times:.4f}")

    # --- visualização (pygame) ---
    visual.show(grid, caminho_total, start, goal)
