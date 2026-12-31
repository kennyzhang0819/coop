"""Rocks, trees, ore and the like as pixel sprites, shaped in three dimensions so that their normals are exact.
all_props() gives name -> [frames of (rgba, normal)], each standing on its lowest row."""
import math
import numpy as np

RAMPS = {  # line, deep, shade, mid, light, glint
    "slate": "17141f 2a2836 413f52 5d5b70 807d90 aba7b0", "moss": "101c16 1b3324 2a4d31 437040 6b9850 a3c46c",
    "pine": "0c1a1c 12302e 1c4a3f 2f6b4d 4f8f5a 8cbc72", "sand": "3a1a16 5e2c20 8a4a2c b5713c d69c57 f2cc88",
    "bark": "1c1216 35211f 52352a 755038 9a7350 c39f74", "ore": "10204a 1a3f86 2469bd 3fa0e0 86d8f6 e2fbff",
    "steel": "181a26 2c3040 474e61 6b7488 98a2b1 d0d6d8", "rust": "261014 47201d 70342a 9c5035 c4784a e8ad72",
    "straw": "33211a 5c4024 87652f b08f42 d3b964 f0e096", "cap": "2c1030 541b45 8a2a55 bd4760 e07f74 f8c49c",
    "cactus": "10221c 1b4030 2b6140 478650 77ab61 b2d183", "gas": "13261b 1f4a2c 32803b 63b84b a8e263 efffa8",
    "lamp": "3b1d10 7a3a14 c06a1c f0a030 ffd873 fff7cf", "wetrock": "0f1a24 1c2c39 2f4553 48626d 6b8690 9ab0b0", "teal": "0c2024 123c40 1c5f5f 338982 68b8a0 b4e4c2",
}
RAMPS = {k: np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in v.split()], float) for k, v in RAMPS.items()}
NAMES = list(RAMPS)
SUN = np.array([-0.55, 0.68, 0.48])


class Pen:
    def __init__(self, w, h, seed=1):
        self.w, self.h = w, h
        self.y, self.x = np.mgrid[0:h, 0:w].astype(float)
        self.y = h - 1 - self.y  # up
        self.z = np.full((h, w), -1e9)
        self.n = np.zeros((h, w, 3))
        self.mat = np.full((h, w), -1)
        self.add = np.zeros((h, w))
        self.rng = np.random.default_rng(seed)

    def put(self, on, z, n, mat, add=0.0):
        on = on & (z > self.z)
        self.z[on] = z[on]
        self.n[on] = np.broadcast_to(n, self.n.shape)[on]
        self.mat[on] = NAMES.index(mat)
        self.add[on] = np.broadcast_to(add, self.z.shape)[on]

    def ball(self, cx, cy, cz, rx, ry, rz, mat, add=0.0, rough=0.0):
        a, b = (self.x - cx) / rx, (self.y - cy) / ry
        if rough:
            t = np.arctan2(b, a)
            k = 1 + rough * (np.sin(t * 5 + cx) + np.sin(t * 9 + cy)) / 2
            a, b = a / k, b / k
        d = 1 - a * a - b * b
        c = np.sqrt(np.maximum(d, 0))
        n = np.stack([a / rx, b / ry, c / rz], -1)
        self.put(d > 0, cz + rz * c, n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9), mat, add)

    def hull(self, planes, mat, add=0.0, inside=None):
        """The block within planes (normal, distance), normals toward us have z > 0."""
        z = np.full(self.z.shape, 1e9)
        n = np.zeros(self.n.shape)
        on = np.ones(self.z.shape, bool) if inside is None else inside
        back = np.full(self.z.shape, -1e9)
        for (a, b, c), d in planes:
            r = d - a * self.x - b * self.y
            if abs(c) < 1e-6:
                on = on & (r > 0)
            elif c > 0:
                q = r / c
                m = q < z
                z = np.where(m, q, z)
                n[m] = (a, b, c)
            else:
                back = np.maximum(back, r / c)
        self.put(on & (z > back), z, n, mat, add)

    def rock(self, cx, r, tall, mat, k=16, cy=0.0, cz=0.0, flat=0.55):
        planes = []
        for i in range(k):
            v = self.rng.normal(size=3)
            v[2] = abs(v[2])
            v /= np.linalg.norm(v)
            s = self.rng.uniform(0.78, 1.0)
            u = np.array([v[0] / r, v[1] / tall, v[2] / r])
            size = np.linalg.norm(u)
            u /= size
            planes.append((u, s / size + u[0] * cx + u[1] * cy + u[2] * cz))
        for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1), (0.6, 0.8, 0), (-0.6, 0.8, 0)):
            u = np.array(v, float)
            e = math.sqrt((u[0] * r) ** 2 + (u[1] * tall) ** 2 + (u[2] * r) ** 2)
            planes.append((u, e * 0.96 + u[0] * cx + u[1] * cy + u[2] * cz))
        self.hull(planes, mat, inside=self.y >= cy)

    def limb(self, x0, y0, x1, y1, r0, r1, mat, z=0.0):
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy + 1e-9
        t = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / l2, 0, 1)
        ex, ey = self.x - x0 - t * dx, self.y - y0 - t * dy
        r = np.maximum(r0 + (r1 - r0) * t, 0.55)
        d = np.sqrt(ex * ex + ey * ey) / r
        c = np.sqrt(np.maximum(0, 1 - d * d))
        self.put(d < 1, z + r * c, np.stack([ex / r, ey / r, c], -1), mat)

    def box(self, x0, x1, y0, y1, z, mat, n=(0, 0, 1), add=0.0):
        self.put((self.x >= x0) & (self.x <= x1) & (self.y >= y0) & (self.y <= y1), np.full(self.z.shape, float(z)), np.array(n, float), mat, add)

    def done(self, line=True):
        on = self.mat >= 0
        lit = self.n @ SUN
        tone = 2.2 + lit * 2.1 + self.add
        step = np.zeros_like(on)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            o = np.roll(on, (dy, dx), (0, 1))
            z = np.roll(self.z, (dy, dx), (0, 1))
            step |= on & o & (z > self.z + 2.2)
            if line and not (dy == -1):
                tone = np.where(on & ~o, 0.4, tone)
        tone = np.where(step, np.minimum(tone, 1.2), tone)
        t = np.clip(np.floor(tone), 0, 5).astype(int)
        out = np.zeros((self.h, self.w, 4), np.uint8)
        table = np.stack([RAMPS[k] for k in NAMES])
        out[..., :3] = table[np.maximum(self.mat, 0), t]
        out[..., 3] = on * 255
        out[~on] = 0
        return out, self.n * on[..., None]


