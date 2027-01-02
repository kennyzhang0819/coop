"""The Long Hunger: a mouth that has grown legs to get on. At rest its horns are folded over the mouth and embers show between them. way=1: it eats."""
from scipy.interpolate import CubicSpline, PchipInterpolator

from brush3 import *

OPEN = "way" in SAID
BLACK, RED, LIGHT = "#17131a", "#e01b24", "#ff8a5c"
begin("#050404")
hide = material("hide", 0.46, wet=0.45)
horn = material("horn", 0.30, 0.12, glow=1.0, wet=0.7)
ember = material("ember", 0.6, glow=1.0)
ground = material("ground", 0.34, wet=0.5)
rnd = np.random.default_rng(11)
R = 1.36 if OPEN else 1.30
MID = np.array((0.0, -0.3, 2.95 if OPEN else 2.42))
TILT = -0.10 if OPEN else 0.16      # the mouth looks up (-) or down (+)


def world(x, up, out):
    c, s = math.cos(TILT), math.sin(TILT)
    return np.stack([x, -(out * c + up * s * -1 * -1) + 0 * x, up * c - out * s], -1) + MID


def polar(rho, b, out):
    return world(rho * np.sin(b), rho * np.cos(b) * 0.96, out)


# one skin: out of the throat, over the lip, round the body
P_ = np.linspace(0, 1, 11)
RHO = np.array([0.0, 0.40, 0.50, 0.68, 0.84, 1.00, 1.22, 1.42, 1.50, 1.20, 0.10]) * R
OUT = np.array([-3.6, -2.5, -1.7, -1.0, -0.40, 0.05, 0.16, -0.35, -1.35, -2.90, -3.70])
OUT[:5] *= 1.0
fr, fo = PchipInterpolator(P_, RHO), PchipInterpolator(P_, OUT)
nu, nv = 1000, 420
b, p = np.meshgrid(np.arange(nu) / nu * 2 * math.pi, np.linspace(0, 1, nv))
b, p = b.ravel(), p.ravel()
q = np.stack([np.cos(b) * 2, np.sin(b) * 2, p * 6], -1)
lip = np.exp(-((p - 0.56) / 0.10) ** 2)
fold = np.abs(np.sin(b * 12 + 1.2 * np.sin(b * 3) + 0.8 * noise(q, 1.6, 2)))
rings = np.abs(np.sin(p * math.pi * 11 + 0.5 * np.sin(b * 3))) * (p < 0.48) * ease(0.14, 0.24, p)
cracks = np.abs(noise(q, 0.55, 5, 2))
out = fo(p)
rho = fr(p) * (1 + 0.10 * lip * (fold - 0.5)) + 0.075 * (noise(q, 0.9, 1)) * ease(0.5, 0.7, p) - 0.10 * rings * fr(p) - 0.09 * np.exp(-(cracks / 0.06) ** 2) * ease(0.6, 0.7, p)
hump = ease(0.60, 0.85, p) * np.maximum(np.cos(b), 0) ** 2 * 0.75
deep = ease(0.46, 0.05, p)
C = ramp(p, (0, 0.09, 0.15, 0.24, 0.36, 0.50, 1), ("#ffc09c", LIGHT, RED, "#6a0a12", "#22090d", BLACK, BLACK))
C = C * (1 - 0.55 * rings * (p > 0.05))[:, None] * (0.75 + 0.45 * fold * lip + 0.25 * (1 - lip))[:, None]
V = polar(rho + hump, b, out)
mesh("skin", V, grid(nu, nv, True), np.column_stack([C, np.zeros(len(p))]), material("skin", 0.62, wet=0.12))
k = p < 0.30
W = polar(rho * 0.985, b, out)
F = grid(nu, nv, True)
F = F[k[F].all(1)]
mesh("throat", W, F, np.column_stack([C, (0.95 * ease(0.19, 0.06, p)) * (1 if OPEN else 1.2)]), ember)

PARTS = {}


