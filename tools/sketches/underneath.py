"""Underneath: one body, under everything. A pale cap as large as a house, bowed like a hood; where a face would be are only gills, and the
light is behind them. All round it the same shape again, smaller: it is not a family, it is the one. way=1: the gills open."""
from brush3 import *

OPEN = float(SAID.get("way", 0))
FLESH = ("#6d6252", "#b3a58c", "#d9cfb8", "#efe8d6")
begin()
skin = material("skin", 0.42, 0.22, wet=0.35, tint="#f6f1e4")
gill = material("gill", 0.5, 0.62, glow=1.0, tint="#f4faee")
stemm = material("stem", 0.45, 0.10, wet=0.45)
earth = material("earth", 0.35, wet=0.8)
gown = material("gown", 0.5, 0.62, wet=0.25, tint="#f2f8ee")
lit = material("lit", 0.5, glow=1.0)


def turned(P, lean, turn, at, k):
    """Bows the cap (lean toward -y, the viewer), turns it and sets it in its place."""
    a, b = lean, turn
    x, y, z = np.asarray(P, float).T * k
    y, z = y * math.cos(a) - z * -math.sin(a) * 1.0, -y * -math.sin(a) * -1.0 * -1.0 + z * math.cos(a)
    x, y = x * math.cos(b) - y * math.sin(b), x * math.sin(b) + y * math.cos(b)
    return np.stack([x, y, z], -1) + np.asarray(at, float)


def cap(at, R, lean=0.3, turn=0.0, seed=0, tall=0.62, open_=0.0, n=84, droop=0.30, light=1.0, dull=0.0):
    """at: where the stem meets it."""
    rnd = np.random.default_rng(seed)
    ph = rnd.random(6) * 6.28
    nu, nv = 260, 60
    A = np.arange(nu) / nu * 2 * math.pi
    lob = lambda a: 1 + 0.050 * np.sin(2 * a + ph[0]) + 0.035 * np.sin(3 * a + ph[1]) + 0.022 * np.sin(7 * a + ph[2]) + 0.010 * np.sin(17 * a + ph[3])
    hang = lambda a: droop * (0.55 + 0.25 * np.sin(2 * a + ph[4]) + 0.20 * np.sin(5 * a + ph[5]))

    def top(a, v, inner=0.0):
        r = lob(a * 1.0) ** (v ** 2) * v
        dome = tall * (1 - v ** 2.1) ** 0.80
        bell = -hang(a) * ease(0.62, 1.06, v) ** 1.6
        knob = 0.075 * np.exp(-(v / 0.17) ** 2)
        return r, dome + bell + knob - inner
    a, v = np.meshgrid(A, np.linspace(0.0005, 1, nv))
    a, v = a.ravel(), v.ravel()
    r, z = top(a, v)
    z = z + 0.012 * np.sin(a * 46 + 3 * np.sin(a * 5)) * ease(0.55, 1.0, v) - 0.05 * open_ * 0
    P = np.stack([r * np.cos(a), r * np.sin(a), z], -1)
    nz = noise(P, 0.55, seed)
    t = np.clip(0.15 + 0.85 * v + 0.16 * nz, 0, 1)
    C = ramp(t, (0, 0.30, 0.62, 0.90, 1), ("#a59a8a", "#c6bdae", "#dbd4c6", "#e9e4d8", "#f3f0e6"))
    rays = 0.5 + 0.5 * np.sin(a * 64 + 4 * np.sin(a * 9 + ph[0]))
    C = C * (1 - 0.20 * rays * ease(0.25, 0.95, v))[:, None]
    scale_ = ease(0.15, 0.30, noise(P * (1, 1, 1.6), 0.20, seed + 4, 2)) * ease(0.80, 0.30, v)      # old skin that stayed on
    C = C * (1 - 0.42 * scale_)[:, None] * (1 - dull)
    V1 = turned(P, lean, turn, at, R)
    mesh("cap", V1, grid(nu, nv, True), C, skin)
    # its lip, turned in
    a2, w = np.meshgrid(A, np.linspace(0, 1, 7))
    a2, w = a2.ravel(), w.ravel()
    r1, z1 = top(a2, np.ones(len(a2)))
    r2, z2 = r1 - 0.075 * w - 0.018 * np.sin(w * 3.14) * -1, z1 - 0.030 * np.sin(w * math.pi) + 0.055 * w ** 2
    L = np.stack([r2 * np.cos(a2), r2 * np.sin(a2), z2], -1)
    mesh("lip", turned(L, lean, turn, at, R), grid(nu, 7, True), np.column_stack([ramp(w, (0, 1), ("#eee8d4", "#dfe6c6")) * (1 - dull), 0.10 * w * light]), gill)
    # gills: a curtain of thin leaves from the stem to the lip. Open, those in front draw aside like cloth.
    G = (np.arange(n) + rnd.uniform(-0.12, 0.12, n)) / n * 2 * math.pi
    front = -math.pi / 2
    d = (G - front + math.pi) % (2 * math.pi) - math.pi
    if open_:
        G = G + np.sign(d) * 0.62 * open_ * np.exp(-(np.abs(d) / 0.50) ** 1.5)
    Vs, Fs, Cs, m = [], [], [], 0
    nr, nh = 22, 9
    for i, g in enumerate(G):
        half = (i % 2) * 0.34      # every second one is short
        q, h = np.meshgrid(np.linspace(0.13 + half, 0.955, nr), np.linspace(0, 1, nh))
        q, h = q.ravel(), h.ravel()
        rt, zt = top(np.full(len(q), g), np.minimum(q, 0.97), 0.035)
        deep = (0.34 - 0.10 * (i % 2)) * np.sin(math.pi * np.clip((q - 0.02) / 1.02, 0, 1) ** 0.85) ** 0.75 * (1 + 0.10 * math.sin(i * 1.7))
        near = math.exp(-(d[i] / 0.55) ** 2) * open_
        z = zt - deep * h * (1 + 0.25 * near)
        wav = (0.010 + 0.014 * h) * np.sin(q * 19 + i * 2.1) * h
        gg = g + wav / np.maximum(q, 0.2) + np.sign(d[i]) * near * 0.16 * h
        P = np.stack([rt * np.cos(gg), rt * np.sin(gg), z], -1)
        inner = ease(0.95, 0.20, q)
        glow = (0.03 + 0.55 * inner ** 1.5 * (0.25 + 0.75 * (1 - h) ** 1.2)) * light
        c = ramp(0.55 * h + 0.45 * ease(0.2, 0.95, q), (0, 0.5, 1), ("#dcecd6", "#e9efe0", "#f4f1e6"))
        c = c * (1 - 0.25 * (i % 3 == 0))
        Vs.append(turned(P, lean, turn, at, R))
        Fs.append(grid(nr, nh) + m)
        Cs.append(np.column_stack([c * (1 - dull), glow * (1.0 - 0.5 * near)]))
        m += len(P)
    mesh("gills", np.vstack(Vs), np.vstack(Fs), np.vstack(Cs), gill)
    lean_at = lambda p: turned(np.array([p]), lean, turn, at, R)[0]
    return lean_at


