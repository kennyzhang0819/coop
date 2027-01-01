"""The Citadel: a castle that wears a helm. Its keep carries the helmet of a giant, which looks about over the land; behind the visor
burns the hall's fire. What they are proud of: the helm and its plume; what is mended: one of the towers, still in its scaffold."""
from humans_houses import *
from model import Model
import citadel_moves

STONE, STONE_LIGHT, IRONWORK = "#5c5762", "#77717c", "#3a3743"
HALF = 1.86                           # the curtain wall
TOP = 1.02
KEEP = V(0.0, 0.34, 0.0)
NECK = 1.92                           # where the helm sits
GATE = -2.16                          # the front of the gatehouse




def walls(m):
    out = []

    def wall(c):
        d = stone(STONE, h=0.17, w=0.36)(c)
        d = lay(d, stone("#5b5762", h=0.20, w=0.44)(c), (c.P[:, 2] < 0.38).astype(np.float32))
        d = lay(d, stone("#5a4842", h=0.22, w=0.30)(c), (c.N[:, 2] > 0.75).astype(np.float32))      # the yard: brown cobbles
        d = lay(d, gold()(c), (np.abs(c.P[:, 2] - 0.405) < 0.016).astype(np.float32))
        return windows(d, c, [(-0.72, 0.50, (-1, 0)), (0.0, 0.50, (-1, 0)), (0.72, 0.50, (-1, 0)), (-0.72, 0.50, (1, 0)), (0.0, 0.50, (1, 0)), (0.72, 0.50, (1, 0)), (-0.6, 0.50, (0, 1)), (0.6, 0.50, (0, 1))], 0.16, 0.36)
    body = block([(x, y, z) for x in (-HALF, HALF) for y in (-HALF, HALF) for z in (0.10, TOP)], 0.018, wall)
    out.append(body.set(name="walls", dens=0.8))
    for x, y, w, d in [(k * 0.68, HALF - 0.08, 0.40, 0.30) for k in (-1.5, -0.5, 0.5, 1.5)] + [(s * (HALF - 0.08), k * 0.68, 0.30, 0.40) for s in (1, -1) for k in (-1.5, -0.5, 0.5, 1.5)]:      # large ones: small ones are gone in the coarser mesh
        out.append(block([(x + a * w / 2, y + b * d / 2, z) for a in (-1, 1) for b in (-1, 1) for z in (TOP - 0.02, TOP + 0.27)], 0.014, stone(STONE_LIGHT, h=0.5, w=0.5)).set(name="crenel", dens=0.5))
    return [p.on("house") for p in out]


