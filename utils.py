def load_map(filepath):
    """Carrega o mapa de um arquivo de texto."""
    try:
        with open(filepath, 'r') as f: 
            return [list(line.strip()) for line in f.readlines()]
    except FileNotFoundError:
        print(f"Erro: Arquivo do mapa '{filepath}' não encontrado.")
        return None

def find_all_coords(map_data, chars):
    """Encontra as coordenadas (y, x) para uma lista de caracteres no mapa."""
    coords = {}
    for y, row in enumerate(map_data):
        for x, cell in enumerate(row):
            if cell in chars: 
                coords[cell] = (y, x)
    return coords

def get_total_route_cost(route, distance_matrix):
    """Calcula o custo total de uma rota com base na matriz de distâncias."""
    total_cost = 0
    for i in range(len(route) - 1):
        total_cost += distance_matrix[route[i]][route[i+1]]
    return total_cost