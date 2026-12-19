import json
import pathlib

def imul(a, b):
    return (to_i32(a) * to_i32(b)) & 0xFFFFFFFF

def u32(n):
    return n & 0xFFFFFFFF

def to_i32(n):
    n &= 0xFFFFFFFF
    return n - 0x100000000 if n >= 0x80000000 else n

def hash32(n):
    n = imul((n & 0xFFFFFFFF) ^ 0x9e3779b9, 0x85ebca6b)
    n ^= u32(n) >> 13
    n = imul(n, 0xC2B2AE35)
    n ^= u32(n) >> 16
    return u32(n)

def rng_from(seed):
    a = to_i32(u32(seed) or 1)

    def r():
        nonlocal a
        a = to_i32(a + 0x6D2B79F5)
        t = to_i32(imul(a ^ (u32(a) >> 15), 1 | a))
        t = to_i32(t + imul(t ^ (u32(t) >> 7), 61 | t) ^ t)
        return u32(t ^ (u32(t) >> 14)) / 4294967296

    return r

def shuffled(arr, r):
    a = arr[:]
    i = len(a) - 1
    while i > 0:
        j = int(r() * (i + 1))
        a[i], a[j] = a[j], a[i]
        i -= 1
    return a

line = pathlib.Path(r"D:\project\block-puzzle\script.js").read_text(encoding="utf-8").splitlines()[48]
raw = line.split("=", 1)[1]
if raw.endswith(";"):
    raw = raw[:-1]
PUZZLES = json.loads(raw)

TIERS = [
    {"n": 4, "k": 3, "left": 2},
    {"n": 4, "k": 4, "left": 2},
    {"n": 5, "k": 4, "left": 2},
    {"n": 5, "k": 5, "left": 3},
    {"n": 6, "k": 6, "left": 3},
    {"n": 7, "k": 7, "left": 4},
]
RAMP = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5]
POST_W = [0.05, 0.07, 0.16, 0.2, 0.24, 0.28]
SET_ORDER = [shuffled(list(range(8)), rng_from(hash32(t * 101 + 7))) for t in range(len(TIERS))]


def tier_of(L):
    if L <= len(RAMP):
        return RAMP[L - 1]
    r = rng_from(hash32(L * 7919 + 13))()
    acc = 0
    for i, w in enumerate(POST_W):
        acc += w
        if r < acc:
            return i
    return 5


def cuts_for(L, tier):
    if L <= 1:
        return 0
    return 2 if tier >= 4 else 1


def level_spec(L):
    tier = tier_of(L)
    if L <= len(RAMP):
        idx = RAMP[: L - 1].count(tier)
    else:
        idx = 3
        for l in range(len(RAMP) + 1, L):
            if tier_of(l) == tier:
                idx += 1
    seed = hash32(L * 977 + 3)
    cuts = cuts_for(L, tier)
    if idx < 8:
        return {
            "L": L,
            "tier": tier,
            "cuts": cuts,
            "src": "data",
            "set": SET_ORDER[tier][idx],
            "t": int(rng_from(seed)() * 8),
            "idx": idx,
        }
    return {"L": L, "tier": tier, "cuts": cuts, "src": "gen", "seed": seed, "idx": idx}


def decode(form, t):
    cells = []
    for y, row in enumerate(form.split("/")):
        for x, c in enumerate(row):
            if c == "1":
                a, b = (y, x) if (t & 1) else (x, y)
                a *= -1 if (t & 2) else 1
                b *= -1 if (t & 4) else 1
                cells.append([a, b])
    mx = min(p[0] for p in cells)
    my = min(p[1] for p in cells)
    return [[x - mx, y - my] for x, y in cells]


def shape_name(cells):
    n = len(cells)
    w = max(c[0] for c in cells) + 1
    h = max(c[1] for c in cells) + 1
    if n == w * h and w == 1:
        return f"{n}-long vertical bar"
    if n == w * h and h == 1:
        return f"{n}-long horizontal bar"
    if n == w * h and w == h:
        return f"{w}×{h} square"
    if n == w * h:
        return f"{w}×{h} rectangle"
    # corners
    s = set(map(tuple, cells))
    if n == 3 and w == 2 and h == 2:
        return "3-cell L"
    if n == 4 and w == 3 and h == 2:
        missing = [(x, y) for y in range(h) for x in range(w) if (x, y) not in s]
        if len(missing) == 2:
            return "S or Z tetromino" if abs(missing[0][0] - missing[1][0]) == 2 else "T or L tetromino"
    if n == 4 and w == 2 and h == 3:
        return "T or L tetromino"
    if n == 5 and (w, h) in ((3, 3),):
        return "5-cell plus or cross"
    return f"{n}-cell shape ({w}×{h})"


