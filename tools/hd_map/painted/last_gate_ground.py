"""The ground of the last gate, by the brush of ground.py (which see) on the moor's grass: trodden earth between the walls, a paved court,
streets of setts, mud before the gates, furrows. python3.13 tools/hd_map/painted/last_gate_ground.py [open] [00 01 ..] -> art3d/hd/painted_gate/.
Plan: last_gate_plan.py. What breaks in a run is laid over this by view/hd_painted/gate.gd."""
import functools
import math
import os

import numpy as np

os.environ.setdefault("LAND", "last_gate")
import ground as G
from ground import col, mix, step
import drawn as D

EARTH, EARTHLIT, EARTHDEEP = col("#857459"), col("#9c8a6a"), col("#655843")
MUD, PUDDLE, BEDDING = col("#5d5142"), col("#56696a"), col("#777263")
SOIL, SOILLIT = col("#7d6749"), col("#ab9166")


def box_in(c, x0, y0, x1, y1):
    """Metres inside a box, less than 0 outside."""
    return np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y))


def line_to(c, pts):
    best = np.full(c.x.shape, 99.0)
    for a, b in zip(pts, pts[1:]):
        d = np.array(b, float) - a
        t = np.clip(((c.x - a[0]) * d[0] + (c.y - a[1]) * d[1]) / (d @ d), 0, 1)
        best = np.minimum(best, np.hypot(c.x - a[0] - t * d[0], c.y - a[1] - t * d[1]))
    return best


plain = G.shapes


