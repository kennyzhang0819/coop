"""The Citadel: a keep of dark stone and steel round a crystal that carries its light. Its gate looks at the camera (-y here)."""
from men import V, turn
from model import *
from paint import *
from shapes import *

ICE = ("#e8ffff", "#1aa6e4")
STONE, STONE_DARK = "#6a6f7b", "#474b57"


def masonry(col=STONE, high=0.21, wide=0.46, team=None, more=None, seam=0.011):
    """Courses of hewn stone, laid by where the wall stands and which way it looks."""
    def skin(c):
        n = c.noise(0.5, 3, 201)
        ang = np.arctan2(c.N[:, 1], c.N[:, 0])
        along = np.where(np.abs(np.cos(ang)) > 0.707, c.P[:, 1], c.P[:, 0])
        flat = np.abs(c.N[:, 2]) > 0.75
        row = np.where(flat, c.P[:, 1], c.P[:, 2]) / high
        k = np.floor(row)
        x = np.where(flat, c.P[:, 0], along) / wide + 0.5 * (k % 2) + 0.13 * np.sin(k * 2.7)
        j = np.floor(x)
        e = np.minimum(np.minimum(row - k, 1 - (row - k)) * high, np.minimum(x - j, 1 - (x - j)) * wide)
        r = (np.sin(j * 127.1 + k * 311.7 + np.round(ang * 2) * 17.0) * 43758.5453) % 1.0
        a = np.tile(rgb(col), (c.n, 1)) * (0.72 + 0.26 * n + 0.22 * r + 0.10 * (c.noise(0.05, 3, 202) - 0.5))[:, None]
        a = mix(a, a * np.array((1.06, 1.0, 0.92)), step(0.6, 0.9, r))
        d = plain(c, a, 0.88, 0.0, 0.35, edge="#a3a9b3", edgy=0.55, dirt=1.2)
        d["h"] += 0.012 * step(0.0, seam * 1.6, e - seam * 0.4) + 0.006 * r + 0.004 * c.noise(0.05, 3, 203)
        d["col"] *= (0.62 + 0.38 * step(0.0, seam, e))[:, None]
        return (more(c, d) or d) if more else d
    return skin


def slates(c):
    """Roofs in the owner's colour: rows of plates, with gold down the ribs."""
    n = c.noise(0.3, 3, 211)
    row = c.q[:, 0] / 0.115
    k = np.floor(row)
    x = c.q[:, 1] / 0.13 + 0.5 * (k % 2)
    r = (np.sin(np.floor(x) * 91.7 + k * 47.3) * 43758.5) % 1.0
    e = np.minimum(np.minimum(x % 1, 1 - x % 1) * 0.13, (row - k) * 0.115)
    d = plain(c, np.tile(np.array((0.70, 0.68, 0.70), np.float32), (c.n, 1)) * (0.72 + 0.25 * n + 0.18 * r)[:, None], 0.6, 0.1, 0.5, edgy=0.5)
    d["team"][:] = 1
    d["h"] += 0.012 * (1 - (row - k)) + 0.006 * step(0, 0.01, e)
    d["col"] *= (0.7 + 0.3 * step(0.0, 0.012, e))[:, None]
    return d


def block_(x0, x1, y0, y1, z0, z1, top=0.0, bevel=0.03, skin=None):
    """A straight block, its top drawn in by so much on all sides."""
    t = top
    return block([(x0, y0, z0), (x1, y0, z0), (x0, y1, z0), (x1, y1, z0), (x0 + t, y0 + t, z1), (x1 - t, y0 + t, z1), (x0 + t, y1 - t, z1), (x1 - t, y1 - t, z1)], bevel, skin or masonry())


def arch(w, h, n=9):
    """Half the way round a pointed arch: (across, up)."""
    out = [(-w, 0.0), (-w, h * 0.45)]
    for i in range(1, n):
        t = i / n
        out.append((-w * math.cos(t * math.pi / 2) ** 0.8, h * 0.45 + h * 0.55 * math.sin(t * math.pi / 2)))
    out.append((0, h))
    return out + [(-x, y) for x, y in out[-2::-1]]