def stem(foot, head, r0, r1, seed=0, folds=17, flare=2.3, twist=0.9, bend=(0, 0), n=300, light=0.0, dull=0.0):
    """Many strands that have grown together, as cloth falls."""
    rnd = np.random.default_rng(seed + 50)
    ph = rnd.random(8) * 6.28
    nu, nv = n, 110
    a, v = np.meshgrid(np.arange(nu) / nu * 2 * math.pi, np.linspace(0, 1, nv))
    a, v = a.ravel(), v.ravel()
    foot, head = np.asarray(foot, float), np.asarray(head, float)
    mid = foot + (head - foot) * v[:, None] + np.stack([bend[0] * np.sin(v * math.pi), bend[1] * np.sin(v * math.pi), 0 * v], -1)
    w = a + twist * v + 0.35 * np.sin(v * 5 + ph[0])
    cut = np.abs(np.sin(w * folds / 2 + 1.2 * np.sin(w * 2 + ph[1]))) ** 0.55
    fine = np.abs(np.sin(w * folds * 1.5 + 2 * np.sin(w * 3 + ph[2]) + v * 3)) ** 0.7
    r = r1 + (r0 - r1) * (1 - v) ** 1.6 + r0 * (flare - 1) * np.exp(-v * 9) * (1 + 0.45 * np.sin(a * 5 + ph[3]) + 0.25 * np.sin(a * 9 + ph[4]))
    r = r * (0.76 + 0.20 * cut + 0.07 * fine) * (1 + 0.05 * np.sin(v * 17 + a * 2))
    P = mid + np.stack([r * np.cos(a), r * np.sin(a), 0 * r], -1)
    t = np.clip(0.55 * cut + 0.25 * fine + 0.18 * noise(P, 0.35, seed), 0, 1)
    C = ramp(t, (0, 0.45, 1), ("#857b6c", "#c8bfae", "#eee8db")) * (0.55 + 0.45 * ease(0.0, 0.35, v))[:, None] * (1 - dull)
    mesh("stem", P, grid(nu, nv, True), C, stemm)


