"""The Burstpod: an old acorn of a creature on two root legs that carries its own egg about, a burr as big as itself, dark, all
spines, with cold light in its cracks. The husk it lies in is open; leaves of the owner's stand out round it. When it must it
ducks, bucks, and throws the burr over its own head."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

NUT, NUT_DARK, NUT_RIM = "#6b3d36", "#33202a", "#b98a6a"
SHELL, SHELL_DARK = "#23292e", "#121519"
COLD, COLD_CORE = "#35d6e8", "#e6ffff"
CUP = V(-0.06, 0, 0.80)
SEED = V(-0.08, 0, 1.17)
R = 0.40
LOBES = 5
HEAD = V(0.62, 0, 0.84)
HIP, KNEE, FOOT = V(-0.02, 0.22, 0.66), V(-0.17, 0.30, 0.36), V(0.06, 0.31, 0.075)


def _sphere(n):
    i = np.arange(n) + 0.5
    z = 1 - 2 * i / n
    a = i * math.pi * (1 + 5 ** 0.5)
    r = np.sqrt(1 - z * z)
    return np.stack([np.cos(a) * r, np.sin(a) * r, z], 1)


def burr():
    pts = _sphere(19)

    def skin(c):
        d = (c.P - SEED) / np.linalg.norm(c.P - SEED, axis=1)[:, None]
        g = np.sort(np.arccos(np.clip(d @ pts.T, -1, 1)), 1)
        gap = g[:, 1] - g[:, 0] + 0.05 * hand(c.P, 0.10, 8)
        a = mix(tile(c, SHELL_DARK), tile(c, SHELL), step(0.10, 0.20, gap))
        a = mix(a, tile(c, "#4a5253"), step(0.34, 0.46, gap + 0.25 * c.N[:, 2]))
        q = plain(c, a, 0.5, edgy=0.0)
        e = step(0.105, 0.075, gap)
        q["emit"] = e
        q["col"] = mix(q["col"], mix(tile(c, COLD), tile(c, COLD_CORE), step(0.050, 0.015, gap)), e)
        q["h"] = -0.012 * step(0.15, 0.09, gap)
        return q
    out = [ball(R, 16, 72, skin).move(*SEED).on("seed").set(name="burr", dens=1.15, alone=True)]
    for i, p in enumerate(pts):
        n = V(*p)
        o = SEED + n * (R - 0.02)
        l = 0.25 if p[2] > -0.45 else 0.13

        def tip(c, o=o, n=n, l=l):
            t = ((c.P - o) @ n) / l
            q = plain(c, mix(tile(c, SHELL_DARK), tile(c, DEAD), step(0.22, 0.34, t)), 0.6, edgy=0.3)
            return q
        out.append(limb([o, o + n * l * 0.5, o + n * l], [0.060, 0.036, 0.0], (6, 3), (20, 20), tip).on("seed").set(name="spine", dens=0.6, alone=True))
    return out


def cup():
    """The open husk: a small pot, five lobes with thorns on their backs, five leaves of the owner's between them."""
    l = [Limb([CUP - (0, 0, 0.16), CUP - (0, 0, 0.05)], [0.22, 0.25], 0.018, 1, 0.10), Limb([CUP + (0.16, 0, -0.06), CUP + (0.40, 0, -0.06), CUP + (0.55, 0, 0.0)], [0.18, 0.125, 0.10], 0.010, 1, 0.10)]
    out = [grown(l, 800, 0.032, 0.0105, wood(NUT, NUT_DARK, NUT_RIM)).on(chain(["cup", "neck"], [CUP - (0, 0, 0.1), CUP + (0.30, 0, -0.06), CUP + (0.55, 0, 0)])).set(name="pot", dens=0.8, reach=0.06)]
    for k in range(LOBES):
        a = TAU * (k + 0.5) / LOBES
        d = V(math.cos(a), math.sin(a), 0)
        p = [CUP + d * 0.20 - (0, 0, 0.06), CUP + d * 0.42 + (0, 0, 0.04), CUP + d * 0.58 + (0, 0, 0.24), CUP + d * 0.66 + (0, 0, 0.47)]
        up = [norm(V(0, 0, 1) - d * 0.4), norm(V(0, 0, 1) - d * 0.8), norm(V(0, 0, 0.5) - d), norm(V(0, 0, 0.3) - d)]
        out.append(leaf(p, 0.27, up, cup=-0.45, keel=0.08, profile=[0.55, 0.85, 1.0, 0.92, 0.66, 0.0], thick=0.045, lo=(5, 6), puff=0, veins=4, hi=(60, 70), skin=husk(NUT, NUT_DARK, NUT_RIM, lit=1 if k % 2 else -1)).on(f"lobe{k}").set(name="husk", dens=0.95))
        for j, (f, w) in enumerate(((0.35, -0.5), (0.45, 0.5), (0.68, 0.0))):
            i = min(int(f * 3), 2)
            o = p[i] + (p[i + 1] - p[i]) * (f * 3 - i) + V(-d[1], d[0], 0) * w * 0.26
            out.append(limb([o, o + d * 0.09 - (0, 0, 0.01), o + d * 0.17 + (0, 0, 0.015)], [0.042, 0.027, 0.0], (5, 3), (18, 18), spike(DEAD, NUT_DARK, 0.3)).on(f"lobe{k}").set(name="thorn", dens=0.6))
        b = TAU * (k + 1) / LOBES
        if k == LOBES - 1:
            continue            # the head is there
        e = V(math.cos(b), math.sin(b), 0)
        far = 0.96 if k in (1, 2) else 0.80
        out += fronds([(CUP + e * 0.24 - (0, 0, 0.06), e + (0, 0, 0.52), far, 0.31, V(0, 0, 1) - e * 0.3, blade(team=1.0, rim=0.8, lit=1 if k % 2 else -1), f"leaf{k}", 0.30)], "leaf", 1.0, cup=0.4)
    return out


