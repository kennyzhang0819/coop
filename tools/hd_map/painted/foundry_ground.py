"""The ground of the painted foundry, by the brush of ground.py (which see): calm iron floors above, trodden cinders below, late evening.
python3.13 tools/hd_map/painted/foundry_ground.py [open] [00 01 ..] -> art3d/hd/painted_foundry/. Plan: foundry_plan.py."""
import json
import os

import numpy as np
from scipy import ndimage as nd

import ground as G
from ground import col, mix, step

G.OUT = os.path.join(G.ROOT, "art3d", "hd", "painted_foundry")
G.PLAN = json.load(open(os.path.join(G.ROOT, "data", "land", "painted", "foundry.json")))
MAP = json.load(open(os.path.join(G.ROOT, "data", "maps", "foundry.json")))
G.CELLS = np.array([[int(c) for c in r] for r in MAP["rows"]])
G.SCENERY = MAP["scenery"]
CINDER, LIT, DEEP = col("#887c84"), col("#a29492"), col("#6c6478")
IRON, IRONLIT, SEAM = col("#828da6"), col("#9da8bd"), col("#4d5470")
WORN, BRASS, ROCK = col("#b5b4bc"), col("#c79a55"), col("#585d7c")
MOLTEN = [col(q) for q in ("#ffe08a", "#ff9d36", "#d9502a")]
G.SHADE = np.array([0.50, 0.55, 0.82])
own_ = lambda p, q: (lambda s: s - np.floor(s))(np.sin(p * 12.9898 + q * 78.233) * 43758.5453)


def plates(x, y, w, h, n3):
    """Iron in large plates: how near a seam, each plate's own number, and its four rivets."""
    q = y / h
    p = x / w + 0.5 * (np.floor(q) % 2)
    fp, fq = (p - np.floor(p) - 0.5) * w, (q - np.floor(q) - 0.5) * h
    seam = np.maximum(np.abs(fp) - w / 2, np.abs(fq) - h / 2)
    rivet = np.hypot(np.abs(fp) - w / 2 + 0.22, np.abs(fq) - h / 2 + 0.22)
    return seam + (n3 - 0.5) * 0.03, own_(np.floor(p), np.floor(q)), rivet


