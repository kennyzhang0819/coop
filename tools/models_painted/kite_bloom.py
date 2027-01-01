"""The Kite Bloom: a hummingbird that a flower has become. Swift's wings of cream petals with broad coral ends, a body of
teal leaves, a beak like a thorn and two long tail feathers. The plume on
its head is the owner's, for that one sees from above whatever it does. Two trumpets under the
wings shoot; at its throat sits a blossom that opens when it lifts somebody."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

H = 0.72
LEAF, LEAF_DARK, LEAF_PALE = "#2f6e62", "#183a3c", "#74a383"
PALE, CORAL, CORAL_DARK = "#d9c6b8", "#d47444", "#8f4030"
GLOW, GLOW_CORE = "#ff7a50", "#fff1e0"
HEAD = V(0.54, 0, H + 0.17)
SHO, WRIST = V(0.12, 0.17, H + 0.10), V(0.26, 0.50, H + 0.15)
MOUTH = V(0.44, 0.27, H - 0.13)
S0, S1, S2 = V(-0.46, 0.05, H + 0.02), V(-0.98, 0.17, H + 0.05), V(-1.50, 0.30, H - 0.02)


def wing_skin(lit):
    """Its own colours: a coral root, cream, a broad coral end and a tip as dark as its back."""
    def skin(c, info):
        d = blade(PALE, CORAL_DARK, PALE, veins=0.35, rim=0.3, root=0.9, lit=lit)(c, info)
        t, s, w = where_on(c, info)
        x = t + 0.05 * hand(c.P, 0.2, 9)
        side = (0.85 + 0.25 * step(-0.1, 0.1, c.q[:, 0] * lit))[:, None]
        d["col"] = mix(d["col"], tile(c, CORAL) * side, np.maximum(step(0.28, 0.20, x + 0.10 * s), step(0.52, 0.58, x + 0.14 * s)))
        d["col"] = mix(d["col"], tile(c, LEAF_DARK), step(0.85, 0.89, x + 0.10 * s))
        return d
    return skin


def body():
    def skin(c):
        """Leaves laid like feathers, from the head backward."""
        u = np.arctan2(c.P[:, 1], c.P[:, 2] - H - 0.05) * 5 / TAU
        v = (c.P[:, 0] + 0.02 * np.abs(u)) / 0.150
        row = np.floor(v)
        x = (u + 0.5 * (row % 2)) % 1.0 - 0.5
        f = (v % 1.0)
        edge = np.abs(x) * 1.15 + (1 - f) * 0.55
        a = mix(tile(c, LEAF), tile(c, LEAF_DARK), step(0.52, 0.60, edge) * 0.75)
        a = mix(a, tile(c, LEAF_PALE), step(0.16, 0.06, np.abs(edge - 0.43)) * 0.45)
        belly = step(-0.05, -0.35, c.N[:, 2] + 0.2 * hand(c.P, 0.2, 2))
        a = mix(a, tile(c, PALE), belly)
        return plain(c, a, 0.7, edge=LEAF_PALE, edgy=0.2)
    l = [Limb([V(-0.50, 0, H + 0.02), V(-0.22, 0, H + 0.02), V(0.10, 0, H + 0.01), V(0.34, 0, H + 0.08)], [0.075, 0.175, 0.250, 0.165], 0.0, 0, 0.1),
         Limb([V(0.34, 0, H + 0.08), HEAD - (0.02, 0, 0), HEAD + (0.06, 0, -0.005)], [0.15, 0.180, 0.150], 0.0, 0, 0.1)]
    out = [grown(l, 1100, 0.030, 0.0105, skin).on(chain(["body", "head"], [V(0.1, 0, H), V(0.38, 0, H + 0.10), HEAD + (0.1, 0, 0)])).set(name="body", dens=1.1, reach=0.05)]
    # the beak, two halves as one thorn
    b = [HEAD + (0.14, 0, -0.03), HEAD + (0.36, 0, -0.035), HEAD + (0.60, 0, -0.075), HEAD + (0.80, 0, -0.15)]
    out.append(limb(b, [0.070, 0.042, 0.026, 0.0], (7, 8), (28, 90), spike("#e0cdb4", "#3a2a30", 0.35)).on("head").set(name="beak", dens=1.1))
    eye = ball(0.056, 8, 28, lambda c: dict(plain(c, mix(tile(c, "#1a1216"), tile(c, GLOW_CORE), step(0.72, 0.84, c.N[:, 2] * 0.75 + c.N[:, 0] * 0.55)), 0.3, edgy=0.0), emit=step(0.72, 0.84, c.N[:, 2] * 0.75 + c.N[:, 0] * 0.55))).move(*(HEAD + (0.085, 0.135, 0.030))).on("head").set(name="eye", dens=1.8)
    ring = ball(0.070, 8, 28, lambda c: plain(c, tile(c, PALE), 0.7, edgy=0.0)).scale(1, 0.7, 1).move(*(HEAD + (0.078, 0.125, 0.028))).on("head").set(name="ring", dens=1.0)
    out += both(ring, eye)
    # the plume, the owner's and nothing else of it
    for k, (y, l, r) in enumerate(((0, 0.62, 0.125), (0.075, 0.50, 0.105), (-0.075, 0.50, 0.105))):
        o = HEAD + (0.0, y, 0.13 - 0.02 * (k > 0))
        p = [o, o + (-0.10, y * 0.6, 0.12), o + (-l * 0.6, y * 1.4, 0.19), o + (-l, y * 2.0, 0.14)]
        out.append(leaf(p, r, [V(0.25, y * 3, 1)] * 4, cup=0.5, keel=0.12, profile="broad", thick=0.018, lo=(4, 6), puff=0, skin=blade(team=1.0, rim=0.8, veins=0.3, lit=1 if k != 1 else -1)).on("crest").set(name="crest", dens=0.9))
    # throat: five petals round a light
    o = V(0.40, 0, H - 0.10)
    f = norm(V(0.65, 0, -0.75))
    u = norm(V(0, 1, 0))
    w = np.cross(f, u)
    for k in range(5):
        a = TAU * k / 5
        d = u * math.cos(a) + w * math.sin(a)
        p = [o + d * 0.03, o + d * 0.10 + f * 0.06, o + d * 0.12 + f * 0.16]
        out.append(leaf(p, 0.075, [f - d * 0.4, f - d * 0.8, f * 0.3 - d], cup=-0.4, keel=0.05, profile="broad", thick=0.016, lo=(4, 4), puff=0, hi=(30, 36), skin=blade(CORAL, CORAL_DARK, "#ecb184", veins=0.2)).on(f"bud{k}").set(name="throat", dens=0.8))
    out.append(ball(0.075, 8, 28, amber(GLOW_CORE, GLOW, by=lambda c: 0.5 + 0.5 * (c.N @ f))).move(*(o + f * 0.045)).on("heart").set(name="heart", dens=0.9, alone=True))
    # the mantle, the owner's: a broad leaf down the back and one over each shoulder
    p = [V(0.34, 0, H + 0.235), V(0.10, 0, H + 0.285), V(-0.22, 0, H + 0.235), V(-0.62, 0, H + 0.13)]
    out.append(leaf(p, 0.235, [V(0, 0, 1)] * 4, cup=0.75, keel=0.14, profile="broad", thick=0.028, lo=(7, 8), puff=0, veins=6, skin=blade("#25605c", LEAF_DARK, "#4d9a86", rim=0.6)).on("body").set(name="mantle", dens=1.1))
    return out


def wing():
    out = [limb([SHO - (0.02, 0.06, 0.03), SHO * 0.5 + WRIST * 0.5 + (0.03, 0, 0.02), WRIST + (0.02, 0.03, 0)], [0.070, 0.050, 0.035], (6, 6), (24, 50), spike("#8d7566", "#3a2a30", 0.2)).on("wing.L").set(name="arm", dens=0.8)]
    rows = [(WRIST, 117, 0.76, 0.135, "wingk.L", 0.030), (WRIST - (0.03, 0.03, 0.012), 131, 0.84, 0.145, "wingk.L", 0.014), (WRIST - (0.07, 0.09, 0.024), 145, 0.82, 0.145, "wingk.L", 0.0),
            (SHO + (0.02, 0.19, -0.004), 156, 0.72, 0.140, "wing.L", -0.010), (SHO + (-0.02, 0.09, -0.016), 168, 0.60, 0.125, "wing.L", -0.020)]
    for k, (o, deg, l, w, bone, z) in enumerate(rows):
        d = V(math.cos(math.radians(deg)), math.sin(math.radians(deg)), 0)
        o = o + (0, 0, z)
        back = V(-0.12, -0.02, 0)
        p = [o, o + d * l * 0.35 + (0, 0, 0.05), o + d * l * 0.72 + back * 0.4 + (0, 0, 0.055), o + d * l + back + (0, 0, 0.015)]
        out.append(leaf(p, w, [V(0, 0, 1)] * 4, cup=0.35, keel=0.10, profile=[0.34, 0.62, 0.86, 1.0, 0.94, 0.66, 0.0], thick=0.020, lo=(5, 7), puff=0, veins=7, hi=(52, 84), skin=wing_skin(1 if k % 2 else -1)).on(bone).set(name="wing", dens=0.95))
    # the owner's over the shoulder
    o = SHO + (0.10, 0.02, 0.055)
    p = [o, o + (-0.02, 0.16, 0.035), o + (-0.13, 0.33, 0.03), o + (-0.30, 0.47, 0.0)]
    out.append(leaf(p, 0.125, [V(0, 0, 1)] * 4, cup=0.45, keel=0.14, profile="broad", thick=0.022, lo=(5, 5), puff=0, veins=4, skin=blade("#25605c", LEAF_DARK, "#4d9a86", rim=0.6, lit=-1)).on("wing.L").set(name="covert", dens=0.95))
    # a trumpet under it
    a = V(0.18, 0.20, H - 0.07)
    w = norm(MOUTH - a)
    horn = lathe([(0.0, 0.030), (0.12, 0.045), (0.22, 0.062), (0.30, 0.095), (0.325, 0.120), (0.315, 0.095), (0.24, 0.045), (0.2, 0.0)], 9, 40, lambda c: plain(c, mix(tile(c, LEAF), tile(c, CORAL), step(0.14, 0.20, c.q[:, 0])), 0.7, edge=PALE, edgy=0.4))
    light = ball(0.062, 7, 24, amber(GLOW_CORE, GLOW, by=lambda c: 0.5 + 0.5 * c.N[:, 0])).move(0.27, 0, 0)
    yaw, pitch = math.degrees(math.atan2(w[1], w[0])), math.degrees(math.asin(w[2]))
    for q, n in ((horn, "horn"), (light, "horn light")):
        out.append(q.rot("y", -pitch).rot("z", yaw).move(*a).on("horn.L").set(name=n, dens=1.0))
    return both(*out)


def tail():
    def sk(c):
        return spike(LEAF_PALE, LEAF_DARK, 0.3)(c)
    out = [limb([S0, S0 * 0.5 + S1 * 0.5 + (0, 0, 0.04), S1, S1 * 0.5 + S2 * 0.5 + (0, 0.0, 0.03), S2], [0.040, 0.030, 0.025, 0.021, 0.016], (5, 10), (18, 110), sk).on(chain(["tail.L", "tailb.L"], [S0, S1, S2])).set(name="streamer", dens=0.7)]
    d = norm(S2 - S1)
    p = [S2 - d * 0.10, S2 + d * 0.07, S2 + d * 0.25, S2 + d * 0.42]
    out.append(leaf(p, 0.205, [V(0, 0, 1)] * 4, cup=0.5, keel=0.14, profile="broad", thick=0.020, lo=(5, 5), puff=0, veins=4, skin=blade(CORAL, CORAL_DARK, "#ecb184", rim=0.6)).on("tailb.L").set(name="racket", dens=0.9))
    o = V(-0.40, 0.05, H + 0.0)
    p = [o, o + (-0.18, 0.05, 0.02), o + (-0.34, 0.12, 0.0), o + (-0.50, 0.20, -0.05)]
    out.append(leaf(p, 0.085, [V(0, 0, 1)] * 4, cup=0.5, keel=0.14, profile="broad", thick=0.018, lo=(4, 5), puff=0, skin=wing_skin(1)).on("tail").set(name="rump", dens=0.8))
    return both(*out)


def kite_bloom(textures=True):
    m = Model("kite_bloom", "plants", ground=False)
    m.hinges = {}
    m.bone("body", (0.05, 0, H))
    m.bone("head", (0.38, 0, H + 0.10), "body")
    m.bone("crest", HEAD + (-0.02, 0, 0.11), "head")
    o = V(0.40, 0, H - 0.10)
    f = norm(V(0.65, 0, -0.75))
    m.bone("heart", o, "body")
    for k in range(5):
        a = TAU * k / 5
        d = V(0, 1, 0) * math.cos(a) + np.cross(f, V(0, 1, 0)) * math.sin(a)
        m.bone(f"bud{k}", o + d * 0.03, "body")
        m.hinges[f"bud{k}"] = np.cross(f, d)        # + opens it
    m.bone("wing.L", SHO, "body")
    m.bone("wingk.L", WRIST - (0.02, 0.03, 0), "wing.L")
    m.bone("horn.L", (0.18, 0.20, H - 0.07), "body")
    m.bone("tail", (-0.42, 0, H + 0.02), "body")
    m.bone("tail.L", S0, "tail")
    m.bone("tailb.L", S1, "tail.L")
    m.bone("tip", MOUTH + (0.06, 0, -0.02), "body")
    m.bone("tip2", MOUTH * V(1, -1, 1) + (0.06, 0, -0.02), "body")
    m.add(body(), wing(), tail())
    import kite_bloom_motion
    kite_bloom_motion.clips(m)
    m.zoom = 0.94
    m.build(textures)
    return m