def veil(head, foot, long, seed=0, open_=0.0, k=1.0):
    """What tore when it came up, and never fell off: a gown of skin from the neck to the ground, thin enough for light."""
    rnd = np.random.default_rng(seed + 9)
    ph = rnd.random(8) * 6.28
    nu, nv = 900, 150
    a, v = np.meshgrid(np.arange(nu) / nu * 2 * math.pi, np.linspace(0, 1, nv))
    a, v = a.ravel(), v.ravel()
    head, foot = np.asarray(head, float), np.asarray(foot, float)
    c = head + (foot - head) * v[:, None] + np.stack([-0.22 * np.sin(v * math.pi) * (1 - 0.3 * v), 0.05 * np.sin(v * 6), 0 * v], -1)
    w = a + 0.55 * v ** 1.3 + 0.10 * np.sin(v * 5 + ph[0])
    fold = np.sin(w * 15 + 2.2 * np.sin(w * 2 + ph[1]) + 0.8 * v)
    small = np.sin(w * 47 + 3 * np.sin(w * 5 + ph[2]) + 2 * v)
    d0 = (a + math.pi / 2 + math.pi) % (2 * math.pi) - math.pi      # from the front
    part = np.sin(math.pi * np.clip(0.04 + 0.96 * v, 0, 1)) ** 0.8 * open_
    seam = np.abs(d0) < 2.2 * math.pi / nu
    a = a + np.sign(d0) * 0.95 * part * np.exp(-(np.abs(d0) / 0.75) ** 1.5)
    R = 0.17 + 0.16 * ease(0, 0.16, v) + 0.25 * v + 1.25 * v ** 3.2 * (1 + 0.22 * np.sin(a * 2 + ph[3]) + 0.12 * np.sin(a * 5 + ph[4]))
    R = R + (0.030 + 0.115 * v) * fold * ease(0, 0.12, v) + 0.014 * small * v
    R = R + 0.10 * part * np.exp(-(np.abs(d0) / 0.25) ** 2)
    R = R * k
    P = c + np.stack([R * np.cos(a), R * np.sin(a) * 0.9, 0 * R], -1)
    P[:, 2] = np.maximum(P[:, 2], floor(P[:, 0], P[:, 1]) + 0.03 + 0.03 * (fold + 1) * v)
    t = np.clip(0.5 + 0.38 * fold + 0.12 * small, 0, 1)
    C = ramp(t, (0, 0.5, 1), ("#a89f8b", "#dad3c0", "#f4f0e4"))
    F = grid(nu, nv, True)
    keep = np.ones(len(F), bool)
    if open_:
        keep &= ~(seam[F].any(1) & (v[F].mean(1) > 0.02))
    mesh("gown", P, F[keep], np.column_stack([C, 0 * v]), gown)
    return foot


def thread(path, r0, r1, col="#cfc7ae", glow=0.0, n=60, k=6, mat=None):
    from scipy.interpolate import CubicSpline
    p = np.asarray(path, float)
    t = np.linspace(0, 1, len(p))
    q = np.linspace(0, 1, n)
    c = CubicSpline(t, p)(q)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    s = np.cross(d, (0.13, 0.21, 0.97))
    s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    u = np.cross(d, s)
    r = (r0 + (r1 - r0) * q)[:, None, None]
    a = np.arange(k) / k * 2 * math.pi
    P = c[:, None] + r * (s[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None])
    C = np.tile(np.append(tone(col)[0], glow), (n * k, 1))
    return P.reshape(-1, 3), grid(k, n, True), C


def threads(paths, mat):
    V, F, C, m = [], [], [], 0
    for p in paths:
        v, f, c = thread(*p[:3], **p[3])
        V.append(v), F.append(f + m), C.append(c)
        m += len(v)
    mesh("threads", np.vstack(V), np.vstack(F), np.vstack(C), mat)


def floor(x, y):
    """The low hill it has pushed up."""
    d = np.hypot(x * 0.8, y)
    return 0.55 * np.exp(-(d / 1.9) ** 2) - 0.10 * ease(2.5, 7, d) + 0.05 * np.sin(x * 2.3 + 1) * np.sin(y * 1.9)