def cells_phrase(cells, ox, oy):
    pts = sorted((oy + cy + 1, ox + cx + 1) for cx, cy in cells)
    return ", ".join(f"row {r} col {c}" for r, c in pts)


DIRS4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def clamp(v, a, b):
    return a if v < a else b if v > b else v


def norm_cells(cells):
    mx = min(c[0] for c in cells)
    my = min(c[1] for c in cells)
    cs = [[x - mx, y - my] for x, y in cells]
    return {
        "cells": cs,
        "w": max(c[0] for c in cs) + 1,
        "h": max(c[1] for c in cs) + 1,
        "x0": mx,
        "y0": my,
    }


def shape_key(cells):
    best = None
    for t in range(8):
        c = []
        for x, y in cells:
            a, b = (y, x) if (t & 1) else (x, y)
            if t & 2:
                a = -a
            if t & 4:
                b = -b
            c.append([a, b])
        mx = min(p[0] for p in c)
        my = min(p[1] for p in c)
        k = json.dumps(sorted(([a - mx, b - my] for a, b in c), key=lambda p: (p[1], p[0])))
        if best is None or k < best:
            best = k
    return best


def partition(n, k, r):
    N = n * n
    owner = [-1] * N
    size = [0] * k
    order = shuffled(list(range(N)), r)
    seeds = []
    min_d = max(1, round(n / (k ** 0.5)))
    while min_d >= 0:
        seeds = []
        for c in order:
            if len(seeds) == k:
                break
            if all(abs(s % n - c % n) + abs((s // n) - (c // n)) > min_d for s in seeds):
                seeds.append(c)
        if len(seeds) == k:
            break
        min_d -= 1
    if len(seeds) < k:
        return None
    for i, c in enumerate(seeds):
        owner[c] = i
        size[i] = 1
    rem = N - k
    while rem > 0:
        cands = []
        for c in range(N):
            if owner[c] != -1:
                continue
            x, y = c % n, c // n
            nb = []
            if x > 0:
                nb.append(c - 1)
            if x < n - 1:
                nb.append(c + 1)
            if y > 0:
                nb.append(c - n)
            if y < n - 1:
                nb.append(c + n)
            for d in nb:
                if owner[d] >= 0:
                    cands.append((owner[d], c))
        if not cands:
            return None
        tot = 0
        ws = []
        for o, _c in cands:
            w = 1 / (size[o] ** 1.7)
            tot += w
            ws.append(w)
        pick = r() * tot
        i = 0
        while i < len(ws) - 1 and pick > ws[i]:
            pick -= ws[i]
            i += 1
        o, c = cands[i]
        owner[c] = o
        size[o] += 1
        rem -= 1
    regions = [[] for _ in range(k)]
    for c in range(N):
        regions[owner[c]].append([c % n, c // n])
    return regions


def random_poly(size, r):
    for _tries in range(60):
        cells = [[0, 0]]
        has = {"0,0"}
        while len(cells) < size:
            cand = []
            for x, y in cells:
                for dx, dy in DIRS4:
                    k = f"{x+dx},{y+dy}"
                    if k in has:
                        continue
                    nb = 0
                    for ex, ey in DIRS4:
                        if f"{x+dx+ex},{y+dy+ey}" in has:
                            nb += 1
                    cand.append([x + dx, y + dy, nb])
            tot = 0
            ws = []
            for c in cand:
                w = 1 if c[2] == 1 else 2.2
                tot += w
                ws.append(w)
            pick = r() * tot
            i = 0
            while i < len(ws) - 1 and pick > ws[i]:
                pick -= ws[i]
                i += 1
            cells.append([cand[i][0], cand[i][1]])
            has.add(f"{cand[i][0]},{cand[i][1]}")
        nc = norm_cells(cells)
        if nc["w"] <= 5 and nc["h"] <= 5:
            return nc
    return norm_cells([[0, 0], [1, 0], [2, 0], [2, 1]])


def generate_puzzle(spec):
    tier = TIERS[spec["tier"]]
    n, k, left = tier["n"], tier["k"], tier["left"]
    r = rng_from(spec["seed"])
    max_size = min(9, -(-int(n * n / k * 1.55) // 1))
    # Math.ceil
    import math
    max_size = min(9, math.ceil(n * n / k * 1.55))
    min_size = 3
    for _attempt in range(600):
        regions = partition(n, k, r)
        if not regions:
            continue
        shapes = [norm_cells(reg) for reg in regions]
        if any(s["cells"].__len__() < min_size or len(s["cells"]) > max_size or s["w"] > 5 or s["h"] > 5 for s in shapes):
            continue
        keys = [shape_key(s["cells"]) for s in shapes]
        if len(set(keys)) < len(shapes) - 1:
            continue
        decoys = []
        for _i in range(left):
            base = len(shapes[int(r() * len(shapes))]["cells"])
            size = clamp(base + (0 if r() < 0.5 else (-1 if r() < 0.5 else 1)), min_size, max_size)
            decoys.append(random_poly(size, r))
        pieces = []
        for s in shapes:
            pieces.append({"cells": s["cells"], "bin": False, "x": s["x0"], "y": s["y0"]})
        for d in decoys:
            pieces.append({"cells": d["cells"], "bin": True})
        return {"n": n, "pieces": pieces}
    return None


def record_from_pieces(L, n, cuts, raw_pieces):
    letters = "ABCDEFGHIJK"
    board = [["."] * n for _ in range(n)]
    pieces = []
    cover = 0
    clash = False
    for fi, p in enumerate(raw_pieces):
        cells = p["cells"]
        item = {"letter": letters[fi], "name": shape_name(cells), "cells": len(cells), "bin": p["bin"]}
        if not p["bin"]:
            x, y = p["x"], p["y"]
            item["at"] = f"top-left at row {y+1}, column {x+1}"
            item["covers"] = cells_phrase(cells, x, y)
            for cx, cy in cells:
                if board[y + cy][x + cx] != ".":
                    clash = True
                board[y + cy][x + cx] = letters[fi]
                cover += 1
        pieces.append(item)
    ok = cover == n * n and not clash and all("." not in row for row in board)
    return {
        "level": L,
        "n": n,
        "cuts": cuts,
        "ok": ok,
        "cover": cover,
        "board": ["".join(row) for row in board],
        "pieces": pieces,
    }


out = []
for L in range(1, 31):
    spec = level_spec(L)
    if spec["src"] != "data":
        gen = generate_puzzle(spec)
        if not gen:
            print("GEN FAILED", spec)
            continue
        raw = []
        for p in gen["pieces"]:
            item = {"cells": p["cells"], "bin": p["bin"]}
            if not p["bin"]:
                item["x"] = p["x"]
                item["y"] = p["y"]
            raw.append(item)
        rec = record_from_pieces(L, gen["n"], spec["cuts"], raw)
        out.append(rec)
        print(f"L{L:02d} GEN {gen['n']}x{gen['n']} cuts={spec['cuts']} ok={rec['ok']} cover={rec['cover']}")
        continue
    st = PUZZLES[spec["tier"]]
    forms = st["sets"][spec["set"]]
    t = spec["t"]
    layout = st["answers"][spec["set"]][0]
    n = st["n"]
    board = [["."] * n for _ in range(n)]
    letters = "ABCDEFGHIJK"
    pieces = []
    cover = 0
    clash = False
    for fi, form in enumerate(forms):
        cells = decode(form, t)
        w = max(c[0] for c in cells) + 1
        h = max(c[1] for c in cells) + 1
        p = layout[fi] if fi < len(layout) else None
        item = {
            "letter": letters[fi],
            "name": shape_name(cells),
            "cells": len(cells),
        }
        if not p:
            item["bin"] = True
            pieces.append(item)
            continue
        x, y = p
        if t & 1:
            x, y = y, x
        if t & 2:
            x = n - x - w
        if t & 4:
            y = n - y - h
        item["bin"] = False
        item["at"] = f"top-left at row {y+1}, column {x+1}"
        item["covers"] = cells_phrase(cells, x, y)
        for cx, cy in cells:
            if board[y + cy][x + cx] != ".":
                clash = True
            board[y + cy][x + cx] = letters[fi]
            cover += 1
        pieces.append(item)
    ok = cover == n * n and not clash and all("." not in row for row in board)
    rec = {
        "level": L,
        "n": n,
        "cuts": spec["cuts"],
        "ok": ok,
        "cover": cover,
        "board": ["".join(row) for row in board],
        "pieces": pieces,
    }
    out.append(rec)
    print(
        f"L{L:02d} {n}x{n} cuts={spec['cuts']} ok={ok} cover={cover} bins={sum(p['bin'] for p in pieces)}"
    )

path = pathlib.Path(r"D:\project\block-puzzle\tools\levels-1-30.json")
path.write_text(json.dumps(out, indent=2), encoding="utf-8")
print("wrote", path, "count", len(out))