def head():
    """An acorn: a smooth nut with two round eyes and a beak of horn, under a knitted cap with a stalk."""
    H = HEAD

    def nut(c):
        up = (c.P[:, 2] - H[2]) / 0.2
        a = mix(tile(c, "#6e4a35"), tile(c, "#a87d55"), step(-0.5, 0.1, up + 0.3 * hand(c.P, 0.15, 3)))
        a = mix(a, tile(c, "#d3b184"), step(0.55, 0.75, c.N[:, 0] * 0.8 + c.N[:, 2] * 0.5))
        return plain(c, a, 0.5, edge=NUT_RIM, edgy=0.3)

    def cap(c):
        u = np.arctan2(c.P[:, 1] - H[1], c.P[:, 0] - H[0])
        v = c.P[:, 2] / 0.052
        row = np.floor(v)
        x = (u * 11 / TAU + 0.5 * (row % 2)) % 1.0
        scale = np.hypot((x - 0.5) * 1.1, (v % 1.0) - 0.2)
        g = (0.66 - 0.18 * step(0.35, 0.50, scale) - 0.20 * step(0.60, 0.72, scale)) * (0.8 + 0.3 * np.clip(c.N[:, 2], 0, 1))
        return plain(c, np.repeat(g[:, None], 3, 1).astype(np.float32), 0.8, edgy=0.0, team=np.ones(c.n, np.float32))
    out = [ball(0.20, 12, 48, nut).scale(1.12, 1.0, 0.98).move(*(H + (0.03, 0, -0.02))).on("head").set(name="nut", dens=1.5),
           lathe([(-0.005, 0.0), (0.0, 0.215), (0.10, 0.205), (0.185, 0.150), (0.226, 0.085), (0.236, 0.0)], 12, 48, cap, axis="z").rot("y", -12).move(*(H + (-0.01, 0, 0.055))).on("head").set(name="cap", dens=1.4)]
    out.append(limb([H + (-0.05, 0, 0.26), H + (-0.08, 0, 0.37), H + (-0.15, 0, 0.44), H + (-0.24, 0, 0.43)], [0.036, 0.028, 0.024, 0.030], (6, 6), (20, 40), spike(DEAD, NUT_DARK, 0.3)).on("stalk").set(name="stalk"))
    eye = ball(0.060, 8, 28, amber(COLD_CORE, COLD, by=lambda c: 0.9 - 9.0 * np.hypot(c.P[:, 2] - HEAD[2] + 0.012, 0.0) + 0.0 * c.N[:, 0])).scale(0.55, 1, 0.95).rot("z", 33).move(*(H + (0.205, 0.105, 0.0))).on("head").set(name="eye", dens=2.0)
    lid = ball(0.080, 8, 28, lambda c: plain(c, tile(c, NUT_DARK), 0.8, edgy=0.0)).scale(0.5, 1, 1.0).rot("z", 33).move(*(H + (0.190, 0.101, -0.002))).on("head").set(name="socket", dens=1.0)
    brow = leaf([H + (0.235, 0.020, 0.030), H + (0.240, 0.085, 0.060), H + (0.195, 0.160, 0.052), H + (0.120, 0.205, 0.010)], 0.050, [V(0.8, 0.4, 0.5)] * 4, cup=0.3, keel=0.0, profile="broad", thick=0.022, lo=(5, 4), puff=0, skin=husk("#8a6344", NUT_DARK, NUT_RIM, line=0.012)).on("head").set(name="brow", dens=1.2)
    out += both(brow)
    out += both(lid, eye)
    out.append(limb([H + (0.19, 0, -0.055), H + (0.27, 0, -0.065), H + (0.305, 0, -0.095)], [0.070, 0.055, 0.0], (6, 4), (24, 24), spike("#8d6a52", "#a87d55", 0.55)).on("head").set(name="beak", dens=1.3))
    return out