def put(mat, V, F, C):
    a = PARTS.setdefault(mat, [[], [], [], 0])
    a[0].append(V), a[1].append(F + a[3]), a[2].append(C)
    a[3] += len(V)


def limb(path, r, mat, colour, n=90, k=20, rough=0.0, ribs=0, groove=0.07, flat=1.0, seed=0, glow=0.0):
    """A bent thing with a thickness along it. colour: f(u) -> rgb."""
    path = np.asarray(path, float)
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    u = np.linspace(0, 1, n)
    c = CubicSpline(l / l[-1], path)(u)
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    s = np.cross(d, (0.25, 0.9, 0.2))
    s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    w = np.cross(d, s)
    th = PchipInterpolator(np.linspace(0, 1, len(r)), r)(u)
    a = np.arange(k) / k * 2 * math.pi
    A, U = np.meshgrid(a, u)
    T = np.repeat(th, k)
    if ribs:
        T = T * (1 - groove * np.abs(np.sin(U.ravel() * math.pi * ribs)) ** 10 * (1 - 0.7 * U.ravel()))
    B = np.repeat(c, k, 0)
    Q = s[:, None] * np.cos(a)[None, :, None] + w[:, None] * (np.sin(a) * flat)[None, :, None]
    Q = Q.reshape(-1, 3)
    if rough:
        T = T * (1 + rough * noise(B + Q * 0.5, 0.38, seed, 4) - 0.5 * rough * np.exp(-(noise(B + Q * 0.4, 0.35, seed + 4, 2) / 0.07) ** 2))
    V = B + Q * T[:, None]
    C = colour(U.ravel())
    put(mat, V, grid(k, n, True), np.column_stack([C, glow * U.ravel() ** 3]))
    return c


def horned(root="#3a0a10"):
    return lambda u: ramp(u, (0, 0.10, 0.28, 0.85, 1), (BLACK, root, "#b8121b", RED, "#ff4a34"))


black = lambda u: ramp(u, (0, 1), (BLACK, BLACK))

# the great horns round the lip
N = 17
for i in range(N):
    a = 2 * math.pi * (i + 0.5) / N + rnd.normal(0, 0.03)
    top = 0.5 + 0.5 * math.cos(a)
    big = (1.0 if i % 2 else 0.80) * rnd.uniform(0.94, 1.06)
    u = np.linspace(0, 1, 7)
    if OPEN:
        rr = R * 1.08 + big * (1.05 + 0.65 * top) * np.sin(u * math.pi * 0.60)
        oo = 0.0 + big * (0.25 * u + 0.75 * u ** 2.2)
        aa = a + 0.10 * u
    else:
        rr = R * 1.08 * (1 - 0.90 * big * u ** 1.25)
        oo = 0.06 + 0.80 * np.sin(u * math.pi * 0.72) * (1.0 if i % 2 else 1.16)
        aa = a + 0.75 * u ** 1.3
    limb(polar(rr, aa, oo), np.array((0.20, 0.160, 0.110, 0.058, 0.003)) * (0.70 + 0.35 * big), horn, horned(), ribs=14, n=150, k=22, flat=0.8, glow=0.10)
# teeth, ring behind ring, down into it
for ring, (at, n, l) in enumerate(((0.45, 26, 0.50), (0.36, 22, 0.42), (0.27, 18, 0.34), (0.18, 14, 0.25))):
    for i in range(n):
        a = 2 * math.pi * (i + 0.5 * (ring % 2)) / n
        l_ = l * rnd.uniform(0.85, 1.15)
        r0, o0 = float(fr(at)), float(fo(at))
        u = np.linspace(0, 1, 5)
        limb(polar(r0 * 1.02 - l_ * np.sin(u * 1.35), a + 0 * u, o0 + l_ * 0.55 * u - l_ * 0.5 * u ** 2), np.array((0.095, 0.085, 0.055, 0.005)) * (l / 0.5) ** 0.7, horn, horned("#5a0c12"), n=26, k=12, glow=0.12)