def window(w=0.09, h=0.42):
    p = plate([(a, b) for a, b in arch(w, h, 5)], 0.03, corner=0.0, rim=0.008, lo=0.4, hi=0.02, back=False, skin=light("#d8fbff", "#1187c4", 0.95, by=lambda c: smooth(c.rim / 0.05) * (0.4 + 0.6 * c.noise(0.12, 2, 220))))
    path = [(a * 1.18, b * 1.06, 0.0) for a, b in arch(w, h, 5)]
    p.add(strap(path, [(0, 0, 1)] * len(path), 0.045, 0.03, steel(STEEL), lo=10, hi=70, bevel=0.3))
    return p


def tower():
    """One of the four at the corners: eight sides, a crown, a roof in the owner's colour."""
    x, y = 1.80, 1.80
    out = []
    body = lathe([(0.10, 0.0), (0.10, 0.70), (0.42, 0.62), (0.50, 0.56), (1.95, 0.51), (2.05, 0.60), (2.30, 0.62), (2.30, 0.0)], 8, 8, masonry(STONE, more=_band(((1.97, 2.06), (0.42, 0.49)))), 0.02, "z", turn=0.5).move(x, y, 0)
    out.append(body.set(name="tower"))
    crown = lathe([(2.28, 0.0), (2.28, 0.66), (2.36, 0.68), (2.44, 0.68), (2.46, 0.60), (2.46, 0.0)], 8, 8, steel(STEEL, more=_band(((2.35, 2.45),))), 0.012, "z", turn=0.5).move(x, y, 0)
    out.append(crown.on("roof.L" if y > 0 else "roof").set(name="crown"))
    roof = lathe([(2.44, 0.0), (2.44, 0.63), (2.50, 0.62), (2.95, 0.30), (3.42, 0.055), (3.42, 0.0)], 8, 8, slates, 0.01, "z", turn=0.5).move(x, y, 0)
    out.append(roof.set(name="roof", dens=1.1))
    ribs = None
    for k in range(8):
        a = TAU * k / 8 + TAU / 16
        rib = limb([(0.635 * math.cos(a), 0.635 * math.sin(a), 2.50), (0.31 * math.cos(a), 0.31 * math.sin(a), 2.96), (0.06 * math.cos(a), 0.06 * math.sin(a), 3.42)], [0.022, 0.018, 0.012], (4, 3), (12, 24), gold(), caps=(False, False))
        ribs = rib if ribs is None else ribs.add(rib)
    out.append(ribs.move(x, y, 0).set(name="ribs", dens=0.5))
    fin = lathe([(3.38, 0.0), (3.38, 0.09), (3.44, 0.10), (3.48, 0.05), (3.54, 0.035), (3.56, 0.065), (3.60, 0.065), (3.64, 0.03), (3.95, 0.0)], 8, 40, gold(), 0.006, "z").move(x, y, 0)
    out.append(fin.set(name="finial"))
    for a in (0, 90):
        w = window(0.085, 0.5).face((1, 0, 0), (0, 0, 1), (0.545, 0, 1.10))
        out.append(w.rot("z", a).move(x, y, 0).set(name="tower window", dens=0.9))
    for p in out:
        if p.name in ("crown", "roof", "ribs", "finial"):
            p.on("roof.L")
        else:
            p.on("tower.L")
    return out


def _band(at):
    def more(c, d):
        for a, b in at:
            d = lay(d, gold()(c), ((c.q[:, 0] > a) & (c.q[:, 0] < b)).astype(np.float32))
        return d
    return more


