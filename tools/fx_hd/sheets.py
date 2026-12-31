"""Paints what bursts, burns and splashes, by simulating it: python3 tools/fx_hd/sheets.py [name ...] (numpy, scipy, pillow).
Writes art3d/fx/<name>.webp: 8 x 8 pictures of 128. Red is heat, green how much covers, blue the light that falls on it.
Half a minute for all. Never edit the pictures. See docs/effects-hd.md."""
import os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter, zoom

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "art3d", "fx")
N = 224           # cells of the simulation
CELL = 128
FRAMES = 64
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
U = (X / N - 0.5) * 2; V = (0.5 - Y / N) * 2   # -1..1, V up
KX = np.fft.fftfreq(N)[None, :] * 2 * np.pi; KY = np.fft.fftfreq(N)[:, None] * 2 * np.pi
K2 = (2 - 2 * np.cos(KX)) + (2 - 2 * np.cos(KY)); K2[0, 0] = 1


def noise(rng, size, seed_shape=(N, N)):
    a = gaussian_filter(rng.standard_normal(seed_shape), size, mode="wrap")
    return (a / a.std()).astype(np.float32)


def take(f, y, x):
    return map_coordinates(f, [y, x], order=1, mode="constant")


def advect(f, vx, vy, dt, sharp=True):
    """MacCormack: one look back, one forth, so that edges stay crisp."""
    a = take(f, Y - dt * vy, X - dt * vx)
    if not sharp:
        return a
    b = take(a, Y + dt * vy, X + dt * vx)
    c = a + 0.5 * (f - b)
    lo = np.minimum(a, gaussian_filter(a, 0.8)); hi = np.maximum(a, gaussian_filter(a, 0.8))
    return np.clip(c, lo - 0.02, hi + 0.02)


def project(vx, vy, swell):
    div = (np.roll(vx, -1, 1) - np.roll(vx, 1, 1) + np.roll(vy, -1, 0) - np.roll(vy, 1, 0)) * 0.5 - swell
    p = np.real(np.fft.ifft2(-np.fft.fft2(div) / K2))
    return vx - (np.roll(p, -1, 1) - np.roll(p, 1, 1)) * 0.5, vy - (np.roll(p, -1, 0) - np.roll(p, 1, 0)) * 0.5


def curl(vx, vy, much):
    """Gives back the small whirls that the steps smear away."""
    w = (np.roll(vy, -1, 1) - np.roll(vy, 1, 1) - np.roll(vx, -1, 0) + np.roll(vx, 1, 0)) * 0.5
    a = np.abs(w); gx = (np.roll(a, -1, 1) - np.roll(a, 1, 1)) * 0.5; gy = (np.roll(a, -1, 0) - np.roll(a, 1, 0)) * 0.5
    l = np.sqrt(gx * gx + gy * gy) + 1e-5
    return much * gy / l * w, -much * gx / l * w


def light(d, way=(-0.7, -0.7), thick=0.16):
    """How much gets through from the upper left, and how it falls on the bulges."""
    s = np.zeros_like(d)
    for i in range(1, 15):
        s += np.roll(np.roll(d, int(-way[1] * i * 3), 0), int(-way[0] * i * 3), 1)
    through = np.exp(-s * thick)
    h = gaussian_filter(d, 1.6)
    gx = np.gradient(h, axis=1); gy = np.gradient(h, axis=0)
    face = (gx * -way[0] + gy * -way[1]) * 7
    return np.clip(0.18 + 0.62 * through + np.clip(face, -0.3, 0.45), 0, 1)


def small(f):
    k = N / CELL
    f = gaussian_filter(f, k * 0.42)
    i = (np.arange(CELL) + 0.5) * k - 0.5
    yy, xx = np.meshgrid(i, i, indexing="ij")
    return map_coordinates(f, [yy, xx], order=1)


def edge():
    return np.clip((1.0 - np.maximum(np.abs(U), np.abs(V))) / 0.08, 0, 1)


