import sys
import time
import itertools

# Importações dos módulos locais
import config
from utils import load_map, find_all_coords
from astar import AStarPathfinder
from route_optimizer_sa import otimizar_rota_recozimento_simulado
from rune_optimizer_ga import (
    otimizar_runas_ag_multiplas, 
    gerar_relatorio_eventos_multiplos
)
from visualization import executar_visualizacao

def main():
    print("--- INICIANDO SETUP (Passos 1 e 2) ---")
    
    # 1. Carregar Mapa e Pontos de Interesse (POIs)
    world_map = load_map(config.MAP_FILE)
    if not world_map: 
        sys.exit()
        
    pathfinder = AStarPathfinder(world_map)
    points_of_interest = ['I', 'Z'] + config.EVENT_CHARS
    poi_coords = find_all_coords(world_map, points_of_interest)
    
    if 'I' not in poi_coords or 'Z' not in poi_coords:
        print("\nERRO: Ponto de início 'I' ou destino 'Z' não encontrado no mapa.")
        sys.exit()

    # 2. Calcular Matriz de Distâncias A*
    distance_matrix = {char: {} for char in poi_coords}
    print(f"Calculando rotas A* entre {len(poi_coords)} pontos...")
    start_time = time.time()
    all_pairs = list(itertools.combinations(poi_coords.keys(), 2))
    
    full_path_segments = {} # Armazena os caminhos A* para visualização

    for i, (start, end) in enumerate(all_pairs):
        path_coords, cost = pathfinder.find_path(poi_coords[start], poi_coords[end])
        distance_matrix[start][end] = cost
        distance_matrix[end][start] = cost
        full_path_segments[(start, end)] = path_coords
        full_path_segments[(end, start)] = path_coords[::-1] if path_coords else None
        print(f"  Calculando rota {i+1}/{len(all_pairs)}...", end='\r')

    print(f"\nMatriz de distâncias calculada em {time.time() - start_time:.2f}s.\n")

    # 3. Otimizar Rota (SA)
    print(f"--- INICIANDO PASSO 3: Otimizando Rota (SA, {config.SA_ITERATIONS} iterações) ---")
    start_time_sa = time.time()
    final_path_sequence, travel_cost = otimizar_rota_recozimento_simulado(
        distance_matrix, config.EVENT_CHARS, 'I', 'Z'
    )
    end_time_sa = time.time()
    print(f"Otimização da Rota (SA) concluída em {end_time_sa - start_time_sa:.2f}s.\n")

    # 4. Otimizar Uso de Runas (AG)
    print(f"--- INICIANDO PASSO 4: Otimizando Runas (AG - 1 a 5 runas, {config.GA_GENERATIONS} gerações) ---")
    start_time_ga = time.time()
    best_strategy, event_cost = otimizar_runas_ag_multiplas(
        final_path_sequence, config.EVENT_DIFFICULTY
    )
    end_time_ga = time.time()
    print(f"Otimização do AG concluída em {end_time_ga - start_time_ga:.2f}s.\n")

    # 5. Gerar Relatório Final
    event_cost_check, event_details = gerar_relatorio_eventos_multiplos(
        best_strategy, final_path_sequence, config.EVENT_DIFFICULTY
    )
    total_final_cost = travel_cost + event_cost if event_cost != float('inf') else float('inf')

    print("="*60)
    print("                     RELATÓRIO FINAL DA JORNADA")
    print("="*60)
    print("\n[ ROTA OTIMIZADA (Recozimento Simulado) ]")
    print(" -> ".join(final_path_sequence))
    print("\n[ RESUMO DOS CUSTOS (Com Otimização Dupla: SA + AG Múltiplas Runas) ]")
    print(f"Custo de Viagem Total .....: {travel_cost:.2f} minutos")
    print(f"Custo em Eventos Total ....: {event_cost:.2f} minutos")
    print("--------------------------------------------------")
    print(f"CUSTO FINAL TOTAL .........: {total_final_cost:.2f} minutos")
    print("\n[ DETALHAMENTO DO USO DE RUNAS (Estratégia do AG - 1 a 5 runas) ]")
    print("-" * 80)
    print(f"{'Evento':<8} | {'Dificuldade':<12} | {'Runas Usadas':<35} | {'Poder Total':<11} | {'Tempo Gasto':<15}")
    print("-" * 80)
    
    if event_details and total_final_cost != float('inf'):
        for detail in event_details:
            # Ajustei o espaçamento de 'Runas Usadas' para <35 para caber mais runas
            print(f"{detail['event']:<8} | {detail['difficulty']:<12} | {detail['rune_used']:<35} | {detail['rune_power']:<11.2f} | {detail['time_spent']:<15.2f}")
    else:
        print(" Nenhuma estratégia de runas válida foi encontrada ou erro ocorreu.")
    print("-" * 80)

    # 6. Preparar dados e executar visualização
    full_path_for_viz = []
    for i in range(len(final_path_sequence) - 1):
        start_node, end_node = final_path_sequence[i], final_path_sequence[i+1]
        segment = full_path_segments.get((start_node, end_node))
        if segment:
            # Não adiciona o último ponto do segmento, pois será o primeiro do próximo
            full_path_for_viz.extend(segment[:-1])
    
    # Adiciona o último ponto da jornada
    last_node = final_path_sequence[-1]
    if poi_coords.get(last_node):
        full_path_for_viz.append(poi_coords[last_node])

    executar_visualizacao(world_map, full_path_for_viz, poi_coords)

if __name__ == "__main__":
    main()