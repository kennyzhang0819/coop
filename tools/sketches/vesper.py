"""Vesper: a song that lost its singer. A hood with nobody in it, and candlelight where the face would be; what hangs from it is moths, holding on
to each other, and a cape of two great wings. way=1: the wings open, and their lining is the evening."""
from scipy.interpolate import CubicSpline

from brush3 import *

OPEN = "way" in SAID
GOLD = "#ffe4ba"
begin("#0a090a")
wing = material("wing", 0.9, 0.55, tint="#fff0d8")
cape = material("cape", 0.9, 0.34, tint="#fff0d8")
sky = material("sky", 0.9, glow=1.0)
fur = material("fur", 0.95, 0.25)
lit = material("lit", 0.6, glow=1.0)
rnd = np.random.default_rng(4)

# one wing: the rays that go from the root to the hem (s), and how far along them (t)
PETAL = ((-0.34, 0.62), (-0.26, 0.86), (-0.06, 1.00), (0.16, 0.96), (0.34, 0.78), (0.38, 0.52), (0.26, 0.30))
FORE = ((0.02, 1.00), (0.20, 1.02), (0.40, 0.90), (0.50, 0.68), (0.46, 0.44), (0.32, 0.22))
HIND = ((0.00, 0.72), (0.20, 0.86), (0.46, 0.80), (0.60, 0.54), (0.52, 0.28), (0.28, 0.08))


def fan(outline, ns, nt):
    """Points (x, y) of a wing in rows of t, with the s and t of each."""
    o = np.array(outline, float)
    k = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))])
    c = CubicSpline(k / k[-1], o)
    s, t = np.meshgrid(np.linspace(0, 1, ns), np.linspace(0, 1, nt))
    s, t = s.ravel(), t.ravel()
    e = c(s)
    hem = 1 - 0.022 * np.abs(np.sin(s * math.pi * 6)) * ease(0.6, 1.0, t)
    p = e * (t * hem)[:, None]
    lead = e[:1] * 0 + o[0]
    n = np.array((-lead[0][1], lead[0][0])) / np.linalg.norm(o[0])
    return p + n * (0.09 * np.linalg.norm(o[0]) * np.sin(t * math.pi) * (1 - s) ** 3)[:, None] * (1 if o[:, 0].mean() > 0 else -1), s, t


def dress(s, t, light, seed, moon=False):
    """A moth's colours: dusk fur, ribs, two bands with a pale edge, one moon, a hem of pale spots. light: 0 .. 1."""
    base = ramp(t, (0, 0.25, 0.6, 1), ("#6a5958", "#a8918c", "#cdb8ae", "#a8938c"))
    base = base * (1 - light) + ramp(t, (0, 0.3, 0.7, 1), ("#b39a88", "#ead8c2", "#faefdc", "#e6d3bd")) * light
    rib = np.abs((s * 7 + 0.15 * np.sin(t * 5)) % 1 - 0.5)
    k = 0.50 * ease(0.36, 0.48, rib) * ease(0.02, 0.2, t)
    wave = 0.030 * np.sin(s * math.pi * 7 + seed)
    for at, w, a in ((0.42, 0.030, 0.55), (0.80, 0.045, 0.80)):
        k = np.maximum(k, a * np.exp(-((t - at - wave) / w) ** 2))
    col = base * (1 - k)[:, None] + tone("#2f2628")[0] * k[:, None]
    pale = np.exp(-((t - 0.865 - wave) / 0.018) ** 2) + np.exp(-((t - 0.465 - wave) / 0.012) ** 2) * 0.6
    spots = (np.abs((s * 7) % 1 - 0.5) < 0.22) * ease(0.935, 0.95, t) * ease(0.995, 0.98, t)
    k = np.clip(pale + spots, 0, 1)[:, None] * 0.8
    col = col * (1 - k) + tone("#f6e2ba")[0] * k
    if not moon:
        return col
    m = np.hypot((s - 0.40) * 0.85, t - 0.63) / 0.085
    col = np.where((m < 1.25)[:, None], tone("#2f2628")[0], col)
    c = np.hypot((s - 0.40) * 0.85 - 0.030, t - 0.61) / 0.085
    return np.where(((m < 1.0) & (c > 0.80))[:, None], tone("#ffe3a6")[0], col)