def leg():
    l = [Limb([HIP, HIP * 0.5 + KNEE * 0.5 + (0.02, 0.02, 0), KNEE], [0.135, 0.105, 0.075], 0.012, 1, 0.07), Limb([KNEE, KNEE * 0.5 + FOOT * 0.5, FOOT], [0.075, 0.062, 0.072], 0.010, 1, 0.07)]
    for a, n in ((0, 0.26), (48, 0.22), (-48, 0.22), (180, 0.15)):
        d = V(math.cos(math.radians(a + 8)), math.sin(math.radians(a + 8)), 0)
        l.append(Limb([FOOT + d * 0.02 - (0, 0, 0.01), FOOT + d * n * 0.6 - (0, 0, 0.012), FOOT + d * n - (0, 0, 0.040)], [0.060, 0.050, 0.030], 0.006, 1, 0.045))

    return both(grown(l, 1000, 0.026, 0.0095, wood(foot=0.18)).on(chain(["thigh.L", "shin.L", "foot.L"], [HIP, KNEE, FOOT, FOOT - (0, 0, 0.1)])).set(name="leg", dens=0.9, reach=0.05))


def burstpod(textures=True):
    m = Model("burstpod", "plants")
    m.hinges = {}
    m.bone("hips", (-0.03, 0, 0.66))
    m.bone("cup", CUP - (0, 0, 0.10), "hips")
    for k in range(LOBES):
        a = TAU * (k + 0.5) / LOBES
        m.bone(f"lobe{k}", CUP + V(math.cos(a), math.sin(a), 0) * 0.22 - (0, 0, 0.05), "cup")
        m.hinges[f"lobe{k}"] = (-math.sin(a), math.cos(a), 0)
        if k < LOBES - 1:
            a = TAU * (k + 1) / LOBES
            m.bone(f"leaf{k}", CUP + V(math.cos(a), math.sin(a), 0) * 0.24 - (0, 0, 0.06), "cup")
            m.hinges[f"leaf{k}"] = (-math.sin(a), math.cos(a), 0)
    m.bone("seed", SEED, "cup")
    m.bone("neck", CUP + (0.30, 0, -0.06), "cup")
    m.bone("head", HEAD + (-0.10, 0, -0.03), "neck")
    m.bone("stalk", HEAD + (-0.05, 0, 0.27), "head")
    m.bone("thigh.L", HIP, "hips")
    m.bone("shin.L", KNEE, "thigh.L")
    m.bone("foot.L", FOOT, "shin.L")
    m.bone("tip", SEED + (0.3, 0, 0.3), "cup")
    m.add(burr(), cup(), head(), leg())
    import burstpod_motion
    burstpod_motion.clips(m)
    m.build(textures)
    return m
