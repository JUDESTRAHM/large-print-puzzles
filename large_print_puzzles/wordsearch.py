"""Word search generator: forward-only words (left-to-right, top-to-bottom,
diagonals reading left-to-right), every word appears exactly once."""
import random

THEMES = {
    "garden": "TROWEL SEEDS COMPOST MULCH WATERING SHOVEL TOMATOES HARVEST BLOSSOM SOIL GREENHOUSE WEEDING PRUNING SPROUT".split(),
    "birds": "CARDINAL ROBIN SPARROW FINCH CHICKADEE BLUEJAY WOODPECKER NUTHATCH HUMMINGBIRD ORIOLE GOLDFINCH WARBLER SWALLOW".split(),
    "kitchen": "SKILLET WHISK LADLE SPATULA COLANDER OVEN TOASTER BLENDER APRON PANTRY MIXER GRATER KETTLE TONGS".split(),
    "travel": "PASSPORT SUITCASE AIRPORT TICKET HOTEL JOURNEY MAP COMPASS CAMERA SOUVENIR CRUISE HIGHWAY VACATION ADVENTURE".split(),
    "holiday": "ORNAMENT STOCKING WREATH GARLAND CANDLE SNOWFLAKE GINGERBREAD EVERGREEN MISTLETOE PRESENTS COCOA TINSEL ANGEL CHIMNEY".split(),
    "winter": "SNOWFLAKE MITTENS SCARF SLEDDING ICICLE FIREPLACE BLANKET COCOA FROST SNOWMAN CARDINAL SKATING BLIZZARD COZY".split(),
    "spring": "BLOSSOM SHOWERS RAINBOW ROBIN SUNSHINE PUDDLE MEADOW BREEZE DAFFODIL PLANTING GREEN BUTTERFLY TULIP BLOOM".split(),
    "thanksgiving": "TURKEY PUMPKIN HARVEST STUFFING CRANBERRY GRATITUDE FAMILY GRAVY CORNBREAD POTATOES FEAST BLESSINGS APPLE CIDER".split(),
}
DIRS_FWD = [(0, 1), (1, 0), (1, 1), (-1, 1)]  # (drow, dcol)
DIRS_ALL = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
FILLER = "ABCDEFGHIJKLMNOPRSTUWY" * 2 + "QXZVKJ"


def count_occurrences(grid, word):
    """Count how many times word appears in the grid in any of 8 directions."""
    n = len(grid)
    total = 0
    for r in range(n):
        for c in range(n):
            for dr, dc in DIRS_ALL:
                er, ec = r + dr * (len(word) - 1), c + dc * (len(word) - 1)
                if 0 <= er < n and 0 <= ec < n and all(
                        grid[r + dr * i][c + dc * i] == word[i] for i in range(len(word))):
                    total += 1
    return total


def _place(words, size, rng):
    for _ in range(200):
        g = [[""] * size for _ in range(size)]
        pos = {}
        ok = True
        for w in sorted(words, key=len, reverse=True):
            cands = []
            for _t in range(400):
                dr, dc = rng.choice(DIRS_FWD)
                r, c = rng.randrange(size), rng.randrange(size)
                er, ec = r + dr * (len(w) - 1), c + dc * (len(w) - 1)
                if not (0 <= er < size and 0 <= ec < size):
                    continue
                if all(g[r + dr * i][c + dc * i] in ("", ch) for i, ch in enumerate(w)):
                    cands.append((r, c, dr, dc))
                    if len(cands) >= 6:
                        break
            if not cands:
                ok = False
                break
            r, c, dr, dc = rng.choice(cands)
            for i, ch in enumerate(w):
                g[r + dr * i][c + dc * i] = ch
            pos[w] = (r, c, dr, dc)
        if ok:
            return g, pos
    return None, None


def clean_words(words, size):
    out = []
    for w in words:
        w = w.strip().upper()
        if w.isalpha() and 3 <= len(w) <= size and w not in out:
            out.append(w)
    return out


def generate(words, size=15, seed=None):
    """Return dict(grid, words, pos). Raises ValueError if it cannot be built."""
    rng = random.Random(seed)
    words = clean_words(words, size)
    if len(words) < 3:
        raise ValueError("need at least 3 usable words (letters only, 3..size long)")
    for _ in range(100):
        g0, pos = _place(words, size, rng)
        if g0 is None:
            continue
        for _f in range(60):
            g = [row[:] for row in g0]
            for r in range(size):
                for c in range(size):
                    if not g[r][c]:
                        g[r][c] = rng.choice(FILLER)
            if all(count_occurrences(g, w) == 1 for w in words):
                return {"grid": g, "words": words, "pos": pos, "size": size}
    raise ValueError("could not build a puzzle from these words; try fewer or shorter words")


def pick_words(theme_words, count, rng):
    ws = list(theme_words)
    rng.shuffle(ws)
    return ws[:count]
