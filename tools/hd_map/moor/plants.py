"""What grows on the moor: a painted sheet of 4 x 4 cards (art3d/hd/moor/leaves.webp) and pieces hung with them
(moor/leaves.glb). python3.13 tools/hd_map/moor/plants.py [sheet|pieces]. After trees.py, whose branch ends it dresses."""
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "art3d", "hd", "moor")
M, S = 512, 2  # a card, and how much larger it is painted


def rgb(h, k=1.0):
    return tuple(int(min(255, int(h[i:i + 2], 16) * k)) for i in (1, 3, 5)) + (255,)


def blend(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


class Card:
    """Painted in units of the card: x 0..1 from the left, y 0..1 from the bottom."""

    def __init__(self, seed):
        self.i = Image.new("RGBA", (M * S, M * S))
        self.d = ImageDraw.Draw(self.i)
        self.r = random.Random(seed)

    def p(self, x, y):
        return (x * M * S, (1 - y) * M * S)

    def poly(self, pts, c):
        self.d.polygon([self.p(*q) for q in pts], c)

    def blade(self, x, y, a, l, w, dark, light, bend=0.3, k=9, fat=0.25):
        """From its foot, darker below; one side in shade."""
        L, R, C = [], [], []
        for j in range(k + 1):
            u = j / k
            q = a + bend * u * u
            x += math.cos(q) * l / k if j else 0
            y += math.sin(q) * l / k if j else 0
            h = w * min(1, fat + u * 2.2) * (1 - u ** 2.2)
            nx, ny = -math.sin(q), math.cos(q)
            L.append((x + nx * h, y + ny * h))
            R.append((x - nx * h, y - ny * h))
            C.append((x, y))
        for j in range(k):
            c = blend(dark, light, (j + 0.5) / k)
            self.poly([L[j], L[j + 1], C[j + 1], C[j]], c)
            self.poly([R[j], R[j + 1], C[j + 1], C[j]], blend(c, (18, 24, 24, 255), 0.28))
        return C[-1]

    def leaf(self, x, y, a, l, w, c):
        n = 7
        up, down = [], []
        for j in range(n + 1):
            u = j / n
            h = w * math.sin(math.pi * u ** 0.8) * (1 + 0.18 * math.sin(u * 20))
            px, py = x + math.cos(a) * l * u, y + math.sin(a) * l * u
            up.append((px - math.sin(a) * h, py + math.cos(a) * h))
            down.append((px + math.sin(a) * h, py - math.cos(a) * h))
        mid = [(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)]
        self.poly(up + mid[::-1], c)
        self.poly(down + mid[::-1], blend(c, (18, 26, 26, 255), 0.25))

    def twig(self, x, y, a, l, w, c, depth, leaves=None, spread=0.7):
        n = 6
        for j in range(n):
            q = a + self.r.uniform(-0.25, 0.25)
            nx, ny = x + math.cos(q) * l / n, y + math.sin(q) * l / n
            h = w * (1 - 0.6 * j / n)
            s, t = -math.sin(q), math.cos(q)
            self.poly([(x + s * h, y + t * h), (nx + s * h * 0.9, ny + t * h * 0.9), (nx - s * h * 0.9, ny - t * h * 0.9), (x - s * h, y - t * h)], c)
            x, y, a = nx, ny, q
            if depth and j > 0:
                for s_ in (-1, 1):
                    if self.r.random() < 0.75:
                        self.twig(x, y, a + s_ * self.r.uniform(spread * 0.6, spread * 1.3), l * self.r.uniform(0.35, 0.6), h * 0.65, c, depth - 1, leaves, spread)
            if leaves and depth == 0:
                leaves(x, y, a)

    def done(self):
        a = np.asarray(self.i).astype(float)
        a = a.reshape(M, S, M, S, 4)
        w = a[..., 3:] / 255
        c = (a[..., :3] * w).sum((1, 3)) / np.maximum(w.sum((1, 3)), 1e-6)
        al = w.mean((1, 3)) * 255
        # colour runs on under what is clear, or edges turn black in the distance
        im = Image.fromarray(np.dstack([c * (al > 3), np.where(al > 3, 255, 0)]).astype(np.uint8), "RGBA")
        out = np.zeros((M, M, 4))
        for r in (0, 3, 9, 27, 81):
            b = np.asarray(im.filter(ImageFilter.GaussianBlur(r)) if r else im).astype(float)
            k = out[..., 3:] < 8
            out = np.where(k, np.dstack([b[..., :3] / np.maximum(b[..., 3:] / 255, 1e-3), b[..., 3:] * 40]), out)
        return np.dstack([np.clip(out[..., :3], 0, 255), al])


def spray(seed, tones, density=1.0, l=0.085, w=0.024):
    """Leaves on a branch that fills the card from its foot in the middle: seen as a mass, light above."""
    c = Card(seed)
    r = c.r
    c.twig(0.5, 0.02, math.pi / 2, 0.8, 0.012, rgb("#3a342c"), 2, None, 0.8)
    n = int(520 * density)
    for i in range(n):
        layer = i / n
        a, d = r.random() * 6.28, r.random() ** 0.6
        x, y = 0.5 + math.cos(a) * d * 0.42, 0.52 + math.sin(a) * d * 0.40
        lump = 0.5 + 0.5 * math.sin(x * 17 + seed) * math.sin(y * 15 + seed * 2)
        if lump < 0.22 and layer > 0.3:
            continue
        t = min(1, max(0, layer * 0.75 + (y - 0.5) * 0.55 + r.uniform(-0.12, 0.12)))
        k = t * (len(tones) - 1)
        j = min(len(tones) - 2, int(k))
        c.leaf(x, y, math.atan2(y - 0.25, x - 0.5) + r.uniform(-0.7, 0.7), l * r.uniform(0.7, 1.2), w * r.uniform(0.8, 1.2), blend(rgb(tones[j]), rgb(tones[j + 1]), k - j))
    return c.done()


def tuft(seed, dark, light, n, w, tall, spread=0.9, seeds=None, bend=0.7):
    c = Card(seed)
    r = c.r
    for i in range(n):
        k = r.uniform(-1, 1)
        layer = i / n
        l = tall * r.uniform(0.6, 1.0) * (1 - 0.35 * abs(k)) * (1 - 0.25 * layer)
        d, e = blend(rgb(dark), rgb(light), layer * 0.25), blend(rgb(dark), rgb(light), 0.45 + 0.55 * r.random())
        tip = c.blade(0.5 + k * 0.16, 0.0, math.pi / 2 - k * spread * 0.55, l, w * r.uniform(0.7, 1.2), d, e, -k * bend * r.uniform(0.4, 1.0))
        if seeds and r.random() < 0.4:
            c.blade(tip[0], tip[1] - 0.10, math.pi / 2 - k * 0.3, 0.17, 0.013, rgb(seeds, 0.7), rgb(seeds, 1.15), 0, 5, 0.9)
    return c.done()


def bare(seed):
    c = Card(seed)
    c.twig(0.5, 0.0, math.pi / 2, 0.78, 0.016, rgb("#4c443c"), 2, None, 0.62)
    c.twig(0.49, 0.0, math.pi / 2 + 0.45, 0.6, 0.010, rgb("#665c4f"), 2, None, 0.6)
    return c.done()


def curtain(seed, dark, light):
    """Ivy or old man's beard hanging from the card's top edge."""
    c = Card(seed)
    r = c.r
    for i in range(46):
        x = r.uniform(0.06, 0.94)
        l = r.uniform(0.25, 0.95) * (1 - abs(x - 0.5) * 0.6)
        y = 1.0
        q = x
        while y > 1 - l:
            y -= 0.030
            q += r.uniform(-0.010, 0.010)
            t = r.random() * 0.6 + (1 - (1 - y) / l) * 0.4
            for s in (-1, 1):
                c.leaf(q, y, -math.pi / 2 + s * r.uniform(0.5, 1.2), r.uniform(0.032, 0.056), 0.017, blend(rgb(dark), rgb(light), t))
    return c.done()


def fern(seed):
    c = Card(seed)
    r = c.r
    for i in range(9):
        k = -1 + 2 * i / 8 + r.uniform(-0.1, 0.1)
        x, y, a = 0.5, 0.0, math.pi / 2 - k * 0.95
        l = 0.86 * (1 - 0.25 * abs(k))
        for j in range(22):
            u = j / 21
            a -= k * 0.028
            x, y = x + math.cos(a) * l / 22, y + math.sin(a) * l / 22
            for s in (-1, 1):
                c.leaf(x, y, a + s * 1.15, 0.13 * math.sin(math.pi * min(1, u * 0.85 + 0.16)), 0.013, blend(rgb("#36452e"), rgb("#7d8a4e"), 0.2 + u * 0.7 + r.uniform(-0.1, 0.1)))
    return c.done()


def pads(seed):
    """Water lilies from above."""
    c = Card(seed)
    r = c.r
    for i in range(15):
        a, d = r.random() * 6.28, 0.36 * r.random() ** 0.5
        x, y, s, o = 0.5 + math.cos(a) * d, 0.5 + math.sin(a) * d, r.uniform(0.055, 0.115), r.random() * 6.28
        t = rgb(r.choice(("#4a5c3c", "#56683f", "#616b3e", "#5b4f3b")))
        ring = [(x + math.cos(o + j * 0.17) * s, y + math.sin(o + j * 0.17) * s * 0.95) for j in range(1, 35)]
        c.poly([(q[0] + 0.004, q[1] - 0.008) for q in ring] + [(x, y)], rgb("#222b25"))
        c.poly(ring + [(x, y)], t)
        c.poly([(x + (q[0] - x) * 0.86, y + (q[1] - y) * 0.86 + 0.003) for q in ring] + [(x, y)], blend(t, (150, 164, 110, 255), 0.25))
        for j in range(3, 33, 5):
            e = ring[j]
            c.d.line([c.p(x, y), c.p(x + (e[0] - x) * 0.8, y + (e[1] - y) * 0.8)], blend(t, (30, 40, 30, 255), 0.35), 3)
    for x, y in ((0.36, 0.60), (0.66, 0.42)):
        for ring, l, t in ((9, 0.055, "#a9a3a0"), (7, 0.038, "#d3cbc0")):
            for j in range(ring):
                c.leaf(x, y, j * 6.283 / ring + l * 9, l, 0.011, rgb(t))
        c.d.ellipse([*c.p(x - 0.010, y + 0.010), *c.p(x + 0.010, y - 0.010)], rgb("#b58f45"))
    return c.done()


def shelf(seed):
    """Pale mushrooms."""
    c = Card(seed)
    r = c.r
    for i in range(11):
        x, h, w = r.uniform(0.18, 0.82), r.uniform(0.18, 0.62), r.uniform(0.06, 0.13)
        c.blade(x, 0, math.pi / 2, h, 0.016, rgb("#6d675c"), rgb("#a59c88"), 0, 5, 1.0)
        dome = [(x + math.cos(a * 0.314) * w, h - 0.02 + math.sin(a * 0.314) * w * 0.8) for a in range(11)]
        c.poly(dome, rgb("#8a6f58"))
        c.poly([(x - w * 0.15 + (q[0] - x) * 0.6, h + (q[1] - h) * 0.75 + 0.012) for q in dome], rgb("#b39a78"))
    return c.done()


CARDS = [lambda: spray(1, ("#232f28", "#3a4a33", "#56663f", "#7f8752")), lambda: spray(2, ("#232f28", "#36452f", "#4f5f3b", "#74794a"), 0.9), lambda: spray(3, ("#2b2a24", "#544c33", "#7a6a3e", "#96814c"), 0.6), lambda: bare(4),
         lambda: tuft(5, "#28332a", "#79854f", 42, 0.020, 0.80), lambda: tuft(6, "#2b352a", "#8d8757", 38, 0.017, 0.92, 1.1), lambda: tuft(7, "#29362f", "#73815a", 30, 0.017, 0.98, 0.45, "#6a4630", 0.35), lambda: tuft(8, "#2c372f", "#94905f", 34, 0.013, 0.99, 0.5, None, 0.5),
         lambda: tuft(9, "#30322b", "#6e5866", 60, 0.012, 0.66, 1.3, "#94718c"), lambda: fern(10), lambda: pads(11), lambda: curtain(12, "#28372a", "#62743f"),
         lambda: spray(13, ("#20292a", "#2f3b33", "#45533a", "#5f6b42"), 1.1, 0.06, 0.02), lambda: shelf(14), lambda: curtain(15, "#3c463c", "#8a917a"), lambda: bare(16)]


def sheet():
    a = np.zeros((M * 4, M * 4, 4))
    for i, f in enumerate(CARDS):
        a[i // 4 * M:(i // 4 + 1) * M, i % 4 * M:(i % 4 + 1) * M] = f()
    Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "leaves.webp"), quality=90, method=4, exact=True)


