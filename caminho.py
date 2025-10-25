
from heapq import heappush, heappop

CUSTO = {
    '.': 1,
    'R': 5,
    'D': 8,
    'F': 10,
    'L': 15, 'N': 15,
    'A': 20,
    'M': 50,
}
BLOQUEADOS = set('#')  # adicione aqui se tiver

def custo_terreno(ch: str) -> int:
    # se não estiver mapeado, trate como 1 (ou ajuste)
    return CUSTO.get(ch, 1)

# Heurística
def manhattan(a, b):
    (x1, y1), (x2, y2) = a, b
    return abs(x1 - x2) + abs(y1 - y2)


def astar(grid, start, goal):
    if start is None or goal is None:
        raise ValueError(f"A*: start/goal inválidos: {start=}, {goal=}")

    h, w = len(grid), len(grid[0])

    def vizinhos(x, y):
        for nx, ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0 <= nx < w and 0 <= ny < h:
                if grid[ny][nx] not in BLOQUEADOS:
                    yield nx, ny

    # heurística informada: Manhattan * menor custo possível
    menor_custo = min(CUSTO.values()) if CUSTO else 1
    def h_est(p): return manhattan(p, goal) * menor_custo

    openh = []
    heappush(openh, (h_est(start), 0, start, None))
    origem = {}
    gscore = {start: 0}
    visited = set()

    while openh:
        f, g, atual, pai = heappop(openh)
        if atual in visited:
            continue
        origem[atual] = pai
        if atual == goal:
            path = []
            cur = atual
            while cur is not None:
                path.append(cur)
                cur = origem[cur]
            path.reverse()
            return path, g
        visited.add(atual)

        x, y = atual
        for nx, ny in vizinhos(x, y):
            # custo para entrar no vizinho
            step = custo_terreno(grid[ny][nx])
            ng = g + step
            if ng < gscore.get((nx, ny), 1e18):
                gscore[(nx, ny)] = ng
                heappush(openh, (ng + h_est((nx, ny)), ng, (nx, ny), atual))

    return None, None

ORDEM_EVENTOS = list("1234567890BCEGHJ")  # fixe a ordem aqui

def ordenar_waypoints(eventos):

    waypoints = []
    for marcador in ORDEM_EVENTOS:
        if marcador in eventos:
            waypoints.append(eventos[marcador])
    return waypoints
    