def towers(m):
    """Four; each wears a small helmet of its own, but the one that is being mended."""
    out = []
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        at = V(sx * 1.86, sy * 1.86, 0.10)
        m.bone(f"tower{i}", at, "house")
        h = 1.34 if sy < 0 else 1.52
        bad = i == 1

        def skin(c, at=at, h=h):
            x = c.q[:, 0]
            a = np.arctan2(c.P[:, 1] - at[1], c.P[:, 0] - at[0])
            row = np.floor(x / 0.17)
            k = (a / (2 * np.pi) * 11 + 0.5 * (row % 2))
            one = np.sin(row * 12.9 + np.floor(k) * 78.2) * 43758.5
            d = steel(STONE)(c)
            joint = (np.abs((x / 0.17) % 1 - 0.5) > 0.46) | (np.abs(k % 1 - 0.5) > 0.475)
            d["col"] = mix(d["col"] * (0.86 + 0.28 * (one - np.floor(one)))[:, None], np.tile(rgb(MORTAR), (c.n, 1)), 0.75 * joint)
            d = lay(d, gold()(c), (np.abs(x - 0.305) < 0.016).astype(np.float32))
            for to in (-90, 0 if at[0] > 0 else 180):
                q = np.angle(np.exp(1j * (a - math.radians(to)))) * 0.45
                e = arch(q, x - 0.56, 0.15, 0.38)
                d = lay(d, gold()(c), (e < 0.028).astype(np.float32))
                d = lay(d, light(*EMBER, by=lambda c: np.clip(-e * 9 + 0.15, 0, 1))(c), ((e < 0) & (np.abs(x - 0.74) > 0.010)).astype(np.float32))
            return d
        t = lathe([(0.0, 0.0), (0.0, 0.58), (0.26, 0.54), (0.30, 0.47), (h - 0.24, 0.44), (h - 0.14, 0.54), (h, 0.54), (h, 0.0)], 14, 100, skin, 0.014, "z").move(*at)
        out.append(t.on(f"tower{i}").set(name="tower", dens=0.85))
        if bad:                                                      # bare rafters, a hoist, boards round it
            for k in range(6):
                a = math.radians(60 * k + 20)
                out.append(limb([at + V(0.46 * math.cos(a), 0.46 * math.sin(a), h - 0.03), at + V(0.03 * math.cos(a), 0.03 * math.sin(a), h + 0.62)], [(0.040, 0.034)] * 2, (5, 2), (20, 30), boards("#a8804e", 0.3), power=3, up=(-math.sin(a), math.cos(a), 0)).on(f"tower{i}").set(name="rafter", dens=0.7))
            for z, r in ((h + 0.15, 0.37), (h + 0.36, 0.20)):
                hoop = lathe([(-0.025, r - 0.02), (-0.025, r + 0.025), (0.025, r + 0.025), (0.025, r - 0.02)], 10, 48, boards("#a8804e", 0.3), 0.004, "z")
                out.append(hoop.move(*(at + V(0, 0, z))).on(f"tower{i}").set(name="batten", dens=0.6))
            part = [sheet(lambda u, v, a0=a0: np.stack([at[0] + (0.06 + 0.52 * v) * np.cos(a0 - 1.0 * u), at[1] + (0.06 + 0.52 * v) * np.sin(a0 - 1.0 * u), at[2] + h + 0.66 - 0.70 * v], -1), (4, 3), (40, 40), 0.03, shingles("#6b4a3a", 0.11, 0.13)) for a0 in (math.radians(140), math.radians(83))]
            out += [p.on(f"tower{i}").set(name="tiles", ghost=True) for p in part]
            for a in (-150, -95, -40, 15):
                q = math.radians(a)
                foot = V(at[0] + 0.57 * math.cos(q), at[1] + 0.57 * math.sin(q), 0.10)
                out.append(limb([foot, foot + V(0, 0, 0.98)], [0.026] * 2, (5, 2), (16, 30), boards("#a8804e", 0.3), up=(1, 0, 0)).on(f"tower{i}").set(name="pole", dens=0.6))
            walk = lathe([(-0.02, 0.50), (-0.02, 0.63), (0.02, 0.63), (0.02, 0.50)], 12, 60, boards("#a8804e", 0.12), 0.004, "z", turn=0.2)
            out.append(walk.move(at[0], at[1], 0.92).on(f"tower{i}").set(name="walk", dens=0.7))
            continue
        cap = lathe([(0.0, 0.0), (0.0, 0.62), (0.05, 0.62), (0.08, 0.52), (0.26, 0.42), (0.56, 0.25), (0.84, 0.09), (0.88, 0.045), (0.94, 0.08), (1.01, 0.05), (1.20, 0.0)], 14, 90,
                    lambda c, at=at: lay(lay(steel(IRONWORK)(c), steel("#242129")(c), (np.abs(((np.arctan2(c.P[:, 1] - at[1], c.P[:, 0] - at[0]) / (2 * np.pi) * 8) % 1) - 0.5) < 0.05).astype(np.float32)), gold()(c), ((c.q[:, 0] < 0.065) | (c.q[:, 0] > 0.86)).astype(np.float32)), 0.010, "z").move(*(at + V(0, 0, h)))
        out.append(cap.on(f"tower{i}").set(name="cap", dens=0.9))
    return out