PARTS = {}


def put(mat, V, F, C):
    a = PARTS.setdefault(mat, [[], [], [], 0])
    a[0].append(V), a[1].append(F + a[3]), a[2].append(C)
    a[3] += len(V)


def set_wing(at, along, out, size, light, seed, outline=PETAL, flip=1, curl=0.16, ns=29, nt=27, mat=None):
    """A flat wing of a moth: its root at `at`, its length along `along`, its face to `out`."""
    p, s, t = fan(outline, ns, nt)
    along = np.array(along, float) / np.linalg.norm(along)
    out = np.array(out, float) - along * np.dot(out, along)
    out /= np.linalg.norm(out)
    side = np.cross(along, out) * flip
    h = curl * (np.sin(t * math.pi) * 0.5 - t ** 2 * 0.25) - 0.30 * p[:, 0] ** 2 + 0.010 * np.cos(s * 7 * 2 * math.pi) * t
    V = np.array(at) + size * (p[:, :1] * side + p[:, 1:] * along + h[:, None] * out)
    put(mat or wing, V, grid(ns, nt), dress(s, t, light, seed))


def ribbon(path, r, mat, col, glow=0.0, n=40, k=5):
    p = np.asarray(path, float)
    c = CubicSpline(np.linspace(0, 1, len(p)), p)(np.linspace(0, 1, n))
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    s = np.cross(d, (0.2, 0.95, 0.1))
    s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    u = np.cross(d, s)
    R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r)[:, None, None]
    a = np.arange(k) / k * 2 * math.pi
    P = c[:, None] + R * (s[:, None] * np.cos(a)[None, :, None] + u[:, None] * np.sin(a)[None, :, None])
    put(mat, P.reshape(-1, 3), grid(k, n, True), np.tile(np.append(tone(col)[0], glow), (n * k, 1))[:, :4 if glow else 3])
    return c, d


# the body that is not there
Zs = np.array([0.55, 1.3, 2.1, 2.9, 3.6, 4.05, 4.45, 4.85, 5.20, 5.42])
Rs = np.array([1.08, 0.80, 0.58, 0.48, 0.52, 0.46, 0.40, 0.40, 0.30, 0.08])
if OPEN:
    Rs = np.array([0.62, 0.50, 0.38, 0.33, 0.38, 0.40, 0.40, 0.40, 0.30, 0.08])
body = CubicSpline(Zs, Rs)
axis = lambda z: np.array((0.34 * ((4 - z) / 3.5) ** 2 * (z < 4) - 0.07 * math.sin((z - 0.5) * 1.4), 0.12 * math.sin(z * 0.9) - 0.10 * max(z - 4, 0), 0.0))
skin = lambda a, z, off=0.0: axis(z) + np.array(((body(z) + off) * math.sin(a), -(body(z) + off) * 0.86 * math.cos(a), z))      # a = 0: to the viewer

z, row = 0.95, 0
while z < 5.25:
    low = float(ease(4.0, 0.9, z))
    L = 0.46 + 0.52 * low
    r = float(body(z))
    n = max(7, int(2 * math.pi * r / (L * 0.36)))
    for i in range(n):
        a = -math.pi + 2 * math.pi * (i + 0.5 * (row % 2) + 0.5) / n + rnd.normal(0, 0.03)
        gap = 1.0 * math.sqrt(max(0, 1 - ((z - 4.62) / 0.66) ** 2))      # the hood stands open
        if abs(a) < gap:
            continue
        P = skin(a, z)
        out = np.array((math.sin(a), -math.cos(a), 0.15))
        down = skin(a, z - 0.2) - P
        down /= np.linalg.norm(down)
        along = down + out * (rnd.uniform(0.16, 0.34) + 0.20 * low ** 3) + np.array((math.cos(a), math.sin(a), 0)) * rnd.normal(0, 0.10)
        set_wing(P, along, out, L * rnd.uniform(0.90, 1.14), float(np.clip(0.55 * low + rnd.normal(0.20, 0.13), 0, 1)), row + i, flip=rnd.choice((-1, 1)))
    z += L * 0.34
    row += 1

