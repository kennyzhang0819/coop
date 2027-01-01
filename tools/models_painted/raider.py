"""The Raider: a highwayman on springs. A cocked hat with a plume, a mask, a cape cut like two wings, a pistol in each fist, bombs at
his belt. What he is proud of: the steel springs under his boots; what is mended: one of them, with a cuff of copper."""
from humans_men import *
from model import Model
from shapes import slab
import raider_moves

J = joints(hips=0.600, chest=0.675, head=0.985, hip=0.085, knee=0.385, shoulder=(0.0, 0.190, 0.925), wrist_l=(0.285, 0.165, 0.800), wrist_r=(0.285, -0.165, 0.800), arm=0.195)
J["fore.R"] = J["fore.L"] * (1, -1, 1)
J["foot.L"] = V(-0.02, 0.120, 0.215)
COAT, VEST, DARK = "#46331f", "#7d5a34", "#33261a"            # warm browns: a black coat looks violet in this light, and violet is the Blight's


def clothes(body):
    hip = J["hips"][2]

    def skin(c):
        p = c.P
        d = cloth(COAT)(c)
        vest = (p[:, 0] > 0.045) & (np.abs(p[:, 1]) < 0.080 + 0.10 * (p[:, 2] - hip)) & (p[:, 2] > hip)
        d = lay(d, leather(VEST)(c), vest.astype(np.float32))
        d = lay(d, cloth("#57504f")(c), ((p[:, 2] < hip + 0.01) & (np.abs(p[:, 1]) < 0.24)).astype(np.float32))
        return d
    return dressed(body, J, skin, 1300, 0.008)


def hat():
    """Three corners, one of them over his nose; turned up between them and edged with gold."""
    z = J["head"][2] + 0.215
    lift = lambda a: (1 - np.cos(3 * a)) / 2           # 0 at the corners

    def brim(u, v):
        a = (u - 0.5) * TAU
        r = 0.105 + (0.185 - 0.085 * lift(a)) * v
        return np.stack([r * np.cos(a) * 1.04, r * np.sin(a), z + 0.018 + (0.155 * lift(a) ** 0.8 * v ** 0.75) - 0.030 * (1 - lift(a)) * v], -1)

    def skin(c):
        d = leather(DARK)(c)
        return lay(d, gold()(c), (c.q[:, 1] > c.q[:, 1].max() - 0.020).astype(np.float32))
    b = sheet(brim, (19, 4), (160, 30), 0.016, skin)
    crown = lathe([(-0.02, 0.120), (0.02, 0.128), (0.045, 0.116), (0.105, 0.108), (0.140, 0.082), (0.152, 0.0)], 14, 64, lambda c: lay(leather(DARK)(c), gold()(c), ((c.q[:, 0] > 0.018) & (c.q[:, 0] < 0.048)).astype(np.float32)), 0.010, "z").move(0, 0, z)
    stem = np.array([(0.02, 0.10, z + 0.06), (-0.10, 0.155, z + 0.20), (-0.27, 0.13, z + 0.225), (-0.40, 0.07, z + 0.10)])

    def plume(u, v):
        p = spline(stem, v)
        w = 0.085 * np.sin(math.pi * np.clip(v * 0.90 + 0.09, 0, 1)) ** 0.6
        s = (u - 0.5) * 2
        return p + np.stack([0.02 * s * w * 4, -s * w * 0.95, s * w * 0.35 - 0.10 * np.abs(s) * w * 4 + 0.008 * np.sin(v * 30 + 3 * np.abs(s))], -1)
    f = sheet(plume, (5, 9), (40, 90), 0.014, cloth(team=1.0, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 0]) < 0.008).astype(np.float32))))
    f.on(lambda v: (lambda t: {"head": 1 - t, "plume": t})(smooth((0.02 - v[:, 0]) / 0.16)))
    clasp = ball(0.030, 7, 24, gold()).move(0.01, 0.110, z + 0.055)
    return [b.on("head").set(name="brim", dens=1.1), crown.on("head").set(name="crown"), f.set(name="plume", dens=1.1, ghost=True), clasp.on("head").set(name="clasp")]