def gatehouse(m):
    out = []
    y0, y1, w, h = GATE, -1.55, 0.74, 1.18

    def wall(c):
        d = stone(STONE_LIGHT, h=0.17, w=0.34)(c)
        return lay(d, gold()(c), (np.abs(c.P[:, 2] - h) < 0.022).astype(np.float32))
    out.append(block([(x, y, z) for x in (-w, w) for y in (y0, y1) for z in (0.10, h + 0.1)], 0.018, wall).on("house").set(name="gatehouse", dens=0.95))
    for x in (-0.57, 0.0, 0.57):
        out.append(block([(x + a, y0 + b, z) for a in (-0.17, 0.17) for b in (-0.03, 0.27) for z in (h + 0.08, h + 0.36)], 0.014, stone(STONE_LIGHT, h=0.5, w=0.5)).on("house").set(name="crenel", dens=0.5))

    def inside(c):
        x, z = c.q[:, 0], c.q[:, 1]
        e = arch(x, z, 0.70, 0.94)
        d = stone("#9a949c", h=0.5, w=0.16)(c)
        d = lay(d, gold()(c), ((e > -0.005) & (e < 0.030)).astype(np.float32))
        return lay(d, light("#ffe3a0", "#a8380c", by=lambda c: np.clip(1.0 - np.hypot(x / 0.5, (z - 0.05) / 0.9), 0, 1))(c), (e < 0).astype(np.float32))
    portal = plate([(-0.46, 0.0), (-0.46, 0.66), (-0.27, 0.96), (0.0, 1.14), (0.27, 0.96), (0.46, 0.66), (0.46, 0.0)], 0.14, corner=0.014, rim=0.012, lo=0.10, hi=0.011, skin=inside)
    out.append(portal.face((0, -1, 0), (0, 0, 1), (0, y0 - 0.05, 0.10)).on("house").set(name="portal"))
    m.bone("glow", (0, y0 - 0.10, 0.35), "house")
    for i, s in enumerate((-1, 1)):
        m.bone(f"door{i}", (0.35 * s, y0 - 0.13, 0.1), "house")
        pts = [(0.0, 0.0), (0.0, 0.58), (-0.16 * s, 0.80), (-0.34 * s, 0.93), (-0.34 * s, 0.0)]
        if s < 0:
            pts = pts[::-1]
        leaf = plate(pts, 0.045, corner=0.008, rim=0.006, lo=0.14, hi=0.012, skin=lambda c: lay(boards("#7a5334", 0.095)(c), gold()(c), ((np.abs(c.q[:, 1] - 0.18) < 0.026) | (np.abs(c.q[:, 1] - 0.56) < 0.026)).astype(np.float32)))
        out.append(leaf.face((0, -1, 0), (0, 0, 1), (0.35 * s, y0 - 0.13, 0.10)).on(f"door{i}").set(name="door", ghost=True))
    steps = [block([(x, y, z) for x in (-0.52 - k, 0.52 + k) for y in (y0 - 0.05, y0 - 0.17 - k) for z in (0.06, z1)], 0.012, stone("#8a848c", h=0.3, w=0.3)) for k, z1 in ((0.0, 0.19),)]
    out += [s.on("root").set(name="step", dens=0.6) for s in steps]
    for x in (-0.60, 0.60):
        out.append(banner((x, y0 - 0.01, 1.10), 0.24, 0.78).on("house"))
    return out


def keep(m):
    at = KEEP

    def skin(c):
        x = c.q[:, 0]
        a = np.arctan2(c.P[:, 1] - at[1], c.P[:, 0] - at[0])
        row = np.floor(x / 0.18)
        k = a / (2 * np.pi) * 20 + 0.5 * (row % 2)
        one = np.sin(row * 12.9 + np.floor(k) * 78.2) * 43758.5
        d = steel(STONE_LIGHT)(c)
        joint = (np.abs((x / 0.18) % 1 - 0.5) > 0.46) | (np.abs(k % 1 - 0.5) > 0.475)
        d["col"] = mix(d["col"] * (0.86 + 0.28 * (one - np.floor(one)))[:, None], np.tile(rgb(MORTAR), (c.n, 1)), 0.75 * joint)
        q = (a / (2 * np.pi) * 12 % 1 - 0.5) * 2 * np.pi * 1.0 / 12
        e = arch(q, x - 0.16, 0.20, 0.44)
        d = lay(d, gold()(c), (e < 0.030).astype(np.float32))
        d = lay(d, light(*EMBER, by=lambda c: np.clip(-e * 9 + 0.15, 0, 1))(c), ((e < 0) & (np.abs(x - 0.36) > 0.012)).astype(np.float32))
        return lay(d, gold()(c), (np.abs(x - 0.80) < 0.045).astype(np.float32))
    z0 = TOP - 0.02
    body = lathe([(0.0, 0.0), (0.0, 1.04), (0.70, 0.98), (0.76, 1.12), (NECK - z0, 1.12), (NECK - z0, 0.0)], 22, 150, skin, 0.014, "z").move(at[0], at[1], z0)
    collar = lathe([(0.0, 0.0), (0.0, 1.04), (0.12, 1.06), (0.34, 0.92), (0.40, 0.70), (0.40, 0.0)], 20, 120, lambda c: lay(steel("#2c2933")(c), gold()(c), (np.abs(c.q[:, 0] - 0.10) < 0.03).astype(np.float32)), 0.02, "z").move(at[0], at[1], NECK - 0.02)
    return [body.on("house").set(name="keep", dens=0.9), collar.on("house").set(name="collar", dens=0.7)]