def walls():
    out = [block_(-2.45, 2.45, -2.45, 2.45, 0.0, 0.16, 0.04, 0.03, masonry(STONE_DARK, 0.2, 0.6)).set(name="plinth", dens=0.6),
           block_(-2.18, 2.18, -2.18, 2.18, 0.14, 0.32, 0.04, 0.03, masonry(STONE_DARK, 0.2, 0.55)).set(name="step", dens=0.6)]
    out.append(block_(-1.62, 1.62, -1.55, 1.62, 0.28, 1.95, 0.08, 0.03, masonry(STONE, more=lambda c, d: _cornice(c, d, 1.80))).set(name="hall"))
    # a walk behind battlements all round
    out.append(block_(-1.68, 1.68, -1.62, 1.68, 1.93, 2.05, -0.04, 0.02, masonry(STONE_DARK, 0.42, 0.42)).set(name="parapet", dens=0.7))
    first = None
    for side in range(4):
        for i in range(5):
            m_ = block([(-0.15, -0.09, 0.0), (0.15, -0.09, 0.0), (-0.15, 0.09, 0.0), (0.15, 0.09, 0.0), (-0.15, -0.09, 0.22), (0.15, -0.09, 0.22), (-0.11, 0.06, 0.32), (0.11, 0.06, 0.32), (-0.11, -0.06, 0.32), (0.11, -0.06, 0.32)], 0.016, masonry(STONE, 0.3, 0.5))
            if first is None:
                first, plain_ = m_, m_.copy()
            else:
                m_ = plain_.copy().set(twin=first)
            out.append(m_.move((i - 2) * 0.46, -1.62, 2.04).rot("z", side * 90).set(name="merlon"))
    # buttresses with steel caps on the three sides without a gate
    but, cap = None, None
    for side in (1, 2, 3):
        for x in (-0.72, 0.0, 0.72):
            b = block([(-0.15, -2.04, 0.28), (0.15, -2.04, 0.28), (-0.15, -1.5, 0.28), (0.15, -1.5, 0.28), (-0.13, -1.72, 1.35), (0.13, -1.72, 1.35), (-0.13, -1.5, 1.7), (0.13, -1.5, 1.7), (-0.14, -1.98, 0.75), (0.14, -1.98, 0.75)], 0.02, masonry(STONE, 0.21, 0.4))
            c = block([(-0.17, -2.0, 0.80), (0.17, -2.0, 0.80), (-0.15, -1.75, 1.40), (0.15, -1.75, 1.40), (-0.17, -1.9, 0.76), (0.17, -1.9, 0.76), (-0.15, -1.66, 1.36), (0.15, -1.66, 1.36)], 0.014, steel(STEEL, wear=0.8, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0]) < 0.03).astype(np.float32))))
            if but is None:
                but, cap, b0, c0 = b, c, b.copy(), c.copy()
            else:
                b, c = b0.copy().set(twin=but), c0.copy().set(twin=cap)
            out += [b.move(x, 0, 0).rot("z", side * 90).set(name="buttress"), c.move(x, 0, 0).rot("z", side * 90).set(name="buttress cap")]
    w1 = None
    for side in (1, 2, 3):
        for x in (-0.36, 0.36):
            w = window(0.10, 0.62)
            if w1 is None:
                w1, w0 = w, w.copy()
            else:
                w = w0.copy().set(twin=w1)
            out.append(w.face((0, -1, 0), (0, 0, 1), (x, -1.575, 0.85)).rot("z", side * 90).set(name="window"))
    return out


def _cornice(c, d, z):
    k = (np.abs(c.P[:, 2] - z) < 0.035) & (np.abs(c.N[:, 2]) < 0.6)
    d = lay(d, gold()(c), k.astype(np.float32))
    d["h"] += 0.012 * k
    return d


