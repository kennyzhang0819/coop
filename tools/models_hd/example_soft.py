"""The worked example of docs/art-units.md for something soft: a horned hog of the woods. Not a unit of the game.
python3.13 tools/models_hd/build.py example_soft to=/tmp/hog"""
from model import *
from paint import *
from shapes import *
from soft import *

# Where the joints are; everything else is hung on them. x is the front, z up.
HIP, KNEE, HOCK, TOE = (-0.30, 0.13, 0.42), (-0.24, 0.15, 0.27), (-0.34, 0.15, 0.14), (-0.29, 0.15, 0.035)
SHOULDER, ELBOW, WRIST, PAW = (0.20, 0.13, 0.42), (0.15, 0.16, 0.27), (0.20, 0.16, 0.13), (0.23, 0.16, 0.035)


def body():
    s = Soft(blend=0.09)
    # 1. Clay: the big masses first. Each names the bone it follows; where two meet, the weights blend.
    s.tube([(-0.38, 0, 0.44), (-0.22, 0, 0.50), (0.02, 0, 0.53), (0.24, 0, 0.55)], [0.13, 0.17, 0.19, 0.17], ["hips", "hips", "chest", "chest"], squash=0.92)
    s.egg((0.20, 0, 0.62), (0.17, 0.12, 0.10), "chest")                                                     # the hump
    s.tube([(0.26, 0, 0.55), (0.42, 0, 0.52)], [0.15, 0.13], ["chest", "head"])
    s.egg((0.46, 0, 0.51), (0.13, 0.115, 0.12), "head", blend=0.06).egg((0.60, 0, 0.45), (0.09, 0.065, 0.062), "head", blend=0.05)
    s.egg((0.56, 0, 0.395), (0.09, 0.05, 0.028), "jaw", blend=0.02)
    s.tube([(-0.42, 0, 0.50), (-0.52, 0, 0.47), (-0.60, 0, 0.40)], [0.05, 0.03, 0.018], ["hips", "tail", "tail"], blend=0.04)

    def limbs(s, q):
        e = ".L" if q > 0 else ".R"
        m = lambda p: (p[0], p[1] * q, p[2])
        s.egg(m((-0.30, 0.12, 0.42)), (0.12, 0.075, 0.14), "thigh" + e).egg(m((0.20, 0.125, 0.45)), (0.10, 0.07, 0.14), "arm" + e)
        s.tube([m(HIP), m(KNEE), m(HOCK), m(TOE)], [0.09, 0.065, 0.036, 0.04], ["thigh" + e, "thigh" + e, "shin" + e, "foot" + e], blend=0.05)
        s.tube([m(SHOULDER), m(ELBOW), m(WRIST), m(PAW)], [0.08, 0.06, 0.036, 0.042], ["arm" + e, "arm" + e, "fore" + e, "hand" + e], blend=0.05)
    s.both(limbs)

    # 2. Sculpting: a few long forms that lead the eye, then folds only where skin really folds.
    def sculpt(p, n):
        h = 0
        for path in both_sides([(0.67, 0.02, 0.41), (0.60, 0.055, 0.415), (0.50, 0.08, 0.43)]):             # the mouth
            h = h + crease(p, path, 0.022, 0.022)
        for path in both_sides([(0.60, 0.035, 0.52), (0.53, 0.085, 0.545), (0.45, 0.10, 0.56)]):            # the brow
            h = h + ridge(p, path, 0.028, 0.026)
        for path in both_sides([(0.10, 0.18, 0.60), (0.12, 0.20, 0.47), (0.20, 0.18, 0.36)]):               # behind the shoulder
            h = h + crease(p, path, 0.035, 0.016)
        neck = lambda p: smooth(1 - np.abs(p[:, 0] - 0.34) / 0.10)
        return h + wrinkles(p, 0.05, 0.010, (1, 3, 1), neck) + lumps(p, 0.12, 0.006)

    # 3. What it is made of: fur above, bare hide on snout and feet. A skin may mix others by any rule.
    def skin(c):
        bare = np.clip(step(0.50, 0.58, c.P[:, 0]) + step(0.13, 0.07, c.P[:, 2]), 0, 1)
        return lay(fur("#5f4a3c", "#a98a66", "#241a18", below="#8c7560")(c), hide("#8a6a60")(c), bare)
    p = s.part(skin, tris=3200, sculpt=sculpt)
    # 4. Where it is used it is worn: here the snout. (A number does it for whole parts.)
    return p.set(name="body", use=lambda p: 1 + 1.5 * step(0.55, 0.65, p[:, 0]))