def conifer(s):
    r = np.random.default_rng(s + 40)
    tall = [66, 78, 56][s]
    p = Pen(44, tall + 6, s)
    p.limb(22, 0, 22, tall * 0.5, 3.0, 1.5, "bark")
    tiers = [6, 7, 5][s]
    for i in range(tiers):
        f = i / (tiers - 1)
        y = 9 + (tall - 16) * f
        wide = (19 - 15 * f) * [1, 0.95, 1.1][s]
        h = 15 - 5 * f
        for k in range(11):  # boughs that hang from the trunk
            a = (k / 10 - 0.5) * math.pi
            x = 22 + math.sin(a) * wide * r.uniform(0.86, 1.04)
            c = math.cos(a) * wide
            p.ball((22 + x * 2) / 3, y + h * 0.28, c * 0.7 + i * 3, 3.6 + 2 * (1 - f), h * 0.34, 3, "pine", add=0.15)
            p.ball(x, y - 1.5 - r.uniform(0, 2.5), c + i * 3, 2.7, 4.6 - 1.5 * f, 2.6, "pine", add=0.1 - 0.5 * (k % 2))
    p.ball(22, tall - 2, 24, 1.8, 6, 2, "pine", add=0.6)
    return p.done()


def rock(s, mat="slate"):
    w, r, t = [(26, 9, 12), (40, 15, 18), (22, 8, 7), (52, 18, 27)][s]
    p = Pen(w, t + 6, s + 5)
    p.rock(w * 0.42, r * 0.9, t, mat)
    p.rock(w * 0.75, r * 0.5, t * 0.5, mat, cz=r * 0.5)
    return p.done()


def spire(s, mat="slate"):
    p = Pen(44, 74, s + 60)
    r = np.random.default_rng(s + 7)
    for i, (x, t, w) in enumerate([(22, 64, 9), (13, 40, 8), (31, 46, 8), (20, 25, 9), (30, 16, 8)]):
        p.rock(x + r.uniform(-2, 2), w, t * r.uniform(0.85, 1.1), mat, k=9, cz=i * 3)
    return p.done()


def deadtree(s, mat="bark"):
    p = Pen(48, 62, s)
    r = np.random.default_rng(s + 11)

    def grow(x, y, a, l, w, deep):
        x1, y1 = x + math.cos(a) * l, y + math.sin(a) * l
        p.limb(x, y, x1, y1, w, w * 0.66, mat, z=deep)
        if deep < 4:
            for side in (-1, 1):
                grow(x1, y1, a + side * r.uniform(0.3, 0.7), l * r.uniform(0.6, 0.8), w * 0.62, deep + 1)
    grow(24, 0, math.pi / 2 + r.uniform(-0.12, 0.12), 20, 3.6, 0)
    p.limb(18, 0, 24, 6, 1.6, 2.4, mat, z=2)
    p.limb(30, 0, 24, 5, 1.6, 2.4, mat, z=2)
    return p.done()