# --- pieces: cards in space ---

class Plant:
    def __init__(self, name, seed):
        self.name, self.r = name, random.Random(seed)
        self.v, self.n, self.uv, self.f = [], [], [], []

    def card(self, kind, at, right, up, normal, bow=0.0):
        """`at` is the middle of its foot; axes as in Blender. The normal is the mass', not the card's."""
        x0, y0 = kind % 4 / 4, kind // 4 / 4
        e = 0.004
        k = len(self.v)
        out = np.cross(right, up)
        out = out / (np.linalg.norm(out) + 1e-9)
        for j in range(3):
            for i in range(2):
                p = np.array(at, float) + np.array(right, float) * (i - 0.5) + np.array(up, float) * j / 2 + out * (bow if j == 1 else 0)
                self.v.append(p)
                q = np.array(normal(p) if callable(normal) else normal, float)
                self.n.append(q / (np.linalg.norm(q) + 1e-9))
                self.uv.append((x0 + e + i * (0.25 - 2 * e), 1 - (y0 + 0.25 - e - j / 2 * (0.25 - 2 * e))))
        for j in range(2):
            a = k + j * 2
            self.f.append((a, a + 1, a + 3, a + 2))

    def puff(self, kinds, at, size, n, flat=0.75, centre=None):
        """A ball of leaves that takes light as one."""
        r = self.r
        c = np.array(at, float)
        mid = np.array(centre if centre is not None else at, float)
        for i in range(n):
            a, z = i * 2.399 + r.random(), 1 - 1.55 * (i + 0.5) / n
            d = np.array([math.cos(a) * math.sqrt(max(0, 1 - z * z)), math.sin(a) * math.sqrt(max(0, 1 - z * z)), z])
            t = np.array([r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1) + 0.6])
            right = np.cross(d, t)
            right /= np.linalg.norm(right)
            up = np.cross(right, d)
            face = up * 0.93 + d * 0.36
            s = size * r.uniform(0.85, 1.25)
            p = c + d * size * 0.52 * np.array([1, 1, flat]) - face * s * 0.5
            self.card(r.choice(kinds), p, right * s, face * s, lambda q: (q - mid) / size + np.array([0, 0, 0.45]) + d * 0.4, 0.10 * s)

    def cross(self, kind, w, h, at=(0, 0, 0), n=3, lean=0.15):
        for i in range(n):
            a = i * math.pi / n + self.r.uniform(-0.2, 0.2)
            d = np.array([math.cos(a), math.sin(a), 0])
            s = np.array([-d[1], d[0], 0])
            self.card(kind, np.array(at) + s * self.r.uniform(-0.1, 0.1) * w, d * w, np.array([s[0] * lean, s[1] * lean, 1]) * h, (s[0] * 0.2, -0.35, 1.0), 0.0)