# the legs it has grown
z0 = MID[2]
low = 0.0 if OPEN else 0.55
LEGS = (((1.55, 1.1, z0 + 0.3), (2.30, 0.50, z0 + 1.45 - low * 0.5), (2.95, 0.0, z0 + 0.35), (2.72, -0.45, 1.05), (2.66, -0.75, 0.10), 0.40),
        ((1.25, 1.1, z0 + 0.5), (2.30, 1.0, z0 + 2.05 - low), (3.00, 0.9, z0 + 1.20 - low), (3.12, 0.75, 1.20), (3.00, 0.6, 0.08), 0.33),
        ((1.00, 2.2, z0 + 0.8), (1.75, 2.6, z0 + 2.75 - low), (2.55, 2.8, z0 + 2.30 - low), (3.55, 2.9, 1.60), (3.70, 2.9, 0.08), 0.30))
for q_ in (-1, 1):
    for j, leg in enumerate(LEGS):
        pts = np.array(leg[:5]) * (q_ * 0.90, 1, 1) + np.array((0, rnd.normal(0, 0.08), rnd.normal(0, 0.06) if OPEN else 0))
        pts[-1, 2] = 0.10
        w = leg[5]
        limb(pts, np.array((1.5, 1.55, 1.20, 0.72, 1.12, 0.66, 0.86, 0.95, 0.60, 0.38, 0.62)) * w, hide, black, n=300, k=72, rough=0.20, ribs=9, groove=0.09, seed=j + 3 * (q_ > 0))
        knee = CubicSpline(np.linspace(0, 1, 5), pts)
        for m, (at, l) in enumerate(((0.24, 0.62), (0.36, 0.95), (0.48, 0.66), (0.60, 0.42), (0.72, 0.30))):      # spurs on the bend
            c, d = knee(at), knee(at + 0.01) - knee(at)
            d /= np.linalg.norm(d)
            o = c - np.array((0.3 * q_, c[1], z0 - 0.6))
            o -= d * np.dot(o, d)
            o /= np.linalg.norm(o)
            l *= w / 0.36
            limb((c + o * w * 0.5, c + o * (w + l * 0.45) + d * -0.05, c + o * (w + l) - d * l * 0.45), np.array((0.30, 0.24, 0.13, 0.01)) * w * 1.1, horn, horned(), ribs=6, n=50, k=16, glow=0.06)
        foot = pts[-1]
        for a in (-0.85, -0.28, 0.28, 0.85):      # four hooves of horn
            d = np.array((math.sin(a) + 0.25 * q_, -math.cos(a), 0))
            limb((foot + (0, 0, 0.16), foot + d * 0.34 * w / 0.36 + (0, 0, 0.26), foot + d * 0.78 * w / 0.36 + (0, 0, 0.02)), np.array((0.42, 0.44, 0.26, 0.01)) * w, horn, horned(), n=40, k=16, glow=0.05)
# the crest behind it
for i in range(9):
    a = (i - 4) * 0.235
    l = (1.95 - 0.20 * abs(i - 4)) * (1 if i % 2 == 0 else 0.72) * (1.0 if OPEN else 0.85)
    r0 = 1.42 * R + 0.55 * math.cos(a) ** 2
    u = np.linspace(0, 1, 5)
    limb(polar(r0 - 0.15 + l * u, a + 0.10 * np.sign(a) * u ** 2, -1.3 - 0.75 * u ** 2), np.array((0.20, 0.15, 0.085, 0.004)), horn, horned(), ribs=8, n=80, k=18, glow=0.05)

# what runs out of it, and the ground
for i in range(9 if OPEN else 6):
    a = math.pi + rnd.uniform(-0.75, 0.75)
    c = polar(np.array(R * 1.05), np.array(a), np.array(0.25))
    e = c[2] - rnd.uniform(0.5, 1.0) * (c[2] - 0.05)
    limb((c, (c[0] + 0.02, c[1], (c[2] + e) / 2), (c[0], c[1], e)), (0.030, 0.011, 0.010, 0.032), ember, lambda u: np.tile(tone(LIGHT)[0], (len(u), 1)), n=40, k=8, glow=0.9)
