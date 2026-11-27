"""Sudoku generator with unique solutions. 'easy' puzzles are solvable with
single-candidate / single-position moves only (no guessing)."""
import random

PEERS = []
for _i in range(81):
    _r, _c = divmod(_i, 9)
    PEERS.append([j for j in range(81) if j != _i and (
        j // 9 == _r or j % 9 == _c or (j // 9 // 3 == _r // 3 and j % 9 // 3 == _c // 3))])
UNITS = ([[r * 9 + c for c in range(9)] for r in range(9)]
         + [[r * 9 + c for r in range(9)] for c in range(9)]
         + [[(br * 3 + r) * 9 + bc * 3 + c for r in range(3) for c in range(3)]
            for br in range(3) for bc in range(3)])
LEVELS = {"easy": 38, "medium": 32, "hard": 27}  # target clue counts


def count_solutions(g, limit=2):
    g = list(g)
    cnt = 0

    def rec():
        nonlocal cnt
        best, bc = -1, None
        for i in range(81):
            if g[i] == 0:
                used = {g[j] for j in PEERS[i]}
                cs = [d for d in range(1, 10) if d not in used]
                if bc is None or len(cs) < len(bc):
                    best, bc = i, cs
                    if len(cs) <= 1:
                        break
        if best < 0:
            cnt += 1
            return
        for d in bc:
            g[best] = d
            rec()
            if cnt >= limit:
                break
        g[best] = 0
    rec()
    return cnt


def full_grid(rng):
    g = [0] * 81

    def rec():
        best, bc = -1, None
        for i in range(81):
            if g[i] == 0:
                used = {g[j] for j in PEERS[i]}
                cs = [d for d in range(1, 10) if d not in used]
                if bc is None or len(cs) < len(bc):
                    best, bc = i, cs
        if best < 0:
            return True
        rng.shuffle(bc)
        for d in bc:
            g[best] = d
            if rec():
                return True
        g[best] = 0
        return False
    rec()
    return g


def singles_solvable(p):
    g = list(p)
    cand = [set(range(1, 10)) if g[i] == 0 else set() for i in range(81)]
    for i in range(81):
        if g[i] == 0:
            cand[i] -= {g[j] for j in PEERS[i]}
    prog = True
    while prog and 0 in g:
        prog = False
        for i in range(81):
            if g[i] == 0 and len(cand[i]) == 1:
                d = next(iter(cand[i]))
                g[i] = d
                cand[i] = set()
                for j in PEERS[i]:
                    cand[j].discard(d)
                prog = True
        for u in UNITS:
            for d in range(1, 10):
                spots = [i for i in u if g[i] == 0 and d in cand[i]]
                if len(spots) == 1 and not any(g[i] == d for i in u):
                    i = spots[0]
                    g[i] = d
                    cand[i] = set()
                    for j in PEERS[i]:
                        cand[j].discard(d)
                    prog = True
    return 0 not in g


def generate(level="easy", seed=None):
    """Return dict(puzzle, solution, level, clues); lists of 81 ints, 0 = blank."""
    if level not in LEVELS:
        raise ValueError("level must be one of %s" % ", ".join(LEVELS))
    rng = random.Random(seed)
    target = LEVELS[level]
    while True:
        sol = full_grid(rng)
        p = sol[:]
        order = list(range(81))
        rng.shuffle(order)
        clues = 81
        for i in order:
            if clues <= target:
                break
            old = p[i]
            p[i] = 0
            if count_solutions(p) != 1 or (level == "easy" and not singles_solvable(p)):
                p[i] = old
            else:
                clues -= 1
        if clues <= target + 2:
            return {"puzzle": p, "solution": sol, "level": level, "clues": clues}
