"""Crowns, bushes and ferns of the painted moor as shingles of painted leaves: python3.13 tools/hd_map/painted/leaves.py [sheet|pieces].
The sheet (art3d/hd/painted/leaves.webp) has 8 x 8 cards: five colours of leaf in four tones from deep shade to sun, three cards
each, then fronds. The light is in the choice of the card: a shingle on the sun's side of its clump is a sunny one. What stands
where a crown is, clump by clump, is kept in crowns.json, from which ground.py paints the shade."""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "art3d", "hd", "painted")
os.makedirs(OUT, exist_ok=True)
N, M, S = 8, 256, 3
# deep, middle, light, sun
GREEN = ("#31594f", "#4f7d47", "#7ba24d", "#b2c862")
BLUE = ("#234a45", "#386a4b", "#5b8f55", "#92b56c")
EMBER = ("#6a4f58", "#a3654a", "#cf9148", "#eec566")
WILLOW = ("#41625c", "#6b8d70", "#a0b688", "#d4ddaa")
ROSE = ("#7b5470", "#b87684", "#dd9f98", "#f4cdb4")
SUN = (-0.50, -0.36, 0.79)
# trunk: height, width; clumps: x, y, z, radius
OAKS = {
    "oak_a": (3.0, 0.52, 0, [(0.0, 0.1, 5.0, 1.5), (1.55, 0.5, 4.2, 1.2), (-1.45, 0.7, 4.4, 1.25), (0.5, -1.4, 4.0, 1.2), (-1.1, -1.0, 3.8, 1.1), (0.4, 1.6, 4.3, 1.1)]),
    "oak_b": (2.6, 0.46, 0, [(0.5, 0.2, 4.6, 1.4), (-1.1, 0.3, 4.0, 1.2), (1.6, -0.7, 3.7, 1.05), (-0.1, -1.2, 3.7, 1.1), (0.9, 1.4, 3.9, 1.0)]),
    "oak_c": (3.4, 0.60, 2, [(0.2, 0.0, 5.5, 1.55), (1.8, 0.2, 4.6, 1.3), (-1.6, 0.3, 4.8, 1.35), (-0.5, 1.7, 4.8, 1.25), (0.9, -1.6, 4.3, 1.2), (-1.0, -1.4, 4.1, 1.15)]),
    "oak_d": (2.8, 0.50, 3, [(0.1, 0.1, 4.8, 1.45), (1.5, 0.4, 4.1, 1.2), (-1.4, 0.5, 4.2, 1.2), (0.3, -1.4, 3.9, 1.15), (-0.6, 1.4, 4.1, 1.05)]),
}
# on the branch of the hollow tree that lives
SPRIGS = {"hollow": (0, [(3.1, -0.8, 2.2, 1.10), (4.0, -1.1, 1.8, 0.85), (3.6, -0.1, 1.7, 0.75)])}
WILLOWS = {"willow": (2.9, 0.50, 4, [(0.0, 0.0, 4.1, 1.55), (1.3, 0.6, 3.6, 1.2), (-1.3, 0.3, 3.7, 1.25), (0.2, -1.3, 3.5, 1.2)])}
FIRS = {"fir_a": (6.4, 0.34, 2.10, 4), "fir_b": (5.0, 0.28, 1.7, 3)}  # height, trunk, spread, tiers


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


