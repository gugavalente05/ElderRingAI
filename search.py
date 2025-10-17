# search.py
# Funções de busca: A* robusto e cálculo da distance_matrix entre POIs.
import heapq
from math import inf

TERRAIN_COSTS = {
    'M': 50, 'A': 20, 'N': 15, 'L': 15, 'F': 10,
    'D': 8,  'R': 5,  '.': 1,  '#': float('inf'),
}

def get_terrain_cost(map_data, pos):
    y, x = pos
    ch = map_data[y][x]
    return TERRAIN_COSTS.get(ch, 1)

def heuristic(a, b):
    # Manhattan distance times minimum step cost (admissible)
    (y1, x1), (y2, x2) = a, b
    min_step = min(c for c in TERRAIN_COSTS.values() if c != float('inf'))
    return (abs(y1 - y2) + abs(x1 - x2)) * min_step

def find_path(map_data, start, goal):
    """
    A* that returns (path_list, cost) or (None, inf) if unreachable.
    Cost measured as sum of terrain costs of entered tiles.
    Start tile cost is NOT added (matches enunciado).
    """
    if start == goal:
        return [start], 0.0

    h_goal = lambda p: heuristic(p, goal)
    open_heap = []
    heapq.heappush(open_heap, (h_goal(start), start))
    came_from = {}
    g_score = {start: 0.0}
    closed = set()

    height = len(map_data)
    width = len(map_data[0])

    while open_heap:
        f_curr, current = heapq.heappop(open_heap)
        if current in closed:
            continue
        if current == goal:
            # reconstruct path
            path = [current]
            while path[-1] in came_from:
                path.append(came_from[path[-1]])
            return path[::-1], g_score[current]

        closed.add(current)
        y, x = current
        for ny, nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
            if not (0 <= ny < height and 0 <= nx < width):
                continue
            if map_data[ny][nx] == '#':
                continue
            neighbor = (ny, nx)
            tentative_g = g_score[current] + get_terrain_cost(map_data, neighbor)
            if tentative_g < g_score.get(neighbor, inf):
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g
                heapq.heappush(open_heap, (tentative_g + h_goal(neighbor), neighbor))

    return None, inf

def compute_distance_matrix(map_data, poi_coords):
    """
    poi_coords: dict char -> (y,x)
    returns distance_matrix: dict[a][b] = cost (float, inf if unreachable)
    """
    keys = list(poi_coords.keys())
    dist = {k: {k2: inf for k2 in keys} for k in keys}
    for k in keys:
        dist[k][k] = 0.0

    # compute pairwise using A*; symmetric
    for i in range(len(keys)):
        a = keys[i]
        for j in range(i+1, len(keys)):
            b = keys[j]
            _, cost = find_path(map_data, poi_coords[a], poi_coords[b])
            dist[a][b] = cost
            dist[b][a] = cost
    return dist
