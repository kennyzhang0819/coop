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
CINDER, LIT, DEEP = col("#75594f"), col("#8f7263"), col("#5c4552")
IRON, GREEN, IRONLIT, SEAM = col("#a2998a"), col("#8b9c8f"), col("#bdb4a2"), col("#5d5a58")
WORN, COPPER, COPPERLIT, ROCK = col("#c4b8a2"), col("#9a7259"), col("#c29a7a"), col("#56606f")
MARK, SOOT = col("#d9c8a4"), np.array([0.60, 0.58, 0.60])
MOLTEN = [col(q) for q in ("#ffe08a", "#ff9d36", "#d9502a")]
G.SHADE = np.array([0.44, 0.60, 0.72])
G.CAMPS = {"bull": "#806655", "hexer": "#4f4c3e", "brothers": "#8d8579", "ring": "#5f4b42", "lair": "#a08a70", "crack": "#625c58"}
own_ = lambda p, q: (lambda s: s - np.floor(s))(np.sin(p * 12.9898 + q * 78.233) * 43758.5453)
CUTS = np.array([(1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (2, 1), (4, 3), (1, 1)])


def plates(x, y, n3):
    """Iron laid in fields, each cut its own way, from one great sheet to twelve small: how near a seam, each plate's number, its
    rivets, how large it is, and where its field has its middle."""
    wide, high = 7.2, 5.4
    row = np.floor(y / high)
    u = x / wide + 0.37 * (row % 3)
    f = own_(np.floor(u), row)
    nx, ny = (CUTS[(f * 7.999).astype(int)][..., k] for k in (0, 1))
    w, h = wide / nx, high / ny
    p, q = (u - np.floor(u)) * nx, (y / high - row) * ny
    fp, fq = (p - np.floor(p) - 0.5) * w, (q - np.floor(q) - 0.5) * h
    seam = np.maximum(np.abs(fp) - w / 2, np.abs(fq) - h / 2)
    rivet = np.hypot(np.abs(fp) - w / 2 + 0.24, np.abs(fq) - h / 2 + 0.24)
    return seam + (n3 - 0.5) * 0.04, own_(np.floor(u) * 7 + np.floor(p), row * 5 + np.floor(q) + 0.5), rivet, w * h, (np.floor(u) + 0.5 - 0.37 * (row % 3)) * wide, (row + 0.5) * high


def shapes(c):
    walk = G.CELLS > 0
    low, high, ramp, rail = (G.CELLS == 1) | (G.CELLS == 4), G.CELLS == 2, G.CELLS == 3, G.CELLS == 4
    gone = np.zeros_like(walk)
    for x0, y0, x1, y1 in G.PLAN["built_on"]:  # floor up to what stands there
        walk = walk.copy()
        walk[y0:y1, x0:x1] = True
        if (G.CELLS[y0:y1, x0:x1] == 2).any():
            high[y0:y1, x0:x1] = True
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
    seam, own, rivet, size, mx, my = plates(c.x, c.y, n3)
    sheet = mix(mix(IRON * full, GREEN, step(0.50, 0.66, c.noise(13, 73)) * 0.75), IRONLIT, step(0.52, 0.72, n1) * 0.6)
    sheet = mix(sheet * (0.96 + 0.08 * own)[..., None], WORN, worn * 0.5)
    seen = step(0.30, 0.55, c.noise(8.0, 74) + np.where(size > 30, 0.0, 0.10)) * (1 - worn * 0.5)  # elsewhere dust has filled the seams
    sheet = mix(sheet, IRONLIT * 1.05, step(-0.18, -0.10, seam) * 0.40 * seen)
    sheet = mix(sheet, SEAM, step(-0.075, -0.035, seam) * 0.80 * seen)
    sheet = mix(sheet, SEAM * 1.1, step(0.085, 0.055, rivet) * 0.6 * seen)
    gone_ = ((own > 0.985) & (size < 9)).astype(float)  # a plate that is missing, one that sank
    sheet = mix(sheet, mix(DEEP * full, CINDER, n3) * mix(full, np.array([0.55, 0.60, 0.68]), step(-0.45, -0.05, seam) * 0.8), gone_ * step(-0.03, -0.07, seam))
    sank = ((own < 0.03) & (size < 20)).astype(float)
    sheet = sheet * mix(full, np.array([0.80, 0.84, 0.88]), sank * (0.6 + 0.4 * step(-0.5, -0.1, seam)))
    lies = c.noise(25, 71) * 0.85 + n2 * 0.15 + 0.10 * worn - 0.52  # where old floor lies open, in few large fields
    drift = (c.noise(2.6, 77) - 0.5) * 0.16 + (n3 - 0.5) * 0.05  # cinders blown over its rim
    old = step(-0.015, 0.035, lies + drift) * step(-0.2, 0.3, -rock)
    c.lies, c.drift, c.open = lies, drift, step(-0.4, -0.8, rock) * (up < -1.2) * step(-0.4, -0.8, void)
    crisp = old * (up < 0)
    for x0, y0 in G.PLAN["grates"]:  # steam comes out of these
        u_, v_ = np.abs(c.x - x0), np.abs(c.y - y0)
        grate = mix(SEAM * 0.75 * full, IRONLIT, step(0.20, 0.27, np.abs(((c.x - x0) / 0.36) % 1 - 0.5)))
        grate = mix(grate, IRON * 1.05, step(0.78, 0.82, np.maximum(u_, v_)))
        c.grates = np.maximum(getattr(c, "grates", 0), step(1.0, 0.96, np.maximum(u_, v_)))
        sheet = mix(sheet, grate, step(1.0, 0.96, np.maximum(u_, v_)))
        old = np.maximum(old, step(1.0, 0.96, np.maximum(u_, v_)))
    crisp = old * (up < 0)
    g = mix(g, sheet * 0.96, crisp)
    on_high = step(-0.02, 0.02, up)
    g = mix(g, sheet, on_high)
    crisp = np.maximum(crisp, on_high)
    # ramps: treads across the way one walks, a brass line along each side
    marks = np.zeros_like(rock)
    for q in G.PLAN["ramps"]:  # another metal; its treads lie across the way down, however it slants
        x0, y0, x1, y1 = q["box"]
        if x1 < c.x.min() - 4 or x0 > c.x.max() + 4 or y1 < c.y.min() - 4 or y0 > c.y.max() + 4:
            continue
        mine = np.zeros_like(walk)
        for y, a, b in q["rows"]:
            mine[y, a:b] = True
        s = c.field(mine, 0.25 if 0 in q["up"] else 1.0)
        inside = step(-0.10, 0.02, s)
        t = (c.x - q["foot"][0]) * q["up"][0] + (c.y - q["foot"][1]) * q["up"][1]
        f = (t / 0.92) % 1
        tread = mix(mix(COPPER * full * (0.95 + 0.10 * own_(np.floor(t / 0.92), 3.0))[..., None], COPPERLIT, worn * 0.35), COPPERLIT * 1.06, step(0.24, 0.16, f) * step(0.02, 0.08, f) * 0.8)
        tread = mix(tread, col("#5c4750"), step(0.06, 0.02, f) * 0.9 + step(0.96, 0.99, f) * 0.9)
        tread = mix(tread, IRONLIT, step(0.12, 0.18, s) * step(0.46, 0.40, s) * 0.85)
        g = mix(g, tread, inside)
        crisp = np.maximum(crisp, inside)
        v = (c.x - q["foot"][0]) * q["up"][1] - (c.y - q["foot"][1]) * q["up"][0]
        for at, in_ in ((-1.0, low), (q["long"] + 1.0, high)):  # a worn hazard band at its foot and head
            band = step(0.62, 0.52, np.abs(t - at)) * step(q["wide"] / 2 + 0.1, q["wide"] / 2 - 0.1, np.abs(v))
            marks = np.maximum(marks, band * step(0.47, 0.53, ((v + t) / 1.7) % 1) * step(1.0, 0.94, ((v + t) / 1.7) % 1))
    for x0, y0, r0, w in G.PLAN["rings"]:
        marks = np.maximum(marks, step(w / 2 + 0.04, w / 2 - 0.04, np.abs(np.hypot(c.x - x0, c.y - y0) - r0)))
    marks = marks * step(0.26, 0.42, c.noise(1.6, 75) * 0.6 + n3 * 0.4) * step(0.1, -0.1, rock)
    g = mix(g, MARK, marks * 0.85)
    drag, _ = G.road(c, G.PLAN["drags"])  # where ladles and ingots were drawn over the floor
    g = g * mix(full, np.array([0.80, 0.80, 0.82]), step(0.1, -0.2, drag + (n2 - 0.5) * 0.9) * (0.4 + 0.6 * step(0.40, 0.60, c.noise(0.9, 76))) * 0.8)
    g = g * mix(full, SOOT, step(3.2, 0.2, np.abs(up) + (n2 - 0.5) * 3.0) * np.where(up < 0, 0.75, 0.40))  # soot toward the walls
    for y0, y1 in G.PLAN["rails"]:  # sleepers and two rails that shine
        v = c.y - y0
        wide = y1 - y0
        bed = step(0.0, 0.25, np.minimum(v, wide - v) + (n3 - 0.5) * 0.3)
        tie = step(0.44, 0.40, np.abs((c.x / 1.05) % 1 - 0.5) * 1.05 + 0.08) * step(0.22, 0.28, np.minimum(v, wide - v))
        r_ = mix(DEEP * 0.88 * full, col("#8a6a58"), tie)
        for at in (wide / 2 - 0.72, wide / 2 + 0.72):
            d = np.abs(v - at)
            r_ = mix(r_, col("#41414a"), step(0.20, 0.15, d) * 0.9)
            r_ = mix(r_, col("#d5d6d2"), step(0.085, 0.055, d))
        g = mix(g, r_, bed)
        crisp = np.maximum(crisp, bed)
    for x0, y0, x1, y1 in G.PLAN["decks"]:  # bridges: the metal of the ramps, in long planks
        inside = step(-0.1, 0.1, np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y)))
        f, k = (c.y / 1.5) % 1, np.floor(c.y / 1.5)
        plank = mix(mix(COPPER * full * (0.94 + 0.12 * own_(k, 1.0))[..., None], COPPERLIT, worn * 0.45), col("#5c4750"), step(0.05, 0.02, np.abs(f - 0.5) * -1 + 0.5) * 0.85)
        s = np.minimum(c.x - x0, x1 - c.x)
        plank = mix(plank, IRON, step(0.95, 0.85, s) * 0.9)
        plank = mix(plank, SEAM, step(0.06, 0.02, np.abs(s - 0.95)) * 0.9)
        g = mix(g, plank, inside)
        bed = inside
        crisp = np.maximum(crisp, bed)
    for y0, y1 in G.PLAN["rails"]:
        c.open = c.open * step(1.4, 1.8, np.abs(c.y - (y0 + y1) / 2) - (y1 - y0) / 2)
    for x0, y0, x1, y1 in G.PLAN["decks"]:
        c.open = c.open * (1 - step(-1.5, -1.2, np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y))))
    for x0, y0, x1, y1 in G.PLAN["built_on"]:
        c.open = c.open * (1 - step(-1.5, -1.2, np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y))))
    foot = step(1.6, 0.1, -rock + (n2 - 0.5) * 1.2) * (up < 0)
    g = mix(g, DEEP * 0.9, foot * 0.6)
    g = mix(g, mix(ROCK * full, ROCK * 0.82, step(0.45, 0.60, n2)), step(-0.1, 0.35, rock))
    g = G.camps(c, g, rock, n2, n3)
    for _, x0, y0 in G.PLAN["camps"]:  # the brush shows where the floor is gone
        crisp = crisp * (1 - 0.8 * step(4.2, 3.2, np.hypot((c.x - x0) / 1.1, (c.y - y0) / 0.9) + (n2 - 0.5) * 1.5))
    for x0, y0, r0 in G.PLAN["blight"]:  # where it has settled: the floor sickly pale and violet, feelers under it like veins
        d = np.hypot(c.x - x0, (c.y - y0) * 1.1) + (n2 - 0.5) * 5.0 + (n3 - 0.5) * 1.5
        k = step(r0, r0 - 2.5, d) * step(0.1, -0.3, rock) * step(0.1, -0.3, void)
        sick = mix(mix(col("#87748a") * full, col("#a08ca4"), step(0.48, 0.70, n1 * 0.5 + n2 * 0.5)), col("#6a5876"), step(0.44, 0.30, n2))
        g = mix(g, sick, k * 0.88)
        vein = np.minimum(np.abs(c.noise(5.0, 81, 2) - 0.5), np.abs(c.noise(3.1, 82, 2) - 0.5) * 1.4)
        g = mix(g, col("#5b4570"), step(0.045, 0.020, vein) * k * 0.75)
        g = mix(g, col("#b08ad8"), step(0.016, 0.006, vein) * k * 0.80)
        g = mix(g, col("#594668"), step(0.9, 0.2, np.abs(d - r0 + 1.2)) * 0.35 * step(0.1, -0.3, rock))
        crisp = crisp * (1 - 0.75 * k)
    shade, dark, contact, pool = G.cast(c, up, n2, n3)
    shade = shade * (0.45 + 0.55 * step(0.43, 0.60, shade))
    shade = np.clip(np.maximum(shade * 0.92, contact), 0, 1) * (1 - 0.4 * step(0.0, 0.4, rock)) * step(0.3, -0.1, void)
    sx, sy = G.PLAN["shade"]
    for x0, y0, x1, y1, h in G.PLAN["blocks"]:  # what stands on the floor throws its shade, and darkens it where it stands
        if x1 + h < c.x.min() or x0 > c.x.max() or y1 < c.y.min() or y0 - h > c.y.max():
            continue
        for i in range(9):
            k = h * i / 8
            shade = np.maximum(shade, step(-0.15, 0.12, np.minimum(np.minimum(c.x - x0 - sx * k, x1 + sx * k - c.x), np.minimum(c.y - y0 - sy * k, y1 + sy * k - c.y)) + (n3 - 0.5) * 0.2) * 0.95)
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
    """Loose plates at the rim of the old floors: askew, half buried."""
    img[:] = mix(img, c.guide, c.crisp)
    at = lambda f, x, y: f[min(c.h - 1, max(0, int((y - c.y0) * c.ppm))), min(c.w - 1, max(0, int((x - c.x0) * c.ppm)))]
    for bx, by, i in [(bx, by, i) for bx, by in c.patches() for i in range(7)]:
        r = np.random.default_rng((bx + 1000, by + 1000, i, 5))
        x, y = (bx + r.random()) * 4, (by + r.random()) * 4
        if not (c.x0 - 2 < x < c.x0 + c.w / c.ppm + 2 and c.y0 - 2 < y < c.y0 + c.h / c.ppm + 2):
            continue
        l = at(c.lies, x, y)
        if not -0.075 < l < 0.03 or at(c.open, x, y) < 0.5 or r.random() > 0.45:
            continue
        w, h, turn = r.uniform(0.9, 2.1), r.uniform(0.7, 1.4), r.normal(0, 0.30) + (1.571 if r.random() < 0.3 else 0)
        tone = (IRON if r.random() < 0.6 else GREEN) * r.uniform(0.92, 1.06)
        cut = r.uniform(0.0, 0.5)
        m = int(c.ppm * 2.0)
        px, py = int((x - c.x0) * c.ppm), int((y - c.y0) * c.ppm)
        a0, a1, b0, b1 = max(0, py - m), min(c.h, py + m), max(0, px - m), min(c.w, px + m)
        if a1 <= a0 or b1 <= b0:
            continue
        u, v = c.x[a0:a1, b0:b1] - x, c.y[a0:a1, b0:b1] - y
        box = lambda u, v: (lambda p, q: np.maximum(np.maximum(np.abs(p) - w / 2, np.abs(q) - h / 2), (p / w + q / h - 1 + cut) * 0.7))(u * np.cos(turn) + v * np.sin(turn), -u * np.sin(turn) + v * np.cos(turn))
        d = box(u, v)
        bury = step(-0.02, 0.05, c.drift[a0:a1, b0:b1] + 0.03 + 0.05 * (d < -0.25))  # cinders lie over part of it
        here = img[a0:a1, b0:b1]
        k = mix(np.ones(3), G.SHADE, at(shade, x, y)).reshape(3)
        here[:] = here * mix(np.ones(d.shape + (3,)), np.array([0.62, 0.64, 0.70]), step(0.10, -0.06, box(u - 0.10, v + 0.05)) * bury)
        face = mix(tone * k * np.ones(d.shape + (3,)), IRONLIT * 1.06 * k, step(-0.10, -0.04, d) * step(0.05, -0.05, u + v))
        face = mix(face, SEAM * k, step(-0.035, -0.01, d) * 0.8)
        here[:] = mix(here, face, step(0.01, -0.02, d) * bury)


G.shapes, G.details = shapes, details
if __name__ == "__main__":
    os.makedirs(G.OUT, exist_ok=True)
    G.main(__file__)