class Card:
    """x 0..1 from the left, y 0..1 from the top, where it hangs."""

    def __init__(self, seed):
        self.i = Image.new("RGBA", (M * S, M * S))
        self.d = ImageDraw.Draw(self.i)
        self.r = random.Random(seed)

    def poly(self, pts, c):
        self.d.polygon([(x * M * S, y * M * S) for x, y in pts], tuple(int(max(0, min(255, v))) for v in c) + (255,))

    def leaf(self, x, y, a, l, w, c, lit, dark):
        """Pointed, a light half and a darker one, a bright stroke at the tip."""
        n = 8
        co, si = math.cos(a), math.sin(a)
        L, R, C = [], [], []
        for j in range(n + 1):
            u = j / n
            h = w * math.sin(math.pi * min(1, u ** 0.72)) ** 0.9 * (1 - 0.25 * u)
            b = 0.06 * l * math.sin(u * 3)
            px, py = x + co * l * u - si * b, y + si * l * u + co * b
            L.append((px + si * h, py - co * h))
            R.append((px - si * h, py + co * h))
            C.append((px, py))
        side, other = (L, R) if si * 0.8 + co < 0.4 else (R, L)
        self.poly(other + C[::-1], dark)
        self.poly(side + C[::-1], c)
        k = n // 2
        self.poly(side[k:] + C[k:][::-1], lit)

    def done(self):
        a = np.asarray(self.i).astype(float).reshape(M, S, M, S, 4)
        w = a[..., 3:] / 255
        c = (a[..., :3] * w).sum((1, 3)) / np.maximum(w.sum((1, 3)), 1e-6)
        al = w.mean((1, 3)) * 255
        im = Image.fromarray(np.dstack([c * (al > 3), np.where(al > 3, 255, 0)]).astype(np.uint8), "RGBA")
        out = np.zeros((M, M, 4))
        for r in (0, 2, 6, 18, 54):  # colour runs on under what is clear
            b = np.asarray(im.filter(ImageFilter.GaussianBlur(r)) if r else im).astype(float)
            out = np.where(out[..., 3:] < 8, np.dstack([b[..., :3] / np.maximum(b[..., 3:] / 255, 1e-3), b[..., 3:] * 40]), out)
        return np.dstack([np.clip(out[..., :3], 0, 255), al])


def shingle(seed, tones, t, narrow):
    """Leaves in four rows, the upper over the lower; dark where the next shingle lies on it, bright at the tips."""
    c = Card(seed)
    r = c.r
    body = rgb(tones[t])
    up = rgb(tones[min(3, t + 1)]) if t < 3 else rgb(tones[3]) * 1.10 + 6
    down = rgb(tones[max(0, t - 1)]) if t > 0 else rgb(tones[0]) * 0.78
    c.poly([(0.16, 0.0), (0.84, 0.0), (0.88, 0.30), (0.72, 0.55), (0.28, 0.55), (0.12, 0.30)], body * 0.4 + down * 0.6)
    for row, (y, n, l) in enumerate(((0.42, 5, 0.53), (0.24, 5, 0.48), (0.05, 4, 0.44), (-0.06, 4, 0.34))):
        todo = list(range(n))
        r.shuffle(todo)
        for i in todo:
            k = (i + 0.5) / n * 2 - 1 + r.uniform(-0.10, 0.10)
            x = 0.5 + k * (0.33 if row else 0.27)
            a = math.pi / 2 - k * (0.62 if not narrow else 0.35) + r.uniform(-0.16, 0.16)
            q = (0.16 if not narrow else 0.34) * row + r.uniform(-0.10, 0.10)  # the upper rows lie deeper in shade
            tone = body + (down - body) * max(0, q) * 1.1 + (up - body) * max(0, 0.30 - q) * 0.7
            le = l * r.uniform(0.82, 1.08) * (1 - 0.18 * abs(k)) * (1.0 if not narrow else 1.06)
            wide = (0.112 if not narrow else 0.080) * r.uniform(0.85, 1.15)
            ink = tone * 0.35 + down * 0.35
            c.leaf(x + 0.008, y + 0.05 * abs(k) + 0.016, a, le * 1.03, wide * 1.16, ink, ink, ink)  # the joint under each leaf
            c.leaf(x, y + 0.05 * abs(k), a, le, wide, tone, tone + (up - tone) * (0.75 if r.random() < 0.6 else 0.25), tone + (down - tone) * 0.55)
    return c.done()