def face():
    z = J["head"][2]
    skull = Soft(0.03).egg((0.012, 0, z + 0.125), (0.108, 0.100, 0.125), "head").egg((0.045, 0, z + 0.055), (0.082, 0.078, 0.060), "head", blend=0.05)
    nose = skull.tube([(0.112, 0, z + 0.135), (0.140, 0, z + 0.095)], [0.014, 0.022], "head", blend=0.02)
    low = z + 0.120

    def skin(c):
        p = c.P
        d = hide("#c08561", "#8d5238", None, 0.05, 0.0, 0.0)(c)
        beard = (p[:, 2] < z + 0.072) & (np.abs(p[:, 1]) < 0.026 + 0.3 * np.maximum(0, p[:, 2] - z - 0.050)) & (p[:, 0] > 0.06)
        d = lay(d, leather("#3a2015")(c), beard.astype(np.float32))
        band = (p[:, 2] > z + 0.112) & (p[:, 2] < z + 0.185)
        d = lay(d, ink("#1c1410")(c), band.astype(np.float32))
        return lay(d, leather("#4a2c1b")(c), ((p[:, 0] < -0.005) & (p[:, 2] > z + 0.03)).astype(np.float32))
    head_ = nose.part(skin, tris=420, cell=0.005).set(name="face", dens=1.3)
    eye = block([(0.126, 0.014, z + 0.132), (0.100, 0.072, z + 0.150), (0.097, 0.070, z + 0.170), (0.124, 0.016, z + 0.154), (0.07, 0.04, z + 0.15)], 0.0, light(*BLUE, by=lambda c: smooth((0.065 - c.q[:, 1]) / 0.03)), cut=0)
    tail = limb([(-0.085, 0, z + 0.13), (-0.145, 0, z + 0.10), (-0.175, 0, z + 0.02), (-0.165, 0, z - 0.07)], [0.030, 0.040, 0.034, 0.003], (7, 5), (32, 40), leather("#4a2c1b"))
    bow = [block([(-0.145, 0.0, z + 0.085), (-0.150, 0.065, z + 0.120), (-0.155, 0.070, z + 0.055), (-0.165, 0.03, z + 0.088)], 0.004, cloth(team=1.0))]
    lip = limb([(0.128, 0.004, z + 0.078), (0.126, 0.040, z + 0.080), (0.100, 0.082, z + 0.108)], [0.013, 0.015, 0.002], (6, 5), (24, 30), leather("#3a2015"))
    return [head_] + [p.on("head") for p in both(eye.set(name="eye", dens=1.8), lip.set(name="moustache")) + [tail.set(name="queue")] + both(*[b.set(name="ribbon") for b in bow])]