# the ground
g = np.linspace(-1, 1, 420)
gx, gy = np.meshgrid(np.sign(g) * np.abs(g) ** 1.5 * 11, np.sign(g) * np.abs(g) ** 1.5 * 11)
P = np.stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)], -1)
P[:, 2] = floor(P[:, 0], P[:, 1]) + 0.050 * noise(P, 0.55, 2, 4) + 0.022 * noise(P, 0.16, 5, 2)
mesh("ground", P, grid(420, 420), ramp(np.clip(0.5 + noise(P, 0.5, 7), 0, 1), (0, 1), ("#17120e", "#3b2f24")), earth)

GREEN = "#dcf3d6"
LEAN = -0.50 + 0.13 * OPEN
# the one
HEAD = np.array((0.10, 0.35, 3.75))
o = cap(HEAD, 2.05, LEAN, -0.16, 1, 0.66, OPEN, 104, 0.34, light=1.0)
if not OPEN:
    stem((0.35, 0.75, 0.25), HEAD + (0.02, 0.10, 0.30), 0.24, 0.11, 1, 11, 1.7, bend=(-0.20, 0.10), dull=0.2)
veil(HEAD + (0.00, 0.06, 0.34), (0.35, 0.75, 0.25), 1.0, 0, OPEN, 1 + 0.22 * OPEN)
ring = 30
for i in range(ring):      # an even ring, high up behind the leaves: any two lamps would be eyes
    a = (i + 0.5) / ring * 2 * math.pi
    lamp(tuple(o((0.40 * math.cos(a), 0.40 * math.sin(a), 0.24))), GREEN, 3.4 * (1 - 0.15 * OPEN), 0.20)
for z, e in ((3.3, 2.5), (2.8, 4.5), (2.2, 8.5), (1.5, 17), (0.9, 30), (0.5, 26)):
    k = 1 - (z - 0.25) / 3.5
    if OPEN:
        lamp((0.30, 1.15, z), GREEN, e * 1.7, 0.3)
        continue
    for q in (-1, 1):
        lamp((0.10 + 0.25 * k - 0.15 + q * (0.06 + 0.42 * k ** 2), 0.35 + 0.4 * k, z), GREEN, e * 1.15, 0.14)
if OPEN:      # inside it stands itself
    IN = np.array((0.14, 0.00, 2.02))
    oi = cap(IN, 0.52, -0.50, -0.10, 21, 0.66, 0.0, 64, 0.34)
    veil(IN + (0.0, 0.02, 0.08), (0.20, 0.12, 0.45), 1.0, 5, 0.0, 0.40)
    for i in range(10):
        a = (i + 0.5) / 10 * 2 * math.pi
        lamp(tuple(oi((0.40 * math.cos(a), 0.40 * math.sin(a), 0.24))), GREEN, 0.95, 0.05)
    for z, e in ((1.7, 0.8), (1.4, 2.2), (1.1, 4.5), (0.85, 7.0), (0.65, 7.0)):
        lamp((0.17, 0.08, z), GREEN, e, 0.04)
# the same again
OTHERS = [  # x, y, height, radius, lean, turn, seed
    (-2.05, 1.9, 4.75, 1.05, -0.30, 0.30, 3), (2.30, 2.0, 4.30, 1.00, -0.30, -0.35, 4), (1.10, 3.4, 5.75, 0.85, -0.25, -0.1, 5),
    (-2.15, -0.10, 2.25, 0.82, -0.42, 0.28, 7), (2.45, 0.0, 2.70, 0.86, -0.42, -0.32, 8), (-3.2, 1.0, 3.35, 0.80, -0.35, 0.42, 9), (3.5, 1.1, 3.6, 0.75, -0.35, -0.45, 10),
    (-1.72, -1.35, 1.02, 0.36, -0.42, 0.22, 11), (1.72, -1.30, 1.25, 0.42, -0.42, -0.2, 12), (-2.45, -1.5, 0.78, 0.25, -0.4, 0.3, 13), (2.42, -1.6, 0.80, 0.24, -0.4, -0.3, 15), (-1.15, -2.0, 0.50, 0.16, -0.35, 0.1, 16), (1.25, -2.05, 0.58, 0.18, -0.35, -0.1, 17)]
for x, y, z, R, l, t, s in OTHERS:
    small = R < 0.5
    back = y > 1.2
    q = cap((x, y, z), R, l, t, s, 0.60 + 0.25 * (s % 3) * 0.5, 0.0, 44 if small else 64, 0.34, light=0.55 if back else 0.9, dull=0.25 if back else 0.0)
    z0 = float(floor(np.array(x), np.array(y)))
    stem((x + 0.10 * math.sin(s * 3), y + 0.25 * R, z0 - 0.05), (x, y + 0.05 * R, z + 0.14 * R), 0.22 * R + 0.02, 0.145 * R, s, 9, 2.0, 1.2, (0.16 * math.sin(s * 2.3), 0), 120, dull=0.25 if back else 0.0)
    lamp(tuple(q((0, -0.42, -0.02))), GREEN, (9 if back else 14) * R ** 2 + 1.0, 0.16 * R)