def shapes(c):
    seen, sun, f = plain(c)
    P = G.PLAN
    g, n1, n2, n3 = f["base"].copy(), c.noise(7.5, 81), c.noise(3.2, 82), c.noise(1.1, 83)
    dry = step(0.9, 1.5, f["near"])  # not in the water
    # between the walls: earth where feet go, grass left in the corners
    town = box_in(c, *P["town"])
    worn = step(7.0, 1.0, line_to(c, P["ring"]) + (n2 - 0.5) * 5)
    for q in P["streets"]:
        worn = np.maximum(worn, step(6.5, 2.0, line_to(c, q["line"]) + (n2 - 0.5) * 3))
    worn = np.maximum(worn, step(5.5, 2.5, -box_in(c, *P["inner"]) + (n2 - 0.5) * 3) * (box_in(c, *P["inner"]) < 1))
    for x0, y0, x1, y1, ring in P["fort"]["walls"]:  # beaten along the inside of the walls
        worn = np.maximum(worn, step(3.4, 1.2, -box_in(c, x0, y0, x1, y1) + (n3 - 0.5) * 1.2) * 0.8)
    for x, y, *_ in P["fort"]["guns"]:
        worn = np.maximum(worn, step(5.0, 2.0, np.hypot(c.x - x, c.y - y) + (n2 - 0.5) * 2))
    bare = step(0.30, 0.62, worn + (n2 - 0.5) * 0.55 + (n3 - 0.5) * 0.25) * step(-0.3, 0.8, town + (n3 - 0.5)) * dry
    e = mix(mix(np.broadcast_to(EARTH, g.shape), EARTHLIT, step(0.50, 0.72, n1) * 0.8), EARTHDEEP, step(0.44, 0.26, n2) * 0.55)
    e = mix(e, EARTHDEEP, step(0.60, 0.72, n3) * 0.25)
    u, v = c.x * 0.8 + c.y * 0.6, -c.x * 0.6 + c.y * 0.8  # straw and chaff trodden in, in drifts
    chaff = step(0.66, 0.74, c.noise(1.0, 87, 2, u / 0.9, v / 0.16)) * step(0.50, 0.70, c.noise(5.0, 88))
    e = mix(e, D.STRAW * 0.92, chaff * 0.6)
    step_ = step(0.20, 0.10, np.hypot((u * 1.9 + np.floor(v * 1.3) * 0.37) % 1 - 0.5, ((v * 1.3) % 1 - 0.5) * 0.8)) * step(0.52, 0.66, c.noise(4.0, 89))  # where boots went
    e = mix(e, EARTHDEEP * 0.94, step_ * 0.35)
    g = mix(g, e, bare * 0.94)
    half = step(0.05, 0.35, bare) * step(0.95, 0.6, bare)
    g = mix(g, EARTHDEEP * 0.95, half * 0.35)
    # before the gates: mud that armies made, ruts through it, water in them
    trod = np.zeros_like(c.x)
    for x, y, q in P["trampled"]:
        trod = np.maximum(trod, step(q, q * 0.45, np.hypot(c.x - x, c.y - y) + (n1 - 0.5) * 5 + (n2 - 0.5) * 2.5))
    trod *= step(0.3, -0.3, town)
    m = mix(mix(np.broadcast_to(EARTH, g.shape), MUD, step(0.48, 0.72, n2) * 0.75), EARTHLIT * 0.95, step(0.62, 0.78, n1) * 0.6)
    g = mix(g, m, trod * 0.9)
    wet = step(0.69, 0.73, n2 * 0.6 + n3 * 0.4) * step(0.5, 0.9, trod)
    g = mix(g, MUD * 0.8, step(0.64, 0.70, n2 * 0.6 + n3 * 0.4) * step(0.5, 0.9, trod) * 0.7)
    g = mix(g, PUDDLE, wet * 0.85)
    for q in P["roads"][:3]:  # the ruts of carts
        d = line_to(c, D.round_corners(q["line"]).tolist()) + (c.noise(5.0, 84) - 0.5) * 0.9
        for at, seed in ((0.55, 85), (1.35, 86)):
            rut = step(0.20, 0.07, np.abs(d - at)) * step(0.34, 0.50, c.noise(3.0, seed))
            g = mix(g, MUD * 0.86, rut * 0.55 * step(0.2, -0.3, f["way"]))
            g = mix(g, EARTHLIT, step(0.12, 0.05, np.abs(d - at - 0.24)) * step(0.34, 0.50, c.noise(3.0, seed)) * 0.35 * step(0.2, -0.3, f["way"]))
    # fields, a dark border of weeds round them
    field = np.zeros_like(c.x)
    for x0, y0, x1, y1, corn in P["furrows"]:
        k = box_in(c, x0, y0, x1, y1) + (n3 - 0.5) * 0.9
        inside = step(-0.2, 0.5, k) * step(0.0, -0.6, f["rock"])
        wave = np.cos((c.y - y0 - 0.72 + (n2 - 0.5) * 0.25) * 2 * math.pi / 0.64)
        s = mix(mix(np.broadcast_to(SOIL, g.shape), SOILLIT, step(0.0, 0.9, wave) * 0.75), SOIL * 0.72, step(-0.3, -1.0, wave) * 0.6)
        if corn:  # wheat as the brush has it: rows of gold, what stands on them is `low_wheat`
            gold = mix(mix(np.broadcast_to(col("#c79f47"), g.shape), col("#ecd07c"), step(-0.1, 0.9, wave + (n3 - 0.5) * 1.2)), col("#8d7038"), step(-0.45, -1.0, wave) * 0.8)
            s = mix(s, gold, 0.92 * step(0.2, 0.9, k))
        g = mix(g, s, inside * 0.95)
        field = np.maximum(field, inside)
    # the inner court: what shows between its flags
    court = step(-0.4, 0.6, box_in(c, *P["inner"]) + (n3 - 0.5) * 0.6)
    g = mix(g, mix(np.broadcast_to(BEDDING, g.shape), D.MOSS * 0.9, step(0.55, 0.75, n2) * 0.6), court * 0.95)
    foot = np.zeros_like(c.x)  # damp and dark where stone stands on it
    for x0, y0, x1, y1, *_ in P["fort"]["walls"] + [[x - q / 2, y - q / 2, x + q / 2, y + q / 2] for x, y, q, *_ in P["fort"]["towers"] + [P["fort"]["keep"]]]:
        foot = np.maximum(foot, step(0.9, 0.0, -box_in(c, x0, y0, x1, y1)))
    g *= 1 - foot[..., None] * np.array([0.30, 0.26, 0.20])
    own = np.maximum(np.maximum(bare, trod * 0.95), np.maximum(field, court))
    f["base"] = g
    f["trod"] = np.maximum(f["trod"], step(0.35, 0.6, own))
    f["way"] = np.where(own > 0.5, np.minimum(f["way"], -1.0), f["way"])
    f["rutted"] = trod
    seen = mix(seen, g * f["light"], own)
    return seen, sun, f


G.shapes = shapes


def on_any(P, x, y):
    at = np.array([x]), np.array([y])
    return D.off_road(*at, P["streets"])[0] < 0.7 or D.in_floor(P["floors"], x, y, 0.5)


theirs = D.stones