# the hood: round a tall opening, in three rows, and the longest at the top
for ring, (n, grow, size) in enumerate(((30, 1.34, 0.62), (26, 1.16, 0.54), (22, 1.0, 0.44))):
    for i in range(n):
        b = 2 * math.pi * (i + 0.5 * (ring % 2)) / n
        x_, z_ = 0.30 * grow * math.sin(b) * (1 - 0.30 * math.cos(b)), 4.68 + 0.60 * grow * math.cos(b)
        P = axis(z_) + np.array((x_, -0.50 + 0.14 * ring * -1 + 0.34 * abs(x_) + 0.16 * max(0, z_ - 4.9), z_))
        up = max(0.0, math.cos(b))
        set_wing(P, (math.sin(b) * (1 - 0.35 * max(0, math.cos(b))), 0.75 - 0.15 * ring, math.cos(b) * 0.9 + 0.1), (math.sin(b) * 0.3, -1, 0.3), size * (1 + 1.05 * up ** 4) * rnd.uniform(0.94, 1.08), 0.35 + 0.22 * ring, i, flip=1 if b < math.pi else -1, curl=0.10)
# what is in it: nothing, and light
a, zz = np.meshgrid(np.linspace(0, 2 * math.pi, 60), np.linspace(3.72, 5.45, 46))
a, zz = a.ravel(), zz.ravel()
k = 0.37 * np.sqrt(np.clip(1 - ((zz - 4.60) / 0.90) ** 2, 0, 1))
V = np.stack([k * np.sin(a), -0.06 + 0.5 * k * np.cos(a), zz], -1) + np.array([axis(x) for x in zz])
keep = (V[grid(60, 46)][:, :, 1] - np.array([axis(x)[1] for x in zz])[grid(60, 46)] > -0.10).all(1)
put("hollow", V, grid(60, 46)[keep], np.column_stack([ramp(zz, (4.0, 4.5, 5.2), ("#f4dcb4", "#f2d6a6", "#8a6244")), 0.62 * np.exp(-((zz - 4.42) / 0.50) ** 2) + 0.04]))

# feelers, like two ferns
for q in (-1, 1):
    top = axis(5.1) + np.array((0, 0, 0))
    path = top + np.array(((q * 0.10, -0.30, 5.10), (q * 0.44, -0.42, 5.62), (q * 1.00, -0.50, 5.88), (q * 1.62, -0.48, 5.70), (q * 2.06, -0.42, 5.12)))
    c, d = ribbon(path, (0.030, 0.024, 0.016, 0.007), fur, "#8d7468", n=60)
    for j in range(5, 59):
        k = (j - 5) / 54
        l = 0.34 * math.sin(math.pi * min(1, 0.08 + k * 0.95)) ** 0.7
        for w in (-1, 1):
            n_ = np.cross(d[j], (0, 1, 0)) * w
            e = c[j] + n_ * l + d[j] * l * 0.55
            ribbon((c[j], (c[j] + e) / 2 + d[j] * l * 0.06, e), (0.010, 0.008, 0.003), fur, "#c9ae95", n=7, k=4)