def blades(s, mat, n, w, h, bend=0.35):
    p = Pen(w, h + 2, s)
    r = np.random.default_rng(s + 3)
    for i in range(n):
        x = w / 2 + r.uniform(-0.22, 0.22) * w
        a = (x / w - 0.5) * 2 * bend * 2 + r.uniform(-bend, bend)
        l = h * r.uniform(0.5, 1.0)
        mid = (x + a * l * 0.3, l * 0.55)
        tip = (np.clip(x + a * l * 0.95, 1, w - 2), l * 0.95 - abs(a) * l * 0.18)
        p.limb(x, 0, *mid, 0.9, 0.8, mat, z=i)
        p.limb(*mid, *tip, 0.8, 0.55, mat, z=i + 0.3)
    return p.done(line=False)


def mushroom(s):
    p = Pen(30, 34, s)
    for x, h, r, z in [(12, 20, 9, 0), (22, 11, 6, 6), (7, 7, 4, 8)][: 3 - s % 2]:
        p.limb(x, 0, x, h, 2.4 * r / 9 + 0.6, 1.6 * r / 9 + 0.5, "straw", z=z)
        p.ball(x, h, z + 2, r, r * 0.62, r, "cap")
        for q in (-0.45, 0.05, 0.5):
            p.ball(x + q * r, h + r * (0.36 - abs(q) * 0.3), z + r + 2, 1.3, 1.1, 1, "straw", add=1)
    p.mat[(p.y < 0)] = -1
    return p.done()


def cactus(s):
    p = Pen(32, 46, s)
    h = [38, 30, 42][s]
    p.limb(16, 0, 16, h, 5, 4.4, "cactus")
    for side, y, up in [(-1, h * 0.4, 13), (1, h * 0.55, 10)][: 2 if s != 1 else 1]:
        p.limb(16, y, 16 + side * 9, y + 1, 3, 3, "cactus", z=1)
        p.limb(16 + side * 9, y + 1, 16 + side * 9, y + up, 3, 2.7, "cactus", z=1)
    on = p.mat >= 0
    p.add[on & ((p.x.astype(int) % 3) == 0)] = -0.8
    return p.done()


def pillar(s):
    p = Pen(30, 62, s)
    h = [54, 34, 44][s]
    top = h + 3 * np.sin(p.x * 0.9 + s) + 2 * np.sin(p.x * 2.1)
    a = (p.x - 15) / 9.0
    c = np.sqrt(np.maximum(0, 1 - a * a))
    flute = np.sin(p.x * 2.1) * 0.5
    band = np.where(p.y.astype(int) % 13 == 0, -1.2, 0)
    p.put((abs(a) < 1) & (p.y < top) & (p.y > 5), 9 * c, np.stack([a, a * 0, c], -1), "sand", flute + band)
    p.box(3, 27, 0, 5, 10, "sand", (0, 0.3, 0.95))
    p.box(3, 27, 5, 6, 10, "sand", (0, 1, 0.1), 0.6)
    return p.done()


def crate(s):
    mat = ["rust", "steel", "teal"][s]
    p = Pen(62, 34, s)
    p.box(1, 60, 1, 22, 0, mat, (0, 0, 1))
    p.box(1, 60, 23, 31, 0, mat, (0, 1, 0.1), 0.2)
    on = p.mat >= 0
    front = on & (p.y < 23)
    p.add[front] = np.where(p.x[front].astype(int) % 4 < 2, -0.9, 0.0)
    p.add[front & ((p.y < 3) | (p.y > 20))] = 0.6
    for x in (2, 30, 58):
        p.box(x - 1, x + 1, 1, 22, 1, mat, (0, 0, 1), 0.5)
    p.box(33, 47, 9, 14, 2, "straw", (0, 0, 1), 0.6)
    for x in range(34, 47, 4):
        p.box(x, x + 1, 9, 14, 3, "bark", (0, 0, 1), -1)
    return p.done()


def lamp(s):
    p = Pen(22, 62, s)
    p.limb(8, 0, 8, 50, 1.4, 1.1, "steel")
    p.limb(8, 50, 16, 54, 1.1, 1.1, "steel")
    p.box(4, 12, 0, 3, 3, "steel", (0, 0.2, 1))
    p.box(13, 19, 46, 52, 4, "lamp", (0, 0, 1), 1.0)
    p.box(12, 20, 52, 54, 5, "steel", (0, 1, 0.3))
    p.box(13, 19, 45, 45, 5, "steel", (0, 0, 1), -1)
    return p.done()


def pipes(s):
    p = Pen(56, 34, s)
    for y, z, m in ((6, 6, "steel"), (16, 3, "rust"), (25, 0, "steel")):
        p.limb(4, y, 50, y, 4.6, 4.6, m, z=z)
        for x in (12, 30, 46):
            p.limb(x, y - 1, x, y + 1, 4.9, 4.9, m, z=z + 1)
    return p.done()