@functools.lru_cache(None)
def stones(of):
    """Those of every land, and the town's: streets of setts, the court's flags, a border round the keep."""
    P, out, r = G.PLAN, list(theirs(of)), np.random.default_rng(91)
    import scipy.ndimage as nd
    free = nd.distance_transform_edt(G.CELLS > 0)

    def put(p, tone, what=""):
        x, y = p.mean(0)
        if 0 <= x < 128 and 0 <= y < 128 and free[int(y), int(x)] > 0.4:
            out.append((p, tone * r.uniform(0.90, 1.10) * np.array([1 + r.normal(0, 0.02), 1, 1 - r.normal(0, 0.02)]), what, len(out)))
    spots = []
    whole = {**P, "paving": [[64, 64, 900, 1.08]]}
    D.setts(put, r, P["streets"], [], whole)
    D.setts(put, r, [{"wide": 1.5, "line": P["ring"]}], [], {**P, "paving": [[64, 64, 900, 0.44]]})  # an older street, most of it under the earth
    for q in P["streets"]:  # kerbs
        (ax, ay), (bx, by) = q["line"][0], q["line"][-1]
        long = math.hypot(bx - ax, by - ay)
        t = np.array([bx - ax, by - ay]) / long
        n = np.array([-t[1], t[0]])
        for side in (-1, 1):
            s = 0.0
            while s < long - 0.5:
                l = r.uniform(0.7, 1.25)
                if r.random() > 0.05:
                    a, b, u, v = np.array([ax, ay]) + t * s, np.array([ax, ay]) + t * (s + l), n * side * (q["wide"] + 0.02), n * side * (q["wide"] + 0.36)
                    put(np.array([a + u, b + u, b + v, a + v]), D.PALE * 0.96)
                s += l
    for _ in range(1500):  # single stones trodden into the earth
        x, y = r.uniform(33, 95), r.uniform(43, 102)
        if 49 < x < 79 and 59 < y < 90 or D.soft(x, y, 4.5, 99)[0] < 0.60 or on_any(P, x, y) or any(abs(x - a) < 0.9 and abs(y - b) < 0.9 for a, b in spots):
            continue
        spots.append((x, y))
        q = r.choice((0.16, 0.24, 0.36))
        m = int(r.integers(5, 8))
        a = r.uniform(0, 6.28) + (np.arange(m) + r.uniform(-0.2, 0.2, m)) / m * 2 * math.pi
        put(np.stack([x + np.cos(a) * q, y + np.sin(a) * q * 0.86], 1), D.STONE[r.integers(0, len(D.STONE))] * 0.95, "sunk")
    x0, y0, x1, y1 = P["inner"]
    kx, ky, side = P["fort"]["keep"]
    k = side / 2 + 0.25
    sq = P["squares"]
    inside = lambda x, y, more: abs(x - kx) < k + more and abs(y - ky) < k + more or any(abs(x - a) < h + more and abs(y - b) < h + more for a, b, h, *_ in sq)
    on_street = lambda x, y: any(D.off_road(np.array([x]), np.array([y]), [q])[0] < 0.05 for q in P["streets"])
    for i in range(4):  # light and dark by turns round the keep
        n = round(2 * k / 0.72)
        for j in range(n + 1):
            a = -k + (2 * k + 0.62) * j / (n + 1) - 0.0
            b = a + (2 * k + 0.62) / (n + 1)
            box = [(a, -k - 0.62, b, -k), (k, a, k + 0.62, b), (-b, k, -a, k + 0.62), (-k - 0.62, -b, -k, -a)][i]
            u0, v0, u1, v1 = box
            p = np.array([(kx + u0, ky + v0), (kx + u1, ky + v0), (kx + u1, ky + v1), (kx + u0, ky + v1)])
            if not any(abs(p.mean(0)[0] - a_) < h and abs(p.mean(0)[1] - b_) < h for a_, b_, h, *_ in sq):
                put(p, D.DARK if j % 2 else D.PALE, "" if j % 2 else "carved")
    y = y0
    while y < y1 - 0.1:
        h = min(float(r.choice((0.72, 0.95, 1.25))), y1 - y)
        x = x0 - r.uniform(0, 0.6)
        while x < x1 - 0.1:
            l = h * r.uniform(1.0, 1.8)
            a, b = max(x, x0), min(x + l, x1)
            m, q = (a + b) / 2, y + h / 2
            x += l
            if b - a < 0.35 or inside(m, q, 0.62 + 0.25) or on_street(m, q):
                continue
            if D.soft(m, q, 3.4, 98)[0] * 0.75 + r.random() * 0.25 < 0.09:
                continue
            put(np.array([(a, y), (b, y), (b, y + h), (a, y + h)]), D.STONE[r.integers(0, len(D.STONE))], "carved" if r.random() < 0.012 else "")
        y += h
    return out


D.stones = stones


if __name__ == "__main__":
    G.main(__file__)