def gate():
    """The gatehouse, pushed forward: a pointed arch in gold, a steel door with light in its seams, two banners."""
    f = -2.12
    stone = block([(-1.02, f, 0.28), (1.02, f, 0.28), (-1.02, -1.3, 0.28), (1.02, -1.3, 0.28), (-0.98, f + 0.05, 2.0), (0.98, f + 0.05, 2.0), (-0.98, -1.3, 2.0), (0.98, -1.3, 2.0), (0, f + 0.08, 2.72), (0, -1.3, 2.72)], 0.03, masonry(STONE_DARK, 0.21, 0.42))
    out = [stone.set(name="gatehouse", dens=1.1)]
    for q in (1, -1):       # the gable's edges
        P = [(q * 1.08, f + 0.02, 1.95), (q * 0.55, f + 0.05, 2.34), (0, f + 0.05, 2.775)]
    g = strap([(x, y + 0.36, z) for x, y, z in P], [(-0.6, 0, 0.8)] * 3, 0.82, 0.05, steel(STEEL_DARK, grooves=lambda q: np.abs((q[:, 1] / 0.18) % 1 - 0.5) * 0.18, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 1]) > 0.355).astype(np.float32))), lo=3, hi=30, bevel=0.3)
    out += both_x(g.set(name="gable"))
    ridge_ = block([(-0.07, f - 0.04, 2.74), (0.07, f - 0.04, 2.74), (0, f - 0.04, 2.90), (-0.07, -1.24, 2.74), (0.07, -1.24, 2.74), (0, -1.24, 2.90)], 0.01, gold())
    out.append(ridge_.set(name="ridge"))
    A = arch(0.44, 1.32)
    door = plate(A, 0.05, corner=0.0, rim=0.01, lo=0.3, hi=0.022, back=False, skin=_door).face((0, -1, 0), (0, 0, 1), (0, f + 0.0, 0.30))
    out.append(door.set(name="door", dens=1.3))
    for k, (s, w, t, sk) in enumerate(((1.14, 0.13, 0.12, gold()), (1.36, 0.12, 0.08, steel(STEEL, rivets=None, wear=0.8)))):
        path = [(a * s, f - 0.01 + 0.04 * k, 0.30 + b * (1 + (s - 1) * 0.42)) for a, b in arch(0.44, 1.32)]
        out.append(strap(path, [(0, -1, 0)] * len(path), w, t, sk, lo=16, hi=140, bevel=0.35).set(name=f"arch {k}", dens=1.1))
    stairs = [block_(-0.72 + 0.06 * i, 0.72 - 0.06 * i, -2.47 + 0.10 * i, -2.0, 0.0, 0.20 + 0.055 * i, 0.0, 0.012, masonry(STONE_DARK, 0.4, 0.5)) for i in range(3)]
    out += [s.set(name="stair", dens=0.7) for s in stairs]
    key = lathe([(0.0, 0.0), (0.0, 0.17), (0.04, 0.18), (0.08, 0.15), (0.08, 0.12), (0.05, 0.0)], 8, 64, gold(), 0.01, turn=0.5)
    key.add(lathe([(0.04, 0.11), (0.10, 0.07), (0.12, 0.0)], 8, 40, light(*ICE, by=lambda c: smooth(1.1 - c.q[:, 2] / 0.11)), 0.0, cut=0))
    out.append(key.aim((0, -1, 0), (0, 0, 1), (0, f - 0.02, 2.02)).set(name="keystone", dens=1.2))
    for q in (1, -1):
        rod = lathe([(-0.21, 0.0), (-0.21, 0.035), (-0.18, 0.022), (0.18, 0.022), (0.21, 0.035), (0.21, 0.0)], 7, 32, gold(), 0.005).move(q * 0.80, f - 0.07, 1.86)
        ban = sheet(lambda u, v: np.stack([(0.5 - u) * 0.34, -0.012 * np.cos((u - 0.5) * 9) * (0.3 + v) - 0.0 * v, -1.0 * v - 0.10 * (1 - 2 * np.abs(u - 0.5)) * smooth(v * 4 - 3)], -1), (4, 6), (50, 110), 0.012, _banner).move(q * 0.80, f - 0.09, 1.86)
        if q == 1:
            r1, b1 = rod, ban
            rod.set(name="rod"), ban.set(name="banner", dens=1.2)
        else:
            rod.set(twin=r1, name="rod"), ban.set(twin=b1, name="banner")
        out += [rod, ban.on((lambda q: lambda v: _hung(v, "banA" if q > 0 else "banB"))(q))]
    for q in (1, -1):       # two pillars with lamps before it
        p = lathe([(0.10, 0.0), (0.10, 0.15), (0.30, 0.15), (0.34, 0.10), (0.92, 0.085), (0.96, 0.13), (1.04, 0.14), (1.06, 0.0)], 8, 48, masonry(STONE, 0.25, 0.3, more=_band(((0.95, 1.05),))), 0.012, "z", turn=0.5).move(q * 0.98, -2.22, 0)
        l = block([(0, 0, 1.52), (0.075, 0, 1.24), (-0.075, 0, 1.24), (0, 0.075, 1.24), (0, -0.075, 1.24), (0, 0, 1.08)], 0.0, light(*ICE, by=lambda c: smooth(1 - np.abs(c.q[:, 2] - 1.26) / 0.2)), cut=0).move(q * 0.98, -2.22, 0)
        if q == 1:
            p1, l1 = p, l
        else:
            p.set(twin=p1), l.set(twin=l1)
        out += [p.set(name="pillar"), l.set(name="lamp", ghost=True)]
    return out


