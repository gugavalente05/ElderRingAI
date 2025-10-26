import heapq
from config import TERRAIN_COSTS

class Node:
    """Nó usado no algoritmo A*."""
    def __init__(self, position, parent=None):
        self.position = position
        self.parent = parent
        self.g = 0  # Custo do início até este nó
        self.h = 0  # Heurística (custo estimado) deste nó até o fim
        self.f = 0  # Custo total (g + h)

    def __lt__(self, other):
        """Comparador para a fila de prioridade (heapq)."""
        return self.f < other.f

    def __eq__(self, other):
        """Comparador para verificar se dois nós são o mesmo."""
        return self.position == other.position

class AStarPathfinder:
    """Implementa o algoritmo A* para encontrar o caminho de menor custo."""
    def __init__(self, map_data):
        self.map_data = map_data
        self.map_height = len(map_data)
        self.map_width = len(map_data[0])

    def get_terrain_cost(self, position):
        """Obtém o custo de movimento para um determinado terreno."""
        y, x = position
        char = self.map_data[y][x]
        if char == '#':
            return float('inf')
        return TERRAIN_COSTS.get(char, 1)

    def heuristic(self, a, b):
        """Calcula a heurística da Distância de Manhattan."""
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def find_path(self, start_pos, end_pos):
        """Encontra o caminho de menor custo entre duas posições."""
        start_node = Node(start_pos)
        end_node = Node(end_pos)
        
        open_list = []
        closed_set = set()
        
        heapq.heappush(open_list, start_node)
        
        while open_list:
            current = heapq.heappop(open_list)
            closed_set.add(current.position)
            
            # Chegou ao destino
            if current.position == end_node.position:
                path = []
                temp = current
                while temp:
                    path.append(temp.position)
                    temp = temp.parent
                return path[::-1], current.g  # Retorna caminho e custo

            y, x = current.position
            
            # Explora vizinhos (Norte, Sul, Leste, Oeste)
            for ny, nx in [(y-1,x), (y+1,x), (y,x-1), (y,x+1)]:
                # Verifica limites do mapa
                if not (0 <= ny < self.map_height and 0 <= nx < self.map_width):
                    continue
                # Verifica obstáculos
                if self.get_terrain_cost((ny, nx)) == float('inf'):
                    continue
                # Verifica se já foi visitado
                if (ny, nx) in closed_set:
                    continue
                    
                neighbor = Node((ny, nx), current)
                neighbor.g = current.g + self.get_terrain_cost(neighbor.position)
                neighbor.h = self.heuristic(neighbor.position, end_node.position)
                neighbor.f = neighbor.g + neighbor.h
                
                # Otimização: não adiciona se já houver um caminho melhor na lista
                if any(n.position == neighbor.position and neighbor.g >= n.g for n in open_list):
                    continue
                    
                heapq.heappush(open_list, neighbor)
                
        return None, 0 # Caminho não encontrado