def frond(seed, tones, t):
    c = Card(seed)
    r = c.r
    body, up, down = rgb(tones[t]), rgb(tones[min(3, t + 1)]), rgb(tones[max(0, t - 1)])
    for j in range(13):
        u = j / 12
        w = 0.44 * math.sin(math.pi * (0.20 + 0.78 * u)) ** 0.85
        for s in (-1, 1):
            a = math.pi / 2 - s * (1.15 - 0.55 * u)
            tone = body + (up - body) * 0.5 * u
            c.leaf(0.5, 0.05 + u * 0.80, a, w * r.uniform(0.92, 1.05), 0.036, tone, tone + (up - tone) * 0.7, tone + (down - tone) * 0.6)
    c.poly([(0.488, 0), (0.512, 0), (0.503, 0.97), (0.497, 0.97)], down)
    return c.done()


def sheet():
    a = np.zeros((N * M, N * M, 4))
    cards = [shingle(p * 100 + t * 10 + v, tones, t, p in (1, 4)) for p, tones in enumerate((GREEN, BLUE, ROSE, EMBER, WILLOW)) for t in range(4) for v in range(3)]
    cards += [frond(900 + i, (GREEN, GREEN, BLUE, BLUE)[i], (1, 2, 1, 2)[i]) for i in range(4)]
    for i, c in enumerate(cards):
        y, x = divmod(i, N)
        a[y * M:y * M + M, x * M:x * M + M] = c
    Image.fromarray(a.astype(np.uint8), "RGBA").save(os.path.join(OUT, "leaves.webp"), quality=88, method=4, exact=True)
    Image.fromarray(np.dstack([a[..., :3] * (a[..., 3:] / 255) + 40 * (1 - a[..., 3:] / 255)]).astype(np.uint8)).save("/tmp/leaves_seen.png") if "see" in sys.argv else None
    print("sheet done")


