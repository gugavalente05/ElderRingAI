import random
from config import (
    RUNE_POWERS_LIST, RUNE_USE_LIMITS, RUNE_NAMES,
    GA_POPULATION_SIZE, GA_GENERATIONS, GA_MUTATION_RATE,
    GA_TOURNAMENT_SIZE, GA_ELITISM_COUNT, GA_PENALTY_FACTOR ### ALTERADO ###
)

def _criar_gene_runas_multiplas():
    """
    Cria um gene (tupla) para um evento, com 1 a 5 runas ÚNICAS.
    (Função inalterada)
    """
    num_runas_para_usar = random.randint(1, 5)
    indices_runas_usadas = random.sample(range(5), num_runas_para_usar)
    return tuple(indices_runas_usadas)

def _criar_individuo_valido_simples():
    """
    ### ALTERADO ###
    Cria uma estratégia de fallback simples que é garantida como válida.
    Cicla o uso das 5 runas, usando apenas uma por evento.
    Uso final: [4, 3, 3, 3, 3] que está dentro dos limites [5, 5, 5, 5, 4].
    """
    #return [((i % 5),) for i in range(16)]
    return [((i % 5), ((i+1) % 5),((i+2) % 5)) for i in range(16)]

def create_individual_runas_multiplas():
    """
    ### ALTERADO ###
    Cria um indivíduo.
    "Semeia" a população: 90% de chance de criar um indivíduo simples
    e válido, e 10% de chance de criar um aleatório (exploratório).
    Isso garante que o AG tenha um ponto de partida válido.
    """
    if random.random() < 0.5:
        # 90% de chance: indivíduo "seguro" e válido
        return _criar_individuo_valido_simples()
    else:
        # 10% de chance: indivíduo "exploratório" aleatório
        return [_criar_gene_runas_multiplas() for _ in range(16)]

def calculate_fitness_runas_multiplas(individual, event_path_difficulties):
    """
    ### ALTERADO ###
    Calcula o fitness usando uma função de penalidade (soft constraint).
    """
    total_cost = 0.0
    penalty = 0.0
    use_counts = [0] * 5

    for i in range(16):
        event_difficulty = event_path_difficulties[i]
        gene_runas = individual[i] 

        if not gene_runas:
            # Penaliza genes vazios ou malformados
            penalty += GA_PENALTY_FACTOR * 100 
            continue 

        current_power = 0
        for runa_idx in gene_runas:
            if not (0 <= runa_idx < len(RUNE_POWERS_LIST)):
                penalty += GA_PENALTY_FACTOR * 100 # Penaliza índice inválido
                continue
            
            current_power += RUNE_POWERS_LIST[runa_idx]
            use_counts[runa_idx] += 1

        if current_power <= 0:
            penalty += GA_PENALTY_FACTOR * 100 # Penaliza poder zero
        else:
            total_cost += event_difficulty / current_power

    # Penalidade "Soft": Adiciona um custo por cada uso ACIMA do limite
    for count, limit in zip(use_counts, RUNE_USE_LIMITS):
        if count > limit:
            overshoot = count - limit
            # A penalidade aumenta quadraticamente para desencorajar fortemente
            penalty += (overshoot * GA_PENALTY_FACTOR)

    # Fitness é o inverso do custo total + penalidade.
    # Soluções inválidas (penalty > 0) terão fitness muito menor,
    # mas ainda serão classificadas (exceder por 1 é melhor que exceder por 10).
    return 1.0 / (total_cost + penalty + 1e-9)

def selection(population_with_fitness):
    """Seleciona um indivíduo usando seleção por torneio."""
    tournament = random.sample(population_with_fitness, GA_TOURNAMENT_SIZE)
    return max(tournament, key=lambda item: item[1])[0]

def crossover(parent1, parent2):
    """Realiza crossover de ponto único."""
    crossover_point = random.randint(1, 15)
    child = parent1[:crossover_point] + parent2[crossover_point:]
    return child

def mutate_runas_multiplas(individual):
    """Aplica mutação, substituindo um gene por um novo gene de runas múltiplas."""
    for i in range(16):
        if random.random() < GA_MUTATION_RATE:
            individual[i] = _criar_gene_runas_multiplas()
    return individual

