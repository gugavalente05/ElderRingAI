import random
import math
from utils import get_total_route_cost
from config import (
    SA_INITIAL_TEMP, SA_MIN_TEMP, SA_COOLING_RATE, SA_ITERATIONS
)

def resolver_rota_vizinho_mais_proximo(distance_matrix, events, start_node, end_node):
    """Cria uma solução inicial gulosa (vizinho mais próximo)."""
    path = [start_node]
    cost = 0
    current = start_node
    unvisited = set(events)
    
    while unvisited:
        nearest = min(unvisited, key=lambda event: distance_matrix[current][event])
        cost += distance_matrix[current][nearest]
        current = nearest
        path.append(current)
        unvisited.remove(current)
        
    cost += distance_matrix[current][end_node]
    path.append(end_node)
    return path, cost

def create_neighbor_solution_2opt(route):
    """Gera uma solução vizinha usando a heurística 2-opt."""
    events_only = route[1:-1]
    if len(events_only) < 2:
        return route
        
    idx1, idx2 = random.sample(range(len(events_only)), 2)
    if idx1 > idx2: 
        idx1, idx2 = idx2, idx1
        
    new_events = events_only[:idx1] + events_only[idx1:idx2+1][::-1] + events_only[idx2+1:]
    return [route[0]] + new_events + [route[-1]]

def otimizar_rota_recozimento_simulado(distance_matrix, events, start_node, end_node):
    """Otimiza a rota (TSP) usando Recozimento Simulado (SA)."""
    
    # Solução inicial
    current_solution, current_cost = resolver_rota_vizinho_mais_proximo(
        distance_matrix, events, start_node, end_node
    )
    print(f"  Rota Inicial (Vizinho Mais Próximo) Custo: {current_cost:.2f}")
    
    best_solution, best_cost = current_solution, current_cost
    temp = SA_INITIAL_TEMP
    
    for i in range(SA_ITERATIONS):
        if temp <= SA_MIN_TEMP: 
            break
            
        new_solution = create_neighbor_solution_2opt(current_solution)
        new_cost = get_total_route_cost(new_solution, distance_matrix)
        
        cost_delta = new_cost - current_cost
        
        # Aceita a nova solução se for melhor, ou com base na probabilidade
        if new_cost < current_cost or random.random() < math.exp(-cost_delta / temp):
            current_solution, current_cost = new_solution, new_cost
            if current_cost < best_cost:
                best_solution, best_cost = current_solution, new_cost
                
        temp *= SA_COOLING_RATE
        
        if i % 2000 == 0:
            print(f"  SA Iteração {i}/{SA_ITERATIONS}... Temp: {temp:.2f}, Melhor Custo: {best_cost:.2f}")
            
    print(f"  Otimização de Rota (SA) concluída. Custo Final: {best_cost:.2f}")
    return best_solution, best_cost