def both_x(p):
    q = p.copy().scale(-1, 1, 1)
    return [p, q.set(twin=p)]


def _hung(v, b):
    t = smooth((1.86 - v[:, 2]) / 1.0)
    return {b: smooth(t * 2) * (1 - smooth(t * 2 - 1)), b + "2": smooth(t * 2 - 1), "root": 1 - smooth(t * 2)}


def _door(c):
    d = steel(STEEL_DARK, wear=0.9, rivets=[(x, y) for x in (-0.3, -0.13, 0.13, 0.3) for y in (0.12, 0.42, 0.72)])(c)
    x, y = c.q[:, 0], c.q[:, 1]
    d["h"] -= 0.012 * ((np.abs(np.abs(x) - 0.215) < 0.008) | (np.abs((y / 0.3) % 1 - 0.95) < 0.03))
    seam = np.minimum(np.abs(x), np.where((np.abs(np.hypot(x, y - 0.72) - 0.13) < 0.05), np.abs(np.hypot(x, y - 0.72) - 0.13), 9))
    glow = 1 - step(0.008, 0.016, seam)
    d = lay(d, light(*ICE, by=lambda c: 1 - step(0.0, 0.012, seam))(c), glow)
    return lay(d, gold()(c), ((np.abs(np.hypot(x, y - 0.72) - 0.185) < 0.016)).astype(np.float32))


def _banner(c):
    d = cloth(team=1.0)(c)
    e = np.minimum(0.17 - np.abs(c.q[:, 0]), c.q[:, 1])
    d = lay(d, gold()(c), ((np.abs(e - 0.024) < 0.007) | (np.abs(c.q[:, 1] - 0.86) < 0.012)).astype(np.float32) * (c.q[:, 2] > -0.5))
    return emblem(d, c, (0, 0.40), 0.17, -1)