def otimizar_runas_ag_multiplas(event_path, event_difficulty_map):
    """Otimiza a alocação de runas (AG) para 1-5 runas por evento."""
    event_path_difficulties = [
        event_difficulty_map[event] for event in event_path if event in event_difficulty_map
    ]

    population = [create_individual_runas_multiplas() for _ in range(GA_POPULATION_SIZE)]
    best_overall_individual, best_overall_fitness = None, 0

    for generation in range(GA_GENERATIONS):
        population_with_fitness = [
            (ind, calculate_fitness_runas_multiplas(ind, event_path_difficulties)) 
            for ind in population
        ]

        current_best_individual_gen, current_best_fitness_gen = max(
            population_with_fitness, key=lambda item: item[1]
        )

        if current_best_fitness_gen > best_overall_fitness:
            best_overall_fitness = current_best_fitness_gen
            best_overall_individual = current_best_individual_gen

        new_population = []
        
        population_with_fitness.sort(key=lambda item: item[1], reverse=True)
        new_population.extend([ind for ind, fit in population_with_fitness[:GA_ELITISM_COUNT]])

        while len(new_population) < GA_POPULATION_SIZE:
            parent1 = selection(population_with_fitness)
            parent2 = selection(population_with_fitness)
            child = crossover(parent1, parent2)
            child = mutate_runas_multiplas(child)
            new_population.append(child)

        population = new_population
        
        if (generation + 1) % 500 == 0:
            cost = (1.0 / best_overall_fitness) if best_overall_fitness > 0 else float('inf')
            print(f"  Geração AG {generation + 1}/{GA_GENERATIONS}... Melhor Custo Eventos: {cost:.2f}")

    final_cost = (1.0 / best_overall_fitness) if best_overall_fitness > 0 else float('inf')
    
    if best_overall_individual is None:
        print("ALERTA: Nenhuma solução válida encontrada pelo AG para runas múltiplas.")
        # ### ALTERADO ### Retorna a estratégia de fallback válida
        fallback_strategy = _criar_individuo_valido_simples()
        fallback_cost = 1.0 / (calculate_fitness_runas_multiplas(fallback_strategy, event_path_difficulties) + 1e-9)
        return (fallback_strategy, fallback_cost)
        
    return best_overall_individual, final_cost

def gerar_relatorio_eventos_multiplos(best_strategy, event_path, event_difficulty_map):
    """Gera os detalhes e o custo total da estratégia de runas múltiplas."""
    total_event_cost = 0
    event_details = []
    events_only = [event for event in event_path if event in event_difficulty_map]
    use_counts_final = [0] * 5

    if best_strategy is None:
        print("ERRO: Estratégia de runas é Nula.")
        return float('inf'), []

    for i in range(16):
        event_char = events_only[i]
        
        # Validação da estrutura do gene (agora uma tupla/lista de 1-5 elementos)
        gene_runas = best_strategy[i]
        if not (isinstance(gene_runas, (tuple, list)) and 1 <= len(gene_runas) <= 5):
            print(f"ERRO: Estratégia inválida no índice {i}. Valor: {gene_runas}")
            event_details.append({
                "event": event_char, "difficulty": event_difficulty_map[event_char],
                "rune_used": "ERRO ESTRUTURAL", "rune_power": 0, "time_spent": float('inf')
            })
            total_event_cost = float('inf')
            continue

        difficulty = event_difficulty_map[event_char]
        
        runes_used_str_list = []
        total_power = 0.0

        for runa_idx in gene_runas:
            if not (0 <= runa_idx < len(RUNE_NAMES)):
                print(f"ERRO: Índice de runa inválido ({runa_idx}) para evento {event_char}")
                continue
            
            rune_name = RUNE_NAMES[runa_idx]
            rune_power = RUNE_POWERS_LIST[runa_idx]
            use_counts_final[runa_idx] += 1
            
            runes_used_str_list.append(rune_name)
            total_power += rune_power

        runes_used_str = " + ".join(runes_used_str_list)

        event_cost = difficulty / total_power if total_power > 0 else float('inf')
        
        if total_event_cost != float('inf'):
            total_event_cost = total_event_cost + event_cost if event_cost != float('inf') else float('inf')

        event_details.append({
            "event": event_char, "difficulty": difficulty,
            "rune_used": runes_used_str, "rune_power": total_power,
            "time_spent": event_cost
        })

    valid = not any(count > limit for count, limit in zip(use_counts_final, RUNE_USE_LIMITS))
    print(f"\nVerificação de validade da solução final: {'Válida' if valid else 'INVÁLIDA'}")
    print(f"Usos finais das runas: {use_counts_final}")

    return total_event_cost, event_details