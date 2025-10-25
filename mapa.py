
def load_map(path):
    with open(path, "r", encoding="utf-8") as f:
        grid = [list(line.rstrip("\n")) for line in f]
    h, w = len(grid), len(grid[0]) if grid else 0
  
    start = goal = None
    eventos = {}
    marcadores = set(list("0123456789BCEGHJ") + ["I", "Z"])
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in marcadores:
                # localizar coordenada de evento inicial e objetivo
                if ch == "I": start = (x, y)
                elif ch == "Z": goal = (x, y)
                else: eventos[ch] = (x, y)


    return grid, (w, h), start, goal, eventos