x, y = np.meshgrid(np.linspace(-9, 9, 400), np.linspace(-6, 9, 360))
P = np.stack([x.ravel(), y.ravel(), 0 * x.ravel()], -1)
h = noise(P, 1.1, 9, 4)
P[:, 2] = 0.10 * h - 0.02
mesh("ground", P, grid(400, 360), np.tile(tone("#141113")[0], (len(P), 1)), ground)
if OPEN:      # it eats: stones and embers go in, turning
    for i in range(190):
        u = 0.60 * rnd.random() ** 0.8
        a = rnd.uniform(0, 2 * math.pi) + 2.2 * u
        rr = 0.25 * R + 2.5 * (1 - u) ** 1.5 + rnd.normal(0, 0.08)
        c = polar(np.array(rr), np.array(a), np.array(1.6 * (1 - u) + 0.3 + rnd.normal(0, 0.2) - 1.2 * u))
        s = rnd.uniform(0.02, 0.085) * (1.1 - 0.6 * u)
        hot = rnd.random() < 0.55 or u > 0.55
        box = np.array([(i_, j_, k_) for i_ in (-1, 1) for j_ in (-1, 1) for k_ in (-1, 1)], float) * rnd.uniform(0.5, 1.3, (8, 1)) * s * (0.45 if hot else 1.0)
        t = rnd.normal(0, 1, (3, 3))
        box = box @ np.linalg.qr(t)[0]
        f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        put("hot" if hot else "stone", c + box, f, np.tile(np.append(tone(LIGHT if hot else "#241d22")[0], 1.0 if hot else 0), (8, 1)))
for m, (V, F, C, _) in list(PARTS.items()):
    mesh("parts", np.vstack(V), np.vstack(F), np.vstack(C), {"hot": ember, "stone": material("stone", 0.95)}.get(m, m) if isinstance(m, str) else m, smooth=not isinstance(m, str))

for o, e in ((-0.55, 7), (-1.4, 24), (-2.3, 60)):
    at = polar(np.array(0.0), np.array(0.0), np.array(o))
    lamp(tuple(at), LIGHT, e * (1.3 if OPEN else 0.9), 0.25)
lamp((0, -3.2, 5.5 if OPEN else 4.6), "#fff1ea", 60, 1.5, tuple(MID), "AREA")
lamp((-5, -7, 8), "#ffeee8", 1900, 3.0, tuple(MID), "AREA")
lamp((6.5, 5, 6.5), "#ff6a50", 1700, 2.5, tuple(MID), "AREA")
lamp((-6.5, 5, 6.5), "#ff6a50", 1700, 2.5, tuple(MID), "AREA")
eye((0.0, -11.5, 2.0 if not OPEN else 1.7), (0.0, 0, 2.95 if OPEN else 2.62), 54 if OPEN else 57)


def page(x, u, v):
    x = np.clip(x, 0, 1) ** 1.06
    x[..., 1], x[..., 2] = np.maximum(x[..., 1], 0.115 * x[..., 0]), np.maximum(x[..., 2], 0.155 * x[..., 0])
    x[..., 0] *= 1 - 0.11 * ease(0.30, 0.15, x[..., 1])
    top = ease(0.40, 0.90, x[..., 1])[..., None]      # what burns is the one light, never yellow
    x = x * (1 - top) + (tone(LIGHT)[0] + (1 - tone(LIGHT)[0]) * 0.55 * ease(0.7, 1.0, x[..., 2])[..., None]) * top
    halo = np.exp(-(((u - 0.5) / 0.40) ** 2 + ((v - 0.42) / 0.36) ** 2))[..., None] * np.array((0.36, 0.026, 0.036), np.float32)
    dark = np.exp(-(x @ np.array((0.3, 0.6, 0.1), np.float32)) / 0.006)[..., None]
    k = ease(-0.02, 0.10, u) * ease(1.02, 0.90, u) * ease(1.02, 0.90, v)
    return (x + halo * dark) * (0.6 + 0.4 * k)[..., None]


shoot(SAID["out"], 1.5, 0.40, 0.30, 1.0, page)