def helm(m):
    """A great helm: dome, brow and cheeks of steel, a cross of gold, a visor on two bolts, the plume in the owner's colour."""
    c0 = V(KEEP[0], KEEP[1], NECK)
    m.bone("helm", c0, "house")
    m.bone("visor", c0 + V(0, 0, 0.74), "helm")
    out = []
    R = 0.98

    def oval(p):
        return p.warp(lambda P: np.stack([(P[:, 0]) * 0.94, P[:, 1] * np.where(P[:, 1] < 0, 1.10, 1.02), P[:, 2]], 1))

    def shell(c):
        x = c.q[:, 0]
        X, Y = c.P[:, 0] - c0[0], c.P[:, 1] - c0[1]
        d = steel("#4b4754")(c)
        ang = np.abs(np.angle(np.exp(1j * (np.arctan2(Y, X) + np.pi / 2))))
        rib = np.abs(X) < 0.050
        d = lay(d, gold()(c), (rib | (np.abs(x - 0.985) < 0.030) | (x < 0.10)).astype(np.float32))
        riv = (np.hypot(((ang / 0.20) % 1 - 0.5) * 0.20, x - 0.90) < 0.024)
        d = lay(d, steel("#d0c8ba")(c), riv.astype(np.float32))
        face = (ang < 1.02) & (x > 0.14) & (x < 0.90)
        fire = light("#ffe9a8", "#b8400c", by=lambda c: np.clip(1.15 - np.hypot(X / 0.75, (x - 0.58) / 0.42), 0.05, 1))(c)
        return lay(d, fire, face.astype(np.float32))
    dome = oval(lathe([(0.0, 0.0), (0.0, R + 0.10), (0.09, R + 0.10), (0.12, R), (0.96, R + 0.01), (1.24, R - 0.10), (1.50, R - 0.34), (1.66, 0.34), (1.70, 0.0)], 22, 160, shell, 0.012, "z")).move(*c0)
    out.append(dome.on("helm").set(name="helm", dens=1.05))

    def mask(z_of, grow, a1):
        """A plate that lies over the face: z_of(a) -> (top, foot)."""
        def fn(u, v):
            a = (u - 0.5) * 2 * a1
            top, foot = z_of(a)
            z = top + (foot - top) * v
            r = R + 0.045 + grow * np.exp(-(a / 0.42) ** 2) * np.sin(np.clip(v * 0.9 + 0.1, 0, 1) * np.pi) + 0.02
            return np.stack([c0[0] + 0.94 * r * np.sin(a), c0[1] - 1.10 * r * np.cos(a), c0[2] + z], -1)
        return fn

    def plate_skin(c):
        a, z = c.P[:, 0] - c0[0], c.P[:, 2] - c0[2]
        d = steel("#8a8592")(c)
        holes = (np.hypot((a / 0.115 % 1 - 0.5) * 0.115, ((z / 0.115) % 1 - 0.5) * 0.115) < 0.027) & (np.abs(np.abs(a) - 0.40) < 0.20) & (z > 0.20) & (z < 0.44)
        d = lay(d, plain(c, "#1b1416", 0.9), holes.astype(np.float32))
        edge = (c.q[:, 1] < 0.035) | (c.q[:, 1] > c.q[:, 1].max() - 0.045) | (np.abs(c.q[:, 0]) > np.abs(c.q[:, 0]).max() - 0.05) | (np.abs(a) < 0.045)
        return lay(d, gold()(c), edge.astype(np.float32))
    visor = sheet(mask(lambda a: (0.56 - 0.05 * np.abs(a), 0.10 + 0.06 * np.abs(a)), 0.26, 1.12), (13, 5), (130, 56), 0.045, plate_skin)
    out.append(visor.on("visor").set(name="visor", ghost=True, dens=1.05))
    brow = sheet(mask(lambda a: (0.98 + 0 * a, 0.72 - 0.05 * np.abs(a) + 0.03 * np.cos(a * 3)), 0.07, 1.12), (11, 3), (120, 30), 0.045, lambda c: lay(steel("#8a8592")(c), gold()(c), ((c.q[:, 1] > c.q[:, 1].max() - 0.045) | (np.abs(c.P[:, 0] - c0[0]) < 0.045)).astype(np.float32)))
    out.append(brow.on("helm").set(name="brow"))
    for s in (1, -1):                                                # the bolts the visor turns on, each in an arm of the visor
        boss = lathe([(0.0, 0.0), (0.0, 0.21), (0.05, 0.20), (0.07, 0.13), (0.12, 0.11), (0.13, 0.0)], 12, 60, gold(), 0.010)
        if s < 0:
            boss.rot("z", 180)
        out.append(boss.move(*(c0 + V(s * 0.90, 0, 0.74))).on("helm").set(name="boss"))
        arm = limb([c0 + V(s * 0.955, 0.02, 0.74), c0 + V(s * 0.95, -0.30, 0.58), c0 + V(s * 0.90, -0.48, 0.40)], [(0.085, 0.035), (0.085, 0.035), (0.11, 0.035)], (6, 4), (30, 50), steel("#8a8592"), power=3, up=(0, 0.4, 1))
        out.append(arm.on("visor").set(name="arm", ghost=True))
    # the plume: a comb over the crown that runs out behind
    for i, (y, z) in enumerate(((0.55, 1.72), (0.95, 1.42))):
        m.bone(f"plume{i}", c0 + V(0, y, z), "helm" if i == 0 else f"plume{i - 1}")

    def crest(u, v):
        """u from the brow to the end behind, v from the tip down to the steel."""
        a = np.pi * (0.16 + 0.60 * np.minimum(u / 0.72, 1.0))
        back = np.maximum(u - 0.72, 0) / 0.28
        ry, rz = 0.98, 1.20
        y = -np.cos(a) * ry * 0.98
        z = 0.52 + np.sin(a) * rz
        ny, nz = -np.cos(a) * 1.0, np.sin(a)
        tall = (0.20 + 0.52 * np.sin(np.clip(u * 1.25, 0, 1) * np.pi * 0.5)) * (1 - 0.35 * back) * (1 + 0.07 * np.sin(u * 46))
        k = tall * (1 - v)
        return np.stack([c0[0] + 0 * u, c0[1] + y + ny * k + 0.50 * back, c0[2] + z + nz * k - 0.16 * back], -1)
    for side in (1, -1):
        def fn(u, v, side=side):
            P = crest(1 - u if side > 0 else u, v)
            P[..., 0] += side * 0.27 * np.sqrt(np.clip(v, 0, 1)) * (1 - 0.55 * v)
            return P
        f = sheet(fn, (15, 4), (150, 50), 0.03, cloth(team=1.0, more=lambda c, d: lay(d, plain(c, "#2a1214", 0.9), ((np.abs((c.q[:, 0] / 0.105) % 1 - 0.5) > 0.44) & (c.q[:, 1] < 0.42)).astype(np.float32) * 0.5)))
        w = lambda q: np.clip((q[:, 1] - c0[1] - 0.55) / 0.35, 0, 1)
        g = lambda q: np.clip((q[:, 1] - c0[1] - 1.0) / 0.35, 0, 1)
        f.on(lambda q, w=w, g=g: {"helm": 1 - smooth(w(q)), "plume0": smooth(w(q)) * (1 - smooth(g(q))), "plume1": smooth(w(q)) * smooth(g(q))}).set(name="plume", ghost=True)
        out.append(f)
    rail = limb([c0 + V(0, -math.cos(a) * 1.0, 0.50 + math.sin(a) * 1.21) for a in np.linspace(0.16 * np.pi, 0.80 * np.pi, 9)], [(0.085, 0.045)] * 9, (6, 12), (30, 110), gold(), power=3, up=(1, 0, 0))
    out.append(rail.on("helm").set(name="rail"))
    return out