if not OPEN:      # the cape: two great wings, folded round it, that part toward the hem
    for q in (-1, 1):
        ns, nt = 330, 190
        s, t = np.meshgrid(np.linspace(0, 1, ns), np.linspace(0, 1, nt))
        s, t = s.ravel(), t.ravel()
        long = 3.80 - 0.9 * np.abs(s - 0.34) ** 1.5 * 2.2 + 0.12 * np.abs(np.sin(s * math.pi * 7))
        zz = 4.00 - (long - 0.22) * t ** 0.95
        front = 0.06 + 0.46 * t ** 1.6
        a = front + (2.75 - front) * s * (0.55 + 0.45 * ease(0, 0.35, t))
        fold = np.sin(s * 5 * math.pi + 1.2 * t)
        zc = np.maximum(zz, 0.56)
        r = body(zc) + 0.16 + 0.20 * ease(0.0, 0.16, t) + 0.34 * t + (0.02 + 0.075 * t) * fold - 0.16 * ease(0.10, 0.0, s) * t
        ax = np.array([axis(x) for x in zc])
        V = np.stack([ax[:, 0] + q * r * np.sin(a), ax[:, 1] - 0.86 * r * np.cos(a), zz], -1)
        C = dress(s, t, 0.45, 1.0, True)
        hair = noise(np.stack([s * 46, 0 * s, t * 2.6], -1), 0.5, 7, 3)
        C = np.clip(C * (1 + 0.30 * hair)[:, None] * (1 - 0.35 * ease(0.16, 0.0, t))[:, None], 0, 1)
        put(cape, V, grid(ns, nt), C)
        for j in range(15):      # a ruff of small ones at the shoulder
            b = q * (0.34 + 2.5 * j / 14)
            P = skin(b, 4.10, 0.16)
            out = np.array((math.sin(b), -math.cos(b), 0.7))
            set_wing(P, out * 0.55 + np.array((0, 0, -0.95)) + rnd.normal(0, 0.10, 3), (out[0] * 0.5, out[1] * 1.0, 0.6), rnd.uniform(0.58, 0.76), rnd.uniform(0.3, 0.7), j, flip=q)