class Mesh:
    def __init__(self, seed):
        self.v, self.f, self.uv = [], [], []
        self.r = random.Random(seed)

    def strip(self, rows, card):
        """Rows of (left, right) from where it hangs to its tip."""
        cy, cx = divmod(card, N)
        e = 0.012
        flip = self.r.random() < 0.5
        at = len(self.v)
        for i, (a, b) in enumerate(rows):
            self.v += [tuple(a), tuple(b)]
        for i in range(len(rows) - 1):
            k = at + i * 2
            v0, v1 = i / (len(rows) - 1), (i + 1) / (len(rows) - 1)
            U = lambda u, v: ((cx + e + (1 - 2 * e) * (1 - u if flip else u)) / N, 1 - (cy + e + (1 - 2 * e) * v) / N)
            self.f.append((k, k + 2, k + 3, k + 1))
            self.uv.append((U(0, v0), U(0, v1), U(1, v1), U(1, v0)))

    def heart(self, c, q, color, squash=0.84, tone=0):
        """The dark inside: a coarse ball, all in one tone."""
        cy, cx = divmod((color * 4 + tone) * 3, N)
        p = ((cx + 0.5) / N, 1 - (cy + 0.25) / N)
        at = len(self.v)
        n, m = 7, 4
        for i in range(m + 1):
            b = -1.2 + 2.77 * i / m
            for j in range(n):
                a = 6.28319 * (j + 0.5 * (i % 2)) / n
                self.v.append((c[0] + q * math.cos(b) * math.cos(a), c[1] + q * math.cos(b) * math.sin(a), c[2] + q * squash * math.sin(b)))
        for i in range(m):
            for j in range(n):
                self.f.append((at + i * n + j, at + i * n + (j + 1) % n, at + (i + 1) * n + (j + 1) % n, at + (i + 1) * n + j))
                self.uv.append((p, p, p, p))

    def clump(self, c, q, color, others=(), size=1.12, low=-34, dim=0.0):
        """A ball tiled with shingles in tiers."""
        r = self.r
        self.heart(c, q * 0.86, color)
        e = low
        tier = 0
        step = math.degrees(size * 0.50 / q)
        while e < 96:
            b = math.radians(min(e, 84))
            n = max(3, round(6.283 * q * math.cos(b) / (size * 0.56)))
            turn = r.random() * 6.28
            for i in range(n):
                a = turn + 6.28319 * (i + r.uniform(-0.18, 0.18)) / n
                out = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)])
                down = np.array([math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), -math.cos(b)])
                side = np.cross(down, out)
                k = r.uniform(-0.30, 0.30)
                down, side = down * math.cos(k) + side * math.sin(k), side * math.cos(k) - down * math.sin(k)
                l, w = size * r.uniform(0.88, 1.18), size * r.uniform(0.44, 0.56)
                at = np.array(c) + out * np.array([1, 1, 0.84]) * q * r.uniform(0.92, 1.0)
                mid = at + down * l * 0.4
                if any(np.linalg.norm((mid - np.array(o[:3])) / (1, 1, 0.84)) < o[3] * 0.82 for o in others):
                    continue
                n_ = out * 0.85 + down * 0.1
                lit = float(n_ @ np.array(SUN)) - dim + r.gauss(0, 0.07)
                tone = 3 if lit > 0.71 else 2 if lit > 0.50 else 1 if lit > 0.20 else 0
                lift = q * 0.05
                rows = []
                for u, o, wide in ((0.0, -0.05, 0.92), (0.5, 0.05, 1.0), (1.0, 0.02, 1.0)):
                    bend = (u * l) ** 2 / (2.4 * q)
                    p = at + down * (u - 0.22) * l + out * (o + lift * u - bend * (0.55 if e > 0 else 0.3))
                    rows.append((p - side * w * wide, p + side * w * wide))
                self.strip(rows, (color * 4 + tone) * 3 + r.randrange(3))
            e += step
            tier += 1

    def made(self, name, bpy):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        l = me.uv_layers.new(name="UVMap")
        l.data.foreach_set("uv", [x for q in self.uv for p in q for x in p])
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        print(f"  {name} {len(self.f) * 2}")
        return o


def fir_tiers(h, spread, n):
    """z of the edge, radius, height of each skirt, from below."""
    return [(h * (0.24 + 0.62 * i / n), spread * (1 - 0.74 * i / n), h * 0.20 * (1 - 0.25 * i / n)) for i in range(n)]


def fir(seed, h, spread, n):
    """Skirts that stand well off each other: each lies in the dark of the one above, its ragged edge in the sun."""
    m = Mesh(seed)
    r = m.r
    for z, q, t in fir_tiers(h, spread, n):
        m.heart((0, 0, z + t * 0.30), q * 0.52, 1, t * 0.32 / (q * 0.52))
        c = max(7, round(6.283 * q / 0.66))
        turn = r.random() * 6.28
        for under in (1, 0):
            for i in range(c):
                a = turn + 6.28319 * (i + 0.5 * under + r.uniform(-0.16, 0.16)) / c
                w = np.array([math.cos(a), math.sin(a), 0])
                s = np.array([-math.sin(a), math.cos(a), 0]) * 6.283 * q / c * r.uniform(0.62, 0.80)
                l = r.uniform(0.86, 1.12) * (1.0 if not under else 1.04)
                foot, tip = w * q * 0.10, w * q * l
                zt, zb = z + t * 1.15 - 0.10 * under, z - r.uniform(0, 0.16) - 0.14 * under
                lit = w[0] * SUN[0] + w[1] * SUN[1] + 0.50 + r.gauss(0, 0.07)
                tone = 0 if under else 3 if lit > 0.72 else 2 if lit > 0.30 else 1
                mid = (foot + tip) * 0.5
                zm = zb + (zt - zb) * 0.62
                m.strip([(foot + (0, 0, zt) - s * 0.35, foot + (0, 0, zt) + s * 0.35), (mid + (0, 0, zm) - s * 0.8, mid + (0, 0, zm) + s * 0.8), (tip + (0, 0, zb) - s, tip + (0, 0, zb) + s)], (4 + tone) * 3 + r.randrange(3))
    for i in range(7):  # the top
        a = i * 0.898 + 0.4
        w, s = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]) * 0.24
        q = h * 0.085
        m.strip([((0, 0, h) - s * 0.3, (0, 0, h) + s * 0.3), (w * q + (0, 0, h * 0.84) - s, w * q + (0, 0, h * 0.84) + s)], (4 + (3 if w[0] < 0 else 2)) * 3 + i % 3)
    return m