def shapes(c):
    walk = G.CELLS > 0
    low, high, ramp, rail = (G.CELLS == 1) | (G.CELLS == 4), G.CELLS == 2, G.CELLS == 3, G.CELLS == 4
    gone = np.zeros_like(walk)
    for x0, y0, x1, y1 in G.PLAN["sunk"]:
        gone[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] |= ~walk[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    for x0, y0, x1, y1, *_ in G.PLAN.get("flats", []):
        walk = walk.copy()
        walk[int(max(0, y0)):int(y1), int(max(0, x0)):int(x1)] |= ~gone[int(max(0, y0)):int(y1), int(max(0, x0)):int(x1)]
    up = c.field(high | ramp, 0.6) + 0.5
    rock, void = c.field(~walk & ~gone, 0.9), c.field(gone, 0.5)
    way, ang = G.road(c, G.PLAN["roads"])
    n1, n2, n3 = c.noise(11, 1), c.noise(4.5, 2), c.noise(2.0, 3)
    way = way + (n2 - 0.5) * 1.6 + (n3 - 0.5) * 0.5
    worn = step(0.8, -1.2, way)
    full = np.ones(c.x.shape + (3,))
    g = mix(mix(CINDER * full, LIT, step(0.50, 0.72, n1) * 0.7), DEEP, step(0.45, 0.26, n1) * 0.7)
    g = mix(g, WORN * 0.97, worn * 0.55)
    # islands of old plates in the cinders, by the ways
    seam, own, rivet = plates(c.x, c.y, 3.2, 2.4, n3)
    sheet = mix(mix(IRON * full * (0.94 + 0.11 * own)[..., None], IRONLIT, step(0.5, 0.75, n1) * 0.5), WORN, worn * 0.45)
    sheet = mix(sheet, IRONLIT * 1.06, step(-0.16, -0.10, seam) * 0.45)
    sheet = mix(sheet, SEAM, step(-0.065, -0.035, seam) * 0.85)
    sheet = mix(sheet, SEAM * 1.1, step(0.085, 0.055, rivet) * 0.7)
    old = step(0.60, 0.68, c.noise(9.0, 71) * 0.75 + own * 0.25) * step(-0.2, 0.3, -rock)
    for x0, y0, x1, y1 in G.PLAN["decks"]:  # bridges are iron from edge to edge
        old = np.maximum(old, step(-0.1, 0.1, np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y))))
    crisp = old * (up < 0)
    g = mix(g, sheet * 0.96, crisp)
    on_high = step(-0.02, 0.02, up)
    g = mix(g, sheet, on_high)
    crisp = np.maximum(crisp, on_high)
    # ramps: treads across the way one walks, a brass line along each side
    slope = c.field(ramp, 0.0)
    for x0, y0, x1, y1, along in G.PLAN["ramps"]:
        inside = step(-0.06, 0.06, np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y)))
        t, s = ((c.y - y0), np.minimum(c.x - x0, x1 - c.x)) if along == "y" else ((c.x - x0), np.minimum(c.y - y0, y1 - c.y))
        f = (t / 0.92) % 1
        tread = mix(mix(IRON * full * 1.02, WORN, worn * 0.4 + 0.15), IRONLIT * 1.10, step(0.70, 0.78, f) * step(0.90, 0.84, f) * 0.8)
        tread = mix(tread, SEAM, step(0.89, 0.94, f) * 0.85)
        tread = mix(tread, BRASS, step(0.16, 0.20, s) * step(0.42, 0.38, s) * 0.9)
        g = mix(g, tread, inside)
        crisp = np.maximum(crisp, inside)
    for y0, y1 in G.PLAN["rails"]:  # sleepers and two rails that shine
        v = c.y - y0
        wide = y1 - y0
        bed = step(0.0, 0.25, np.minimum(v, wide - v) + (n3 - 0.5) * 0.3)
        tie = step(0.44, 0.40, np.abs((c.x / 1.05) % 1 - 0.5) * 1.05 + 0.08) * step(0.22, 0.28, np.minimum(v, wide - v))
        r_ = mix(DEEP * 0.88 * full, col("#84695f"), tie)
        for at in (wide / 2 - 0.72, wide / 2 + 0.72):
            d = np.abs(v - at)
            r_ = mix(r_, col("#3f4260"), step(0.20, 0.15, d) * 0.9)
            r_ = mix(r_, col("#c9d3e6"), step(0.085, 0.055, d))
        g = mix(g, r_, bed)
        crisp = np.maximum(crisp, bed)
    foot = step(1.6, 0.1, -rock + (n2 - 0.5) * 1.2) * (up < 0)
    g = mix(g, DEEP * 0.9, foot * 0.6)
    g = mix(g, mix(ROCK * full, ROCK * 0.82, step(0.45, 0.60, n2)), step(-0.1, 0.35, rock))
    shade, dark, contact, pool = G.cast(c, up, n2, n3)
    shade = shade * (0.45 + 0.55 * step(0.43, 0.60, shade))
    shade = np.clip(np.maximum(shade * 0.92, contact), 0, 1) * (1 - 0.4 * step(0.0, 0.4, rock)) * step(0.3, -0.1, void)
    low_end = np.zeros_like(walk)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        low_end |= low & np.roll(ramp, (dy, dx), (0, 1))
    falls = step(-0.6, -2.4, c.field(low_end, 0.6))
    deep = step(1.3, 0.1, -up) * step(0.05, -0.1, up) * falls
    shade = np.maximum(shade * falls, deep * 0.5)
    shaded = g * mix(full, G.SHADE, shade)
    molten = np.zeros_like(rock)
    for q in G.PLAN.get("molten", []):  # gutters in the floor with iron lips, plates across them where one walks
        d, run = G.road(c, [{"wide": q["wide"], "line": q["line"]}])
        u = c.x * np.cos(run) + c.y * np.sin(run)
        over = step(0.42, 0.36, np.abs((u / q.get("every", 3.0)) % 1 - 0.5) * q.get("every", 3.0) / q.get("plate", 1.5))
        lip = step(0.36, 0.30, d) * step(-0.02, 0.04, d)
        heat = mix(mix(MOLTEN[2] * full, MOLTEN[1], step(-0.02, -0.16, d + (n3 - 0.5) * 0.12)), MOLTEN[0], step(-0.16, -0.30, d + (c.noise(1.2, 72) - 0.5) * 0.35))
        flow = step(0.03, -0.03, d) * (1 - over)
        shaded = shaded + MOLTEN[1] * (step(1.9, 0.0, d) * 0.30 * (1 - flow))[..., None]
        shaded = mix(shaded, SEAM * 0.9, lip * 0.9)
        shaded = mix(shaded, mix(IRON * full, IRONLIT, step(-0.2, 0.3, d)) * 0.95, step(0.34, 0.28, d) * over)
        shaded = mix(shaded, heat, flow)
        crisp, molten = np.maximum(crisp, step(0.5, 0.3, d)), np.maximum(molten, step(1.9, 0.0, d))
    for x0, y0, q in G.PLAN.get("glow", []):
        shaded = shaded + col("#ff9a44") * (step(q, 0.3, np.hypot(c.x - x0, (c.y - y0) * 1.1) + (n3 - 0.5) * 0.5) * 0.24)[..., None]
    sun = np.maximum(1 - np.maximum(shade, deep * 0.6), molten * 0.9)
    lie = np.where(worn > 0.5, ang, 0.3 + (n1 - 0.5) * 1.2)
    c.crisp = 0.35 + 0.53 * crisp
    return shaded, sun, {"way": way, "near": np.full(c.x.shape, 9.0), "rock": rock, "up": up, "shade": shade, "n1": n1, "on_way": worn, "lie": lie}


def details(c, img, way, near, rock, up, shade, n1):
    img[:] = mix(img, c.guide, c.crisp)


G.shapes, G.details = shapes, details
if __name__ == "__main__":
    os.makedirs(G.OUT, exist_ok=True)
    G.main(__file__)