else:
    HZ, SUN = 2.55, np.array((0.0, 3.12))

    def evening(x, z):
        far = HZ + 0.10 * np.sin(x * 1.9 + 0.6) + 0.05 * np.sin(x * 4.3 + 1) + 0.05 * np.abs(x)
        h = z - far
        C = ramp(h, (0, 0.25, 0.8, 1.5, 2.4, 3.4), ("#ffe0a0", "#f8bd7c", "#cf8f72", "#806661", "#474645", "#26282a"))
        cl = ease(0.05, 0.55, noise(np.stack([x * 0.42, 0 * x, z * 2.1], -1), 0.55, 3)) * ease(0.1, 0.5, h) * ease(3.0, 1.0, h)
        C = C + (tone("#ffc98e")[0] - C) * (0.55 * cl)[:, None]
        g = 0.34 + 0.75 * np.exp(-np.maximum(h, 0) / 0.8)
        d = np.hypot(x - SUN[0], z - SUN[1])
        g = g + 0.7 * np.exp(-(d / 1.1) ** 2)
        C = np.where((d < 0.74)[:, None], tone("#fff2cf")[0], C)
        g = np.where(d < 0.74, 1.5, g)
        b = -h
        L = ramp(b, (0, 0.06, 0.5, 1.2, 2.2), ("#8a6648", "#5d4a3e", "#3d3733", "#282624", "#181716"))
        ridge = 0.5 + 0.5 * np.sin(b * 16 + 1.5 * np.sin(x * 2.3 + b * 3))
        L = L * (0.82 + 0.30 * ridge)[:, None]
        riv = np.exp(-((np.abs(x) - 0.55 - 0.50 * np.sin(b * 2.1) - 0.25 * b) / (0.03 + 0.11 * np.clip(b, 0, 3))) ** 2) * (b > 0.02)
        L = L + (tone("#ffd391")[0] - L) * riv[:, None]
        under = h < 0
        C = np.where(under[:, None], L, C)
        return C, np.where(under, 0.42 + 0.9 * riv, g), h
    GREAT = (((0.0, 0.10, 4.02), ((2.30, 1.78), (2.72, 1.72), (2.86, 1.28), (2.62, 0.62), (2.18, 0.10), (1.62, -0.30), (0.92, -0.62), (0.10, -0.80))),
             ((0.0, 0.22, 3.62), ((2.10, -0.25), (2.48, -0.62), (2.44, -1.20), (2.06, -1.72), (1.66, -2.20), (1.62, -2.86), (1.26, -2.92), (1.10, -2.30), (0.70, -2.16), (0.05, -2.10))))
    for g_, (root, o) in enumerate(GREAT):
        for q in (-1, 1):
            ns, nt = 420, 330
            p, s, t = fan(o, ns, nt)
            V = np.array(root) + np.stack([q * p[:, 0], 0.10 * np.sin(t * 3) - 0.34 * (p[:, 0] / 2.8) ** 2 + 0.035 * np.cos(s * 9 * 2 * math.pi) * t, p[:, 1]], -1)
            C, g, h = evening(V[:, 0], V[:, 2])
            star = (rnd.random(len(s)) > 0.9988) & (h > 1.5)
            for k in (0, 1, ns, ns + 1):
                C[np.roll(star, k)], g[np.roll(star, k)] = tone("#fff6de")[0], 2.0
            rib = np.abs((s * 9 + 0.10 * np.sin(t * 5)) % 1 - 0.5) * np.maximum(t, 0.05)
            dark = ease(0.030, 0.010, 0.5 * np.maximum(t, 0.05) - rib) * 0.72 * ease(0.16, 0.34, t)
            dark = np.maximum(dark, 0.55 * np.exp(-((t - 0.60 - 0.02 * np.sin(s * 9 * 2 * math.pi)) / 0.006) ** 2))
            hem = ease(0.875, 0.91, t + 0.018 * np.cos(s * 9 * 2 * math.pi))
            edge = np.maximum(hem, np.maximum(ease(0.030, 0.012, s), 0))
            C = C * (1 - 0.88 * dark)[:, None]
            g = g * (1 - 0.85 * dark) * (1 - edge)
            C = C * (1 - edge)[:, None] + tone("#4a3c3a")[0] * edge[:, None]
            m = np.hypot(((s * 9) % 1 - 0.5) * 0.085, (t - 0.948) * 0.9)
            moon = (m < 0.021) & (np.hypot(((s * 9) % 1 - 0.5) * 0.085 - 0.009, (t - 0.942) * 0.9) > 0.016)
            C[moon], g[moon] = tone("#ffe2a4")[0], 0.9
            put(sky, V, grid(ns, nt), np.column_stack([C, g]))
            for j in range(46):      # those that hold the hem
                i = int((j + 0.5) / 46 * ns)
                P = V[(nt - 1) * ns + i]
                out = P - V[(nt - 30) * ns + i]
                out /= np.linalg.norm(out)
                set_wing(P - out * 0.10, out + rnd.normal(0, 0.16, 3), (0, -1, 0.1), rnd.uniform(0.17, 0.30), rnd.uniform(0.2, 0.8), j, flip=rnd.choice((-1, 1)), ns=15, nt=15)


def moth(at, size, head, face, flap, light, seed):
    head, face = np.array(head, float), np.array(face, float)
    head /= np.linalg.norm(head)
    side = np.cross(head, face)
    side /= np.linalg.norm(side)
    face = np.cross(side, head)
    for q in (1, -1):
        for o, f, l in ((FORE, 0.42, 1.0), (HIND, -0.35, 0.95)):
            d = side * q * math.cos(flap) + face * math.sin(flap) + head * f
            n = face * math.cos(flap) - side * q * math.sin(flap)
            set_wing(at, d, n, size * l, light, seed, o, flip=q if np.dot(np.cross(d, n), -head) > 0 else -q, ns=21, nt=19, curl=0.06)
    at = np.array(at)
    ribbon((at + head * 0.22 * size, at, at - head * 0.42 * size), (0.03 * size, 0.085 * size, 0.07 * size, 0.01 * size), fur, "#9a8274", n=12)