def willow(seed, clumps):
    """Clumps under long curtains that hang over their rim."""
    m = Mesh(seed)
    r = m.r
    for c in clumps:
        others = [o for o in clumps if o is not c]
        m.clump(c[:3], c[3], 4, others, 1.0, 25)
        n = round(6.283 * c[3] / 0.40)
        for i in range(n):
            a = 6.28319 * (i + r.uniform(-0.25, 0.25)) / n
            w, s = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]) * r.uniform(0.26, 0.36)
            q, l = c[3] * r.uniform(0.92, 1.10), r.uniform(1.5, 2.4)
            top = np.array(c[:3])
            if any(np.hypot(*(top + w * q - np.array(o[:3]))[:2]) < o[3] * 0.72 for o in others):
                continue
            lit = w[0] * SUN[0] + w[1] * SUN[1] + 0.42 + r.gauss(0, 0.1)
            tone = 3 if lit > 0.78 else 2 if lit > 0.36 else 1 if lit > 0.0 else 0
            rows = [(top + w * q * u + (0, 0, z) - s * k, top + w * q * u + (0, 0, z) + s * k) for u, z, k in ((0.55, c[3] * 0.72, 0.8), (0.98, c[3] * 0.30, 1.0), (1.12, -l * 0.45, 1.0), (1.14, -l, 0.9))]
            m.strip(rows, (4 * 4 + tone) * 3 + r.randrange(3))
    return m


def fern(seed, n, l, blue):
    m = Mesh(seed)
    r = m.r
    for i in range(n):
        a = i * 6.28319 / n + r.uniform(-0.2, 0.2)
        w, q = np.array([math.cos(a), math.sin(a), 0]), l * r.uniform(0.8, 1.1)
        s = np.array([-math.sin(a), math.cos(a), 0]) * q * 0.27
        rise = r.uniform(0.40, 0.62)
        rows = []
        for u in (0, 0.35, 0.7, 1.0):
            p = w * q * u + np.array([0, 0, q * (rise * 2.1 * u - (rise * 2.1 - 0.06) * u * u)])
            rows.append((p - s, p + s))
        m.strip(rows, 60 + (2 if blue else 0) + (1 if w[0] * SUN[0] + w[1] * SUN[1] > -0.15 else 0))
    return m


PALMS = {"palm_a": (4.15, 0.7, 12, 2.5), "palm_b": (3.05, -0.5, 10, 2.1)}  # height, lean, fronds, their length