def example_soft(textures=True):
    m = Model("example_soft", "beasts", size=1024)
    m.bone("hips", (-0.25, 0, 0.45))
    m.bone("chest", (0.05, 0, 0.5), "hips")
    m.bone("head", (0.34, 0, 0.54), "chest")
    m.bone("jaw", (0.46, 0, 0.42), "head")
    m.bone("tail", (-0.42, 0, 0.50), "hips")
    m.bone("tip", (0.72, 0, 0.45), "head")
    for a, b, up in (("thigh", HIP, "hips"), ("shin", KNEE, "thigh.L"), ("foot", HOCK, "shin.L"), ("arm", SHOULDER, "chest"), ("fore", ELBOW, "arm.L"), ("hand", WRIST, "fore.L")):
        m.bone(a + ".L", b, up)
    b = body()
    m.add(b)
    # 5. What grows on it: fur as locks where the outline should break up, the owner's mane along the back.
    back = scatter(b, 70, lambda p, n: (np.abs(p[:, 1]) < 0.075) & (n[:, 2] > 0.4) & (p[:, 0] > -0.36) & (p[:, 0] < 0.36))
    m.add(coat(b, back, lock(0.19, 0.085, 35, fur(team=1.0)), 34, lambda p: 0.75 + 0.9 * max(0, p[0] + 0.1)))
    flank = scatter(b, 30, lambda p, n: (np.abs(n[:, 1]) > 0.6) & (p[:, 0] > -0.4) & (p[:, 0] < 0.3) & (p[:, 2] > 0.34) & (p[:, 2] < 0.5), seed=4)
    m.add(coat(b, flank, lock(0.13, 0.06, 25, fur("#5f4a3c", "#a98a66", "#241a18")), 16))
    tusk = horn([(0.58, 0.055, 0.42), (0.63, 0.09, 0.43), (0.66, 0.095, 0.49), (0.65, 0.085, 0.55)], [0.017, 0.015, 0.010, 0.001], bone(), 5)
    horns = horn([(0.44, 0.08, 0.60), (0.40, 0.15, 0.68), (0.45, 0.20, 0.77), (0.53, 0.20, 0.82)], [0.036, 0.030, 0.019, 0.001], bone("#b09a78", "#3e3028"), 10)
    at, out = seat(b, (0.545, 0.09, 0.525), 0.006)
    eye = ball(0.021, 8, 24, light("#fff2b0", "#ff9a10", 0.9, by=lambda c: step(0.5, 0.95, c.N @ out))).move(*at)
    root, _ = seat(b, (0.40, 0.12, 0.60), 0.01)
    ear = leaf(0.18, 0.11, 40, 0.5, 0.05, 0, foliage("#5d8a3c", veins=6), (5, 5)).aim((-0.55, 0.75, 0.35), (0.4, 0.3, 1), root).set(through=0.8)
    m.add(both(tusk, horns, eye, ear), bone="head")
    for at, n in ((TOE, "foot.L"), (PAW, "hand.L")):
        first = claw(0.055, 0.03, 70, bone("#4a3d35", "#241c1a"))
        for i, y in enumerate((-0.026, 0.0, 0.026)):
            k = first if i == 0 else first_plain.copy().set(twin=first)
            if i == 0:
                first_plain = first.copy()
            m.add(both(k.move(at[0] + 0.03, at[1] + y, 0.03).on(n)))

    # 6. Moving: feet by stride_foot and reach, what hangs by hang.
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def legs(p, spots):
        for (a, b, c), (x, z, pitch) in spots.items():
            f = rest[c]
            p.reach(a, b, c, (f.x + x, f.y, f.z + z), (1 if a[0] == "t" else -1, 0, 0.1))
            p.to(c, Matrix.Rotation(math.radians(pitch), 3, "Y"))
    feet = {q: (("thigh." + q, "shin." + q, "foot." + q), ("arm." + q, "fore." + q, "hand." + q)) for q in "LR"}

    def idle(p, t):
        p.move("hips", 0, 0, -0.012 + 0.006 * wave(t, 2))
        p.turn("chest", y=1.2 * wave(t, 2, 0.1))
        p.turn("head", y=ease(t, (0, 0), (0.3, 16), (0.6, 14), (0.8, 0)) + wave(t, 2, 0.2), z=ease(t, (0, 0), (0.2, 14), (0.5, -10), (0.9, 0)))
        p.turn("jaw", y=ease(t, (0.3, 0), (0.38, 12), (0.46, 2), (0.54, 12), (0.62, 0)))
        legs(p, {feet[q][k]: (0, 0, 0) for q in "LR" for k in (0, 1)})

    def walk(p, t):       # a trot: legs crosswise together
        p.move("hips", 0, 0, -0.03 + 0.022 * wave(t, 2, 0.1))
        p.turn("hips", y=2.5 * wave(t, 2, 0.3), z=3 * wave(t))
        p.turn("chest", y=-3 * wave(t, 2, 0.25), z=-5 * wave(t))
        p.turn("head", y=3 * wave(t, 2, 0.45), z=2 * wave(t))
        spots = {}
        for q, ph in (("L", 0.0), ("R", 0.5)):
            for k, more in ((0, 0.0), (1, 0.46)):
                spots[feet[q][k]] = stride_foot(t + ph + more, 0.7, 0.42, 0.10)
        legs(p, spots)

    def trail(loop):
        return lambda poses, s: hang(poses, s, [("tail", (-0.62, 0, 0.38))], loop, stiff=60, damp=5)
    m.info["stride"] = 0.7
    m.clip("idle", 3.0, idle, True, trail(True))
    m.clip("walk", 0.4, walk, True, trail(True))
    m.build(textures)
    return m
