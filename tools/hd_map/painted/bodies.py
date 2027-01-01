"""The stones of a map as bodies, each exactly over the one drawn in the ground: python3.13 tools/hd_map/painted/bodies.py [moor|foundry|mesa]
-> art3d/hd/<art>/stones.bin. view/hd_painted/stones.gd builds them. The picture below them is what one sees from far.
A stone: middle (2 float), turn of its picture (float), how much of a cell of stones.webp a metre is (float), tone (3 bytes), cell (byte),
points (byte), how many mm it lies over others (byte), how far it leans (byte, 800 is 1, 255: it has sunk) and which way (byte), then a point: angle, three radii in mm (4 x uint16), way out (byte), free byte. Iron and boards have the cells 16 to 18: painted_stone.gdshader draws rivets and grain on them,
and instead of how much of a cell a metre is they say how large they are: half the width in cm, and a thousand times half the depth. All of it deflated, after its length."""
import math
import os
import struct
import sys
import zlib

import numpy as np

WHICH = sys.argv[1] if len(sys.argv) > 1 else "moor"
os.environ.setdefault("LAND", WHICH)
sys.argv = sys.argv[:1]
import ground as G  # noqa: E402

if not WHICH.startswith("moor"):
    __import__(WHICH.removesuffix("_wide") + "_ground")
import drawn as D  # noqa: E402

RIM, IN = 0.045, 0.165  # where the bevel ends, and the painted rim
CELLS = {"plain": (0, 1, 2, 3), "crack": (6, 7, 8, 9), "moss": (10, 11), "leaf": (12,), "star": (14,), "spiral": (15,), "iron": (16,), "tread": (17,), "board": (18,)}
SIGNS = {"leaves": 13, "gear": 4, "sun": 5}  # of near.py


def far(p, what, seed, mid, a, level):
    """How far from its middle the stone ends, or is `level` deep, along angles."""
    lo, hi = np.zeros(len(a)), np.full(len(a), np.hypot(*(p - mid).T).max() + 0.2)
    for _ in range(18):
        m = (lo + hi) / 2
        d = D.outline(p, what, seed, mid[0] + np.cos(a) * m, mid[1] + np.sin(a) * m)[2]
        lo, hi = np.where(d < level, m, lo), np.where(d < level, hi, m)
    return lo


def simpler(q, a, off=0.007):
    """Which of a ring's points are needed."""
    n = len(q)
    keep = {0, n // 3, 2 * n // 3}
    todo = [(0, n // 3), (n // 3, 2 * n // 3), (2 * n // 3, n)]
    while todo:
        i, j = todo.pop()
        if j - i < 2:
            continue
        s, e = q[i], q[j % n]
        d = e - s
        l = max(1e-6, np.hypot(*d))
        t = q[i + 1:j]
        h = np.abs((t[:, 0] - s[0]) * d[1] - (t[:, 1] - s[1]) * d[0]) / l
        if h.max() > off:
            k = i + 1 + int(h.argmax())
            keep.add(k)
            todo += [(i, k), (k, j)]
    return sorted(keep)


def main():
    out, points = [], 0
    for p, tone, what, seed in D.stones(0):
        mid = p.mean(0)
        r = np.random.default_rng(seed + 9000)
        x, y, d, _, dice, _ = D.outline(p, what, seed, np.array([mid[0]]), np.array([mid[1]]))
        if d[0] > -0.05:
            continue
        dice.random(6)
        luck = dice.random()  # as drawn.lay throws them
        edge = np.concatenate([p + (np.roll(p, -1, 0) - p) * t for t in np.linspace(0, 1, 24, endpoint=False)[:, None]])
        a = np.unique(np.round(np.arctan2(edge[:, 1] - mid[1], edge[:, 0] - mid[0]), 4))
        r0 = far(p, what, seed, mid, a, 0.0)
        k = simpler(np.stack([np.cos(a) * r0, np.sin(a) * r0], 1), a, 0.018 if what in ("iron", "tread", "board", "sett") else 0.009)
        a, r0 = a[k], r0[k]
        deep = -float(d[0])
        r1, r2 = far(p, what, seed, mid, a, -min(RIM, deep * 0.35)), far(p, what, seed, mid, a, -min(IN, deep * 0.8))
        _, _, _, (nx, ny), _, _ = D.outline(p, what, seed, mid[0] + np.cos(a) * r0, mid[1] + np.sin(a) * r0)
        long = np.roll(p, -1, 0) - p
        turn, scale = r.uniform(0, 6.283), 1 / 2.4
        if what in ("wheel", "star", "spiral"):
            cell, turn, scale = SIGNS[D.EMBLEM] if what == "wheel" else CELLS[what][0], 0.0, 1 / 3.1
        elif what in ("iron", "tread", "board"):
            turn = math.atan2(*long[0][::-1])
            e = np.array([[math.cos(turn), -math.sin(turn)], [math.sin(turn), math.cos(turn)]])
            w, h = np.ptp((p - p.mean(0)) @ e, axis=0) / 2
            cell, scale = CELLS[what][0], float(round(w * 100) + 1000 * round(h * 100))
        elif what == "plate":
            cell, turn, scale = SIGNS[D.EMBLEM], math.atan2(*long[0][::-1]), 1 / (np.hypot(*long[1]) * 1.05)
        elif what == "carved":
            cell, turn, scale = CELLS["leaf"][0], math.atan2(*long[np.argmax(np.hypot(*long.T))][::-1]), 1 / 0.95
        else:
            kind = "crack" if luck < 0.20 else "moss" if luck < 0.34 or what == "sunk" and luck < 0.75 else "plain"
            cell = int(r.choice(CELLS["plain" if kind == "moss" and D.EMBLEM == "sun" else kind]))  # no moss in the desert
            scale = min(scale, 0.92 / (2 * r0.max()))
        c = np.clip(tone * 255, 0, 255).astype(int)
        sunk, tilt, to = D.mood(seed, what)
        c = (c * (0.86 if sunk else 1)).astype(int)
        out.append(struct.pack("<4f8B", mid[0], mid[1], turn, scale, *c, cell, len(a), {"over": 14, **{k: 22 for k in D.MIDDLES}}.get(what, 0), 255 if sunk else round(tilt * 800), round(to / (2 * math.pi) * 255)))
        q = np.zeros(len(a), [("a", "<u2"), ("r", "<u2", 3), ("n", "u1"), ("f", "u1")])
        q["a"], q["r"] = np.round((a % (2 * math.pi)) / (2 * math.pi) * 65535), np.round(np.stack([r0, r1, r2], 1) * 1000)
        q["n"] = np.round((np.arctan2(ny, nx) % (2 * math.pi)) / (2 * math.pi) * 255)
        q["f"] = round(min(1.0, deep / 0.25) * 255)
        out.append(q.tobytes())
        points += len(a)
    raw = struct.pack("<I", len(out) // 2) + b"".join(out)
    packed = zlib.compress(raw, 9)
    open(os.path.join(G.OUT, "stones.bin"), "wb").write(struct.pack("<I", len(raw)) + packed)
    print(len(out) // 2, "stones,", points, "points,", len(raw), "->", len(packed), "bytes")


if __name__ == "__main__":
    main()