def citadel(textures=True):
    m = Model("citadel", "humans")
    m.zoom = 1.0
    m.bone("house", (0, 0, 0.1), "root")
    m.add(footing(2.47, cut=0.42), walls(m), towers(m), gatehouse(m), keep(m), helm(m))
    m.bone("smoke", (-0.95, 1.30, 2.02), "house")
    stack = lathe([(0.0, 0.0), (0.0, 0.17), (0.80, 0.14), (0.82, 0.19), (0.94, 0.20), (0.94, 0.12), (0.8, 0.10), (0.8, 0.0)], 12, 60, lambda c: lay(courses(c, "#6a4034", h=0.085, w=0.16, tone=0.2, gap=0.1), steel(IRONWORK)(c), (c.q[:, 0] > 0.81).astype(np.float32)), 0.008, "z").move(-0.95, 1.30, 1.0)
    m.add(stack.on("house").set(name="stack", dens=0.8))
    at = (-1.86, 1.86, 3.55)
    pole = limb([(-1.86, 1.86, 2.3), (-1.86, 1.86, 2.9), at], [0.030, 0.028, 0.022], (6, 3), (22, 50), steel(IRONWORK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "tower3", 1.00, 0.28)
    m.add(pole.on("tower3").set(name="pole"), tip_.on("tower3").set(name="tip"), flag)
    plume = [("plume0", Vector(m.bones["plume1"][0])), ("plume1", Vector(m.bones["plume1"][0]) + Vector((0, 0.45, -0.35)))]
    citadel_moves.clips(m, chain, plume)
    m.build(textures)
    return m