def keep(name, pics):
    big = Image.new("RGB", (CELL * 8, CELL * 8))
    for i, (h, d, l) in enumerate(pics):
        a = np.stack([small(np.clip(c, 0, 1)) for c in (h, d * edge(), l)], -1)
        big.paste(Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)), (i % 8 * CELL, i // 8 * CELL))
    big.save(os.path.join(OUT, name + ".webp"), quality=93, method=5)
    print(name, os.path.getsize(os.path.join(OUT, name + ".webp")) // 1024, "KB")


def gas(name, seed, start, each=None, swell=lambda t, heat: 0, rise=0.9, cool=0.03, thin=0.985, whirl=0.35, drag=0.985, steps=3, soot=0.0, thick=0.16, time=None):
    rng = np.random.default_rng(seed)
    heat, dens, vx, vy = start(rng)
    pics = []
    for f in range(FRAMES):
        for s in range(steps if time is None else time(f)):
            t = f + s / steps
            if each:
                heat, dens, vx, vy = each(rng, t, heat, dens, vx, vy)
            fx, fy = curl(vx, vy, whirl)
            vx = (vx + fx) * drag; vy = (vy + fy - rise * heat * 0.12) * drag
            vx, vy = project(vx, vy, swell(t, heat))
            nx = advect(vx, vx, vy, 1.0, False); ny = advect(vy, vx, vy, 1.0, False)
            heat = advect(heat, vx, vy, 1.0); dens = advect(dens, vx, vy, 1.0)
            vx, vy = nx, ny
            burnt = np.clip(heat, 0, 1) * cool
            heat = np.clip(heat * (1 - cool) - cool * 0.12, 0, 2)
            dens = np.clip(dens * thin + burnt * soot, 0, 2.2)
        pics.append((heat, 1 - np.exp(-1.9 * np.maximum(dens, heat * 0.8)), light(np.maximum(dens, heat * 0.5), thick=thick)))
    keep(name, pics)


TILE = None


def rough():
    """Heaps of round lumps on lumps, a tile: what the skin of a cloud is like."""
    global TILE
    if TILE is None:
        rng = np.random.default_rng(1)
        a = np.zeros((256, 256))
        for size, much in ((13, 1.0), (6.5, 0.6), (3.2, 0.36), (1.6, 0.2)):
            n = gaussian_filter(rng.standard_normal((256, 256)), size, mode="wrap")
            a += much * (1 - np.abs(n / n.std()) * 0.8)
        TILE = ((a - a.mean()) / a.std()).astype(np.float32)
    return TILE


def billow(name, parts, thick=1.6, hot=1.0, tear=1.0, lump=0.30):
    """Balls of smoke or fire that fly, swell, roll and tear. `parts(t)` gives rows of x, y, z, radius, heat, cover, seed
    for each picture (t in 0..1); z is towards the eye."""
    tile = rough(); pics = []
    for f in range(FRAMES):
        t = (f + 0.5) / FRAMES
        top = np.full((N, N), -9.0, np.float32)     # the nearest skin
        dens = np.zeros((N, N), np.float32); heat = np.zeros((N, N), np.float32); near = np.zeros((N, N), np.float32)
        rows = parts(t); order = np.argsort(rows[:, 2])
        for x, y, z, r, h, c, seed in rows[order]:
            if r <= 0.005 or c <= 0.004: continue
            R = r * 1.45; x0 = int((x / 2 + 0.5 - R / 2) * N); y0 = int((0.5 - y / 2 - R / 2) * N); w = int(R * N) + 2
            ys = slice(max(0, y0), max(0, min(N, y0 + w))); xs = slice(max(0, x0), max(0, min(N, x0 + w)))
            if ys.stop <= ys.start or xs.stop <= xs.start: continue
            dx = (U[ys, xs] - x) / r; dy = (V[ys, xs] - y) / r
            d2 = dx * dx + dy * dy
            bulge = 1 + 0.55 * d2   # the skin turns away at the rim
            k = 44.0 * r ** 0.45 / 0.55
            iy = (seed * 977 + dy * bulge * k + t * 30 * (seed % 1 - 0.5)) % 256; ix = (seed * 577 + dx * bulge * k + t * 38 * ((seed * 7) % 1 - 0.5)) % 256
            n = map_coordinates(tile, [iy, ix], order=1, mode="wrap")
            e = 1 + lump * n * 0.55 - np.sqrt(d2)
            solid = np.clip(e * 3.2 - (1 - c) * tear * (1.1 - 0.35 * n), 0, 1)
            high = z + r * (np.sqrt(np.clip(1 - d2 * 0.9, 0, 1)) + lump * 0.5 * n)
            see = solid * np.clip(c * 1.6, 0, 1)
            glow = np.clip(h * (1.05 + 0.55 * n - 0.55 * d2), 0, 1.5)   # lumps are bright, creases have cooled
            up = np.clip((high - top[ys, xs]) / (0.16 * r + 0.01) + 0.5, 0, 1) * see
            heat[ys, xs] = heat[ys, xs] * (1 - up) + glow * up
            top[ys, xs] = top[ys, xs] * (1 - up) + high * up
            dens[ys, xs] = 1 - (1 - dens[ys, xs]) * (1 - see * np.clip(thick * 0.5, 0, 1))
        z = np.where(top < -5, np.nan, top); fill = np.nanmin(z) if np.isfinite(z).any() else 0
        z = np.where(np.isnan(z), fill, z)
        fine = gaussian_filter(z, 0.9); wide = gaussian_filter(z, 9)
        gx = np.gradient(fine, axis=1) * N / 2; gy = np.gradient(fine, axis=0) * N / 2
        nz = 1 / np.sqrt(1 + (gx * 0.8) ** 2 + (gy * 0.8) ** 2)
        face = (gx * 0.42 + gy * 0.72) * nz * 0.8          # from the upper left
        lit = np.clip(0.40 + 0.42 * face + 0.14 * nz + np.clip((fine - wide) * 2.2, -0.32, 0.16), 0.04, 1)
        pics.append((heat * hot, dens, lit))
    keep(name, pics)


def cloud(rng, n, r0, spread, size, grow, fly, lift, life, fire, late=0.0, flat=1.0, aim=None):
    """`n` balls thrown out from a middle, as a function for `billow`."""
    a = rng.uniform(0, 2 * np.pi, n); u = rng.uniform(-1, 1, n); q = np.sqrt(1 - u * u)
    way = np.stack([np.cos(a) * q, np.sin(a) * q, u], 1)
    if aim is not None:
        way = way * aim[2] + np.array([aim[0], aim[1], 0.0])
    far = rng.uniform(0.25, 1.0, n) ** 0.6
    size_ = size * rng.uniform(0.6, 1.25, n) * (1.25 - 0.55 * far); seed = rng.uniform(1, 900, n)
    born = late * rng.uniform(0, 1, n) ** 1.5; hot = rng.uniform(0.75, 1.25, n); lasts = life * rng.uniform(0.72, 1.1, n)

    def at(t):
        age = np.clip(t - born, 0, None); on = (t >= born)
        go = (1 - np.exp(-age * spread)) * fly
        p = way * (r0 + go * far)[:, None]
        p[:, 1] = p[:, 1] * flat + lift * age ** 1.25 * (0.6 + 0.6 * (seed % 1))
        r = size_ * (0.35 + 0.65 * (1 - np.exp(-age * 16))) * (1 + grow * age)
        h = np.clip(fire * hot * np.exp(-age * (5.0 + 4.5 * far)) * 1.45 - 0.10 * (age > 0.06), 0, 1.6)
        c = np.clip(1.0 - (age / lasts) ** 1.6, 0, 1)
        return np.stack([p[:, 0], p[:, 1], p[:, 2], r * on, h, c * on, seed], 1)
    return at


def both(*all_):
    return lambda t: np.concatenate([a(t) for a in all_])


def boom(seed):
    rng = np.random.default_rng(seed + 60)
    billow("boom" + "ab"[seed % 2], both(
        cloud(rng, 46, 0.03, 9.0, 0.155, 0.55, 0.46, 0.20, 0.95, 1.25),
        cloud(rng, 26, 0.02, 12.0, 0.085, 0.5, 0.74, 0.10, 0.55, 1.35),
        cloud(rng, 14, 0.0, 6.0, 0.19, 0.6, 0.20, 0.24, 1.0, 1.0, 0.05)), lump=0.36)


def dirt():
    """Earth thrown up in tongues that hang and come down."""
    rng = np.random.default_rng(8)
    jets = []
    for ang, p in ((-0.95, 0.75), (-0.62, 1.05), (-0.30, 1.35), (-0.04, 1.6), (0.24, 1.4), (0.55, 1.15), (0.9, 0.8)):
        n = 15; k = np.linspace(0.12, 1, n); seed = rng.uniform(1, 900, n)
        jets.append((ang + rng.normal(0, 0.035, n), p * k * rng.uniform(0.9, 1.08, n), k, seed, rng.uniform(-0.2, 0.2, n)))

    def at(t):
        rows = []
        for ang, p, k, seed, z in jets:
            go = 1 - np.exp(-t * 6.5)
            x = np.sin(ang) * p * go * 0.95; y = -0.80 + np.cos(ang) * p * go - 1.25 * t * t * (0.5 + 0.5 * k)
            r = (0.105 - 0.062 * k) * (0.5 + 0.5 * min(1, t * 14)) * (1 + 1.5 * t)
            c = np.clip(1.05 - (t / (0.62 + 0.3 * (1 - k))) ** 1.5, 0, 1)
            h = np.clip(0.8 * np.exp(-t * 26) * (1.1 - k), 0, 1)
            rows.append(np.stack([x, np.maximum(y, -0.86), z + k * 0.1, r, h, c, seed], 1))
        return np.concatenate(rows)
    base = cloud(rng, 22, 0.03, 8.0, 0.15, 0.7, 0.55, 0.12, 0.95, 0.0, flat=0.28)
    def low(t):
        b = base(t); b[:, 1] -= 0.74; return b
    billow("dirt", both(at, low), lump=0.42)


def puff(seed):
    rng = np.random.default_rng(seed + 90)
    billow("puff" + "ab"[seed % 2], cloud(rng, 24, 0.10, 3.0, 0.25, 0.55, 0.26, 0.16, 1.0, 0.0), lump=0.24, tear=1.1)


def ring():
    """Dust that rolls outwards over the ground, from straight above."""
    rng = np.random.default_rng(31); n = 58
    a = np.linspace(0, 2 * np.pi, n, endpoint=False) + rng.normal(0, 0.05, n); far = rng.uniform(0.78, 1.08, n); seed = rng.uniform(1, 900, n); size = rng.uniform(0.055, 0.105, n)

    def at(t):
        go = 0.12 + 0.66 * (1 - np.exp(-t * 5.5)) * far
        r = size * (0.55 + 1.35 * t ** 0.5); c = np.clip(1 - (t / 0.95) ** 1.25, 0, 1) * np.ones(n)
        return np.stack([np.cos(a) * go, np.sin(a) * go, far * 0.1, r, np.zeros(n) + 0.35 * np.exp(-t * 22), c, seed], 1)
    billow("ring", at, lump=0.44, tear=1.3)


def smoke_jet():
    """What a big gun lets out: a tongue of fire to the right that turns to rolling smoke."""
    rng = np.random.default_rng(12); n = 44
    k = np.linspace(0, 1, n); side = rng.normal(0, 1, n); z = rng.normal(0, 0.06, n); seed = rng.uniform(1, 900, n); size = rng.uniform(0.75, 1.25, n)
    m = 9; b = np.concatenate([np.full(m, 1.0), np.full(m, -1.0)]); q = np.tile(np.linspace(0.1, 1, m), 2); s2 = rng.uniform(1, 900, 2 * m)

    def at(t):
        go = 1 - np.exp(-t * 11)
        x = -0.86 + 1.42 * k * go + 0.10 * t; wide = 0.045 + 0.20 * k * go + 0.16 * t
        y = side * wide * 0.55 + 0.20 * t * t
        r = (0.045 + 0.10 * np.sin(np.pi * np.clip(k * 0.86 + 0.1, 0, 1))) * size * (0.55 + 0.45 * go) * (1 + 1.3 * t)
        h = np.clip(1.55 * np.exp(-t * (13 + 5 * k)) - 0.05 * (t > 0.08), 0, 1.6)
        c = np.clip(1 - (t / (0.55 + 0.4 * (1 - np.abs(k - 0.5)))) ** 1.4, 0, 1)
        jet = np.stack([x, y, z, r, h, c, seed], 1)
        gx = -0.80 + 0.12 * q * go; gy = b * (0.04 + 0.42 * q * go)
        out = np.stack([gx, gy, q * 0, 0.055 * (1 - 0.5 * q) * (1 + 1.6 * t), np.clip(1.4 * np.exp(-t * 19), 0, 1.5) * np.ones(2 * m), np.clip(1 - (t / 0.5) ** 1.3, 0, 1) * np.ones(2 * m), s2], 1)
        return np.concatenate([jet, out])
    billow("muzzle", at, lump=0.38)


def flame():
    """A small fire that goes on; its end runs into its beginning."""
    rng = np.random.default_rng(21)
    h = np.zeros((N, N), np.float32); d = h.copy(); vx = h.copy(); vy = h.copy()
    pics = []
    for f in range(FRAMES + 16 + 30):
        for s in range(3):
            n = noise(rng, 5)
            src = np.exp(-((U / 0.30) ** 2 + ((V + 0.74) / 0.10) ** 2)) * np.clip(1 + 0.5 * n, 0, 2)
            h = np.maximum(h, src * 1.25); d = np.maximum(d, src * 0.25)
            fx, fy = curl(vx, vy, 0.42)
            vx = (vx + fx + src * n * 0.5) * 0.98; vy = (vy + fy - h * 0.23) * 0.98
            vx, vy = project(vx, vy, 0)
            nx = advect(vx, vx, vy, 1.0, False); ny = advect(vy, vx, vy, 1.0, False)
            h = advect(h, vx, vy, 1.0); d = advect(d, vx, vy, 1.0); vx, vy = nx, ny
            d = d * 0.975 + h * 0.006; h = np.clip(h * 0.945 - 0.012, 0, 2)
        if f >= 30:
            pics.append((h, 1 - np.exp(-2.0 * np.maximum(d * 0.6, h)), light(d)))
    for i in range(16):
        k = i / 16.0
        pics[i] = tuple(a * k + b * (1 - k) for a, b in zip(pics[i], pics[FRAMES + i]))
    keep("flame", pics[:FRAMES])


def wisp():
    """Light that curls: what plants and spirits burst into. Hardly any smoke."""
    def start(rng):
        a = np.arctan2(V, U); r = np.hypot(U, V) + 1e-3
        h = np.clip(np.exp(-(r / 0.17) ** 2) * (0.75 + 0.75 * np.abs(np.sin(a * 6 + r * 20))), 0, 1.6)
        p = 4.4 * np.clip(r / 0.1, 0, 1) * np.exp(-(r / 0.3) ** 2) * (1 + 0.8 * np.sin(a * 6))
        return h * 1.6, h * 0.1, (p * U / r + 1.7 * V * np.exp(-(r / .4) ** 2)) + noise(rng, 5) * 0.4, (-p * V / r + 1.7 * U * np.exp(-(r / .4) ** 2)) + noise(rng, 5) * 0.4
    gas("wisp", 77, start, rise=0.25, cool=0.028, thin=0.96, whirl=0.55, drag=0.975)


def splash(name, seed, up):
    """Something thick bursts: drops that stretch, tear and fall, as one skin."""
    rng = np.random.default_rng(seed)
    n = 210
    a = rng.uniform(0, 2 * np.pi, n) if not up else rng.normal(np.pi / 2, 0.75, n)
    v = rng.uniform(0.2, 1.0, n) ** 0.7
    p = np.stack([rng.normal(0, 0.06, n), rng.normal(-0.15 if up else 0, 0.05, n)], 1)
    vel = np.stack([np.cos(a) * v, np.sin(a) * v], 1) * 0.085
    size = rng.uniform(0.022, 0.075, n) * (1.25 - v * 0.75)
    pics = []
    for f in range(FRAMES):
        field = np.zeros((N, N), np.float32)
        t = f / FRAMES
        for i in range(n):
            s = size[i] * (1 - t) ** 0.55 * (1 + 0.6 * np.exp(-f / 3))
            if s < 0.006: continue
            sp = np.hypot(*vel[i]); e = 1 + min(sp * 24, 2.4)
            c, q = vel[i] / (sp + 1e-6)
            px, py = p[i]
            x0 = int((px / 2 + 0.5 - 0.17) * N); y0 = int((0.5 - py / 2 - 0.17) * N); w = int(N * 0.34)
            ys = slice(max(0, y0), max(0, min(N, y0 + w))); xs = slice(max(0, x0), max(0, min(N, x0 + w)))
            dx = U[ys, xs] - px; dy = V[ys, xs] - py
            al = (dx * c + dy * q) / e; ac = (-dx * q + dy * c) * np.sqrt(e)
            field[ys, xs] += np.exp(-(al ** 2 + ac ** 2) / s ** 2)
        p += vel
        vel *= 0.93 if not up else 0.965
        vel[:, 1] -= 0.0011 if not up else 0.0026
        field *= 1 + 0.12 * noise(np.random.default_rng(3), 4)
        cover = np.clip((field - 0.42) * 5, 0, 1)
        h = gaussian_filter(np.minimum(field, 1.6), 1.2)
        gx = np.gradient(h, axis=1) * N / 14; gy = np.gradient(h, axis=0) * N / 14
        nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
        face = (gx * 0.55 + gy * 0.6) * nz
        spec = np.clip((gx * 0.45 + gy * 0.55 + 0.72) * nz, 0, 1) ** 22
        lit = np.clip(0.42 + 0.5 * face + 0.12 * nz, 0.05, 1)
        pics.append((spec * cover, cover, lit))
    keep(name, pics)


def slash():
    """The bow a blade draws through the air, from straight above: streaks that run round and thin out behind the edge."""
    rng = np.random.default_rng(51)
    a = np.arctan2(V, U); r = np.hypot(U, V)
    streak = gaussian_filter(rng.standard_normal((1, 400)), (0, 2.2), mode="wrap")[0]; streak = streak / streak.std()
    fine = streak[np.clip((r * 330).astype(int), 0, 399)]
    pics = []
    for f in range(FRAMES):
        t = f / (FRAMES - 1)
        lead = -1.75 + 3.5 * (1 - (1 - min(1, t * 2.4)) ** 2.2)
        tail = 2.5 * (1 - 0.35 * t)
        back = np.clip((lead - a) / tail, 0, 1); on = (lead - a > 0) & (a > -1.95)
        swell = np.clip(np.sin(np.clip((a + 1.9) / 3.8, 0, 1) * np.pi), 0, 1) ** 0.6
        inner = 0.86 - 0.40 * swell * (1 - back) ** 0.8; outer = 0.90
        k = np.clip((r - inner) / (outer - inner + 1e-3), 0, 1) * (r < outer) * np.clip((outer - r) / 0.02, 0, 1)
        fade = (1 - back) ** 1.3 * np.clip(1.25 - t * 1.5, 0, 1)
        body = np.clip(k ** 1.6 * (0.75 + 0.42 * fine) - 0.35 * t, 0, 1.3) * on * swell * fade
        edge_ = np.exp(-((r - 0.875) / 0.014) ** 2) * on * swell * fade
        glow = np.clip(body * 0.75 + edge_ * 1.0, 0, 1)
        pics.append((glow, np.clip(glow * 1.4, 0, 1), np.ones_like(glow)))
    keep("slash", pics)


def claws():
    """Three nails rake across, and the cuts glow a moment."""
    rng = np.random.default_rng(52); n = noise(rng, 5)
    pics = []
    for f in range(FRAMES):
        t = f / (FRAMES - 1); reach = -1.0 + 2.1 * (1 - (1 - min(1, t * 3.2)) ** 2); out = np.zeros((N, N))
        for i, (o, l, w) in enumerate(((-0.34, 0.72, 0.050), (0.0, 0.88, 0.066), (0.34, 0.68, 0.048))):
            y = V - o + 0.22 * U * U - 0.02 * n; along = np.clip(1 - (np.abs(U) / l) ** 2, 0, 1)
            open_ = np.clip((reach - U) * 5, 0, 1) * np.clip(1.15 - t * 1.25 - 0.25 * np.clip(reach - U, 0, 2) * (t > 0.2), 0, 1)
            ww = w * along * (0.35 + 0.65 * open_) + 1e-4
            out = np.maximum(out, np.clip(1.25 - np.abs(y) / ww, 0, 1) * open_ * (along > 0))
        pics.append((np.clip(out * 1.1, 0, 1), np.clip(out * 1.5, 0, 1), np.ones_like(out)))
    keep("claws", pics)


def jets(name, seed, many, wide, long, fall, slow, bubbles=0, up=0.0, stem=0.12, cone=0.0, tip=1.5):
    """What is thick flies in strings: each jet is a chain whose points leave at different speeds, so it stretches, thins and tears."""
    rng = np.random.default_rng(seed); LINKS = 15
    a = np.arange(many) / many * 2 * np.pi + rng.normal(0, 0.35, many)
    if cone:
        a = rng.normal(np.pi / 2, cone, many)
    far = rng.uniform(0.35, 1.0, many) ** 0.8 * long
    w = rng.uniform(0.6, 1.35, many) * wide
    root = rng.normal(0, 0.07, (many, 2)); bend = rng.normal(0, 0.5, many)
    k = np.linspace(stem, 1, LINKS)
    way = np.stack([np.cos(a[:, None] + bend[:, None] * k * 0.5), np.sin(a[:, None] + bend[:, None] * k * 0.5) + up], -1)
    tear = rng.uniform(0.25, 0.75, (many, LINKS)); pops = rng.uniform(0.05, 0.55, bubbles)
    ba = rng.uniform(0, 2 * np.pi, bubbles); br = rng.uniform(0.05, 0.42, bubbles); bs = rng.uniform(0.05, 0.12, bubbles)
    pics = []
    for f in range(FRAMES):
        t = (f + 2) / (FRAMES + 1); out = 1 - np.exp(-slow * t)
        p = root[:, None, :] + way * (far[:, None] * k * out / (1 - np.exp(-slow)))[..., None]
        p[..., 1] -= fall * t * t * (0.5 + 0.5 * k)
        field = np.zeros((N, N), np.float32)
        for i in range(many):
            for j in range(LINKS):
                last = j == LINKS - 1
                left = 1.0 if last else np.clip((tear[i, j] + 0.25 - t) * 5, 0, 1)
                s = w[i] * (tip if last else 0.85 - 0.35 * k[j]) * (0.55 + 0.45 * left) * (1 - t) ** 0.4
                if s < 0.007 or (left <= 0 and j % 4): continue
                q = p[i, j]; d = (p[i, j] - p[i, j - 1]) if j else (p[i, 1] - p[i, 0])
                l = np.hypot(*d) + 1e-6; c, z = d / l
                e = max(1.0, l / s * 0.75) if left > 0.3 and not last else 1.15
                x0 = int((q[0] / 2 + 0.32) * N); y0 = int((0.32 - q[1] / 2) * N); m = int(N * 0.36)
                ys = slice(max(0, y0), max(0, min(N, y0 + m))); xs = slice(max(0, x0), max(0, min(N, x0 + m)))
                dx = U[ys, xs] - q[0]; dy = V[ys, xs] - q[1]
                g = np.exp(-(((dx * c + dy * z) / e) ** 2 + (dx * z - dy * c) ** 2) / s ** 2)
                field[ys, xs] = np.maximum(field[ys, xs], g * 1.5) + 0.12 * g
        for b in range(bubbles): # they swell and burst
            age = t / pops[b]
            if age < 1.15:
                d = np.hypot(U - np.cos(ba[b]) * br[b] * out, V - np.sin(ba[b]) * br[b] * out + fall * t * t * 0.4)
                r = bs[b] * (0.4 + 0.6 * min(1, age * 1.4)) * (1 if age < 1 else 1.3)
                shell = np.exp(-((d - r) / 0.014) ** 2) * (1.2 if age < 1 else 0.7) + (d < r) * 0.45 * (age < 1)
                field = np.maximum(field, shell)
        cover = np.clip((field - 0.34) * 4, 0, 1)
        h = gaussian_filter(np.minimum(field, 1.5), 1.1)
        gx = np.gradient(h, axis=1) * N / 14; gy = np.gradient(h, axis=0) * N / 14
        nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2)
        spec = np.clip((gx * 0.45 + gy * 0.55 + 0.72) * nz, 0, 1) ** 20
        lit = np.clip(0.42 + 0.5 * (gx * 0.55 + gy * 0.6) * nz + 0.12 * nz, 0.05, 1)
        pics.append((spec * cover, cover, lit))
    keep(name, pics)


def ichor():
    jets("ichor", 61, 19, 0.030, 0.88, 0.40, 6.5, bubbles=16, stem=0.3)


def sap():
    jets("sap", 62, 24, 0.034, 0.85, 1.15, 4.5, up=0.2, stem=0.66, cone=1.1, tip=1.15)


def spall():
    """Metal struck: a fan of sparks that fall in bows, some of which burst again."""
    rng = np.random.default_rng(63); n = 74
    a = rng.uniform(0, 2 * np.pi, n); v = rng.uniform(0.25, 1.0, n) ** 1.3 * 1.5; life = rng.uniform(0.25, 1.0, n); w = rng.uniform(0.006, 0.013, n)
    pics = []
    for f in range(FRAMES):
        t = (f + 1) / FRAMES; out = np.zeros((N, N), np.float32)
        for i in range(n):
            if t > life[i]: continue
            hot = (1 - t / life[i]) ** 0.6
            for j in range(9):
                s = max(0.0, t - j * 0.0075)
                r = v[i] * (1 - np.exp(-3.2 * s)) / 3.2 * 3.0
                x = np.cos(a[i]) * r; y = np.sin(a[i]) * r - 0.75 * s * s
                m = 9; cx = int((x / 2 + 0.5) * N); cy = int((0.5 - y / 2) * N)
                if not (m < cx < N - m and m < cy < N - m): continue
                ys = slice(cy - m, cy + m); xs = slice(cx - m, cx + m)
                out[ys, xs] = np.maximum(out[ys, xs], np.exp(-((U[ys, xs] - x) ** 2 + (V[ys, xs] - y) ** 2) / w[i] ** 2) * hot * (1 - j / 11))
        flash = np.exp(-(np.hypot(U, V) / (0.10 + 0.1 * t)) ** 2) * np.clip(1 - t * 7, 0, 1)
        h = np.clip(out * 1.25 + flash, 0, 1)
        pics.append((h, np.clip(h * 1.4, 0, 1), np.ones_like(h)))
    keep("spall", pics)


JOBS = {"spall": spall, "ichor": ichor, "sap": sap, "slash": slash, "claws": claws, "booma": lambda: boom(2), "boomb": lambda: boom(3), "dirt": dirt, "puffa": lambda: puff(2), "puffb": lambda: puff(3), "muzzle": smoke_jet, "flame": flame, "ring": ring,
        "wisp": wisp, "splash": lambda: splash("splash", 9, False), "gush": lambda: splash("gush", 13, True)}


def run(name):
    JOBS[name]()


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    with Pool(4) as pool:
        pool.map(run, sys.argv[1:] or list(JOBS), chunksize=1)
