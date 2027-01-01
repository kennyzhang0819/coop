"""The Bulb Ward: a shy little monk of garlic. A robe of papery skins with rosy streaks hangs from his neck to the ground, two lit eyes
look out of a clove of a head, and he carries a clove of light before him. The robe opens over him like a parasol when he shelters
somebody. The tuft of leaves on his crown is the owner's."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

PEARL, PEARL_SHADE, PEARL_LIT = "#d2c8b9", "#98827b", "#efe8da"
ROSE, ROSE_DARK, STRAW = "#b0506a", "#6b2f45", "#a98558"
GLOW, GLOW_CORE = "#ff86cf", "#fff3fa"
SKINS = 7
NECK, HEAD = V(-0.01, 0, 0.86), V(0.03, 0, 1.03)
SHO, ELB, WRI = V(0.06, 0.20, 0.78), V(0.16, 0.37, 0.64), V(0.42, 0.20, 0.66)
HIP, KNEE, FOOT = V(0.0, 0.13, 0.34), V(0.07, 0.16, 0.20), V(0.03, 0.16, 0.06)
HANDS = V(0.47, 0, 0.72)


def paper(lit=1, inner=False):
    """Dry skin: long fine ribs from the neck down, rosy streaks that fray toward the hem, a straw edge."""
    def skin(c, info):
        t, s, w = where_on(c, info)
        x = c.q[:, 0]
        h = hand(c.P, 0.25, 4)
        a = mix(tile(c, PEARL_SHADE), tile(c, PEARL), step(-0.25, 0.05, x / np.maximum(w, 1e-3) * lit + 0.5 * h + 0.25))
        a = mix(a, tile(c, PEARL_LIT), step(0.42, 0.55, x / np.maximum(w, 1e-3) * lit + 0.4 * h) * 0.8)
        u = x / np.maximum(w, 1e-3)
        rib = np.abs(((u * 3.5 + 0.06 * np.sin(t * 7)) % 1.0) - 0.5) * 2
        streak = step(0.72 + 0.20 * t, 0.84 + 0.14 * t, rib) * step(0.02, 0.15, t) * step(1.0, 0.86, t + 0.15 * h)
        a = mix(a, tile(c, ROSE), streak * 0.85)
        a = mix(a, tile(c, STRAW), step(0.88, 0.94, t + 0.06 * np.sin(u * 9)))
        a = mix(a, tile(c, ROSE_DARK), step(0.10, 0.02, t) * 0.5)
        behind = c.q[:, 2] < -0.5
        a = np.where(behind[:, None], mix(a, tile(c, ROSE), 0.45) * 0.72, a)
        return plain(c, a, 0.75, edge=PEARL_LIT, edgy=0.4)
    return skin


def body():
    """The bulb in the robe: cloves side by side."""
    def fn(u, v):
        r = spline(np.array([0.05, 0.25, 0.345, 0.33, 0.22, 0.12], float), v)[..., 0]
        z = 0.17 + 0.72 * v
        a = TAU * u
        k = 1 + 0.10 * np.abs(np.sin(a * 4)) ** 0.7
        return np.stack([NECK[0] + np.cos(a) * r * k, np.sin(a) * r * k, z], -1)

    def clove(c):
        a = np.arctan2(c.P[:, 1], c.P[:, 0] - NECK[0])
        g = np.abs(np.sin(a * 4))
        b = mix(tile(c, ROSE_DARK), tile(c, PEARL), step(0.15, 0.45, g))
        b = mix(b, tile(c, ROSE), step(0.75, 0.95, np.abs(np.sin(a * 20))) * step(0.45, 0.7, g) * 0.4)
        return plain(c, b, 0.6, edge=PEARL_LIT, edgy=0.3)
    out = [loft(fn, (14, 7), (110, 60), clove).on("body").set(name="bulb", dens=0.8, soft=80)]

    # feet of roots
    legs = [limb([HIP, KNEE, FOOT], [0.085, 0.070, 0.060], (6, 5), (22, 40), spike("#b9a184", "#6d5446", 0.2)).on(chain(["leg.L", "shin.L"], [HIP, KNEE, FOOT])).set(name="leg", dens=0.7)]
    for k, a in enumerate((-50, -12, 26, 64)):
        d = V(math.cos(math.radians(a + 8)), math.sin(math.radians(a + 8)), 0)
        l = 0.17 if k in (1, 2) else 0.13
        legs.append(limb([FOOT - d * 0.02 + (0, 0, 0.01), FOOT + d * l * 0.55 - (0, 0, 0.012), FOOT + d * l - (0, 0, 0.048)], [0.042, 0.032, 0.008], (5, 4), (16, 24), spike("#d8c7a6", "#8a6d55", 0.3)).on("foot.L").set(name="root", dens=0.8))
    out += both(*legs)
    return out


def robe():
    out = []
    for k in range(SKINS):
        a = TAU * (k + 0.5) / SKINS
        d = V(math.cos(a), math.sin(a), 0)
        b = 0.50 + 0.03 * (k % 2)
        p = [NECK + d * 0.075 + (0, 0, 0.045), NECK + d * 0.30 - (0, 0, 0.075), NECK + d * b - (0, 0, 0.34), NECK + d * (b - 0.065) - (0, 0, 0.66), NECK + d * (b + 0.02) - (0, 0, 0.79)]
        up = [norm(d + (0, 0, 2)), norm(d + (0, 0, 0.9)), norm(d + (0, 0, 0.15)), norm(d - (0, 0, 0.1)), norm(d + (0, 0, 0.3))]
        out.append(leaf(p, 0.255, up, cup=0.62, keel=0.05, profile=[0.26, 0.55, 0.84, 0.98, 1.0, 0.92, 0.82, 0.62], thick=0.018, lo=(6, 9), puff=0, veins=0, wave=0.0, hi=(64, 96), skin=paper(1 if k % 2 else -1)).on(chain([f"skin{k}", f"skinb{k}"], [p[0], p[2], p[4]])).set(name="skin", dens=1.0))
    # a collar of short ones
    for k in range(5):
        a = TAU * k / 5 + 0.2
        d = V(math.cos(a), math.sin(a), 0)
        p = [NECK + d * 0.05 + (0, 0, 0.07), NECK + d * 0.17 + (0, 0, 0.055), NECK + d * 0.30 - (0, 0, 0.02)]
        out.append(leaf(p, 0.125, [norm(d + (0, 0, 2)), norm(d * 0.7 + (0, 0, 1)), norm(d + (0, 0, 0.8))], cup=0.5, keel=0.05, profile="broad", thick=0.014, lo=(4, 4), puff=0, hi=(36, 44), skin=paper(1 if k % 2 else -1)).on("body").set(name="collar", dens=0.9))
    return out


def head():
    H = HEAD

    def fn(u, v):
        r = spline(np.array([0.10, 0.205, 0.225, 0.155, 0.075, 0.045], float), v)[..., 0]
        a = TAU * u
        return np.stack([H[0] - 0.03 * v + np.cos(a) * r, np.sin(a) * r, H[2] - 0.15 + 0.43 * v], -1)

    def face(c):
        p = c.P - H
        a = np.arctan2(p[:, 1], p[:, 0])
        b = mix(tile(c, PEARL_SHADE), tile(c, PEARL_LIT), step(-0.5, -0.1, c.N[:, 2] + 0.3 * hand(c.P, 0.2, 2)))
        b = mix(b, tile(c, ROSE), step(0.80, 0.95, np.abs(np.sin(a * 6 + 0.5 * np.sin(p[:, 2] * 20)))) * step(0.02, 0.12, p[:, 2]) * 0.75)
        # the gap he looks out of
        front = p[:, 0] > 0
        gap = np.hypot(p[:, 1] / 0.160, (p[:, 2] + 0.005 + 0.9 * p[:, 1] ** 2) / 0.066)
        k = step(1.0, 0.88, gap) * front
        b = mix(b, tile(c, ROSE_DARK), step(1.22, 1.08, gap) * front)
        b = mix(b, tile(c, "#1d1216"), k)
        e = np.hypot((np.abs(p[:, 1]) - 0.073) / 0.037, (p[:, 2] + 0.005) / 0.043)
        lit = step(1.0, 0.85, e) * front
        d = plain(c, b, 0.6, edge=PEARL_LIT, edgy=0.3 * (1 - k))
        d["emit"] = lit
        d["col"] = mix(d["col"], mix(tile(c, GLOW), tile(c, GLOW_CORE), step(0.80, 0.55, e)), lit)
        return d
    out = [loft(fn, (12, 7), (110, 70), face).on("head").set(name="head", dens=1.9, soft=80)]
    # the tuft: the owner's
    top = H + V(-0.03, 0, 0.25)
    rows = [(0, 0.10, 0.52, 0.125, 0.0), (75, 0.50, 0.50, 0.125, 0.05), (150, 0.70, 0.50, 0.130, 0.08), (215, 0.70, 0.48, 0.125, 0.08), (288, 0.50, 0.48, 0.125, 0.05)]
    for k, (ang, lean, l, w, drop) in enumerate(rows):
        a = math.radians(ang)
        d = norm(V(math.cos(a) * lean, math.sin(a) * lean, 1))
        o = norm(V(-math.cos(a), -math.sin(a), 0.9)) if lean > 0.3 else norm(V(1, 0, 0.3))        # one sees their upper side
        e = V(math.cos(a), math.sin(a), 0)
        p = [top - (0, 0, 0.03), top + d * l * 0.4, top + d * l * 0.75 + e * 0.05 - (0, 0, drop * 0.2), top + d * l + e * 0.09 - (0, 0, drop)]
        out.append(leaf(p, w, [o] * 4, cup=-0.35, keel=0.12, profile=[0.45, 0.75, 1.0, 0.95, 0.7, 0.0], thick=0.020, lo=(4, 6), puff=0, veins=0, skin=blade(team=1.0, rim=0.8, lit=1 if k % 2 else -1)).on(f"tuft{k}").set(name="tuft", dens=1.0))
    return out


def arms():
    out = [limb([SHO, SHO * 0.5 + ELB * 0.5 + (0, 0.02, 0.01), ELB, ELB * 0.5 + WRI * 0.5, WRI], [0.052, 0.046, 0.041, 0.037, 0.034], (6, 8), (22, 70), spike("#c9b594", "#7a5f50", 0.15)).on(chain(["arm.L", "fore.L"], [SHO, ELB, WRI])).set(name="arm", dens=0.8)]
    w = norm(WRI - ELB)
    for k, (y, z) in enumerate(((-0.05, 0.03), (0.015, 0.045), (0.06, 0.0))):
        d = norm(w + V(0, y * 6, z * 6))
        out.append(limb([WRI - w * 0.01, WRI + d * 0.07, WRI + d * 0.145 - V(0, 0.02, 0)], [0.028, 0.023, 0.005], (5, 3), (14, 22), spike("#e0d0b0", "#9a7d62", 0.2)).on("hand.L").set(name="finger", dens=0.9))
    out = both(*out)

    def clove(u, v):
        r = spline(np.array([0.012, 0.070, 0.088, 0.060, 0.022, 0.0], float), v)[..., 0]
        a = TAU * u
        return np.stack([HANDS[0] + np.cos(a) * r, HANDS[1] + np.sin(a) * r, HANDS[2] - 0.10 + 0.27 * v], -1)
    out.append(loft(clove, (9, 7), (50, 40), amber(GLOW_CORE, GLOW, by=lambda c: 0.5 + 0.55 * np.sin(4 * np.arctan2(c.P[:, 1] - HANDS[1], c.P[:, 0] - HANDS[0])))).on("clove").set(name="clove of light", dens=1.0, alone=True, ghost=True))
    return out


def bulb(textures=True):
    m = Model("bulb", "plants")
    m.hinges = {}
    m.bone("hips", (0, 0, 0.36))
    m.bone("body", (0, 0, 0.46), "hips")
    m.bone("head", HEAD - (0.02, 0, 0.12), "body")
    for k in range(5):
        m.bone(f"tuft{k}", HEAD + V(-0.03, 0, 0.22), "head")
    for k in range(SKINS):
        a = TAU * (k + 0.5) / SKINS
        d = V(math.cos(a), math.sin(a), 0)
        m.bone(f"skin{k}", NECK + d * 0.075 + V(0, 0, 0.045), "body")
        m.bone(f"skinb{k}", NECK + d * 0.50 - V(0, 0, 0.34), f"skin{k}")
        m.hinges[f"skin{k}"] = (-d[1], d[0], 0)
    m.bone("arm.L", SHO, "body")
    m.bone("fore.L", ELB, "arm.L")
    m.bone("hand.L", WRI, "fore.L")
    m.bone("clove", HANDS, "body")
    m.bone("leg.L", HIP, "hips")
    m.bone("shin.L", KNEE, "leg.L")
    m.bone("foot.L", FOOT, "shin.L")
    m.bone("tip", HANDS + (0.05, 0, 0.06), "clove")
    m.add(body(), robe(), head(), arms())
    import bulb_motion
    bulb_motion.clips(m)
    m.build(textures)
    return m