def keep():
    """The middle: a drum with a gallery, four gold claws, and between them the crystal."""
    out = []
    drum = lathe([(1.95, 0.0), (1.95, 1.18), (2.12, 1.14), (2.18, 1.02), (2.75, 0.94), (2.82, 1.08), (2.98, 1.10), (3.02, 0.98), (3.02, 0.62), (2.90, 0.56), (2.86, 0.0)], 12, 12,
                 masonry(STONE, more=lambda c, d: _keep_top(c, _band(((2.82, 2.99),))(c, d))), 0.02, "z", turn=0.5)
    out.append(drum.set(name="keep"))
    w1 = None
    for k in range(6):
        w = window(0.10, 0.40)
        if w1 is None:
            w1, w0 = w, w.copy()
        else:
            w = w0.copy().set(twin=w1)
        out.append(w.face((0, -1, 0.1), (0, 0, 1), (0, -0.985, 2.28)).rot("z", 60 * k + 30).set(name="keep window"))
    claw1 = None
    for k in range(4):
        c = limb([(0.88, 0, 2.95), (1.02, 0, 3.22), (0.92, 0, 3.58), (0.60, 0, 3.86), (0.46, 0, 3.84)], [(0.11, 0.10), (0.10, 0.095), (0.075, 0.075), (0.045, 0.05), (0.004, 0.004)], (7, 6), (48, 80), lambda c: lay(gold()(c), steel(STEEL_DARK)(c), ((c.q[:, 0] > 0.16) & (c.q[:, 0] < 0.36)).astype(np.float32)), power=3)
        foot = block([(0.72, -0.14, 2.9), (0.72, 0.14, 2.9), (1.12, -0.14, 2.9), (1.12, 0.14, 2.9), (0.80, -0.10, 3.12), (0.80, 0.10, 3.12), (1.10, -0.10, 3.12), (1.10, 0.10, 3.12)], 0.02, steel(STEEL, wear=0.8))
        if claw1 is None:
            claw1, foot1, c0, f0 = c, foot, c.copy(), foot.copy()
        else:
            c, foot = c0.copy().set(twin=claw1), f0.copy().set(twin=foot1)
        out += [c.rot("z", 45 + 90 * k).on(f"claw{k}").set(name="claw"), foot.rot("z", 45 + 90 * k).set(name="claw foot")]

    def ice(c):
        n = c.noise(0.35, 3, 230)
        h = np.clip((c.P[:, 2] - 2.7) / 2.1, 0, 1)
        k = np.clip(0.85 * step(0.1, 1.0, c.N[:, 0] * 0.6 - c.N[:, 1] * 0.35 + 0.6 * c.N[:, 2]) * (0.35 + 0.8 * h) + 0.5 * (n - 0.5) + 0.08, 0, 1)
        d = light("#c4f4ff", "#0868b8", 0.85, by=lambda c: k)(c)
        return d
    big = lathe([(2.78, 0.0), (3.10, 0.24), (3.52, 0.40), (4.25, 0.22), (4.78, 0.0)], 6, 24, ice, 0.0, "z", cut=0)
    big.v_ = None
    big.warp(lambda v: v + np.stack([0.05 * np.sin(v[:, 2] * 3), 0.04 * np.cos(v[:, 2] * 4), 0 * v[:, 2]], 1) * (np.abs(v[:, 2] - 3.8) < 0.9)[:, None])
    out.append(big.on("crystal").set(name="crystal", dens=0.9, alone=True, ghost=True, soft=12))
    s1 = None
    for k, (a, r, z, s) in enumerate(((20, 0.62, 3.30, 0.30), (140, 0.66, 3.55, 0.24), (255, 0.64, 3.42, 0.27))):
        sh = lathe([(-0.5, 0.0), (-0.1, 0.20), (0.15, 0.17), (0.65, 0.0)], 5, 16, light("#dffcff", "#0b7ec8", 1.0, by=lambda c: step(-0.5, 0.9, c.N[:, 2])), 0.0, "z", cut=0)
        if s1 is None:
            s1, s0 = sh, sh.copy()
        else:
            sh = s0.copy().set(twin=s1)
        out.append(sh.scale(s * 1.2).rot("x", 12 * (k - 1)).move(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z).on("shards").set(name="shard", dens=0.6, alone=True, ghost=True, soft=12))
    return out


def _keep_top(c, d):
    k = (c.q[:, 2] < 0.60) & (c.N[:, 2] > 0.5) & (c.P[:, 2] > 2.8)
    return lay(d, light(*ICE, by=lambda c: smooth(1.1 - c.q[:, 2] / 0.5), heat=0.85)(c), k.astype(np.float32))


def citadel(textures=True):
    m = Model("citadel", "humans", size=2048)
    m.bone("tower.L", (1.80, 1.80, 0.2))
    m.bone("roof.L", (1.80, 1.80, 2.35), "tower.L")
    m.bones.update({"towerB.L": ((-1.80, 1.80, 0.2), "root"), "towerB.R": ((-1.80, -1.80, 0.2), "root"), "roofB.L": ((-1.80, 1.80, 2.35), "towerB.L"), "roofB.R": ((-1.80, -1.80, 2.35), "towerB.R")})
    m.bone("crystal", (0, 0, 3.6))
    m.bone("shards", (0, 0, 3.4))
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m.bone(f"claw{k}", (0.90 * math.cos(a), 0.90 * math.sin(a), 3.0))
    for b, x in (("banA", 0.80), ("banB", -0.80)):
        m.bone(b, (x, -2.21, 1.86))
        m.bone(b + "2", (x, -2.21, 1.36), b)
    t = both(*tower())
    behind = []
    for p in t:
        q = p.copy().scale(-1, 1, 1).set(twin=p.twin or p)
        q.bone = p.bone.replace(".", "B.")
        behind.append(q)
    m.add(walls(), t, behind, gate(), keep())
    clips(m)
    m.build(textures)
    return m