flying = []
if OPEN:
    for i in range(46):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(2.7, 3.9)
        flying.append(((r * math.cos(a), rnd.uniform(-1.4, 0.6), 3.0 + r * math.sin(a)), rnd.uniform(0.07, 0.20), (math.cos(a), 0, math.sin(a))))
    for i in range(12):
        flying.append(((rnd.normal(0.2, 0.4), rnd.uniform(-1.0, -0.4), rnd.uniform(-0.1, 0.7)), rnd.uniform(0.10, 0.22), (rnd.normal(0, 1), 0, rnd.normal(0, 0.6))))
else:
    for i in range(70):      # the hem goes on as a flight, out to the side and up
        w = (i + rnd.random()) / 70
        flying.append(((0.75 + 2.5 * w ** 0.9 + rnd.normal(0, 0.16 + 0.15 * w), rnd.normal(-0.5, 0.45), 0.62 - 0.55 * math.sin(w * 2.4) + 3.0 * w ** 2.6 + rnd.normal(0, 0.13 + 0.18 * w)),
                       rnd.uniform(0.15, 0.36) * (1 - 0.45 * w), (1, rnd.normal(0, 0.3), 1.6 * w - 0.3 + rnd.normal(0, 0.4))))
    for i in range(26):
        flying.append(((rnd.uniform(-3.0, 3.0), rnd.uniform(-1.2, 1.6), rnd.uniform(0.2, 6.2)), rnd.uniform(0.05, 0.13), rnd.normal(0, 1, 3)))
for i, (at, size, head) in enumerate(flying):
    moth(at, size, head, (rnd.normal(0, 0.45), -1, rnd.normal(0.3, 0.3)), rnd.uniform(-0.15, 0.85), rnd.uniform(0.2, 0.9), i)

for i in range(900):      # powder
    p = np.array((rnd.normal(0.1, 1.1 + 0.5 * OPEN), rnd.normal(-0.6, 0.8), rnd.uniform(0.0, 6.2)))
    t = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]) * rnd.uniform(0.006, 0.014)
    f = np.array([(0, 2, 4, 4), (2, 1, 4, 4), (1, 3, 4, 4), (3, 0, 4, 4), (2, 0, 5, 5), (1, 2, 5, 5), (3, 1, 5, 5), (0, 3, 5, 5)])
    put("powder", p + t, f[:, :3], np.tile((1.0, 0.85, 0.6, rnd.uniform(0.15, 1.0)), (6, 1)))
for m, (V, F, C, _) in list(PARTS.items()):
    mesh("parts", np.vstack(V), np.vstack(F), np.vstack(C), lit if isinstance(m, str) else m)

for z, e in ((3.7, 50), (3.0, 90), (2.3, 130), (1.6, 170), (1.0, 150)):
    lamp(tuple(axis(z) + (0, 0, z)), GOLD, e * (0.5 if OPEN else 1), 0.16)
lamp(tuple(axis(4.5) + (0, -0.25, 4.5)), GOLD, 17, 0.16)
lamp((-5, -8, 8), "#dcd2d0", 2600 if not OPEN else 900, 4.0, (0, 0, 3.0), "AREA")
lamp((5, 6, 7), "#ffe2c8", 2600, 3.0, (0, 0, 3.4), "AREA")
lamp((-5, 6, 5), "#ffe2c8", 2000, 3.0, (0, 0, 3.0), "AREA")
eye((0.0, -10.5, 2.2), (0.06, 0, 3.10), 54 if not OPEN else 53)


def page(x, u, v):
    grey = (x @ np.array((0.3, 0.6, 0.1), np.float32))[..., None]
    x = (grey + (x - grey) * 0.70) * np.array((0.985, 1.0, 1.0), np.float32)
    k = ease(-0.02, 0.10, u) * ease(1.02, 0.90, u) * ease(1.02, 0.90, v)
    halo = np.exp(-(((u - 0.5) / 0.36) ** 2 + ((v - 0.52) / 0.42) ** 2))[..., None] * np.array((0.120, 0.092, 0.072), np.float32)
    return (1 - (1 - x) * (1 - halo)) * (0.6 + 0.4 * k)[..., None]


shoot(SAID["out"], 1.3, 0.40, 0.32, 1.0, page)
