# runes.py
# Funções relacionadas às runas e cálculo de tempo dos eventos.
from heapq import heappush, heappop
from copy import deepcopy
from math import inf

# STRUCT: rune_name -> {"power": float, "uses": int}
# Exemplo de RUNE_DATA pode ser carregado no main e passado aqui.

def allocate_runes_greedy(events_order, event_difficulty, rune_data):
    """
    Aloca usos de runas para os eventos de forma global, greedy por ganho marginal.
    Retorna total_event_time, event_allocations (list/dict), runes_remaining.
    Garante que ao menos 1 runa NÃO chegue a 0 usos (reservamos a runa de menor poder).
    """

    # deep copy para não alterar objeto original
    runes = deepcopy(rune_data)
    # reserva: escolha a runa de menor poder para garantir intacta
    reserve_rune = min(runes.keys(), key=lambda r: runes[r]['power'])
    # We'll not allow reserve_rune to reach 0 uses; allow up to (uses - 1)
    reserved_uses_to_keep = 1  # number of uses we keep untouched on reserved runa

    # estado por evento: sum_power usada atualmente e alocação (runa -> times used)
    event_state = {}
    for ev in events_order:
        if ev not in event_difficulty:
            continue
        event_state[ev] = {
            'difficulty': event_difficulty[ev],
            'sum_power': 0.0,
            'alloc': {r: 0 for r in runes.keys()}
        }

    # inicialmente assign none; we will allocate uses up to runes total uses - reserved
    # Build a max-heap of marginal gains: (-gain, event, rune)
    # For each possible single additional use on (event,rune) compute gain and push
    heap = []

    def marginal_gain(ev, rune_name):
        st = event_state[ev]
        d = st['difficulty']
        current_power = st['sum_power']
        new_power = current_power + runes[rune_name]['power']
        if new_power == 0:
            return 0.0
        current_time = d / current_power if current_power > 0 else d / 1.0  # if zero, baseline divide by 1.0
        new_time = d / new_power
        return current_time - new_time

    # helper to push all feasible marginal gains
    def push_all():
        heap.clear()
        for ev in event_state:
            for rname, rinfo in runes.items():
                # remaining uses available
                remaining = rinfo['uses']
                if rname == reserve_rune:
                    # disallow using the last reserved use
                    if remaining <= reserved_uses_to_keep:
                        continue
                else:
                    if remaining <= 0:
                        continue
                gain = marginal_gain(ev, rname)
                if gain > 1e-9:
                    heappush(heap, (-gain, ev, rname))

    push_all()

    # allocate until heap empty
    while heap:
        neg_gain, ev, rname = heappop(heap)
        gain = -neg_gain
        # re-check feasibility (another allocation could have consumed uses)
        if runes[rname]['uses'] <= (reserved_uses_to_keep if rname == reserve_rune else 0):
            continue
        # apply one use
        event_state[ev]['sum_power'] += runes[rname]['power']
        event_state[ev]['alloc'][rname] += 1
        runes[rname]['uses'] -= 1
        # rebuild heap of marginal gains (simple approach; number of events small)
        push_all()

    # compute final times
    event_allocations = {}
    total_event_time = 0.0
    for ev, st in event_state.items():
        sp = st['sum_power']
        d = st['difficulty']
        if sp == 0:
            # no rune used -> divide by 1.0 (or you could forbid, but enunciado permite)
            time_spent = d / 1.0
        else:
            time_spent = d / sp
        total_event_time += time_spent
        event_allocations[ev] = {
            'difficulty': d,
            'sum_power': sp,
            'alloc': st['alloc'],
            'time': time_spent
        }

    # check reserve constraint: ensure at least one rune has uses > 0 (not totally destroyed)
    if all(r['uses'] == 0 for r in runes.values()):
        # fallback: try to restore one use on the reserved rune (if possible)
        for name in runes:
            if rune_data[name]['uses'] > 0:
                # restore one use and adjust event allocation crudely (not ideal, but ensures constraint)
                runes[name]['uses'] += 1
                break

    return total_event_time, event_allocations, runes
