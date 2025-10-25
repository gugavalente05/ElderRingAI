# runas.py
import numpy as np
from typing import List, Tuple

ORDEM_EVENTOS = "1234567890BCEGHJ"

RUNA_NOME  = ["Godrick","Radahn","Morgott","Malenia","Rykard"]
RUNA_PODER  = np.array([1.6,      1.4,      1.3,      1.2,      1.0], dtype=float)

MAX    = 5   # demais runas
MAX_UM = 4   # uma runa deve ficar com <=4 (Fixei a de menor poder)

# Funcoes auxiliares
def build_difficulties(diffs_map: dict, eventos_presentes: dict):
    labels = [m for m in ORDEM_EVENTOS if m in eventos_presentes]
    diffs  = np.array([float(diffs_map[m]) for m in labels], dtype=float)
    return labels, diffs


def avalia(mask: np.ndarray, diffs: np.ndarray):
    power_sum = mask @ RUNA_PODER  # (E,)
    zero_ev   = (power_sum <= 0)
    time_part = np.where(zero_ev, 1e6, diffs / np.maximum(power_sum, 1e-9)).sum()

    uses = mask.sum(axis=0)  # (5,)
    over5 = np.clip(uses - MAX, 0, None).sum() * 1e5
    has_one_leq4 = np.any(uses <= MAX_UM)
    pen_one4 = 0.0 if has_one_leq4 else 5e4

    return time_part + over5 + pen_one4

def reparar(mask: np.ndarray):
    E = mask.shape[0]

    # 1) garante pelo menos 1 runa por evento (prefira maior poder)
    for e in range(E):
        if mask[e].sum() == 0:
            for r in np.argsort(-RUNA_PODER):
                mask[e, r] = 1
                break

    # 2) aplica limites: Rykard (idx=4) <=4; demais <=5
    uses = mask.sum(axis=0)
    r_leq4 = 4  # fixo: Rykard como a runa com limite 4

    # corta excessos de Rykard
    if uses[r_leq4] > MAX_UM:
        idx = np.where(mask[:, r_leq4] == 1)[0]
        np.random.shuffle(idx)
        for e in idx[MAX_UM:]:
            mask[e, r_leq4] = 0

    # recalc e corta excessos das demais (<=5)
    uses = mask.sum(axis=0)
    for r in range(5):
        cap = MAX if r != r_leq4 else MAX_UM
        if uses[r] > cap:
            idx = np.where(mask[:, r] == 1)[0]
            np.random.shuffle(idx)
            for e in idx[cap:]:
                mask[e, r] = 0

    # 3) re-garante que ninguém ficou vazio após cortes
    for e in range(E):
        if mask[e].sum() == 0:
            uses = mask.sum(axis=0)
            for r in np.argsort(-RUNA_PODER):
                cap = MAX_UM if r == r_leq4 else MAX
                if uses[r] < cap:
                    mask[e, r] = 1
                    break

# Inicio guloso
def init_pop(n_pop: int, E: int, diffs: np.ndarray, p_on: float = 0.30):
    pop = (np.random.rand(n_pop, E, 5) < p_on).astype(np.uint8)

    # indivíduo guloso: eventos mais difíceis primeiro, runas mais fortes respeitando caps
    greedy = np.zeros((E, 5), dtype=np.uint8)
    usos   = np.zeros(5, dtype=int)
    caps   = np.array([MAX, MAX, MAX, MAX, MAX_UM], dtype=int)
    ordem_evt = np.argsort(-diffs)  # índices dos eventos por dificuldade decrescente
    for e in ordem_evt:
        for r in np.argsort(-RUNA_PODER):  # Godrick -> ... -> Rykard
            if usos[r] < caps[r]:
                greedy[e, r] = 1
                usos[r] += 1
                break
        # se sobrar "slot" no evento, pode ligar uma segunda runa forte (opcional)
    reparar(greedy)
    pop[0] = greedy

    for i in range(1, n_pop):
        reparar(pop[i])
    return pop

def quem_sorevive(pop: np.ndarray, fits: np.ndarray, k: int = 3):
    idx = np.random.randint(0, len(pop), size=k)
    return int(idx[np.argmin(fits[idx])])

def crossover(a: np.ndarray, b: np.ndarray, p: float = 0.5):
    mask = (np.random.rand(*a.shape) < p)
    c = np.where(mask, a, b).astype(np.uint8)
    reparar(c)
    return c

def mutacao(ind: np.ndarray, p: float = 0.02):
    flip = (np.random.rand(*ind.shape) < p)
    ind[:] = ind ^ flip.astype(np.uint8)
    reparar(ind)

# Funcao principal
def genetico (diffs: np.ndarray, n_pop=200, n_gen=300, seed=42):
    np.random.seed(seed)
    E = len(diffs)
    pop = init_pop(n_pop, E, diffs)

    def time_sum(mask):
        power_sum = mask @ RUNA_PODER
        return np.where(power_sum <= 0, 1e6, diffs / np.maximum(power_sum, 1e-9)).sum()

    fits = np.array([avalia(ind, diffs) for ind in pop])
    best_i = int(np.argmin(fits))
    best   = pop[best_i].copy()
    best_f = float(fits[best_i])

    for _ in range(n_gen):
        new_pop = [best.copy()]  # elitismo

        while len(new_pop) < n_pop:
            i1 = quem_sorevive(pop, fits)
            i2 = quem_sorevive(pop, fits)
            filbo = crossover(pop[i1], pop[i2], p=0.5)
            mutacao(filbo, p=0.02)
            new_pop.append(filbo)

        pop  = np.stack(new_pop, axis=0)
        fits = np.array([avalia(ind, diffs) for ind in pop])
        cur  = int(np.argmin(fits))
        if fits[cur] < best_f:
            best_f = float(fits[cur])
            best   = pop[cur].copy()

    return best, best_f, float(time_sum(best))

# Exibicao
def exibir(labels: List[str], mask: np.ndarray, time_sum: float):
    uses = mask.sum(axis=0)
    print("\nAlocação de runas por evento:")
    for lab, bits in zip(labels, mask):
        runas = [RUNA_NOME[i] for i, b in enumerate(bits) if b]
        print(f"  Evento {lab}: {runas if runas else ['(nenhuma)']}")
    print("Usos totais por runa:", {name: int(uses[i]) for i, name in enumerate(RUNA_NOME)})
    print(f"Soma de tempos dos eventos: {time_sum:.4f}")