def springs(m):
    """Under each boot a bow of steel like the leg of a hare, and a coil at the heel."""
    A, K = J["foot.L"], J["shin.L"]
    x, y, z = A
    out = []
    shaft = limb([K * 0.60 + A * 0.40, K * 0.30 + A * 0.70, A + (0, 0, 0.02)], [0.078, 0.070, 0.058], (9, 3), (48, 32), leather("#4a3226"))
    cuff = lathe([(-0.020, 0.072), (-0.020, 0.092), (0.030, 0.100), (0.030, 0.075)], 11, 48, leather("#5d3f2c"), 0.006, "z").move(*(K * 0.64 + A * 0.36))
    shoe = limb([(x - 0.075, y, z - 0.005), (x - 0.03, y, z + 0.008), (x + 0.05, y, z - 0.002), (x + 0.125, y + 0.004, z - 0.022), (x + 0.160, y + 0.005, z - 0.030)], [(0.030, 0.030), (0.055, 0.050), (0.058, 0.046), (0.048, 0.030), (0.018, 0.014)], (9, 5), (56, 48), leather("#4a3226"), power=2.5)
    plate_ = block([(x - 0.085, y - 0.045, z - 0.062), (x - 0.085, y + 0.045, z - 0.062), (x + 0.150, y - 0.040, z - 0.066), (x + 0.150, y + 0.040, z - 0.066), (x - 0.085, y - 0.045, z - 0.038), (x - 0.085, y + 0.045, z - 0.038), (x + 0.140, y - 0.038, z - 0.046), (x + 0.140, y + 0.038, z - 0.046)], 0.006, gold())
    flat = [(0.046, 0.013), (0.050, 0.014), (0.050, 0.014), (0.052, 0.014), (0.050, 0.013), (0.040, 0.010)]
    bow = limb([(x + 0.13, y, z - 0.072), (x - 0.01, y, z - 0.082), (x - 0.135, y, z - 0.110), (x - 0.120, y, z - 0.172), (x + 0.02, y, 0.017), (x + 0.155, y, 0.012)], flat, (6, 12), (40, 110), raw("#b9bdc6", wear=0), up=(0, 0, 1), power=3.4)
    bow.warp(lambda v: np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0.0)]))
    t = np.linspace(0, 1, 40)
    coil = limb(np.column_stack([x + 0.045 + 0.040 * np.cos(t * TAU * 3), y + 0.040 * np.sin(t * TAU * 3), 0.030 + t * 0.105]), [0.011] * 40, (4, 26), (10, 260), gold())
    wide = lambda v: np.column_stack([x + (v[:, 0] - x) * 1.36 - 0.01, y + (v[:, 1] - y) * 1.42, v[:, 2]])          # what he is proud of has to be seen from above
    coil.warp(lambda v: np.column_stack([x + 0.045 + (v[:, 0] - x - 0.045) * 1.5, y + (v[:, 1] - y) * 1.5, v[:, 2]]))
    bow.warp(wide)
    plate_.warp(lambda v: np.column_stack([x + (v[:, 0] - x) * 1.15, y + (v[:, 1] - y) * 1.25, v[:, 2]]))
    for p, n, b in ((shaft, "shaft", "shin.L"), (cuff, "cuff", "shin.L"), (shoe, "shoe", "foot.L"), (plate_, "sole", "foot.L"), (bow, "spring", "foot.L"), (coil, "coil", "foot.L")):
        out.append(p.on(b).set(name=n))
    mend = lathe([(-0.030, 0.0), (-0.030, 0.030), (0.030, 0.030), (0.030, 0.0)], 8, 32, steel(BRASS), 0.005).scale(1.2, 2.8, 0.9).move(x - 0.05, -y, 0.030).on("foot.R").set(name="mend")
    return both(*out) + [mend]


def pistol(side):
    """Brass and steel with a mouth like a trumpet, light in its chamber."""
    q = 1 if side == "L" else -1
    at = in_fist(J, side, 1.25)
    barrel = lathe([(0.03, 0.0), (0.03, 0.034), (0.09, 0.036), (0.10, 0.028), (0.24, 0.026), (0.29, 0.040), (0.335, 0.062), (0.345, 0.062), (0.345, 0.050), (0.28, 0.022), (0.28, 0.0)], 12, 64,
                   lambda c: lay(lay(steel(IRON_MID)(c), gold()(c), ((c.q[:, 0] > 0.285) & (c.q[:, 2] > 0.037)).astype(np.float32)), ink("#0c0b10")(c), ((c.q[:, 0] > 0.27) & (c.q[:, 2] < 0.051) & (c.N[:, 0] > -0.3) & (c.q[:, 2] < 0.05)).astype(np.float32)), 0.004).move(0, 0, 0.052)
    chamber = lathe([(-0.03, 0.0), (-0.03, 0.036), (-0.012, 0.046), (0.022, 0.046), (0.034, 0.038), (0.034, 0.0)], 10, 48, lambda c: lay(gold()(c), light(*BLUE)(c), ((np.abs(c.q[:, 0] - 0.005) < 0.014) & (np.abs(np.sin(c.q[:, 1] / 0.046 * 2)) > 0.45)).astype(np.float32)), 0.004).move(0.005, 0, 0.052)
    butt = limb([(0.0, 0, 0.035), (-0.012, 0, -0.030), (-0.040, 0, -0.085)], [(0.022, 0.026), (0.020, 0.024), (0.026, 0.030)], (7, 4), (32, 32), leather("#6b3f24"), up=(1, 0, 0))
    return [p.move(*at).on(f"gun.{side}").set(name="pistol", dens=1.1, ghost=True) for p in (barrel, chamber, butt)], at


