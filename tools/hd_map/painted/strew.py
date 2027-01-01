"""Where small things may lie in groups: off the ways, nearer to walls than to the middle of a place, each group by itself."""
import math


def to_road(roads, x, y):
    best = 99.0
    for q in roads:
        for (a, b), (c, d) in zip(q["line"], q["line"][1:]):
            l = (c - a) ** 2 + (d - b) ** 2
            t = max(0.0, min(1.0, ((x - a) * (c - a) + (y - b) * (d - b)) / l)) if l else 0.0
            best = min(best, math.hypot(x - a - t * (c - a), y - b - t * (d - b)) - q["wide"])
    return best


def open_(cells, x, y, q):
    """All of one height within q cells: no ramp, rail or rock."""
    h, w = len(cells), len(cells[0])
    if not (q <= x < w - q and q <= y < h - q):
        return False
    k = cells[int(y)][int(x)]
    return k in (1, 2) and all(cells[v][u] == k for v in range(int(y - q), int(y + q) + 1) for u in range(int(x - q), int(x + q) + 1))


def busy(the_map, camps=()):
    """Where others need the room: bases, ore, wells, camps."""
    return [(x, y, 13) for x, y in the_map["starts"] + the_map["expands"]] + [(x, y, 4.5) for x, y in the_map["ore"] + the_map["vents"]] + [(x, y, 7.5) for _, x, y in camps]


def groups(r, cells, roads, keep_off, apart, inner=0.1, room=2.3, off=2.6):
    """Places for groups, `apart` from each other. Of those far from any wall only the share `inner` stays."""
    h, w = len(cells), len(cells[0])
    got = []
    for _ in range(9000):
        x, y = r.uniform(3, w - 3), r.uniform(4, h - 4)
        if not open_(cells, x, y, room) or to_road(roads, x, y) < off or any(math.hypot(x - a, y - b) < c for a, b, c in keep_off) or any(math.hypot(x - a, y - b) < apart for a, b in got):
            continue
        if all(open_(cells, x + a, y + b, 0.5) for a, b in ((6, 0), (-6, 0), (0, 6), (0, -6))) and r.random() > inner:
            continue
        got.append((x, y))
    return got


def about(r, x, y, kinds, near=1.0, far=1.35):
    """One after the other round a place: (kind, x, y)."""
    a0 = r.uniform(0, 6.28)
    out = []
    for i, k in enumerate(kinds):
        a, q = a0 + i * 6.28 / len(kinds), r.uniform(near, far)
        out.append((k, round(x + math.cos(a) * q, 2), round(y + math.sin(a) * q, 2)))
    return out


def spread(many, spots):
    """Which of so many kinds goes where, so that the same stands as far from itself as can be."""
    last, out = [[] for _ in range(many)], []
    for x, y in spots:
        k = max(range(many), key=lambda i: (min([math.hypot(x - a, y - b) for a, b in last[i]] + [999.0 - len(last[i]) - i * 0.01])))
        last[k].append((x, y))
        out.append(k)
    return out