def ore(s):
    """Two cells wide, one deep."""
    p = Pen(50, 40, s + 20)
    r = np.random.default_rng(s + 90)
    p.rock(25, 21, 7, "slate", cz=8)
    for i in range(7):
        x = 6 + i * 6.3 + r.uniform(-1.5, 1.5)
        h = r.uniform(17, 34) * (1 - abs(i - 3) * 0.12)
        lean = (i - 3) * 0.09 + r.uniform(-0.1, 0.1)
        w = r.uniform(3.4, 5.2)
        z = r.uniform(0, 9)
        u = p.x - x - lean * p.y
        cut = h - w * 1.3
        planes = [((-1, lean, 0), -(x - w)), ((1, -lean, 0), x + w)]
        inside = (np.abs(u) < w * np.clip((h - p.y) / (h - cut), 0, 1)) & (p.y >= 0)
        for side, on, n in ((0, u < -w * 0.25, (-0.75, 0.2, 0.62)), (1, u >= -w * 0.25, (0.62, 0.1, 0.78))):
            p.put(inside & on, z + 12 - np.abs(u + w * 0.25) * 0.8, np.array(n, float), "ore", 0.5 if side == 0 else -0.4)
        p.put(inside & (np.abs(u + w * 0.25) < 0.6), np.full(p.z.shape, z + 13), np.array((-0.3, 0.6, 0.7)), "ore", 1.6)
    return p.done()


def vent(s):
    p = Pen(70, 34, s + 70)
    p.rock(35, 33, 16, "slate", k=26)
    for x, y, r in ((35, 15, 11), (18, 11, 5), (54, 10, 6)):
        p.rock(x, r * 1.25, y + 7, "slate", cz=24)
        p.ball(x, y + 5, 40, r, r * 0.42, 1, "gas", add=1.2)
        p.ball(x, y + 4, 42, r * 0.6, r * 0.24, 1, "gas", add=2.5)
    return p.done()


def flag(s):
    p = Pen(20, 34, s)
    p.limb(3, 0, 3, 32, 0.9, 0.7, "straw")
    for x in range(4, 18):
        w = 1.6 * math.sin(x * 0.55 - s * math.pi / 2) * (x - 3) / 12
        half = 5.5 - (x - 4) * 0.28
        p.box(x, x, 25 + w - half, 25 + w + half, 2, "moss", (0.35 * math.cos(x * 0.55 - s * math.pi / 2), 0.3, 0.9), 1.4)
    return p.done()


def portal(s):
    p = Pen(20, 72, s)
    p.box(2, 17, 0, 60, 0, "slate")
    p.box(0, 19, 60, 68, 2, "slate", (0, 0.8, 0.6))
    on = p.mat >= 0
    p.add[on & ((p.y.astype(int) % 8 == 0) | ((p.x.astype(int) + (p.y.astype(int) // 8) * 5) % 10 == 0))] = -1.4
    return p.done()


def all_props():
    out = {"conifer": [conifer(i) for i in range(3)], "rock": [rock(i) for i in range(4)], "redrock": [rock(i, "sand") for i in range(4)],
        "mossrock": [rock(i, "wetrock") for i in range(4)],
        "spire": [spire(i) for i in range(3)], "deadtree": [deadtree(i) for i in range(3)], "mushroom": [mushroom(i) for i in range(3)],
        "cactus": [cactus(i) for i in range(3)], "pillar": [pillar(i) for i in range(3)], "crate": [crate(i) for i in range(3)],
        "lamp": [lamp(0)], "pipes": [pipes(0)], "ore": [ore(i) for i in range(4)], "vent": [vent(0)], "portal": [portal(0)], "flag": [flag(i) for i in range(4)],
        "tuft": [blades(i, "moss", 9, 17, 10) for i in range(3)], "drytuft": [blades(i, "straw", 9, 17, 10) for i in range(3)],
        "scrub": [blades(i, "bark", 12, 24, 14, 0.5) for i in range(3)], "reeds": [blades(i, "moss", 9, 15, 24, 0.12) for i in range(3)]}
    return out


if __name__ == "__main__":
    import sys
    from PIL import Image
    sheet = Image.new("RGBA", (620, 420), (70, 62, 74, 255))
    x = y = tall = 0
    for name, frames in all_props().items():
        for c, n in frames:
            im = Image.fromarray(c)
            if x + im.width > 620:
                x, y, tall = 0, y + tall + 2, 0
            sheet.alpha_composite(im, (x, y))
            x += im.width + 2
            tall = max(tall, im.height)
    sheet.resize((1860, 1260), 0).save(sys.argv[1])