def pieces():
    import bpy
    sys.path.insert(0, os.path.join(HERE, ".."))
    import kit
    kit.target("moor")
    ends = json.load(open(os.path.join(OUT, "trees.json")))
    all_ = []
    for name in ("live_a", "live_b"):
        p = Plant("crown_" + name[-1], 3)
        t = np.array(ends[name])
        mid = t[:, :3].mean(0) - np.array([0, 0, 0.8])
        kept = []
        for q in sorted(t.tolist(), key=lambda q: -q[2]):
            if all(np.linalg.norm(np.array(q[:3]) - k) > 1.25 for k in kept):
                kept.append(np.array(q[:3]))
                p.puff((0, 1, 0, 12), q[:3], p.r.uniform(1.15, 1.65) * (1 if name == "live_a" else 0.9), 10, 0.6, np.array(q[:3]) * 0.65 + mid * 0.35)
        for q in t.tolist()[::3]:
            p.card(14, np.array(q[:3]) - [0, 0, 1.5], (0.9, 0.2, 0), (0, 0, 1.6), (0, -0.6, 0.8))
        all_.append(p)
    for name in ("dead_a", "dead_b", "dead_c"):
        p = Plant("twigs_" + name[-1], 4)
        for i, q in enumerate(ends[name]):
            d = np.array(q[3:6]) + [0, 0, 0.2]
            d /= np.linalg.norm(d)
            for k in range(2):
                s = np.cross(d, [p.r.gauss(0, 1), p.r.gauss(0, 1), 0.3])
                s /= np.linalg.norm(s)
                l = p.r.uniform(1.3, 1.9)
                p.card(p.r.choice((3, 15)), np.array(q[:3]) - d * 0.15, s * l * 0.9, d * l, (0, -0.3, 1))
            if i % 4 == 0 and name != "dead_c":
                p.card(14, np.array(q[:3]) - [0, 0, 1.25], (0.6, 0.3, 0), (0, 0, 1.3), (0, -0.6, 0.8))
        all_.append(p)
    for i, (name, kind, w, h, n) in enumerate((("tuft_a", 4, 0.95, 0.62, 3), ("tuft_b", 5, 1.05, 0.78, 3), ("rush", 7, 0.85, 1.15, 3), ("heather", 8, 0.95, 0.60, 3), ("fern", 9, 1.35, 0.72, 3), ("shrooms", 13, 0.6, 0.5, 2))):
        p = Plant(name, 10 + i)
        p.cross(kind, w, h, n=n)
        all_.append(p)
    p = Plant("reeds", 20)
    for i in range(7):
        a = i * 2.4
        p.cross(6 if i % 3 else 7, 0.95, p.r.uniform(1.25, 1.85), (math.cos(a) * 0.30 * math.sqrt(i), math.sin(a) * 0.24 * math.sqrt(i), -0.1), 2, 0.1)
    all_.append(p)
    p = Plant("bush", 21)
    for i in range(4):
        a = i * 1.9
        p.puff((12, 1), (math.cos(a) * 0.45 * (i > 0), math.sin(a) * 0.35 * (i > 0), 0.35), p.r.uniform(0.9, 1.25), 8, 0.7, (0, 0, 0))
    all_.append(p)
    p = Plant("bush_dry", 22)
    for i in range(3):
        a = i * 2.2
        p.puff((2, 12), (math.cos(a) * 0.4 * (i > 0), math.sin(a) * 0.35 * (i > 0), 0.3), p.r.uniform(0.8, 1.1), 8, 0.7, (0, 0, 0))
    all_.append(p)
    p = Plant("pads", 23)
    p.card(10, (0, -0.95, 0.02), (1.9, 0, 0), (0, 1.9, 0), (0, 0, 1))
    all_.append(p)
    for name, kind in (("ivy", 11), ("beard", 14)):  # hangs over an edge at z = 0, its face to the camera
        p = Plant(name, 24)
        p.card(kind, (0, -0.14, -1.35), (1.9, 0, 0), (0, 0.06, 1.45), (0, -0.8, 0.6), -0.05)
        p.card(kind, (0.5, -0.24, -0.95), (1.4, 0.1, 0), (0, 0.10, 1.02), (0, -0.8, 0.6), -0.06)
        all_.append(p)
    p = Plant("lip", 25)  # grass that leans over an edge
    for i in range(5):
        x = -1.0 + i * 0.5 + p.r.uniform(-0.1, 0.1)
        p.card(4 + i % 2, (x, 0.14, -0.05), (0.85, p.r.uniform(-0.2, 0.2), 0), (0, -0.42, 0.34 + p.r.uniform(-0.05, 0.1)), (0, -0.3, 1), 0.08)
    all_.append(p)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = []
    for p in all_:
        me = bpy.data.meshes.new(p.name)
        me.from_pydata([tuple(q) for q in p.v], [], p.f)
        uv = me.uv_layers.new()
        for l in me.loops:
            uv.data[l.index].uv = p.uv[l.vertex_index]
        me.polygons.foreach_set("use_smooth", [True] * len(p.f))
        me.normals_split_custom_set_from_vertices([tuple(q) for q in p.n])
        o = bpy.data.objects.new(p.name, me)
        bpy.context.scene.collection.objects.link(o)
        obs.append(o)
        print(p.name, len(p.f) * 2)
    kit.export("leaves", obs)


for s in sys.argv[1:] or ("sheet", "pieces"):
    globals()[s]()