def clips(m):
    TOWERS = (("tower.L", "roof.L", 1, 1), ("tower.R", "roof.R", 1, -1), ("towerB.L", "roofB.L", -1, 1), ("towerB.R", "roofB.R", -1, -1))

    def banners(p, t, much=1.0):
        for b, ph in (("banA", 0.0), ("banB", 0.3)):
            p.turn(b, x=(2.5 * wave(t, 4, ph) + 1.2 * wave(t, 9, ph)) * much - 1.5, z=2 * wave(t, 1, ph) * much)
            p.turn(b + "2", x=(4 * wave(t, 4, ph - 0.12) + 2 * wave(t, 9, ph - 0.1)) * much)

    def idle(p, t):
        p.move("crystal", 0, 0, 0.055 * wave(t, 4)).turn("crystal", x=1.5 * wave(t, 1, 0.2), z=360 * t)
        p.move("shards", 0, 0, 0.07 * wave(t, 4, -0.18)).turn("shards", z=-360 * t)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            s = 1.2 * wave(t, 4, -0.1)
            p.turn(f"claw{k}", x=math.sin(a) * s, y=-math.cos(a) * s)
        banners(p, t)

    def death(p, t):
        """The light goes wild and out, the crystal drops through the keep, and the towers follow one by one."""
        s = t * 2.4
        rise = ease(s, (0, 0), (0.35, 1, "out"))
        drop = ease(s, (0.45, 0), (0.95, 1, "in"))
        p.move("crystal", 0, 0, 0.22 * rise + 0.02 * wave(s, 11) * (1 - drop) - 1.5 * drop).turn("crystal", x=16 * drop, y=-12 * drop, z=220 * ease(s, (0, 0), (0.95, 1, "in")))
        p.size("crystal", 1 + 0.10 * rise - 0.25 * drop)
        p.move("shards", 0, 0, 0.3 * rise - 2.4 * drop).turn("shards", z=-400 * ease(s, (0, 0), (0.95, 1, "in"))).size("shards", 1 + 0.8 * rise - 1.2 * drop)
        for k in range(4):
            a = math.radians(45 + 90 * k)
            o = 38 * ease(s, (0.28, 0), (0.5, 1, "out")) + 46 * ease(s, (0.9 + 0.08 * k, 0), (1.35 + 0.08 * k, 1, "in"))
            p.turn(f"claw{k}", x=-math.sin(a) * o, y=math.cos(a) * o)
        for i, (tw, ro, x, y) in enumerate(TOWERS):
            at = 0.75 + (0.0, 0.32, 0.18, 0.46)[i]
            f = ease(s, (at, 0), (at + 0.75, 1, "in"))
            j = settle(s, at + 0.75, 1, 5, 8)
            p.move(tw, 0.10 * x * f, 0.08 * y * f, -0.95 * f + 0.02 * j).turn(tw, x=-7 * y * f, y=8 * x * f)
            g = ease(s, (at + 0.05, 0), (at + 0.70, 1, "in"))
            p.move(ro, 0.35 * x * g, 0.28 * y * g, -0.55 * g).turn(ro, x=-34 * y * g, y=30 * x * g, z=20 * g)
        shake = 0.012 * wave(s, 9) * ease(s, (0.4, 0), (0.6, 1), (1.8, 1), (2.3, 0))
        p.move("root", shake, 0, -0.18 * ease(s, (0.9, 0), (2.1, 1)))
        banners(p, t, 2.5)
    m.clip("idle", 12.0, idle, True)
    m.clip("death", 2.4, death)