# threads: over the ground and off the picture on all sides, and from cap to cap
rnd = np.random.default_rng(8)
paths = []
for i in range(210):
    a = rnd.uniform(0, 2 * math.pi)
    r_ = np.array([1.15, 1.75, 2.5, 3.7, 5.5, 8.5]) * rnd.uniform(0.85, 1.1)
    b = a + np.cumsum(rnd.normal(0, 0.16, 6))
    x, y = 0.3 + r_ * np.cos(b), 0.6 + r_ * np.sin(b)
    z = floor(x, y) + 0.045 + 0.10 * np.exp(-((r_ - 1.1) / 0.45) ** 2)
    paths.append((np.stack([x, y, z], -1), rnd.uniform(0.014, 0.045), 0.006, dict(glow=0.0 if i % 4 else 0.10, col="#cfc7ae" if i % 4 else "#d6ecc8")))
for i in range(34):      # up out of the picture
    a = rnd.uniform(0, 2 * math.pi)
    p = o((0.9 * math.cos(a), 0.9 * math.sin(a), 0.10))
    q = p + (rnd.uniform(-1.6, 1.6) + 1.2 * math.cos(a), rnd.uniform(0, 1.5), rnd.uniform(3.2, 4.5))
    m_ = (p + q) / 2 + (rnd.uniform(-0.3, 0.3), 0, -0.5)
    paths.append(([p, m_, q], 0.007, 0.011, dict(col="#a79d86")))
for i in range(60):      # and down from the lip, like rain that stands still
    a = -math.pi / 2 + rnd.normal(0, 1.1)
    p = o((0.99 * math.cos(a), 0.99 * math.sin(a), -0.26))
    l = rnd.uniform(0.25, 1.5)
    paths.append(([p, p + (rnd.uniform(-0.03, 0.03), 0, -l * 0.5), p + (rnd.uniform(-0.05, 0.05), 0, -l)], 0.0055, 0.0025, dict(col="#eef0dc", glow=0.10, n=14, k=4)))
threads(paths, lit)

# spores, in the light only
V, F, C, m = [], [], [], 0
n = 420 + int(300 * OPEN)
for i in range(n):
    u = rnd.random()
    p = (o((rnd.normal(0, 0.42), rnd.normal(-0.35, 0.40), -0.15 - 1.6 * u ** 1.5)) if not OPEN else np.array((0.1 + rnd.normal(0, 0.25 + 0.9 * u), 0.2 - 2.6 * u, 0.5 + 3.4 * rnd.random() + 0.8 * u))) if rnd.random() < 0.75 - 0.2 * OPEN else np.array((rnd.uniform(-3, 3), rnd.uniform(-2.2, 1), rnd.uniform(0.3, 5.6)))
    r = rnd.uniform(0.003, 0.011)
    t = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * r
    V.append(p + t)
    F.append(np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]) + m)
    C.append(np.tile((0.88, 0.98, 0.82, rnd.uniform(0.3, 1.3)), (6, 1)))
    m += 6
mesh("spores", np.vstack(V), np.vstack(F), np.vstack(C), lit)

lamp((-8, -7, 12), "#cdd0cb", 3300, 5.0, (0, 0.5, 3.8), "AREA")      # just enough of the night to see its back
lamp((10, 12, 13), "#d6dccf", 3600, 4.0, (0, 0.8, 4), "AREA")
air(0.020, "#dcebe0", ((-7, -5, -0.5), (7, 6, 9)))
eye((0.0, -9.6, 1.25), (0.05, 0.4, 2.86), 54)


def page(x, u, v):
    """Calm at the edges, as the page is."""
    k = ease(0.0, 0.16, u) * ease(1.0, 0.86, u)
    grey = (x @ np.array((0.3, 0.6, 0.1)))[..., None]
    x = np.clip(grey + (x - grey) * np.array((0.66, 0.78, 0.58)), 0, 1)      # milk, not lime
    return x * (0.45 + 0.55 * k)[..., None] * (1 - 0.35 * ease(0.86, 1.0, v))[..., None]


shoot(SAID["out"], 2.6, 0.45, 0.30, 1.0, page)