def palm(seed, h, lean, n, l):
    """Fronds that rise and bend over, the old ones hanging under them."""
    m = Mesh(seed)
    r = m.r
    for low in (1, 0):
        for i in range(n if not low else n * 2 // 3):
            a = (i + 0.5 * low) * 6.28319 / (n if not low else n * 2 // 3) + r.uniform(-0.18, 0.18)
            w, q = np.array([math.cos(a), math.sin(a), 0]), l * r.uniform(0.85, 1.1) * (0.8 if low else 1)
            s = np.array([-math.sin(a), math.cos(a), 0]) * q * 0.24
            rise, fall = (0.10, 0.75) if low else (0.42, 0.72)
            rows = []
            for u in (0, 0.3, 0.65, 1.0):
                p = np.array([lean, 0, h]) + w * q * u * (0.72 if low else 0.9) + np.array([0, 0, q * (rise * 2 * u - (rise + fall) * u * u)])
                rows.append((p - s, p + s))
            m.strip(rows, 60 + (0 if low else (1 if w[0] * SUN[0] + w[1] * SUN[1] > -0.3 else 0)))
    return m


def bush(seed, clumps, color):
    m = Mesh(seed)
    for c in clumps:
        m.clump(c[:3], c[3], color, [o for o in clumps if o is not c], 0.66, -8)
    return m


# crowns seen from above only, without trunks, for where nobody walks: x, y, z, radius
WOODS = {"wood_a": (0, [(0, 0, 1.7, 1.75), (2.3, 0.7, 1.1, 1.35), (-1.6, 1.7, 0.9, 1.3)]), "wood_b": (1, [(0.2, 0, 1.4, 1.6), (-2.1, 0.5, 1.0, 1.35), (1.3, -1.9, 0.8, 1.25)])}


def wood(seed, clumps, color):
    m = Mesh(seed)
    for c in clumps:
        m.clump(c[:3], c[3], color, [o for o in clumps if o is not c], 1.15, 4)
    return m


def pieces():
    import sculpt
    from sculpt import bpy, kit
    kit.target("painted")
    sculpt.begin()
    made, kept = [], {}
    for i, (name, (h, w, color, clumps)) in enumerate(OAKS.items()):
        m = Mesh(i + 1)
        most = max(c[2] for c in clumps)
        for c in clumps:
            m.clump(c[:3], c[3], color, [o for o in clumps if o is not c], dim=(most - c[2]) * 0.13)
        made.append(m.made(name, bpy))
        kept[name] = [[x, -y, z, q] for x, y, z, q in clumps]
    for name, (color, clumps) in SPRIGS.items():
        m = Mesh(60)
        for c in clumps:
            m.clump(c[:3], c[3], color, [o for o in clumps if o is not c], 0.95)
        made.append(m.made(name, bpy))
        kept[name] = [[x, -y, z, q] for x, y, z, q in clumps]
    for name, (h, w, color, clumps) in WILLOWS.items():
        made.append(willow(40, clumps).made(name, bpy))
        kept[name] = [[x, -y, z, q * 1.15] for x, y, z, q in clumps]
    for i, (name, (h, w, spread, n)) in enumerate(FIRS.items()):
        made.append(fir(20 + i, h, spread, n).made(name, bpy))
        kept[name] = [[0, 0, z + t * 0.3, q * 0.95] for z, q, t in fir_tiers(h, spread, n)]
    made.append(bush(31, [(0, 0, 0.36, 0.62), (0.62, 0.15, 0.24, 0.46), (-0.48, -0.32, 0.20, 0.42)], 0).made("bush_a", bpy))
    made.append(bush(32, [(0, 0, 0.30, 0.52), (-0.50, 0.12, 0.20, 0.40)], 1).made("bush_b", bpy))
    made.append(fern(41, 10, 1.15, False).made("fern_a", bpy))
    made.append(fern(42, 8, 0.95, True).made("fern_b", bpy))
    for i, (name, q) in enumerate(PALMS.items()):
        made.append(palm(70 + i, *q).made(name, bpy))
        kept[name] = [[q[1], 0, q[0], q[3] * 0.72]]
    for i, (name, (color, clumps)) in enumerate(WOODS.items()):
        made.append(wood(50 + i, clumps, color).made(name, bpy))
        kept[name] = [[x, -y, z, q] for x, y, z, q in clumps]
    kit.export("leaves", made)
    json.dump(kept, open(os.path.join(OUT, "crowns.json"), "w"))
    print("pieces done")


if __name__ == "__main__":
    for s in [a for a in sys.argv[1:] if a != "see"] or ("sheet", "pieces"):
        globals()[s]()
