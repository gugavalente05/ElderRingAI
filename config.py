# Constantes Globais
MAP_FILE = 'mapa_t1_instancia.txt'

TERRAIN_COSTS = {
    'M': 50, 'A': 20, 'N': 15, 'L': 15, 'F': 10,
    'D': 8,  'R': 5,  '.': 1,
}

EVENT_DIFFICULTY = {
    '1': 55,  '2': 60,  '3': 65,  '4': 70,  '5': 75,
    '6': 90,  '7': 95,  '8': 120, '9': 125, '0': 130,
    'B': 135, 'C': 150, 'E': 155, 'G': 160, 'H': 170,
    'J': 180
}

RUNE_DATA = {
    "Godrick": {"power": 1.6, "uses": 5},
    "Radahn":  {"power": 1.4, "uses": 5},
    "Morgott": {"power": 1.3, "uses": 5},
    "Malenia": {"power": 1.2, "uses": 5},
    "Rykard":  {"power": 1.0, "uses": 4},
}

# Parametros do Algoritmo Genético (AG)
GA_POPULATION_SIZE = 100
GA_GENERATIONS = 50000
GA_MUTATION_RATE = 0.05
GA_TOURNAMENT_SIZE = 5
GA_ELITISM_COUNT = 2

# Parametros do Recozimento Simulado (SA)
SA_INITIAL_TEMP = 10000.0
SA_MIN_TEMP = 10**(-100)
SA_COOLING_RATE = 0.9999
SA_ITERATIONS = 1000000

# Estruturas de dados auxiliares
RUNE_NAMES = ["Godrick", "Radahn", "Morgott", "Malenia", "Rykard"]
RUNE_POWERS_LIST = [RUNE_DATA[name]["power"] for name in RUNE_NAMES]
RUNE_USE_LIMITS = [RUNE_DATA[name]["uses"] for name in RUNE_NAMES]

EVENT_CHARS = list(EVENT_DIFFICULTY.keys())
for char in EVENT_CHARS:
    if char not in TERRAIN_COSTS: 
        TERRAIN_COSTS[char] = 1
TERRAIN_COSTS['I'] = 1
TERRAIN_COSTS['Z'] = 1

GA_PENALTY_FACTOR = 1000.0