def gear(m):
    hip = J["hips"][2]
    out = []
    P, O = around(hip + 0.02, 0.124, 0.152, 16)
    out.append(strap(P, O, 0.046, 0.014, leather("#3a2418"), closed=True, lo=14).on("hips").set(name="belt"))
    out.append(block([(0.140, -0.035, hip - 0.005), (0.140, 0.035, hip - 0.005), (0.140, -0.035, hip + 0.05), (0.140, 0.035, hip + 0.05), (0.160, -0.028, hip + 0.002), (0.160, 0.028, hip + 0.002), (0.160, -0.028, hip + 0.044), (0.160, 0.028, hip + 0.044)], 0.004, gold()).on("hips").set(name="buckle"))
    first = None
    for i, (a, b) in enumerate(((118, "bomb.L"), (-118, "bomb.R"), (-82, "bomb"))):
        r = math.radians(a)
        b_ = ball(0.050, 9, 32, lambda c: lay(steel(IRON)(c), gold()(c), (np.abs(c.q[:, 0]) < 0.011).astype(np.float32)))
        b_.add(lathe([(0.040, 0.016), (0.062, 0.016), (0.062, 0.0)], 7, 20, gold(), 0.002))
        first, b_ = (b_, b_) if first is None else (first, b_.set(twin=first))
        at = V(0.150 * math.cos(r), 0.178 * math.sin(r), hip - 0.035)
        m.bones[b] = (tuple(at), "hips")
        out.append(b_.rot("y", -90).move(*at).on(b).set(name="bomb"))
    strap_ = [(-0.10, -0.12, 0.925), (0.03, -0.11, 0.965), (0.130, -0.04, 0.87), (0.140, 0.05, 0.75), (0.09, 0.13, 0.66)]
    out.append(strap(strap_, [(-0.5, 0, 1), (0.4, 0, 1), (1, 0, 0.2), (1, 0.3, 0), (0.7, 0.8, 0)], 0.042, 0.014, leather("#3a2418"), lo=8).on("chest").set(name="bandolier"))
    at = J["arm.L"]
    pad = plate([(-0.095, -0.05), (-0.08, 0.06), (0, 0.085), (0.08, 0.06), (0.095, -0.05), (0, -0.09)], 0.020, rx=0.11, ry=0.13, corner=0.018, lo=0.07, bulge=0.008, skin=leather("#4a3226"))
    out += both(pad.face((0.05, 0.70, 0.74), (0, -0.4, 1), at + (0, 0.045, 0.055)).on("pad.L").set(name="shoulder"))
    return out


def raider(textures=True):
    m = Model("raider", "humans")
    m.zoom = 1.0
    man = man_of(m, J, 1.15)
    m.bone("plume", (-0.06, 0.13, J["head"][2] + 0.37), "head")
    body = figure(J, (0.118, 0.150, 0.125), (0.104, 0.124, 0.115), 0.88, 0.80)
    m.add(clothes(body), face(), hat(), springs(m), gear(m))
    for side in "LR":
        parts, at = pistol(side)
        m.bones[f"gun.{side}"] = (tuple(at), f"hand.{side}")
        m.add(parts, glove(J, side, 1.25, "#3a2a24"), vambrace(J, side, "#4a3226"))
    at = V(*m.bones["gun.R"][0])
    m.bone("tip", at + (0.38, 0, 0.052), "gun.R")
    m.bone("tip2", V(*m.bones["gun.L"][0]) + (0.38, 0, 0.052), "gun.L")

    def wing(c):
        d = lay(cloth(team=1.0)(c), cloth("#4a3022")(c), (c.q[:, 2] < -0.5).astype(np.float32))
        out = c.q[:, 2] > -0.5
        d = lay(d, cloth("#33241a")(c), ((c.q[:, 1] > 0.285) & out).astype(np.float32))
        return lay(d, gold()(c), ((np.abs(c.q[:, 1] - 0.285) < 0.011) & out).astype(np.float32))
    cloak, trail = cape(m, J, 0.40, 1.25, 0.17, wing, lo=(13, 6), n=2)

    def cut(v):         # two points, like wings folded
        t = np.clip((J["arm.L"][2] + 0.05 - v[:, 2]) / 0.40, 0, 1)
        a = np.abs(np.arctan2(v[:, 1], -v[:, 0]))
        v = v.copy()
        v[:, 2] -= 0.13 * t ** 2 * np.cos((a - 0.62) * 3.0)
        return v
    m.add(cloak.warp(cut))
    m.add(scarf(body, J, 0.075, 0.035, 0.026, 420, cloth(team=1.0)))
    raider_moves.clips(m, man, trail)
    m.info["look"] = {"head": 0.8}
    m.build(textures)
    return m
