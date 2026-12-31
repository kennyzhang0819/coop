"""The other Plants: one main colour and one shape each, so that they are told apart in a crowd. docs/models-plants.md."""
from plants import *


def ramp(name, *five):
    RAMPS[name] = list(five)
    LIN[name] = np.array([lin(h) for h in five])


ramp("briar", "#24141a", "#45232a", "#6b3a38", "#94584a", "#cf9470")
ramp("husk", "#4a3226", "#7d5a3c", "#ab8350", "#d0ad74", "#f3e2bc")
ramp("fern", "#1f330e", "#3b5a14", "#62891c", "#94ba2c", "#dcef7a")
ramp("plum", "#1e1428", "#36213f", "#553157", "#7c4a75", "#b886a4")
ramp("night", "#14121e", "#262235", "#3d3750", "#5c5570", "#9c94ac")
ramp("teal", "#0c2f36", "#125059", "#1d7d7c", "#3fb39f", "#a8f2d4")
ramp("sun", "#7a3608", "#b8640e", "#e0951c", "#f7bf38", "#ffec94")
ramp("ember", "#5a1a0c", "#94300e", "#cc5314", "#ee7f26", "#ffc06a")
ramp("wine", "#360e1e", "#5c1730", "#8a2440", "#b83e54", "#ec8a86")
ramp("lilac", "#332f58", "#5a5488", "#8a84b8", "#b8b2da", "#eae6fa")
ramp("azure", "#122a5c", "#1c4a94", "#2f76cc", "#62a8ec", "#c4e4ff")
ramp("reed", "#2a3812", "#4d611f", "#768c30", "#a3b64c", "#dfe690")
ramp("honey", "#5c2f08", "#8f4f0c", "#bf7a12", "#e3a01e", "#ffdc70")
ramp("cream", "#6e5a44", "#a48a66", "#d0b98e", "#eadbb4", "#fff8e0")


def whorl(at, axis, n, l, w, open, ramp="leaf", bend=20, start=0.0, r=0.05, thick=0.03, tip=0.7, gap=None):
    """A ring of petals round an axis, `open` degrees away from it; a positive bend curls them outward."""
    A = Vector(axis).normalized()
    s = Vector((0, 1, 0)) if abs(A.y) < 0.9 else Vector((1, 0, 0))
    s = (s - A * s.dot(A)).normalized()
    t = A.cross(s)
    k, q = math.cos(math.radians(open)), math.sin(math.radians(open))
    out = []
    for i in range(n):
        deg = start + 360 * i / n
        if gap and gap(deg % 360):
            continue
        a = math.radians(deg)
        o = s * math.cos(a) + t * math.sin(a)
        out.append(tuft(Vector(at) + o * r, A * k + o * q, l, w, ramp, bend, A * q - o * k, thick, tip))
    return out


def tuft(at, d, length, width, ramp, bend=25, up=(0, 0, 1), thick=0.03, tip=0.6, n=5):
    """The kit's, but smoother."""
    return leaf(length, width, ramp, thick, bend, 0.18, n, tip).aim(d, up).move(*at)


def tipped(cut, a, b, at, d, length, width, bend=25, up=(0, 0, 1), thick=0.03, tip=0.6, n=6, rib=None):
    """A leaf in two colours with a sharp line between them, cut of n pieces from its root; and a rib down the middle."""
    p = leaf(length, width, a, thick, bend, 0.18, n, tip)
    per = 4
    f = p.f
    low, high = f[:per * cut] + f[-2:], f[per * cut:-2]
    out = [Part(p.v.copy(), low, a, 20).set(noise=0.06), Part(p.v.copy(), high, b, 20).set(noise=0.06)]
    if rib:
        out.append(leaf(length * 0.8, width * 0.13, rib, 0.01, bend, 0.0, n, 0.5).move(0.02 * length, 0, 0.012))
    for q in out:
        used = sorted({i for x in q.f for i in x})
        q.v, q.f = q.v[used], [tuple(used.index(i) for i in x) for x in q.f]
        q.aim(d, up).move(*at)
    return out


def team(parts):
    return [p.team() for p in parts]


def frond(at, d, l, w, ramp="fern", droop=50, n=7, up=(0, 0, 1), rib="reed", sweep=0.55):
    """A fern's frond: a rib that arches over, with leaflets left and right."""
    d, up = Vector(d).normalized(), Vector(up)
    up = (up - d * up.dot(d)).normalized()
    s = up.cross(d)
    pts, dirs = [Vector(at)], []
    for i in range(n + 1):
        a = math.radians(droop) * i / n
        e = d * math.cos(a) - up * math.sin(a)
        dirs.append(e)
        pts.append(pts[-1] + e * l / (n + 1))
    out = [tube(pts, [0.035 * (1 - i / (n + 2)) + 0.008 for i in range(n + 2)], 4, rib, smooth=60)]
    for i in range(1, n + 2):
        e = dirs[min(i, n)]
        k = w / 2 * math.sin(math.pi * (0.22 + 0.74 * i / (n + 1.6))) ** 0.7
        for q in (1, -1):
            out.append(leaf(k * 1.25, l / n * 0.95, ramp, 0.016, 18, 0.2, 2, 0.7).aim(e * sweep + s * q, up * 1 + e * 0.12).move(*pts[i]))
    out.append(leaf(l / n * 1.5, l / n * 0.9, ramp, 0.016, 10, 0.2, 2, 0.7).aim(dirs[-1], up).move(*pts[-1]))
    return out


def leg(m, name, hip, knee, foot, ra, rk, rf, ramp="bark", low="bark_dark", bow=(0, 0, 0), claws=(0.16, (-35, 35), False), up="body"):
    """A leg on both sides with a joint: bones <name>.L and <name>k.L."""
    m.bone(name + ".L", hip, up)
    m.bone(name + "k.L", knee, name + ".L")
    k = Vector(knee)
    over = k + (k - Vector(foot)).normalized() * rk * 0.4
    m.add(both(limb(hip, over, ra, rk, ramp, 7, bow).on(name + ".L"), limb(knee, foot, rk, rf, low, 7).on(name + "k.L"),
               *(toes(foot, claws[0], name + "k.L", claws[1], claws[2], low) if claws else [])))


def pace(h, swing, stand=0.5):
    """How far a leg of height h carries in one round of `walk`."""
    return round(2 * h * math.sin(math.radians(swing)) / stand, 2)


def fit(m, k, at=(0, 0, 0)):
    """Makes a finished model k times as big, with `at` moved to the middle."""
    at = np.array(at, float)
    seen = set()
    for p in m.parts:
        if id(p) in seen:
            continue
        seen.add(id(p))
        p.v = (p.v - at) * k
        if callable(p.bone):
            p.bone = lambda q, f=p.bone: f(np.array(q) / k + at)
        if p.paint:
            p.paint = lambda q, n, f=p.paint: f(np.array(q) / k + at, n)
        if p.flat_glow:
            p.flat_glow = lambda q, f=p.flat_glow: f(np.array(q) / k + at)
    m.bones = {n: (tuple((np.array(b) - (0 if n == "root" else at)) * k), up) for n, (b, up) in m.bones.items()}


def root_mole():
    """Drill of a striped seed, digging paws, a sprout of two leaves, a flower on the rump, a back of bent root."""
    m = Model("root_mole", "plants")
    m.bone("body", (0, 0, 0.24))
    m.bone("nose", (0.27, 0, 0.25), "body")
    m.bone("tip", (0.62, 0, 0.17), "nose")
    m.bone("sprout", (-0.02, 0, 0.45), "body")
    m.bone("tail", (-0.3, 0, 0.36), "body")
    m.bone("paw.L", (0.16, 0.2, 0.22), "body")
    m.bone("foot.L", (-0.2, 0.18, 0.18), "body")
    m.add(tube([(-0.42, 0, 0.2), (-0.36, 0, 0.27), (-0.18, 0, 0.32), (0.05, 0, 0.32), (0.22, 0, 0.27), (0.3, 0, 0.24)], [(0.08, 0.07), (0.19, 0.17), (0.26, 0.22), (0.25, 0.22), (0.19, 0.17), (0.15, 0.13)], 15, "bark", ridge=(5, 0.07), twist=14, smooth=45), bone="body")
    for x, a in ((-0.24, -8), (0.0, 4), (0.17, 12)):   # rings of root over the back
        m.add(tube([(x, 0.25, 0.22), (x - 0.03, 0.2, 0.44), (x - 0.05, 0, 0.55), (x - 0.03, -0.2, 0.44), (x, -0.25, 0.22)], [0.03, 0.05, 0.06, 0.05, 0.03], 7, "bark", ridge=(3, 0.1)).set(lift=0.05).rot("y", a, (x, 0, 0.3)).scale(1, 0.95, 0.95), bone="body")
    drill = lathe([(0, 0.13), (0.03, 0.165), (0.1, 0.155), (0.105, 0.14), (0.18, 0.12), (0.185, 0.105), (0.25, 0.085), (0.255, 0.07), (0.36, 0)], 12, "cream", smooth=30)
    drill.paint = lambda p, n: "ember" if any(a < p[0] - 0.27 < b for a, b in ((0.05, 0.103), (0.183, 0.252))) else "cream"
    m.add(drill.rot("y", 12).move(0.27, 0, 0.25), bone="nose")
    m.add(both(gem_of((0.3, 0.13, 0.39), 0.045)), bone="body")
    m.add(both(limb((0.14, 0.17, 0.27), (0.25, 0.31, 0.14), 0.08, 0.085, "bark_dark", 6).on("paw.L"),
               hull([(0.2, 0.24, 0.02), (0.2, 0.42, 0.02), (0.2, 0.25, 0.17), (0.2, 0.4, 0.15), (0.36, 0.25, 0.02), (0.36, 0.41, 0.02), (0.34, 0.27, 0.12), (0.34, 0.39, 0.11)], "bark_dark", 0.015).on("paw.L"),
               *[tube([(0.33, y, 0.07), (0.42, y * 1.03, 0.075), (0.5, y * 1.04, 0.0)], [0.04, 0.035, 0], 5, "bone").on("paw.L") for y in (0.265, 0.33, 0.395)],
               limb((-0.2, 0.16, 0.24), (-0.24, 0.26, 0.08), 0.08, 0.07, "bark_dark", 6).on("foot.L"), *toes((-0.24, 0.26, 0.08), 0.13, "foot.L", (-30, 30), False)))
    m.add(tube([(0.0, 0, 0.48), (0.03, 0, 0.6), (0.0, 0, 0.72)], [0.055, 0.042, 0.035], 6, "leaf_dark"), bone="sprout")
    for a, l, r in ((68, 0.5, "leaf"), (-68, 0.5, "leaf"), (170, 0.36, "leaf_dark")):
        m.add(leaf(l, 0.27, r, 0.03, 52, 0.2, 5, 0.75).rot("y", -28).rot("z", a).move(0, 0, 0.68), bone="sprout")
    m.add(team(whorl((-0.31, 0, 0.42), (-0.45, 0, 1), 6, 0.23, 0.2, 66, bend=22, thick=0.03)), bone="tail")
    m.add(lathe([(0, 0.075), (0.06, 0.06), (0.09, 0)], 6).aim((-0.45, 0, 1)).move(-0.31, 0, 0.42).glow(HOT, SAP, (-0.34, 0, 0.51), 0.09), bone="tail")
    m.info["stride"] = 0.62

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, -0.008 * (1 + b))), "nose": (0, 4 * wave(t, 2), 6 * wave(t)), "sprout": (4 * wave(t, 1, 0.2), 5 * b, 0), "tail": (0, 3 * wave(t, 1, 0.4), 0)}

    def walk(t):
        d = {"body": dict(p=(0, 0, 0.02 * wave(t, 2)), r=(4 * wave(t), 3 * wave(t, 2, 0.2), 5 * wave(t, 1, 0.25))), "sprout": (-8 * wave(t), 14 + 8 * wave(t, 2), 0), "nose": (0, -4, -5 * wave(t, 1, 0.25)), "tail": (0, 5 * wave(t, 2, 0.3), 0)}
        for b, ph in (("paw.L", 0), ("foot.R", 0.1), ("paw.R", 0.5), ("foot.L", 0.6)):
            a, k = step(t, ph, 30, 0.045)
            d[b] = dict(r=(0, a, 0), p=(0, 0, k))
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.18, -0.6), (0.34, 1), (0.6, 0.4), (1, 0))
        return {"body": dict(p=(0.12 * k, 0, 0.03 * abs(k)), r=(0, 10 * k, 0)), "nose": (360 * curve(t, (0.1, 0), (0.6, 1)), 0, 0), "sprout": (0, -18 * k, 0), "paw.L": (0, -40 * k, 0), "paw.R": (0, -40 * k, 0)}

    def work(t):   # nose down in the ore, paws throwing it back by turns
        d = {"body": dict(p=(0.02, 0, 0.03 + 0.012 * wave(t, 4)), r=(2 * wave(t, 2), 20, 0)), "nose": (720 * t, 0, 0), "sprout": (5 * wave(t, 4), 8 * wave(t, 4, 0.2) - 6, 0), "tail": (0, 6 * wave(t, 4), 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t * 2, ph, 42, 0.07)
            d["paw." + s] = dict(r=(0, a - 14, 0), p=(0.02, 0, k))
        d["foot.L"] = d["foot.R"] = dict(r=(0, -20, 0), p=(0, 0, -0.03))
        return d

    def death(t):
        k = curve(t, (0, 0), (0.5, 1), (0.65, 0.92), (1, 1))
        return {"root": dict(r=(100 * k, 0, 0), p=(0, 0.1 * k, 0.24 * k)), "paw.L": (0, -40 * k, 0), "paw.R": (0, 30 * k, 0), "foot.L": (0, 30 * k, 0), "sprout": (-40 * k, 0, 0), "nose": (0, 16 * k, 0)}
    m.clip("idle", 2.2, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.7, attack, hit=0.22)
    m.clip("work", 1.0, work, True)
    m.clip("death", 0.8, death)
    m.build()


def bramble():
    """Four high arched legs, a gun of a pod slung in front, a back of thorns, one amber slit, dark red briar."""
    m = Model("bramble", "plants")
    m.bone("body", (0, 0, 0.86))
    m.bone("head", (0.26, 0, 0.92), "body")
    m.bone("gun", (0.3, 0, 0.74), "body")
    m.bone("tip", (1.12, 0, 0.72), "gun")
    m.bone("back", (-0.2, 0, 1.05), "body")
    for n, x, fx in (("fore", 0.2, 0.62), ("hind", -0.3, -0.72)):
        s = 1 if x > 0 else -1
        leg(m, n, (x, 0.2, 0.9), (x + 0.24 * s, 0.56, 1.12), (fx, 0.72, 0.08), 0.13, 0.11, 0.06, "briar", "briar", (0, 0, 0.1), (0.17, (-30, 30), False))
        k = np.array((x + 0.24 * s, 0.56, 1.12))
        m.add(both(tube([k + (0, 0, 0.02), k + (0.05 * s, 0.08, 0.13), k + (0.02 * s, 0.1, 0.3)], [0.07, 0.05, 0], 5, "bone").on(n + "k.L"),
                   *[tube([q, q + (0.06 * s, 0.05, 0.02), q + (0.13 * s, 0.09, 0.07)], [0.04, 0.03, 0], 4, "bone").on(n + "k.L") for q in (k * 0.72 + np.array((fx, 0.72, 0.08)) * 0.28, k * 0.42 + np.array((fx, 0.72, 0.08)) * 0.58)]))
    # Body: a knot of briar under three lapped plates.
    m.add(tube([(-0.55, 0, 0.86), (-0.42, 0, 0.9), (-0.12, 0, 0.93), (0.2, 0, 0.9), (0.36, 0, 0.86)], [(0.1, 0.09), (0.25, 0.2), (0.31, 0.24), (0.27, 0.21), (0.17, 0.14)], 12, "briar", ridge=(5, 0.08), twist=16, smooth=45), bone="body")
    for x, w, z, a in ((-0.44, 0.24, 1.02, -26), (-0.16, 0.3, 1.1, -10), (0.12, 0.28, 1.09, 6)):
        pl = hull([(-0.17, 0, 0.04), (-0.15, w, -0.12), (0.17, 0, 0.06), (0.15, w * 0.95, -0.1), (0.02, w * 0.62, 0.09), (0.0, 0, 0.13), (0.0, w * 1.12, -0.16)], "bark_dark", 0.02, both=True)
        m.add(pl.rot("y", a).move(x, 0, z), bone="back")
    for x, y, z, l in ((-0.5, 0, 1.12, 0.36), (-0.24, 0.12, 1.22, 0.4), (-0.24, -0.12, 1.22, 0.4), (0.04, 0.0, 1.24, 0.32)):
        m.add(tube([(x, y, z - 0.06), (x - 0.05, y * 1.4, z + l * 0.45), (x - 0.18, y * 1.7, z + l)], [0.075, 0.05, 0], 6, "bone"), bone="back")
    for x, a in ((-0.02, 112), (-0.3, 140)):
        m.add(both(tuft((x, 0.12, 1.2), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0.12), 0.52, 0.34, "white", 45, (0, 0, 1), 0.035, 0.7).team()), bone="back")
    # Head: a brow with one slit.
    m.add(hull([(0.3, 0.17, 0.86), (0.5, 0.1, 0.88), (0.54, 0, 0.9), (0.3, 0.19, 1.04), (0.46, 0.12, 1.05), (0.52, 0, 1.06), (0.26, 0.1, 1.17), (0.4, 0, 1.17), (0.2, 0.0, 1.16)], "briar", 0.02, both=True).set(lift=0.08), bone="head")
    m.add(hull([(0.5, 0.115, 0.985), (0.49, 0.115, 0.945), (0.565, 0, 0.99), (0.555, 0, 0.93), (0.4, 0.1, 0.96)], bevel=0, both=True).glow(HOT, SAP, (0.57, 0, 0.96), 0.14), bone="head")
    m.add(both(tube([(0.4, 0.13, 1.08), (0.5, 0.2, 1.2), (0.62, 0.22, 1.24)], [0.05, 0.035, 0], 5, "bone")), bone="head")
    # The gun: a green pod with an amber muzzle.
    pod = lathe([(-0.14, 0), (-0.08, 0.1), (0.08, 0.15), (0.26, 0.13), (0.32, 0.1), (0.62, 0.085), (0.68, 0.11), (0.76, 0.1), (0.76, 0.06), (0.6, 0.05), (0.6, 0)], 9, "leaf_dark", smooth=40)
    pod.paint = lambda p, n: "leaf_dark" if p[0] < 0.62 else ("husk", 0.06) if p[0] < 0.98 else ("ember", 0.1)
    m.add(pod.move(0.34, 0, 0.72), bone="gun")
    m.add(lathe([(0, 0.06), (0.09, 0.055), (0.13, 0)], 8).move(1.0, 0, 0.72).glow(HOT, SAP, (1.12, 0, 0.72), 0.1), bone="gun")
    m.add(both(tuft((0.4, 0.1, 0.78), (1, 0.25, 0.1), 0.34, 0.17, "leaf", 20, (0, 1, 0.8))), bone="gun")
    m.info["stride"] = pace(0.95, 26)

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, -0.02 * (1 + b))), "head": (0, 2 * wave(t, 2), 9 * wave(t, 1, 0.2)), "gun": (0, 2 * b, 0), "back": (0, 1.5 * b, 0),
                **{f"{n}.{s}": ((-2 if s == "L" else 2) * (1 + b) * 0.6, 0, 0) for n in ("fore", "hind") for s in "LR"}, **{f"{n}k.{s}": ((3 if s == "L" else -3) * (1 + b) * 0.4, 0, 0) for n in ("fore", "hind") for s in "LR"}}

    def walk(t):
        d = {"body": dict(p=(0, 0, 0.03 * wave(t, 2, 0.1)), r=(3 * wave(t), 3 * wave(t, 2), 0)), "head": (0, -3 * wave(t, 2), 0), "gun": (0, 4 * wave(t, 2, -0.1), 0), "back": (0, 3 * wave(t, 2, -0.15), 0)}
        for b, ph in (("fore.L", 0), ("hind.R", 0.06), ("fore.R", 0.5), ("hind.L", 0.56)):
            a, k = step(t, ph, 26, 1.0)
            s = 1 if b.endswith("L") else -1
            d[b] = (14 * k * s, a, 0)
            d[b.replace(".", "k.")] = (-6 * k * s, (30 if "fore" in b else 24) * k, 0)
        return d

    def attack(t):
        k = curve(t, (0, 1), (0.1, 0.8), (0.4, -0.15), (0.6, 0))
        k = 0 if t == 0 else k
        return {"body": dict(p=(-0.09 * k, 0, -0.03 * k), r=(0, -8 * k, 0)), "gun": dict(p=(-0.14 * k, 0, 0), r=(0, -4 * k, 0)), "back": (0, -6 * k, 0), "head": (0, 5 * k, 0),
                **{f"{n}.{s}": (0, 6 * k, 0) for n in ("fore", "hind") for s in "LR"}}

    def death(t):
        k = curve(t, (0, 0), (0.55, 1), (0.68, 0.93), (1, 1))
        d = {"body": dict(p=(0, 0, -0.56 * k), r=(12 * k, 10 * k, 14 * k)), "head": (0, 26 * k, 0), "gun": (0, 6 * k, 0)}
        for n, y in (("fore", -14), ("hind", 14)):
            d[n + ".L"], d[n + ".R"] = (38 * k, y * k, 0), (-34 * k, y * k, 0)
            d[n + "k.L"], d[n + "k.R"] = (30 * k, 0, 0), (-34 * k, 0, 0)
        return d
    m.clip("idle", 2.6, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 0.8, attack, hit=0.0)
    m.clip("death", 1.0, death)
    m.build()


def bulb():
    """A pale bulb in layers of skin, a crown of petals open to the sky, a flame of sap in it, seams that shine, two leaves for hands."""
    m = Model("bulb", "plants")
    m.bone("body", (0, 0, 0.22))
    m.bone("crown", (0, 0, 0.98), "body")
    m.bone("flame", (0, 0, 1.1), "crown")
    m.bone("tip", (0.12, 0, 1.3), "crown")
    m.bone("hand.L", (0.02, 0.36, 0.56), "body")
    for n, x, y in (("foot", 0.18, 0.2), ("heel", -0.18, 0.2)):
        m.bone(n + ".L", (x, y, 0.2), "body")
        m.add(both(*toes((x, y, 0.2), 0.24, n + ".L", (0, 60) if x > 0 else (180, 120), False)))
    m.add(lathe([(0.12, 0.1), (0.17, 0.27), (0.32, 0.38), (0.5, 0.385), (0.7, 0.29), (0.86, 0.17), (1.0, 0.12), (1.06, 0.13)], 16, "husk", 45, "z"), bone="body")
    # Skins: broad scales that lap from below, open in front, where the light comes through.
    for z, r, n, l, w, st in ((0.17, 0.31, 6, 0.86, 0.46, 0), (0.14, 0.34, 6, 0.62, 0.42, 30), (0.1, 0.33, 6, 0.36, 0.3, 0)):
        for k in range(n):
            a = math.radians(360 * k / n + st)
            c, q = math.cos(a), math.sin(a)
            s = tuft((c * r, q * r, z), (c * 0.35, q * 0.35, 1), l, w, "cream" if (k + (st > 0)) % 2 else "husk", 56, (c, q, -0.35), 0.035, 0.55)
            m.add(s.set(lift=0.04 if st else -0.02), bone="body")
    for a in (-30, 30, 90, -90, 150, 210):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        seam = tube([(c * 0.36, q * 0.36, 0.24), (c * 0.435, q * 0.435, 0.42), (c * 0.40, q * 0.40, 0.62), (c * 0.29, q * 0.29, 0.8)], [0.0, 0.04, 0.036, 0.0], 5)
        m.add(seam.glow(HOT, SAP, (c * 0.45, q * 0.45, 0.48), 0.24), bone="body")
    m.add(team(whorl((0, 0, 1.0), (0, 0, 1), 5, 0.5, 0.36, 50, bend=38, start=36, r=0.09, thick=0.035)), bone="crown")
    m.add(whorl((0, 0, 0.98), (0, 0, 1), 5, 0.34, 0.24, 74, "leaf", bend=30, start=0, r=0.1), bone="crown")
    m.add(lathe([(-0.02, 0.07), (0.07, 0.115), (0.18, 0.075), (0.34, 0)], 7, axis="z").move(0, 0, 1.03).glow(HOT, SAP, (0, 0, 1.13), 0.2), bone="flame")
    for a, l, r in ((70, 0.36, "leaf_dark"), (112, 0.38, "leaf")):
        m.add(both(tuft((0.02 if a > 80 else 0.12, 0.34, 0.6), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0.55), l, 0.25, r, 60, (0, 0, 1), 0.035, 0.7).on("hand.L")))
    m.info["stride"] = 0.5

    def idle(t):
        b = wave(t)
        return {"body": dict(s=(1 + 0.012 * b, 1 + 0.012 * b, 1 - 0.015 * b)), "crown": dict(r=(3 * wave(t, 1, 0.2), 3 * b, 0)), "flame": dict(s=(1, 1, 1 + 0.12 * wave(t, 3))), "hand.L": (8 * wave(t, 1, 0.1), 0, 0), "hand.R": (-8 * wave(t, 1, 0.1), 0, 0)}

    def walk(t):
        d = {"body": dict(p=(0, 0, 0.05 * abs(wave(t))), r=(8 * wave(t), 7, 0)), "crown": (-7 * wave(t, 1, -0.1), 6 * wave(t, 2), 0), "flame": dict(s=1 + 0.08 * wave(t, 2)), "hand.L": (-10 + 14 * wave(t, 2), 0, 0), "hand.R": (10 - 14 * wave(t, 2), 0, 0)}
        for b, ph in (("foot.L", 0), ("heel.R", 0.0), ("foot.R", 0.5), ("heel.L", 0.5)):
            a, k = step(t, ph, 34, 0.05)
            d[b] = dict(r=(0, a, 0), p=(-0.003 * a, 0, k))
        return d

    def attack(t):   # a beam that goes on: it loops
        w = wave(t, 2)
        return {"body": dict(r=(0, 9 + w, 0)), "crown": dict(r=(0, 14, 0), s=1.06 + 0.03 * w), "flame": dict(s=1.35 + 0.2 * w), "hand.L": (28 + 4 * w, 0, 26), "hand.R": (-28 - 4 * w, 0, -26)}

    def death(t):
        k = curve(t, (0, 0), (0.5, 1), (0.64, 0.93), (1, 1))
        return {"root": dict(r=(-82 * k, 0, 0), p=(0, -0.1 * k, 0.32 * k)), "crown": dict(r=(-14 * k, 0, 0), s=1 - 0.2 * k), "flame": dict(s=1 - 0.95 * k), "hand.L": (-40 * k, 0, 0), "hand.R": (30 * k, 0, 0)}
    m.clip("idle", 2.8, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 0.7, attack, True, hit=0.0)
    m.clip("death", 0.9, death)
    m.build()


def glaive_fern():
    """A cloak of fronds that trails behind, a fiddlehead rolled over the brow, a crescent of amber held in front, crouched, lime green."""
    m = Model("glaive_fern", "plants")
    m.bone("hips", (-0.04, 0, 0.48))
    m.bone("chest", (0.0, 0, 0.62), "hips")
    m.bone("head", (0.12, 0, 0.92), "chest")
    m.bone("curl", (0.02, 0, 1.12), "head")
    m.bone("cloak", (-0.14, 0, 0.86), "chest")
    m.bone("trail", (-0.42, 0, 0.72), "cloak")
    m.bone("arm.L", (0.08, 0.2, 0.84), "chest")
    m.bone("blade", (0.44, 0, 0.62), "chest")
    m.bone("tip", (0.72, 0, 0.62), "chest")
    leg(m, "leg", (-0.02, 0.13, 0.5), (0.16, 0.2, 0.32), (-0.03, 0.2, 0.08), 0.11, 0.085, 0.06, "bark", "bark_dark", claws=(0.17, (-32, 32), True), up="hips")
    m.add(tube([(-0.05, 0, 0.42), (-0.02, 0, 0.58), (0.05, 0, 0.78), (0.09, 0, 0.94)], [(0.13, 0.11), (0.15, 0.13), (0.19, 0.15), (0.1, 0.1)], 9, "bark", ridge=(4, 0.08), twist=15), bone="chest")
    m.add(both(limb((0.08, 0.2, 0.84), (0.2, 0.34, 0.66), 0.07, 0.06, "bark", 6).on("arm.L"), limb((0.2, 0.34, 0.68), (0.4, 0.2, 0.62), 0.06, 0.06, "bark", 6).on("arm.L")))
    # Fronds: a long back, shorter sides, two over the shoulders in the team's colour.
    for a, l, w, z, r in ((180, 1.0, 0.42, 0.98, "fern"), (152, 0.92, 0.38, 0.96, "fern"), (208, 0.92, 0.38, 0.96, "fern"), (124, 0.74, 0.34, 0.94, "leaf_dark"), (236, 0.74, 0.34, 0.94, "leaf_dark")):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        f = frond((c * 0.08, q * 0.12, z), (c, q, 0.42), l, w, r, 78, 7)
        for p in f:
            p.on("trail" if p.v[:, 0].mean() < -0.5 else "cloak")
        m.add(f)
    for a in (82, 278):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tuft((0.04, q * 0.1, 0.98), (c, q, 0.3), 0.46, 0.34, "white", 62, (0, 0, 1), 0.035, 0.65).team(), bone="chest")
    m.add(tuft((0.0, 0, 1.0), (-1, 0, 0.5), 0.55, 0.3, "white", 58, (0, 0, 1), 0.035, 0.7).team(), bone="cloak")
    # Head and its curl.
    m.add(hull([(0.32, 0, 0.9), (0.34, 0, 1.0), (0.24, 0.1, 0.9), (0.27, 0.13, 1.02), (0.2, 0.1, 1.15), (0.26, 0, 1.17), (0.02, 0.12, 0.96), (0.0, 0.1, 1.12), (-0.02, 0, 1.18)], "fern", 0.02, both=True), bone="head")
    m.add(hull([(0.345, 0.03, 0.985), (0.34, 0.03, 0.94), (0.265, 0.135, 1.02), (0.265, 0.13, 0.96), (0.2, 0.05, 0.98)], bevel=0, both=True).glow(HOT, SAP, (0.36, 0, 0.97), 0.16), bone="head")
    ring = [(0.08, 0, 1.12), (-0.03, 0, 1.26)] + [(0.13 + 0.2 * (1 - i / 13) * math.sin(math.radians(-100 + 48 * i)), 0.0, 1.36 + 0.2 * (1 - i / 13) * math.cos(math.radians(-100 + 48 * i))) for i in range(10)]
    m.add(tube(ring, [0.1, 0.09] + [0.085 - 0.004 * i for i in range(10)], 7, "fern").set(lift=0.08).scale(1, 1.25, 1), bone="curl")
    # The glaive: a crescent, lying, so that it is seen from above.
    out = [(0.62 * math.cos(math.radians(a)), 0.5 * math.sin(math.radians(a))) for a in range(-105, 106, 21)]
    inn = [(-0.16 + 0.58 * math.cos(math.radians(a)), 0.43 * math.sin(math.radians(a))) for a in range(86, -87, -21)]
    shape = [(x * 0.62, y) for x, y in out] + [(x * 0.62, y) for x, y in inn]
    m.add(crescent(0.36, 0.5, 0.15, 0.035).glow("#ffe9a0", "#f08a10", (0.36, 0, 0), 0.42).move(0.36, 0, 0.64), bone="blade")
    m.add(crescent(0.31, 0.44, 0.07, 0.05).glow(HOT).move(0.36, 0, 0.64), bone="blade")
    m.info["stride"] = pace(0.5, 38)

    def idle(t):
        b = wave(t)
        return {"hips": dict(p=(0, 0, -0.012 * (1 + b))), "chest": (0, 2 * b, 0), "head": (0, -2 * b, 5 * wave(t, 1, 0.3)), "curl": (0, 5 * wave(t, 1, -0.2), 0), "cloak": (0, 3 * wave(t, 1, -0.2), 0), "trail": (0, 5 * wave(t, 1, -0.35), 3 * wave(t, 1, 0.1)),
                "blade": (0, 3 * b, 5 * wave(t, 1, 0.1)), "leg.L": (0, -2 * (1 + b), 0), "leg.R": (0, -2 * (1 + b), 0), "legk.L": (0, 3 * (1 + b), 0), "legk.R": (0, 3 * (1 + b), 0)}

    def walk(t):
        d = {"hips": dict(p=(0, 0, 0.05 * abs(wave(t, 1, 0.12)) - 0.03), r=(0, 14, 0)), "chest": (0, 6, 10 * wave(t, 1, 0.25)), "head": (0, -16, -9 * wave(t, 1, 0.25)), "curl": (0, -8 + 8 * wave(t, 2), 0), "cloak": (0, 4 + 6 * wave(t, 2, -0.1), 0), "trail": (0, 6 + 9 * wave(t, 2, -0.25), 6 * wave(t)), "blade": (0, -10, 12 * wave(t, 1, 0.25))}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 38, 66)
            d[f"leg.{s}"], d[f"legk.{s}"] = (0, a - 12, 0), (0, k, 0)
        return d

    def attack(t):   # turns, lets the glaive fly, and it is back
        turn = curve(t, (0, 0), (0.12, 40), (0.26, -34), (0.5, -14), (1, 0))
        far = curve(t, (0.18, 0), (0.28, 1), (0.6, 1), (0.75, 0))
        return {"chest": (0, curve(t, (0, 0), (0.12, -6), (0.26, 14), (1, 0)), turn), "head": (0, 0, -turn * 0.7), "cloak": (0, 0.2 * abs(turn), -turn * 0.5), "trail": (0, 0.3 * abs(turn), -turn * 0.4),
                "blade": dict(p=(0.35 * far, 0, 0), r=(0, 0, -360 * curve(t, (0.12, 0), (0.75, 1))), s=max(0.02, 1 - 1.4 * curve(t, (0.24, 0), (0.32, 1), (0.58, 1), (0.8, 0)))), "arm.L": (0, 0, -turn * 0.4), "arm.R": (0, 0, -turn * 0.4),
                "leg.L": (0, -14 * abs(turn) / 40, 0), "leg.R": (0, 14 * abs(turn) / 40, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.45, 1), (0.6, 0.93), (1, 1))
        return {"root": dict(r=(-14 * k, 72 * k, 0), p=(-0.2 * k, 0, 0.16 * k)), "chest": (0, 10 * k, 0), "head": (0, -20 * k, 20 * k), "cloak": (0, 4 * k, 0), "trail": (0, 26 * k, 0), "blade": dict(r=(0, -60 * k, 40 * k), p=(0, 0.2 * k, 0)), "leg.L": (0, 30 * k, 0), "leg.R": (0, 44 * k, 0), "arm.L": (0, -50 * k, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 1.0, attack, hit=0.25)
    m.clip("death", 0.9, death)
    fit(m, 0.96)
    m.build()


def crescent(front, half, wide, thick, n=9):
    """A moon lying flat, its points back: front is how far its middle reaches, half how far its points stand out."""
    out, inn = [], []
    for i in range(n + 1):
        a = -1 + 2 * i / n
        x, y = front * (1 - abs(a) ** 2.2), half * math.sin(a * math.pi / 2) ** 1 if abs(a) < 1 else half * a
        w = wide * (1 - abs(a) ** 1.8)
        out.append((x, y))
        if 0 < i < n:
            inn.append((x - w, y * (1 - 0.35 * w / wide * abs(a))))
    v, f = [], []
    k = len(out)
    pairs = [(out[0], out[0])] + list(zip(out[1:-1], inn)) + [(out[-1], out[-1])]
    for (ox, oy), (ix, iy) in pairs:
        mx, my = ox * 0.55 + ix * 0.45, oy * 0.55 + iy * 0.45
        tip = (ox, oy) == (ix, iy)
        z = 0 if tip else thick
        v += [(ox, oy, 0), (mx, my, z), (ix, iy, 0), (mx, my, -z)]
    for i in range(k - 1):
        a, b = 4 * i, 4 * i + 4
        for j in range(4):
            q = (j + 1) % 4
            f.append((a + j, b + j, b + q, a + q))
    p = Part(v, f, "sun", 20)
    bm = to_bm(p)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return from_bm(bm, "sun", 20)


def sporecaller():
    """A wide cap, dark as a plum, with the team's rim and pale spots; a pale stout stalk; two lamps on stalks; stubby roots; a light on top."""
    m = Model("sporecaller", "plants")
    m.bone("body", (0, 0, 0.2))
    m.bone("cap", (0, 0, 0.66), "body")
    m.bone("lamp.L", (0.12, 0.26, 0.62), "body")
    m.bone("tip", (0.2, 0, 1.12), "cap")
    m.bone("arm.L", (0.06, 0.2, 0.46), "body")
    m.bone("foot.L", (0.0, 0.12, 0.2), "body")
    m.add(both(*toes((0.0, 0.13, 0.18), 0.22, "foot.L", (-25, 35), True, "husk")))
    m.add(tube([(0, 0, 0.1), (0, 0, 0.2), (0.01, 0, 0.36), (0, 0, 0.56), (0, 0, 0.72)], [0.17, 0.225, 0.215, 0.17, 0.19], 12, "cream", ridge=(6, 0.06), smooth=50), bone="body")
    m.add(whorl((0, 0, 0.47), (0, 0, -1), 7, 0.25, 0.2, 28, "husk", 26, 25, 0.15), bone="body")   # a ragged collar
    m.add(both(limb((0.05, 0.18, 0.47), (0.22, 0.27, 0.34), 0.06, 0.05, "cream", 6).on("arm.L"), tube([(0.2, 0.26, 0.35), (0.29, 0.25, 0.36), (0.36, 0.21, 0.4)], [0.05, 0.04, 0], 5, "bone").on("arm.L")))
    m.add(hull([(0.2, 0.0, 0.5), (0.2, 0.09, 0.56), (0.18, 0.1, 0.61), (0.21, 0.02, 0.6), (0.24, 0, 0.555), (0.12, 0.05, 0.55)], bevel=0, both=True).glow(HOT, SAP, (0.25, 0, 0.56), 0.13), bone="body")
    # The cap: gills below, a rolled rim in the team's colour, spots that lie on it.
    n = 18
    cap = [(0.68, 0.42), (0.76, 0.5), (0.87, 0.45), (0.98, 0.33), (1.05, 0.18), (1.075, 0.0)]
    bump = lambda x, y, z: (x * (1 + 0.035 * math.sin(3 * math.atan2(y, x) + 1)), y * (1 + 0.035 * math.sin(3 * math.atan2(y, x) + 1)), z)
    m.add(lathe([(0.7, 0.4)] + cap[1:], n, "plum", 50, "z").warp(bump), bone="cap")
    m.add(lathe([(0.655, 0.40), (0.635, 0.49), (0.68, 0.545), (0.755, 0.53), (0.775, 0.48), (0.72, 0.42)], n, smooth=50, axis="z").warp(bump).team(), bone="cap")
    m.add(lathe([(0.6, 0.12), (0.655, 0.46), (0.7, 0.46)], n, "husk", 25, "z").warp(lambda x, y, z: (x, y, z)).set(lift=-0.05), bone="cap")
    rnd = random.Random(5)
    for a, r, s in ((20, 0.3, 0.1), (85, 0.36, 0.085), (140, 0.28, 0.105), (200, 0.37, 0.09), (255, 0.27, 0.1), (315, 0.37, 0.095), (52, 0.44, 0.05), (112, 0.45, 0.045), (170, 0.43, 0.05), (232, 0.44, 0.045), (285, 0.45, 0.05), (345, 0.44, 0.05)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        z = float(np.interp(r, [0.0, 0.18, 0.33, 0.45, 0.5], [1.075, 1.05, 0.98, 0.87, 0.78]))
        slope = float(np.interp(r, [0, 0.2, 0.36, 0.45], [0.1, 0.35, 0.95, 1.7]))
        m.add(lathe([(-0.03, s), (0.02, s * 0.92), (0.045, s * 0.5), (0.05, 0)], 7, "cream", 30).aim((c * slope, q * slope, 1)).move(c * r, q * r, z).set(lift=0.06), bone="cap")
    m.add(team(whorl((0, 0, 1.05), (0, 0, 1), 5, 0.17, 0.13, 52, bend=20, r=0.05)), bone="cap")
    m.add(lathe([(-0.02, 0.06), (0.05, 0.075), (0.14, 0)], 7, axis="z").move(0, 0, 1.08).glow(HOT, SAP, (0, 0, 1.18), 0.13), bone="cap")
    m.add(both(tube([(0.05, 0.16, 0.55), (0.14, 0.4, 0.58), (0.2, 0.56, 0.72), (0.23, 0.6, 0.86)], [0.045, 0.035, 0.028, 0.02], 6, "plum").on("lamp.L"), lathe([(-0.09, 0), (-0.03, 0.065), (0.04, 0.06), (0.1, 0)], 7, axis="z").move(0.24, 0.6, 0.92).glow(HOT, SAP, (0.24, 0.6, 0.94), 0.11).on("lamp.L")))
    m.info["stride"] = 0.34

    def idle(t):
        b = wave(t)
        return {"cap": dict(r=(2.5 * wave(t, 1, 0.25), 2.5 * b, 0), s=(1 + 0.02 * b, 1 + 0.02 * b, 1 - 0.03 * b)), "body": dict(s=(1, 1, 1 + 0.015 * b)), "lamp.L": (6 * wave(t, 1, 0.1), 5 * b, 0), "lamp.R": (-6 * wave(t, 1, 0.3), 5 * wave(t, 1, 0.4), 0), "arm.L": (0, 5 * b, 0), "arm.R": (0, 5 * wave(t, 1, 0.3), 0)}

    def walk(t):
        d = {"body": dict(p=(0, 0, 0.035 * abs(wave(t))), r=(9 * wave(t, 1, 0.02), 5, 5 * wave(t, 1, 0.25))), "cap": (-8 * wave(t, 1, -0.08), 5 * wave(t, 2, 0.1), 0), "lamp.L": (10 * wave(t, 2), 8 * wave(t), 0), "lamp.R": (-10 * wave(t, 2), -8 * wave(t), 0), "arm.L": (0, 18 * wave(t, 1, 0.25), 0), "arm.R": (0, -18 * wave(t, 1, 0.25), 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 28, 0.05)
            d["foot." + s] = dict(r=(0, a, 0), p=(0, 0, k))
        return d

    def attack(t):   # the cap draws in and puffs
        k = curve(t, (0, 0), (0.22, -1), (0.32, 1), (0.6, 0.2), (1, 0))
        return {"cap": dict(r=(0, 14 * max(0, k) - 6 * min(0, k) * -1, 0), s=(1 + 0.12 * k, 1 + 0.12 * k, 1 - 0.16 * k)), "body": (0, 7 * k, 0), "arm.L": (0, -60 * abs(k), 0), "arm.R": (0, -60 * abs(k), 0), "lamp.L": (0, -14 * k, 0), "lamp.R": (0, -14 * k, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (0.72, 0.94), (1, 1))
        return {"root": dict(r=(70 * k, -30 * k, 0), p=(0, 0.1 * k, 0.16 * k)), "cap": dict(r=(20 * k, 0, 0), s=(1 + 0.08 * k, 1 + 0.08 * k, 1 - 0.35 * k)), "lamp.L": (-40 * k, 0, 0), "lamp.R": (-30 * k, 0, 0)}
    m.clip("idle", 2.6, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 0.8, attack, hit=0.25)
    m.clip("death", 0.9, death)
    fit(m, 0.92)
    m.build()


def nightthorn():
    """Hooded and grey as night, a scythe of dark leaf far too big for it, a torn cloak, a scarf in the team's colour, one pale light for a face."""
    m = Model("nightthorn", "plants")
    m.bone("hips", (0, 0, 0.5))
    m.bone("chest", (0.02, 0, 0.66), "hips")
    m.bone("head", (0.1, 0, 0.98), "chest")
    m.bone("cloak", (-0.12, 0, 0.9), "chest")
    m.bone("scarf", (-0.14, 0.05, 0.96), "chest")
    m.bone("arm.L", (0.02, 0.18, 0.88), "chest")
    m.bone("blade", (0.18, -0.24, 0.74), "chest")
    m.bone("tip", (-0.1, -0.3, 1.8), "blade")
    leg(m, "leg", (0, 0.1, 0.52), (0.13, 0.13, 0.32), (-0.05, 0.14, 0.07), 0.085, 0.07, 0.05, "night", "night", claws=(0.15, (-28, 28), True), up="hips")
    m.add(tube([(0.0, 0, 0.44), (0.0, 0, 0.6), (0.05, 0, 0.8), (0.06, 0, 0.94)], [(0.12, 0.09), (0.11, 0.09), (0.18, 0.13), (0.12, 0.1)], 9, "night", ridge=(4, 0.08)), bone="chest")
    # Cloak: ragged strips of dead leaf.
    for a, l, w, z in ((180, 0.72, 0.3, 0.92), (150, 0.66, 0.27, 0.93), (210, 0.66, 0.27, 0.93), (122, 0.52, 0.24, 0.93), (238, 0.52, 0.24, 0.93)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tuft((c * 0.09, q * 0.13, z), (c, q, -0.5), l, w, "night", 28, (0, 0, 1), 0.03, 0.55), bone="cloak")
    for a, l in ((165, 0.44), (196, 0.44), (96, 0.3), (264, 0.3)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tuft((c * 0.06, q * 0.12, 0.97), (c, q, -0.15), l, 0.26, "plum", 50, (0, 0, 1), 0.03, 0.6), bone="cloak")
    # Scarf, blown back.
    m.add(tube([(0.17, 0.0, 0.95), (0.08, 0.13, 0.98), (-0.08, 0.12, 1.0), (-0.13, 0, 1.01), (-0.08, -0.12, 1.0), (0.08, -0.13, 0.98), (0.17, 0.0, 0.95)], [0.055] * 7, 6).team(), bone="chest")
    for y, l, s in ((0.06, 0.78, 16), (-0.02, 0.6, -8)):
        m.add(tuft((-0.1, y, 1.02), (-1, s / 60, 0.3), l, 0.2, "white", 46, (0, 0, 1), 0.03, 0.45).team(), bone="scarf")
    # Hood.
    m.add(hull([(0.26, 0, 1.24), (0.24, 0.1, 1.17), (0.24, 0.11, 1.03), (0.1, 0.16, 1.0), (0.05, 0.17, 1.16), (0.12, 0.1, 1.31), (-0.1, 0.12, 1.05), (-0.14, 0.08, 1.24), (-0.26, 0, 1.32), (0.05, 0, 1.38), (-0.12, 0, 1.0)], "night", 0.02, both=True).set(lift=0.06), bone="head")
    m.add(hull([(0.245, 0, 1.2), (0.25, 0.075, 1.15), (0.25, 0.08, 1.05), (0.25, 0, 1.0), (0.2, 0.05, 1.1)], "ink", 0, both=True), bone="head")
    m.add(hull([(0.262, 0.012, 1.1), (0.255, 0.075, 1.135), (0.255, 0.07, 1.105), (0.275, 0.03, 1.115), (0.22, 0.04, 1.11)], bevel=0).glow("#f2fffa", "#4fe8c0", (0.27, 0.03, 1.12), 0.07), bone="head")
    m.add(hull([(0.262, -0.012, 1.1), (0.255, -0.075, 1.135), (0.255, -0.07, 1.105), (0.275, -0.03, 1.115), (0.22, -0.04, 1.11)], bevel=0).glow("#f2fffa", "#4fe8c0", (0.27, -0.03, 1.12), 0.07), bone="head")
    m.add(both(limb((0.02, 0.17, 0.9), (0.06, 0.25, 0.72), 0.06, 0.05, "night", 6).on("arm.L"), limb((0.06, 0.25, 0.73), (0.18, 0.15, 0.7), 0.05, 0.05, "night", 6).on("arm.L")))
    # The scythe: a leaf wider than its bearer, carried over the shoulder.
    out = [(0.0, 0.05), (0.14, 0.16), (0.4, 0.25), (0.75, 0.25), (1.05, 0.13), (1.3, -0.16), (1.02, -0.08), (0.7, -0.05), (0.36, -0.09), (0.12, -0.1), (0.0, -0.05)]
    bl = slab(out, 0.05, "teal", 0.022, rim=0.8).set(noise=0.02)
    edge = slab([(0.12, -0.085), (0.36, -0.075), (0.7, -0.035), (1.02, -0.065), (1.3, -0.16), (1.03, -0.115), (0.7, -0.09), (0.36, -0.13), (0.12, -0.12)], 0.056, bevel=0).glow("#c8fff0", "#38e0b4", (0.7, 0, 0), 0.6)
    vein = slab([(0.06, 0.03), (0.42, 0.13), (0.78, 0.13), (1.0, 0.06), (0.78, 0.1), (0.42, 0.095)], 0.06, "teal", 0).set(lift=0.4)
    grip = tube([(-0.32, 0, 0.0), (-0.12, 0, 0.01), (0.1, 0, 0)], [0.028, 0.036, 0.05], 6, "bark_dark")
    for p in (bl, edge, vein, grip):
        m.add(p.rot("x", 62).rot("y", -58).rot("z", 158).move(0.18, -0.24, 0.72), bone="blade")
    m.info["stride"] = pace(0.52, 40)

    def idle(t):
        b = wave(t)
        return {"hips": dict(p=(0, 0, -0.01 * (1 + b))), "chest": (0, 2 * b, 0), "head": (0, 0, 7 * wave(t, 1, 0.2)), "cloak": (0, 4 * wave(t, 1, -0.2), 0), "scarf": (4 * wave(t, 2), 6 * wave(t, 1, -0.3), 7 * wave(t, 1, 0.1)), "blade": (0, 2 * b, 0), "leg.L": (0, -1.5 * (1 + b), 0), "leg.R": (0, -1.5 * (1 + b), 0), "legk.L": (0, 2.5 * (1 + b), 0), "legk.R": (0, 2.5 * (1 + b), 0)}

    def walk(t):
        d = {"hips": dict(p=(0, 0, 0.03 * abs(wave(t, 1, 0.12)) - 0.05), r=(0, 20, 0)), "chest": (0, 8, 7 * wave(t, 1, 0.25)), "head": (0, -20, -6 * wave(t, 1, 0.25)), "cloak": (0, 18 + 7 * wave(t, 2, -0.1), 0), "scarf": (6 * wave(t, 2), 14 + 8 * wave(t, 2, -0.2), 8 * wave(t)), "blade": (0, -6, 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 40, 70)
            d[f"leg.{s}"], d[f"legk.{s}"] = (0, a - 16, 0), (0, k, 0)
        return d

    def attack(t):   # one long reaping cut, over the shoulder and across
        a = curve(t, (0, 0), (0.14, -14), (0.28, 118), (0.5, 126), (0.8, 30), (1, 0))
        turn = curve(t, (0, 0), (0.14, -36), (0.3, 44), (0.52, 50), (0.85, 6), (1, 0))
        push = curve(t, (0, 0), (0.14, -0.06), (0.28, 0.2), (0.6, 0.14), (1, 0))
        k = max(0.0, push / 0.2)
        return {"hips": dict(p=(push, 0, -0.06 * k)), "chest": (0, 16 * k, turn), "head": (0, -8 * k, -turn * 0.7), "blade": (0, a, -10 * k), "cloak": (0, 22 * k, -turn * 0.5), "scarf": (0, 20 * k, -turn * 0.7), "arm.R": (0, -0.4 * a, 0), "arm.L": (0, -0.3 * a, 0),
                "leg.L": (0, -30 * k, 0), "legk.L": (0, 24 * k, 0), "leg.R": (0, 22 * k, 0)}

    def death(t):   # sinks into its own cloak
        k = curve(t, (0, 0), (0.7, 1), (1, 1))
        return {"hips": dict(p=(-0.05 * k, 0, -0.36 * k), r=(0, 34 * k, 0)), "chest": (0, 26 * k, 0), "head": (0, 16 * k, 0), "cloak": (0, -42 * k, 0), "scarf": (0, -46 * k, 0), "blade": dict(r=(0, -78 * k, 30 * k), p=(0, -0.1 * k, 0.05 * k)), "leg.L": (0, -96 * k, 0), "leg.R": (0, -60 * k, 0), "legk.L": (0, 120 * k, 0), "legk.R": (0, 110 * k, 0), "arm.L": (0, 40 * k, 0), "arm.R": (0, 40 * k, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.95, attack, hit=0.22)
    m.clip("death", 1.0, death)
    m.build()


def sun_reed():
    """Four reeds for legs as high as a tree, a burning sunflower for a head, a small woody body high up, roots with lamps below it, thorns and leaves on the back."""
    m = Model("sun_reed", "plants")
    H = 2.75
    m.bone("body", (0, 0, H))
    m.bone("neck", (0.42, 0, H + 0.12), "body")
    m.bone("head", (0.72, 0, H + 0.62), "neck")
    m.bone("tip", (1.0, 0, H + 0.7), "head")
    m.bone("petals", (0.74, 0, H + 0.64), "head")
    m.bone("lamps", (-0.05, 0, H - 0.2), "body")
    m.bone("tail", (-0.45, 0, H + 0.15), "body")
    for n, x, kx, fx in (("fore", 0.3, 0.62, 0.72), ("hind", -0.36, -0.66, -0.8)):
        s = 1 if x > 0 else -1
        hip, knee, foot = np.array((x, 0.26, H + 0.02)), np.array((kx, 0.74, 1.62)), np.array((fx, 0.98, 0.12))
        m.bone(n + ".L", hip, "body")
        m.bone(n + "k.L", knee, n + ".L")
        for a, b, r0, r1, bone, k in ((hip, knee, 0.13, 0.1, n + ".L", 4), (knee, foot, 0.1, 0.07, n + "k.L", 5)):
            path, rad = [], []   # a reed: joint after joint
            for i in range(k):
                for f, g in ((0.0, 1.28), (0.09, 0.95), (0.88, 0.88)):
                    u = (i + f) / k
                    path.append(a + (b - a) * u + np.array((0.06 * s, 0.05, 0)) * math.sin(math.pi * u))
                    rad.append((r0 + (r1 - r0) * u) * g)
            path.append(b), rad.append(r1)
            r = tube(path, rad, 7, "reed", smooth=40)
            m.add(both(r.on(bone)))
        m.add(both(*toes(foot, 0.32, n + "k.L", (-40, 0, 40), True, "reed", "bone"), tube([knee + (0, 0, -0.05), knee + (0.1 * s, 0.12, 0.05), knee + (0.14 * s, 0.2, 0.26)], [0.1, 0.07, 0], 5, "bone").on(n + "k.L"),
                   *[tuft(hip + (0.02 * s, 0.05, 0.12), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0.25), 0.62, 0.3, r, 70, (0, 0, 1), 0.04, 0.7).on(n + ".L") for a, r in ((90 - 40 * s, "leaf"), (90 + 14 * s, "leaf_dark"))]))
    m.add(tube([(-0.62, 0, H + 0.1), (-0.48, 0, H + 0.08), (-0.1, 0, H), (0.28, 0, H + 0.04), (0.48, 0, H + 0.16)], [(0.1, 0.1), (0.26, 0.2), (0.36, 0.28), (0.29, 0.24), (0.15, 0.15)], 12, "bark_dark", ridge=(5, 0.09), twist=14, smooth=45), bone="body")
    for x, y, l, r in ((-0.38, 0.0, 0.5, 0.09), (-0.12, 0.13, 0.44, 0.08), (-0.12, -0.13, 0.44, 0.08), (0.14, 0, 0.36, 0.07)):
        m.add(tube([(x, y, H + 0.2), (x - 0.06, y * 1.5, H + 0.26 + l * 0.5), (x - 0.22, y * 1.9, H + 0.26 + l)], [r, r * 0.7, 0], 6, "bone"), bone="body")
    for a, l in ((180, 0.75), (138, 0.66), (222, 0.66)):   # the team's leaves on the back
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tuft((-0.3 + c * 0.1, q * 0.14, H + 0.26), (c, q, 0.35), l, 0.42, "white", 50, (0, 0, 1), 0.045, 0.7).team(), bone="tail")
    m.add(both(tuft((0.1, 0.16, H + 0.25), (0.3, 1, 0.3), 0.55, 0.4, "white", 55, (0, 0, 1), 0.045, 0.7).team()), bone="body")
    for i, (x, y, l) in enumerate(((-0.25, 0.12, 0.62), (0.02, -0.14, 0.78), (0.2, 0.1, 0.5), (-0.1, 0.02, 0.4))):
        m.add(tube([(x, y, H - 0.14), (x + 0.03, y * 1.2, H - 0.14 - l * 0.5), (x - 0.02, y, H - 0.14 - l)], [0.06, 0.04, 0.025], 5, "bark_dark"), bone="lamps")
        if i < 3:
            m.add(lathe([(-0.12, 0), (-0.04, 0.085), (0.04, 0.08), (0.11, 0)], 7, axis="z").move(x - 0.02, y, H - 0.2 - l).glow(HOT, SAP, (x, y, H - 0.2 - l), 0.14), bone="lamps")
    # Neck and flower. It looks ahead and up, so that it shows from above.
    m.add(tube([(0.36, 0, H + 0.12), (0.5, 0, H + 0.24), (0.58, 0, H + 0.42), (0.68, 0, H + 0.62)], [0.16, 0.12, 0.105, 0.12], 8, "reed", smooth=45), bone="neck")
    m.add(both(tuft((0.5, 0.06, H + 0.26), (0.3, 1, 0.5), 0.4, 0.24, "leaf", 50)), bone="neck")
    ax, at = Vector((0.8, 0, 0.6)).normalized(), Vector((0.72, 0, H + 0.68))
    m.add(whorl(at - ax * 0.04, ax, 13, 0.62, 0.27, 84, "ember", -16, 0, 0.16, 0.035, 0.6), bone="petals")
    m.add(whorl(at + ax * 0.02, ax, 13, 0.5, 0.23, 72, "sun", -14, 14, 0.15, 0.035, 0.6), bone="petals")
    m.add(lathe([(-0.12, 0.06), (-0.1, 0.24), (0.04, 0.27), (0.1, 0.22), (0.08, 0.17), (0.0, 0.15)], 14, "bark_dark", 40).aim(ax).move(*at), bone="head")
    m.add(lathe([(0, 0.17), (0.09, 0.14), (0.13, 0)], 10).aim(ax).move(*(at + ax * 0.03)).glow(HOT, "#ff9a1c", at + ax * 0.14, 0.2), bone="head")
    m.info["stride"] = pace(2.7, 17, 0.55)

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.03 * b), r=(1.2 * wave(t, 1, 0.25), 0, 0)), "neck": (0, 3 * wave(t, 1, 0.1), 5 * wave(t, 1, 0.3)), "petals": dict(s=1 + 0.02 * wave(t, 2)), "lamps": (5 * wave(t, 1, 0.2), 5 * wave(t), 0), "tail": (0, 4 * wave(t, 1, -0.2), 0),
                **{f"{n}.{s}": (0, -0.7 * b, 0) for n in ("fore", "hind") for s in "LR"}, **{f"{n}k.{s}": (0, 1.2 * b, 0) for n in ("fore", "hind") for s in "LR"}}

    def walk(t):
        d = {"body": dict(p=(0, 0, 0.06 * wave(t, 2, 0.1) - 0.04), r=(2.5 * wave(t), 2 * wave(t, 2), 0)), "neck": (0, -4 * wave(t, 2, 0.1), 3 * wave(t)), "lamps": (6 * wave(t), 9 * wave(t, 2, -0.1), 0), "tail": (0, 6 * wave(t, 2, -0.2), 0)}
        for b, ph in (("fore.L", 0), ("hind.R", 0.08), ("fore.R", 0.5), ("hind.L", 0.58)):
            a, k = step(t, ph, 17, 1.0, 0.55)
            d[b] = (0, a - 9 * k, 0)
            d[b.replace(".", "k.")] = (0, 34 * k, 0)
        return d

    def attack(t):   # the beam sweeps from one side to the other
        up = curve(t, (0, 1), (0.35, 0.9), (0.7, 0), (1, 0))
        turn = curve(t, (0, -26), (0.32, 26), (0.75, 0), (1, 0))
        return {"neck": (0, 14 * up, turn), "head": (0, 10 * up, turn * 0.4), "petals": dict(s=1 + 0.16 * up), "body": dict(p=(-0.06 * up, 0, 0), r=(0, -2 * up, 0)), "lamps": (0, 8 * wave(t), 0), "tail": (0, -7 * up, 0)}

    def death(t):   # the reeds give way one after the other
        k = curve(t, (0, 0), (0.7, 1), (0.8, 0.96), (1, 1))
        e = curve(t, (0, 0), (0.4, 1))
        return {"body": dict(p=(0.35 * k, 0.1 * k, -2.42 * k), r=(16 * k, 16 * k, 10 * k)), "neck": (0, 34 * k, 0), "head": (0, 10 * k, 24 * k), "lamps": dict(s=1 - 0.8 * k), "petals": dict(s=1 - 0.12 * k),
                "fore.L": (66 * k, -40 * e, 0), "fore.R": (-60 * k, -30 * k, 0), "hind.L": (60 * k, 30 * k, 0), "hind.R": (-66 * k, 44 * e, 0),
                "forek.L": (0, -26 * k, 0), "forek.R": (0, -34 * k, 0), "hindk.L": (0, 20 * k, 0), "hindk.R": (0, 26 * k, 0)}
    m.clip("idle", 3.4, idle, True)
    m.clip("walk", 1.0, walk, True)
    m.clip("attack", 1.05, attack, hit=0.0)
    m.clip("death", 1.6, death)
    m.build()


def burstpod():
    """A round wooden husk, split open in front over a blazing white core, spines swept back, many short legs, a collar of the team's leaves."""
    m = Model("burstpod", "plants")
    C = Vector((0, 0, 0.72))
    m.bone("body", C)
    m.bone("core", (0.06, 0, 0.74), "body")
    m.bone("tip", (0.62, 0, 0.74), "body")
    m.bone("jaw.L", (-0.2, 0.2, 0.72), "body")
    m.bone("spines", (-0.3, 0, 0.9), "body")
    names = []
    for i, a in enumerate((28, 90, 152)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        n = f"leg{i}"
        m.bone(n + ".L", (0.3 * c, 0.34 * q, 0.46), "body")
        names.append(n)
        m.add(both(limb((0.3 * c, 0.32 * q, 0.5), (0.52 * c, 0.6 * q, 0.42), 0.1, 0.085, "bark_dark", 6, (0, 0, 0.06)).on(n + ".L"), limb((0.52 * c, 0.6 * q, 0.44), (0.56 * c, 0.66 * q, 0.1), 0.085, 0.055, "bark_dark", 6).on(n + ".L"),
                   tube([(0.56 * c, 0.66 * q, 0.13), (0.6 * c, 0.7 * q, 0.07), (0.66 * c, 0.76 * q, 0.0)], [0.055, 0.045, 0], 5, "bone").on(n + ".L")))
    # Two halves of a husk, thick, with a pale lining, that part from the core.
    R = 0.52
    def shell(u, v, r):
        """u from the slit (0) round the side to the back (1), v from below to the top."""
        gap = float(np.interp(math.degrees(v), [-68, -14, 14, 42, 66], [0.3, 0.5, 0.62, 0.95, 1.5]))
        a = gap + (math.pi - gap) * u
        return (C[0] + r * math.cos(a) * math.cos(v) * 1.04, C[1] + r * math.sin(a) * math.cos(v), C[2] + r * math.sin(v) * 0.98)
    us, vs = [0, 0.1, 0.28, 0.5, 0.74, 1.0], [math.radians(x) for x in (-68, -40, -14, 14, 36, 54, 66)]
    v, f = [], []
    for r in (R, R - 0.1):
        for b in vs:
            for u in us:
                rr = r * (1.05 if u == 0 and r == R else 1.0)
                v.append(shell(u, b, rr))
    nu, nv = len(us), len(vs)
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i
            f.append((a, a + 1, a + nu + 1, a + nu))
            b = a + nu * nv
            f.append((b, b + nu, b + nu + 1, b + 1))
    for j in range(nv - 1):
        a, b = j * nu, j * nu + nu * nv
        f.append((a, a + nu, b + nu, b))
    for i in range(nu - 1):
        a, b = i, i + nu * nv
        f.append((a, b, b + 1, a + 1))
        a, b = (nv - 1) * nu + i, (nv - 1) * nu + i + nu * nv
        f.append((a, a + 1, b + 1, b))
    half = Part(v, f, "bark", 40)
    def skin(p, n):
        d = (Vector(p) - C).length
        if d < R - 0.05:
            return ("cream", 0.1)
        return ("cream", 0.05) if d > R * 1.04 else "bark"
    half.paint = skin
    m.add(both(half.on("jaw.L")))
    rnd = random.Random(11)
    for a, z in ((75, 0.62), (75, 0.92), (108, 0.76), (140, 0.62), (140, 0.94), (118, 1.08)):   # lapped plates of bark on the halves
        k = math.sqrt(max(0.05, 1 - ((z - C[2]) / R) ** 2))
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        d = Vector((c * k, q * k, (z - C[2]) / R))
        pl = hull([(0, -0.17, -0.13), (0, 0.17, -0.13), (0, -0.14, 0.13), (0, 0.14, 0.13), (0.07, -0.1, -0.08), (0.07, 0.1, -0.08), (0.055, 0, 0.09), (0.03, 0, -0.2)], "bark", 0.018).aim(d).move(*(C + d * (R - 0.02)))
        m.add(both(pl.set(lift=rnd.uniform(-0.12, 0.06)).on("jaw.L")))
    # The core.
    m.add(lathe([(-0.4, 0), (-0.36, 0.2), (-0.2, 0.36), (0.02, 0.41), (0.22, 0.35), (0.37, 0.19), (0.42, 0)], 16).move(0.03, 0, 0.75).glow("#ffffff", "#0b86cc", (0.33, -0.08, 0.98), 0.44), bone="core")
    for a, e, l in ((180, 18, 0.52), (155, 40, 0.46), (205, 40, 0.46), (180, 64, 0.44), (150, 8, 0.42), (210, 8, 0.42), (128, 58, 0.36), (232, 58, 0.36)):
        d = Vector((math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))))
        p = C + d * 0.46
        m.add(tube([p, p + d * l * 0.55, p + d * l + Vector((-0.03, 0, 0.1))], [0.1, 0.065, 0], 6, "husk"), bone="spines")
    for a in (72, 112, 248, 288):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tuft((c * 0.12 - 0.12, q * 0.2, 1.16), (c, q, 0.1), 0.44, 0.34, "white", 62, (0, 0, 1), 0.035, 0.7).team(), bone="spines")
    m.info["stride"] = 0.62

    def legs(t, swing, lift):
        d = {}
        for i, n in enumerate(names):
            for s, ph in (("L", 0.0), ("R", 0.5)):
                a, k = step(t, ph + i * 0.5, swing, lift)
                d[f"{n}.{s}"] = dict(r=(0, a, 0), p=(0, 0, k))
        return d

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.012 * b)), "core": dict(s=1 + 0.05 * wave(t, 2)), "jaw.L": (0, 0, 2 + 2 * b), "jaw.R": (0, 0, -2 - 2 * b), "spines": (0, 2 * wave(t, 1, 0.3), 0)}

    def walk(t):
        return {**legs(t, 24, 0.07), "body": dict(p=(0, 0, 0.02 * wave(t, 2)), r=(3 * wave(t), 3, 0)), "core": dict(s=1 + 0.04 * wave(t, 2)), "spines": (0, 3 * wave(t, 2, 0.2), 0)}

    def attack(t):   # opens and lets the core go; it grows again
        o = curve(t, (0, 0), (0.25, 1), (0.6, 0.8), (1, 0))
        s = curve(t, (0, 1), (0.22, 1.3), (0.3, 0.05), (0.55, 0.05), (1, 1))
        k = curve(t, (0.2, 0), (0.3, 1), (0.6, 0))
        return {"jaw.L": (0, 0, 20 * o), "jaw.R": (0, 0, -20 * o), "core": dict(s=s, p=(0.3 * curve(t, (0.2, 0), (0.3, 1), (0.31, 0)), 0, 0)), "body": dict(p=(-0.1 * k, 0, -0.02 * k), r=(0, -10 * k, 0)), "spines": (0, -8 * k, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (1, 1))
        d = {"body": dict(p=(0, 0, -0.24 * k)), "jaw.L": dict(r=(-26 * k, 0, 46 * k), p=(0, 0.1 * k, 0)), "jaw.R": dict(r=(26 * k, 0, -46 * k), p=(0, -0.1 * k, 0)), "core": dict(s=curve(t, (0, 1), (0.25, 1.35), (0.4, 0.02))), "spines": (0, -20 * k, 0)}
        for i, n in enumerate(names):
            d[n + ".L"], d[n + ".R"] = (34 * k, 0, 0), (-34 * k, 0, 0)
        return d
    m.clip("idle", 2.2, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 1.2, attack, hit=0.28)
    m.clip("death", 1.0, death)
    m.build()


def elder_bloom():
    """An immense flower that looks up, three rings deep, on a stump with a furnace in it, two arms of root that end in claws, on a skirt of roots."""
    m = Model("elder_bloom", "plants")
    m.bone("body", (0, 0, 0.5))
    m.bone("bloom", (0.02, 0, 1.45), "body")
    m.bone("inner", (0.1, 0, 1.6), "bloom")
    m.bone("heart", (0.35, 0, 0.92), "body")
    m.bone("tip", (0.75, 0, 1.7), "bloom")
    m.bone("arm.L", (0.05, 0.52, 1.05), "body")
    m.bone("fore.L", (0.18, 0.88, 0.95), "arm.L")
    m.bone("skirt", (0, 0, 0.45), "body")
    # Roots it glides on.
    for i in range(9):
        a = math.radians(20 + 40 * i)
        c, q = math.cos(a), math.sin(a)
        w = 0.14 if i % 2 else -0.14
        r = 0.86 if i % 2 else 0.98
        t = [(0.22 * c, 0.22 * q, 0.6), (0.48 * c, 0.48 * q, 0.42), (0.74 * r * c - w * q, 0.74 * r * q + w * c, 0.16), (r * c - w * q * 0.6, r * q + w * c * 0.6, 0.02)]
        m.add(tube(t, [0.2, 0.17, 0.11, 0.0], 7, "night", ridge=(3, 0.1), smooth=45), bone="skirt")
    m.add(whorl((0, 0, 0.62), (0, 0, -1), 9, 0.42, 0.3, 42, "moss", 20, 12, 0.36), bone="skirt")
    # The stump and its furnace, a ring of grown wood round it.
    m.add(tube([(0, 0, 0.42), (0, 0, 0.62), (0.02, 0, 0.95), (0.0, 0, 1.22), (0.0, 0, 1.4)], [0.4, 0.46, 0.47, 0.36, 0.42], 14, "bark", ridge=(7, 0.06), twist=8, smooth=40), bone="body")
    ring = lathe([(-0.06, 0.16), (-0.04, 0.27), (0.05, 0.29), (0.12, 0.24), (0.1, 0.17)], 12, "bark").aim((1, 0, 0.25)).move(0.42, 0, 0.94).set(lift=0.12)
    m.add(ring, bone="body")
    m.add(lathe([(0, 0.2), (0.07, 0.17), (0.1, 0)], 10).aim((1, 0, 0.25)).move(0.42, 0, 0.94).glow(HOT, "#ff8a14", (0.55, 0, 0.99), 0.2), bone="heart")
    # Arms.
    m.add(both(rock((0.02, 0.54, 1.12), (0.24, 0.22, 0.24), 4, "bark", 0.03).on("arm.L"), limb((0.05, 0.54, 1.08), (0.16, 0.88, 0.92), 0.16, 0.12, "bark", 7).on("arm.L"), limb((0.16, 0.88, 0.95), (0.5, 0.9, 0.62), 0.13, 0.12, "bark_dark", 7, (0.05, 0.05, 0)).on("fore.L"),
               *[tube([(0.48, 0.9, 0.64), (0.62 + 0.03 * k, 0.9 + 0.1 * (k - 1), 0.52), (0.72 + 0.03 * k, 0.88 + 0.13 * (k - 1), 0.36)], [0.07, 0.055, 0], 5, "bone").on("fore.L") for k in range(3)],
               tube([(0.0, 0.62, 1.26), (-0.04, 0.78, 1.42), (0.0, 0.88, 1.6)], [0.07, 0.05, 0], 5, "bone").on("arm.L"), tuft((-0.05, 0.6, 1.22), (-0.3, 1, 0.1), 0.5, 0.32, "leaf_dark", 60, (0, 0, 1), 0.04, 0.7).on("arm.L")))
    # The bloom: dark petals outside, the team's in the middle, pale ones round the heart.
    ax, at = Vector((0.42, 0, 1)).normalized(), Vector((0.0, 0, 1.42))
    m.add(whorl(at - ax * 0.02, ax, 11, 0.98, 0.5, 80, "wine", 6, 0, 0.16, 0.05, 0.65), bone="bloom")
    m.add(team(whorl(at + ax * 0.06, ax, 11, 0.86, 0.46, 62, bend=6, start=16, r=0.14, thick=0.05, tip=0.65)), bone="bloom")
    m.add(whorl(at + ax * 0.12, ax, 8, 0.62, 0.36, 44, "wine", 4, 5, 0.12, 0.045, 0.65), bone="inner")
    m.add(whorl(at + ax * 0.16, ax, 10, 0.36, 0.13, 42, "sun", 18, 0, 0.1, 0.03, 0.6), bone="inner")
    m.add(lathe([(0.1, 0.19), (0.24, 0.19), (0.36, 0.11), (0.4, 0)], 10).aim(ax).move(*at).glow("#ffffff", SAP, at + ax * 0.42, 0.24), bone="inner")
    m.add(whorl(at - ax * 0.08, ax, 7, 0.55, 0.36, 104, "leaf_dark", 20, 8, 0.2, 0.04), bone="bloom")
    m.info["air"] = False

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.03 * b)), "bloom": dict(r=(2 * wave(t, 1, 0.2), 2 * b, 5 * wave(t, 1, 0.1)), s=1 + 0.015 * b), "inner": dict(r=(0, 0, -8 * wave(t, 1, 0.1)), s=1 + 0.03 * wave(t, 2)), "heart": dict(s=1 + 0.08 * wave(t, 3)), "arm.L": (5 * b, 4 * wave(t, 1, 0.2), 0), "arm.R": (-5 * b, 4 * wave(t, 1, 0.4), 0), "fore.L": (0, 5 * wave(t, 1, 0.1), 0), "fore.R": (0, 5 * wave(t, 1, 0.3), 0), "skirt": dict(r=(0, 0, 3 * b))}

    def walk(t):   # roots that writhe under a body that does not bob
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.03 * wave(t, 2)), r=(3 * b, 7, 0)), "bloom": dict(r=(-4 * wave(t, 1, -0.1), 6 + 2 * wave(t, 2), 0)), "inner": (0, 0, 4 * b), "heart": dict(s=1 + 0.08 * wave(t, 2)), "skirt": dict(r=(3 * wave(t, 2), -5 + 3 * wave(t, 2, 0.25), 11 * b), s=(1 + 0.05 * wave(t, 2), 1 + 0.05 * wave(t, 2, 0.5), 1)),
                "arm.L": (4 * b, 16 + 6 * wave(t, 1, 0.2), 0), "arm.R": (4 * b, 16 - 6 * wave(t, 1, 0.2), 0), "fore.L": (0, 12, 0), "fore.R": (0, 12, 0)}

    def attack(t):   # the arms gather, the bloom bursts forward
        k = curve(t, (0, 0), (0.18, -1), (0.32, 1), (0.6, 0.3), (1, 0))
        g = curve(t, (0, 0), (0.18, 1), (0.32, 0), (1, 0))
        return {"body": dict(p=(0.1 * k, 0, 0), r=(0, 9 * k, 0)), "bloom": dict(r=(0, 13 * k, 0), s=1 + 0.09 * k), "inner": dict(s=1 + 0.35 * g + 0.15 * max(0, k)), "heart": dict(s=1 + 0.3 * g), "arm.L": (0, -30 * k, 26 * k), "arm.R": (0, -30 * k, -26 * k), "fore.L": (0, -34 * k, 0), "fore.R": (0, -34 * k, 0)}

    def death(t):   # folds up and burns out
        k = curve(t, (0, 0), (0.75, 1), (1, 1))
        return {"body": dict(p=(0, 0, -0.32 * k), r=(0, 12 * k, 0)), "bloom": dict(r=(14 * k, 30 * k, 30 * k), p=(0.08 * k, 0, -0.2 * k), s=1 - 0.2 * k), "inner": dict(s=curve(t, (0, 1), (0.3, 1.5), (0.45, 0.1))), "heart": dict(s=1 - 0.95 * k), "arm.L": (-46 * k, 20 * k, 0), "arm.R": (46 * k, 30 * k, 0), "fore.L": (0, 40 * k, 0), "fore.R": (0, 30 * k, 0), "skirt": dict(r=(0, -12 * k, 20 * k), s=(1.1, 1.1, 1.0))}
    m.info.pop("air")
    m.clip("idle", 3.2, idle, True)
    m.clip("walk", 0.9, walk, True)
    m.clip("attack", 1.1, attack, hit=0.32)
    m.clip("death", 1.3, death)
    m.build()


def watchpod():
    """A lantern of a pod that hangs under a turning propeller of three leaves; set, it opens to a flower with one great eye of light."""
    m = Model("watchpod", "plants", ground=False)
    m.bone("body", (0, 0, 0.5))
    m.bone("rotor", (0, 0, 0.98), "body")
    m.bone("lamp", (0, 0, 0.6), "body")
    m.bone("tip", (0, 0, 0.4), "body")
    m.bone("roots", (0, 0, 0.3), "body")
    N = 6
    for i in range(N):
        a = math.radians(60 * i + 30)
        m.bone(f"petal{i}", (0.1 * math.cos(a), 0.1 * math.sin(a), 0.34), "body")
        m.bone(f"sepal{i}", (0.08 * math.cos(a + 0.52), 0.08 * math.sin(a + 0.52), 0.32), "body")
    m.bone("stem", (0, 0, 0.7), "body")
    m.add(tube([(0, 0, 0.72), (0.01, 0, 0.78), (0.015, 0, 0.88), (0, 0, 1.0)], [0.1, 0.06, 0.04, 0.05], 8, "bark_dark", ridge=(3, 0.1)), bone="stem")
    m.add(lathe([(0.96, 0), (0.97, 0.075), (1.03, 0.08), (1.08, 0.0)], 8, "bark", axis="z"), bone="rotor")
    for k in range(3):
        a = 120 * k + 15
        m.add(leaf(0.62, 0.34, "fern", 0.03, 22, 0.16, 7, 0.6).rot("x", 14).rot("y", -6).rot("z", a).move(0, 0, 1.0), bone="rotor")
        m.add(leaf(0.55, 0.05, "reed", 0.01, 21, 0.0, 6, 0.4).rot("x", 14).rot("y", -6).rot("z", a).move(0, 0, 1.012).set(lift=0.3), bone="rotor")
        m.add(leaf(0.22, 0.2, "white", 0.03, 10, 0.2, 3, 0.6).rot("x", 14).rot("y", -14).rot("z", a).move(0, 0, 1.045).team(), bone="rotor")
    # The light, and the petals that close round it.
    m.add(lathe([(0.38, 0), (0.41, 0.1), (0.47, 0.165), (0.55, 0.19), (0.63, 0.175), (0.7, 0.13), (0.76, 0.07), (0.78, 0)], 16, axis="z").glow("#ffffff", "#f58a08", (0.03, -0.14, 0.7), 0.17), bone="lamp")
    m.add(whorl((0, 0, 0.36), (0, 0, 1), 9, 0.2, 0.1, 86, "sun", 10, 10, 0.05, 0.02), bone="roots")
    for i in range(N):
        a = math.radians(60 * i + 30)
        c, q = math.cos(a), math.sin(a)
        p = tuft((c * 0.12, q * 0.12, 0.33), (c * 0.75, q * 0.75, 1), 0.5, 0.2, "husk", 58, (c, q, -0.6), 0.03, 0.6)
        m.add(p.team() if i % 2 else p, bone=f"petal{i}")
        a += 0.52
        c, q = math.cos(a), math.sin(a)
        m.add(tuft((c * 0.12, q * 0.12, 0.31), (c, q, 0.35), 0.24, 0.17, "leaf", -30, (0, 0, 1), 0.025, 0.7), bone=f"sepal{i}")
    m.add(lathe([(0.24, 0.03), (0.29, 0.1), (0.36, 0.12), (0.41, 0.1)], 9, "bark", axis="z"), bone="body")
    for x, y, l in ((0.03, 0.03, 0.18), (-0.04, 0.02, 0.13), (0.0, -0.04, 0.15)):
        m.add(tube([(x, y, 0.28), (x * 1.6, y * 1.6, 0.28 - l * 0.5), (x * 1.3, y, 0.28 - l)], [0.04, 0.03, 0.012], 5, "bark_dark"), bone="roots")
    m.add(lathe([(-0.05, 0), (0.0, 0.035), (0.05, 0)], 6, axis="z").move(0.04, 0.03, 0.09).glow(HOT, SAP, (0.04, 0.03, 0.09), 0.06), bone="roots")
    m.info["air"] = True

    def opened(k, sway=0.0):
        d = {}
        for i in range(N):
            a = math.radians(60 * i + 30)
            c, q = math.cos(a), math.sin(a)
            g = k * (100 if i % 2 else 84) + sway
            d[f"petal{i}"] = dict(r=axis_turn((-q, c, 0), g), s=1 + 0.35 * k)
            a += 0.52
            d[f"sepal{i}"] = dict(r=axis_turn((-math.sin(a), math.cos(a), 0), 14 * k), s=1 + 0.9 * k)
        return d

    def idle(t):
        b = wave(t)
        return {**opened(0.04 + 0.03 * b), "body": dict(p=(0, 0, 0.04 * b), r=(3 * wave(t, 1, 0.3), 3 * wave(t, 1, 0.1), 0)), "rotor": (0, 0, 360 * t), "lamp": dict(s=1 + 0.05 * wave(t, 2)), "roots": (6 * wave(t, 1, 0.2), 6 * b, 0)}

    def walk(t):
        return {**opened(0.02), "body": dict(p=(0, 0, 0.02 * wave(t)), r=(2 * wave(t), 16, 0)), "rotor": (0, 0, 360 * t), "roots": (0, 24 + 6 * wave(t, 1, 0.2), 0)}

    def attack(t):
        k = math.sin(math.pi * t)
        return {**opened(0.3 * k), "rotor": (0, 0, 360 * t), "lamp": dict(s=1 + 0.3 * k)}

    def seat(k):
        return {"rotor": dict(p=(0, 0, -0.62 * k), s=max(0.02, 1 - 1.15 * k)), "stem": dict(s=max(0.02, 1 - 1.15 * k)), "roots": dict(s=1 + 1.3 * k, p=(0, 0, 0.1 * k)), "lamp": dict(p=(0, 0, -0.1 * k), s=1 + 0.35 * k), "body": dict(p=(0, 0, -0.08 * k))}

    def setting(t):
        k = curve(t, (0, 0), (0.3, 0.05), (0.85, 1.05), (1, 1))
        d = {**opened(k), **seat(curve(t, (0, 0), (0.5, 1)))}
        d["rotor"]["r"] = (0, 0, 360 * curve(t, (0, 0), (0.5, 1)))
        return d

    def s_idle(t):
        d = {**opened(1.0, 3 * wave(t)), **seat(1.0)}
        d["lamp"]["s"] = 1.35 + 0.08 * wave(t, 2)
        d["body"]["r"] = (0, 0, 4 * wave(t))
        return d

    def death(t):
        k = t * t
        return {**opened(0.5 * k), "root": dict(p=(0, 0, -0.35 * k), r=(50 * k, -30 * k, 90 * k)), "rotor": dict(r=(0, 0, 250 * t), p=(0.1 * k, 0, 0.3 * k)), "lamp": dict(s=curve(t, (0, 1), (0.3, 1.4), (0.5, 0.05)))}
    m.clip("idle", 1.0, idle, True)
    m.clip("walk", 0.6, walk, True)
    m.clip("attack", 0.6, attack, hit=0.0)
    m.clip("set", 0.9, setting)
    m.clip("s_idle", 2.6, s_idle, True)
    m.clip("death", 0.9, death)
    m.build()


def axis_turn(axis, deg):
    """The turn about any axis, as the three angles a pose wants."""
    e = Matrix.Rotation(math.radians(deg), 3, Vector(axis)).to_euler("XYZ")
    return tuple(math.degrees(x) for x in e)


def seed_gate():
    """A tall pale husk of lapped scales with red tips, four long leaves above, a lamp on a curled root in front; set, it lies open round an egg of light."""
    m = Model("seed_gate", "plants", ground=False)
    m.bone("body", (0, 0, 0.7))
    m.bone("egg", (0, 0, 1.0), "body")
    m.bone("tip", (0, 0, 0.3), "body")
    m.bone("wing.L", (-0.05, 0.12, 1.62), "body")
    m.bone("vane.L", (-0.1, 0.1, 1.6), "body")
    m.bone("lamp", (0.62, 0, 0.42), "body")
    m.bone("roots", (0, 0, 0.42), "body")
    N = 6
    A = [math.radians(60 * i) for i in range(N)]
    for i, a in enumerate(A):
        m.bone(f"scale{i}", (0.18 * math.cos(a), 0.18 * math.sin(a), 0.5), "body")
    for i, a in enumerate(A):
        for da, z, r, l, w, bend in ((0, 0.52, 0.26, 1.2, 0.62, 52), (0.52, 0.48, 0.33, 0.8, 0.54, 48)):
            c, q = math.cos(a + da), math.sin(a + da)
            m.add([x.set(lift=0.2) for x in tipped(4, "cream", "wine", (c * r, q * r, z), (c * 0.5, q * 0.5, 1), l, w, bend, (c, q, -0.5), 0.045, 0.45)], bone=f"scale{i}")
    m.add(lathe([(0.36, 0.2), (0.5, 0.3), (0.62, 0.27), (0.6, 0.0)], 12, "bark", axis="z"), bone="body")
    m.add(lathe([(0.55, 0), (0.62, 0.15), (0.85, 0.255), (1.05, 0.25), (1.28, 0.15), (1.42, 0)], 14, axis="z").glow("#ffffff", "#14aede", (0.08, -0.14, 1.2), 0.36), bone="egg")
    m.add(both(tuft((0.0, 0.05, 1.5), (0.1, 1, 0.4), 0.3, 0.2, "leaf_dark", 60)), bone="body")
    m.add(whorl((0, 0, 0.52), (0, 0, 1), 8, 0.44, 0.3, 82, "leaf_dark", 34, 10, 0.24, 0.035), bone="body")
    m.add(team(whorl((0, 0, 0.56), (0, 0, 1), 8, 0.36, 0.26, 74, bend=30, start=32, r=0.26, thick=0.035)), bone="body")
    # Two bent stems behind the husk carry the leaves.
    m.add(both(tube([(-0.2, 0.12, 0.5), (-0.52, 0.3, 0.85), (-0.5, 0.28, 1.3), (-0.12, 0.12, 1.62)], [0.07, 0.065, 0.055, 0.06], 7, "bark")), bone="body")
    for n, a, l, w, up in (("wing", 86, 0.98, 0.4, 0.45), ("vane", 142, 0.92, 0.36, 0.6)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(both(*[x.on(n + ".L") for x in tipped(4, "leaf", "wine", (-0.12 + 0.05 * c, 0.1, 1.62), (c, q, up), l, w, 22, (0, 0, 1), 0.045, 0.55, rib="moss")]))
        m.add(both(tuft((-0.12 + 0.05 * c, 0.1, 1.665), (c, q, up), l * 0.46, w * 0.6, "white", 10, (0, 0, 1), 0.03, 0.6).team().on(n + ".L")))
    m.add(tube([(0.2, 0, 0.45), (0.42, 0, 0.3), (0.64, 0, 0.32), (0.74, 0, 0.5), (0.66, 0, 0.62), (0.58, 0, 0.58)], [0.07, 0.06, 0.05, 0.045, 0.035, 0.02], 6, "bark"), bone="lamp")
    m.add(lathe([(-0.11, 0), (-0.03, 0.085), (0.04, 0.08), (0.12, 0)], 7, axis="z").move(0.6, 0, 0.47).glow(HOT, SAP, (0.6, 0, 0.5), 0.13), bone="lamp")
    for x, y, l in ((0.08, 0.08, 0.26), (-0.12, 0.06, 0.2), (0.02, -0.12, 0.3), (-0.05, -0.02, 0.36)):
        m.add(tube([(x, y, 0.42), (x * 1.3, y * 1.3, 0.42 - l * 0.5), (x, y, 0.42 - l)], [0.06, 0.04, 0.0], 5, "bark_dark"), bone="roots")
    m.info["air"] = True

    def opened(k, sway=0.0):
        return {f"scale{i}": dict(r=axis_turn((-math.sin(a), math.cos(a), 0), 62 * k + sway)) for i, a in enumerate(A)}

    def flap(x):
        return {"wing.L": (-x, 0, 0), "wing.R": (x, 0, 0), "vane.L": (-x * 0.8, 0, 0), "vane.R": (x * 0.8, 0, 0)}

    def idle(t):
        b = wave(t)
        return {**opened(0.015 + 0.012 * b), **flap(7 * wave(t, 2)), "body": dict(p=(0, 0, 0.04 * b), r=(1.5 * wave(t, 1, 0.2), 1.5 * b, 0)), "egg": dict(s=0.8), "lamp": (0, 5 * wave(t, 1, 0.1), 0), "roots": (5 * wave(t, 1, 0.3), 5 * b, 0)}

    def walk(t):
        return {**opened(0.0), **flap(16 * wave(t)), "body": dict(p=(0, 0, 0.04 * wave(t, 1, 0.25)), r=(0, 14, 0)), "egg": dict(s=0.8), "lamp": (0, 14 + 5 * wave(t), 0), "roots": (0, 26 + 6 * wave(t, 1, 0.2), 0)}

    def attack(t):
        k = math.sin(math.pi * t)
        return {**opened(0.25 * k), **flap(10 * k), "egg": dict(s=0.8 + 0.2 * k)}

    def setting(t):
        k = curve(t, (0, 0), (0.75, 1.06), (1, 1))
        return {**opened(k), **flap(-12 * k), "egg": dict(s=0.8 + 0.3 * k), "body": dict(p=(0, 0, 0.0))}

    def s_idle(t):
        b = wave(t)
        return {**opened(1.0, 2 * b), **flap(-12 + 3 * wave(t, 1, 0.2)), "egg": dict(s=1.1 + 0.04 * wave(t, 2), r=(0, 0, 0)), "body": dict(p=(0, 0, 0.02 * b)), "lamp": (0, 4 * b, 0), "roots": (4 * wave(t, 1, 0.3), 4 * b, 0)}

    def death(t):
        k = t * t
        return {**opened(0.9 * k), **flap(-50 * k), "root": dict(p=(0, 0, -0.35 * k), r=(34 * k, -22 * k, 50 * k)), "egg": dict(s=curve(t, (0, 0.8), (0.3, 1.3), (0.5, 0.03))), "lamp": (0, 50 * k, 0)}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 0.9, walk, True)
    m.clip("attack", 0.8, attack, hit=0.0)
    m.clip("set", 1.2, setting)
    m.clip("s_idle", 3.2, s_idle, True)
    m.clip("death", 1.1, death)
    m.build()


def kite_bloom():
    """A bird of a flower: a long green beak, wings of orange petals swept back, one blue petal up, blue breast of dew, two streamers with tufts."""
    m = Model("kite_bloom", "plants", ground=False)
    H = 0.5
    m.bone("body", (0, 0, H))
    m.bone("beak", (0.42, 0, H + 0.03), "body")
    m.bone("tip", (1.22, 0, H), "beak")
    m.bone("wing.L", (0.12, 0.12, H + 0.04), "body")
    m.bone("wingk.L", (-0.1, 0.5, H + 0.08), "wing.L")
    m.bone("crest", (0.05, 0, H + 0.16), "body")
    m.bone("tail", (-0.5, 0, H), "body")
    m.bone("tailk", (-0.95, 0, H - 0.02), "tail")
    m.add(tube([(-0.62, 0, H), (-0.4, 0, H + 0.01), (-0.05, 0, H + 0.03), (0.28, 0, H + 0.05), (0.5, 0, H + 0.04)], [(0.05, 0.05), (0.13, 0.1), (0.19, 0.15), (0.16, 0.14), (0.11, 0.1)], 14, "leaf_dark", smooth=50), bone="body")
    beak = tube([(0.4, 0, H + 0.05), (0.62, 0, H + 0.07), (0.92, 0, H + 0.03), (1.24, 0, H - 0.03)], [(0.14, 0.12), (0.12, 0.1), (0.07, 0.06), 0], 8, "leaf", smooth=45)
    beak.paint = lambda p, n: ("sun", 0.05) if p[0] > 0.95 else ("wine", 0.1) if n.z < -0.3 else "leaf"
    m.add(beak, bone="beak")
    m.add(both(gem_of((0.52, 0.1, H + 0.11), 0.04)), bone="beak")
    m.add(lathe([(-0.14, 0), (-0.06, 0.1), (0.05, 0.11), (0.14, 0)], 9).aim((1, 0, -0.2)).move(0.2, 0, H + 0.2).glow("#ffffff", "#2a8cf0", (0.24, -0.03, H + 0.29), 0.17), bone="body")
    # Wings: long petals, each laid under the one before it; the inner one the team's.
    for a, l, w, x, y, r in ((104, 1.0, 0.3, 0.16, 0.1, "ember"), (118, 1.06, 0.3, 0.08, 0.1, "sun"), (131, 1.0, 0.28, 0.0, 0.1, "ember"), (144, 0.86, 0.26, -0.09, 0.09, "sun")):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        z = 0.09 - 0.022 * (a - 104) / 13
        rib = tuft((x, y, H + z + 0.014), (c, q, 0.2), l * 0.8, 0.045, "cream", 24, (0, 0, 1), 0.01, 0.4)
        for p in (tuft((x, y, H + z), (c, q, 0.2), l, w, r, 24, (0, 0, 1), 0.035, 0.6), rib):
            for s, k in ((".L", p), (".R", p.mirror())):
                m.add(k.on(lambda v, s=s: {"wing" + s: 1.0} if abs(v[1]) < 0.4 else {"wingk" + s: 1.0} if abs(v[1]) > 0.6 else {"wing" + s: 0.5, "wingk" + s: 0.5}))
    m.add(both(tuft((0.1, 0.07, H + 0.16), (math.cos(math.radians(122)), math.sin(math.radians(122)), 0.24), 0.62, 0.27, "white", 24, (0, 0, 1), 0.035, 0.65).team().on("wing.L")))
    # A crest of petals along the back.
    for i, (a, l, r) in enumerate(((52, 0.62, "azure"), (38, 0.6, "ember"), (24, 0.62, "sun"), (12, 0.6, "ember"))):
        m.add(tuft((0.06 - 0.1 * i, 0, H + 0.15), (-math.cos(math.radians(a)), 0, math.sin(math.radians(a))), l, 0.2, r, -14, (0.5, 0, 1), 0.035, 0.6), bone="crest")
    # Streamers.
    for y, l, r in ((0.12, 0.62, "azure"), (-0.12, 0.62, "wine")):
        s = 1 if y > 0 else -1
        m.add(tube([(-0.48, 0.3 * y, H), (-0.75, y, H + 0.02), (-0.97, 1.6 * y, H - 0.02)], [0.05, 0.035, 0.03], 5, r), bone="tail")
        m.add(tube([(-0.95, 1.55 * y, H - 0.02), (-1.15, 1.9 * y, H), (-1.33, 1.8 * y, H + 0.03)], [0.032, 0.028, 0.02], 5, r), bone="tailk")
        for d in (-0.6, 0.0, 0.6):
            m.add(tuft((-1.28, 1.8 * y, H + 0.03), (-1, d, 0.2), 0.32, 0.17, "white", 20, (0, 0, 1), 0.03, 0.6).team(), bone="tailk")
    for s in (1, -1):   # claws tucked under
        m.add(tube([(-0.1, 0.09 * s, H - 0.1), (-0.25, 0.11 * s, H - 0.2), (-0.42, 0.11 * s, H - 0.24)], [0.045, 0.035, 0], 5, "bone"), bone="body")
    m.add(tuft((0.1, 0, H - 0.1), (-1, 0, -0.18), 0.62, 0.3, "wine", -8, (0, 0, -1), 0.03, 0.6), bone="body")
    m.info["air"] = True

    def flap(w, k):
        return {"wing.L": (w, 0, 0), "wing.R": (-w, 0, 0), "wingk.L": (k, 0, 0), "wingk.R": (-k, 0, 0)}

    def idle(t):
        return {**flap(12 * wave(t), 12 * wave(t, 1, -0.15)), "body": dict(p=(0, 0, 0.04 * wave(t, 1, 0.45))), "beak": (0, 3 * wave(t, 1, 0.2), 0), "crest": (0, 4 * wave(t, 1, -0.2), 0), "tail": (0, 6 * wave(t, 1, -0.2), 5 * wave(t)), "tailk": (0, 9 * wave(t, 1, -0.35), 8 * wave(t, 1, -0.15))}

    def walk(t):
        w = wave(t)
        return {**flap(4 + 18 * w, 16 * wave(t, 1, -0.15)), "body": dict(p=(0, 0, -0.04 * w), r=(0, 5, 0)), "beak": (0, -4, 0), "crest": (0, 10 + 4 * wave(t, 1, -0.1), 0), "tail": (0, 5 * wave(t, 1, -0.2), 0), "tailk": (0, 10 * wave(t, 1, -0.4), 0)}

    def attack(t):   # twice, on the move
        k = abs(math.sin(2 * math.pi * t)) * (1 - 0.4 * t)
        return {**flap(-10 * k, -10 * k), "body": dict(p=(-0.05 * k, 0, 0), r=(0, -4 * k, 0)), "beak": dict(p=(-0.05 * k, 0, 0), r=(0, 5 * k, 0)), "crest": (0, 12 * k, 0), "tail": (0, 6 * wave(t), 0), "tailk": (0, 9 * wave(t, 1, -0.2), 0)}

    def death(t):
        k = t * t
        return {"root": dict(p=(0.3 * k, 0, -0.35 * k), r=(110 * k, 34 * k, 40 * k)), "wing.L": (50 * k, 0, 30 * k), "wing.R": (20 * k, 0, -40 * k), "wingk.L": (40 * k, 0, 0), "wingk.R": (30 * k, 0, 0), "tail": (0, -30 * k, 0), "tailk": (0, -40 * k, 0)}
    m.clip("idle", 1.6, idle, True)
    m.clip("walk", 0.6, walk, True)
    m.clip("attack", 0.7, attack, hit=0.0, hit2=0.3)
    m.clip("death", 0.9, death)
    fit(m, 0.94)
    m.build()


def snapvine():
    """A flytrap that flies: a head that is a trap with teeth, two traps for wings, green outside and red within, fringed with teeth, a long tail with a red bud."""
    m = Model("snapvine", "plants", ground=False)
    H = 0.5
    m.bone("body", (0, 0, H))
    m.bone("jaw", (0.4, 0, H), "body")
    m.bone("lid", (0.4, 0, H + 0.04), "body")
    m.bone("tip", (0.98, 0, H), "body")
    m.bone("wing.L", (0.1, 0.14, H + 0.03), "body")
    m.bone("wingk.L", (-0.05, 0.55, H + 0.08), "wing.L")
    m.bone("tail", (-0.45, 0, H), "body")
    m.bone("tailk", (-0.88, 0, H + 0.02), "tail")
    m.add(tube([(-0.6, 0, H), (-0.35, 0, H + 0.01), (0.0, 0, H + 0.03), (0.3, 0, H + 0.03), (0.46, 0, H)], [(0.07, 0.07), (0.15, 0.12), (0.22, 0.17), (0.19, 0.16), (0.16, 0.13)], 15, "moss", ridge=(5, 0.06), smooth=50), bone="body")
    # Head: two lobes like cupped hands.
    def lobe(up):
        s = 1 if up else -1
        v, f, n, k = [], [], 7, 4
        for side, r in ((0, 1.0), (1, 0.84)):
            for j in range(k + 1):
                e = math.radians(90 * j / k)
                for i in range(n + 1):
                    a = math.radians(-100 + 200 * i / n)
                    x, y = math.cos(a) * math.cos(e) * 0.33 * r, math.sin(a) * math.cos(e) * 0.3 * r
                    v.append((0.62 + x * (1 if x > 0 else 0.8), y, H + s * (0.02 + math.sin(e) * 0.25 * r)))
        w = n + 1
        for j in range(k):
            for i in range(n):
                a = j * w + i
                f.append((a, a + 1, a + w + 1, a + w))
                b = a + w * (k + 1)
                f.append((b, b + w, b + w + 1, b + 1))
        for i in range(n):
            b = w * (k + 1)
            f.append((i, b + i, b + i + 1, i + 1))
        for j in range(k):
            a, b = j * w, j * w + w * (k + 1)
            f.append((a, a + w, b + w, b))
            f.append((a + n, b + n, b + n + w, a + n + w))
        if not up:
            f = [q[::-1] for q in f]
        p = Part(v, f, "leaf", 50)
        C = np.array((0.62, 0, H))
        p.paint = lambda q, nn: ("wine", 0.22) if np.dot(np.array(nn), q - C) < 0 or abs(q[2] - H) < 0.03 else ("leaf" if up else "leaf_dark")
        return p
    m.add(lobe(True), bone="lid")
    m.add(lobe(False), bone="jaw")
    for i, a in enumerate((-78, -52, -26, 0, 26, 52, 78)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        b, up = ("lid", -1) if i % 2 else ("jaw", 1)
        p = np.array((0.62 + 0.3 * c, 0.275 * q, H + 0.015))
        m.add(tube([p, p + (0.07 * c, 0.07 * q, 0.05 * up), p + (0.15 * c, 0.13 * q, 0.17 * up)], [0.04, 0.032, 0], 5, "bone"), bone=b)
    m.add(both(gem_of((0.66, 0.17, H + 0.2), 0.05)), bone="lid")
    # Wings: a lobe each, red along the open edge, with teeth.
    L = [(0.24, 0.12), (0.2, 0.42), (0.04, 0.74), (-0.24, 1.0), (-0.52, 1.14), (-0.48, 0.96), (-0.42, 0.74), (-0.34, 0.5), (-0.28, 0.28), (-0.2, 0.1)]
    zed = lambda x, y: H + 0.05 + 0.14 * math.sin(min(1, abs(y) / 1.1) * math.pi * 0.62)
    v, f = [], []
    rows = [((0.24, 0.1), (-0.24, 0.1)), ((0.24, 0.3), (-0.33, 0.3)), ((0.17, 0.52), (-0.41, 0.52)), ((0.03, 0.74), (-0.48, 0.76)), ((-0.18, 0.95), (-0.55, 0.96)), ((-0.42, 1.08), (-0.62, 1.09)), ((-0.68, 1.16), (-0.68, 1.16))]
    cols = 5
    for lay in (0, 1):
        for a, b in rows:
            for i in range(cols):
                u = i / (cols - 1)
                x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
                z = zed(x, y) + 0.05 * math.sin(math.pi * u) - (0.05 * math.sin(math.pi * (0.12 + 0.76 * u)) + 0.012 if lay else 0)
                v.append((x, y, z))
    R = len(rows)
    for j in range(R - 1):
        for i in range(cols - 1):
            a = j * cols + i
            f.append((a, a + cols, a + cols + 1, a + 1)[::-1])
            b = a + R * cols
            f.append((b, b + 1, b + cols + 1, b + cols)[::-1])
        for i, flip in ((0, False), (cols - 1, True)):
            a, b = j * cols + i, j * cols + i + R * cols
            q = (a, b, b + cols, a + cols)
            f.append(q if flip else q[::-1])
    b = R * cols
    for i in range(cols - 1):
        f.append((i, i + 1, b + i + 1, b + i)[::-1])
    wing = Part(v, f, "leaf", 40)
    bm = to_bm(wing)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    wing = from_bm(bm, "leaf", 40)
    back = lambda y: float(np.interp(abs(y), [r[1][1] for r in rows], [r[1][0] for r in rows]))
    front = lambda y: float(np.interp(abs(y), [r[0][1] for r in rows], [r[0][0] for r in rows]))
    def skin(p, n):
        u = (front(p[1]) - p[0]) / max(0.02, front(p[1]) - back(p[1]))
        return ("wine", 0.2) if n.z < -0.2 or u > 0.68 else ("leaf", 0.05) if u < 0.45 else "leaf_dark"
    wing.paint = skin
    def bend(s):
        return lambda v: {"wing" + s: 1.0} if abs(v[1]) < 0.42 else {"wingk" + s: 1.0} if abs(v[1]) > 0.66 else {"wing" + s: 0.5, "wingk" + s: 0.5}
    m.add(wing.copy().on(bend(".L")), wing.mirror().on(bend(".R")))
    for y in (0.26, 0.42, 0.58, 0.74, 0.9, 1.04):
        x = back(y)
        t = tube([(x + 0.03, y, zed(x, y)), (x - 0.06, y + 0.015, zed(x, y) + 0.01), (x - 0.17, y + 0.03, zed(x, y) + 0.05)], [0.034, 0.027, 0], 5, "bone")
        m.add(t.copy().on(bend(".L")), t.mirror().on(bend(".R")))
    # The team's leaves lie over the shoulders.
    m.add(both(tuft((0.2, 0.05, H + 0.2), (-0.55, 1, 0.12), 0.58, 0.32, "white", 22, (0, 0, 1), 0.035, 0.65).team().on("wing.L")))
    m.add(tuft((0.14, 0, H + 0.21), (-1, 0, 0.12), 0.6, 0.28, "white", 26, (0, 0, 1), 0.035, 0.65).team(), bone="body")
    # Tail.
    m.add(tube([(-0.55, 0, H), (-0.75, 0.04, H + 0.03), (-0.9, 0.0, H + 0.02)], [0.075, 0.055, 0.045], 6, "leaf_dark"), bone="tail")
    m.add(tube([(-0.88, 0, H + 0.02), (-1.06, -0.05, H + 0.02), (-1.24, 0, H + 0.05)], [0.045, 0.04, 0.035], 6, "leaf_dark"), bone="tailk")
    m.add(whorl((-1.2, 0, H + 0.05), (-1, 0, 0.05), 5, 0.34, 0.2, 30, "wine", -34, 0, 0.03, 0.03, 0.6), bone="tailk")
    m.add(both(tuft((-0.62, 0.04, H + 0.02), (-0.8, 0.8, 0.1), 0.3, 0.13, "leaf", 20)), bone="tail")
    m.info["air"] = True

    def flap(w, k):
        return {"wing.L": (w, 0, 0), "wing.R": (-w, 0, 0), "wingk.L": (k, 0, 0), "wingk.R": (-k, 0, 0)}

    def mouth(k):
        return {"lid": (0, -30 * k, 0), "jaw": (0, 20 * k, 0)}

    def idle(t):
        return {**flap(9 * wave(t), 13 * wave(t, 1, -0.18)), **mouth(0.25 + 0.2 * wave(t, 1, 0.3)), "body": dict(p=(0, 0, 0.04 * wave(t, 1, 0.45)), r=(0, 2 * wave(t, 1, 0.1), 0)), "tail": (0, 5 * wave(t, 1, -0.2), 7 * wave(t)), "tailk": (0, 7 * wave(t, 1, -0.3), 12 * wave(t, 1, -0.2))}

    def walk(t):
        return {**flap(4 + 15 * wave(t), 20 * wave(t, 1, -0.18)), **mouth(0.1), "body": dict(p=(0, 0, -0.04 * wave(t)), r=(0, 5, 0)), "tail": (0, 6 * wave(t, 1, -0.25), 8 * wave(t)), "tailk": (0, 9 * wave(t, 1, -0.4), 14 * wave(t, 1, -0.2))}

    def attack(t):   # the trap stays open while the beam goes on: it loops
        w = wave(t, 2)
        return {**flap(12 + 3 * w, 8 + 3 * w), **mouth(1.0 + 0.08 * w), "body": dict(p=(-0.02 * w, 0, 0), r=(0, -4, 0)), "tail": (0, 10, 8 * wave(t)), "tailk": (0, 12, 12 * wave(t, 1, -0.2))}

    def death(t):
        k = t * t
        return {**flap(-60 * k, -50 * k), **mouth(1.2 * k), "root": dict(p=(0.2 * k, 0, -0.35 * k), r=(-80 * k, 30 * k, 50 * k)), "tail": (0, -40 * k, 30 * k), "tailk": (0, -40 * k, 40 * k)}
    m.clip("idle", 1.8, idle, True)
    m.clip("walk", 0.7, walk, True)
    m.clip("attack", 0.6, attack, True, hit=0.0)
    m.clip("death", 0.9, death)
    fit(m, 0.87)
    m.build()


def storm_lotus():
    """A bowl of a pale lotus as wide as a house, two great horns that close round it, a blue flame over a golden heart, roots that hang with sparks on them."""
    m = Model("storm_lotus", "plants", ground=False)
    H = 0.95
    m.bone("body", (0, 0, H))
    m.bone("outer", (0, 0, H - 0.1), "body")
    m.bone("inner", (0, 0, H), "body")
    m.bone("flame", (0.05, 0, H + 0.62), "body")
    m.bone("tip", (0.4, 0, H + 0.9), "body")
    m.bone("horn.L", (-0.45, 0.85, H - 0.05), "body")
    for i in range(5):
        a = math.radians(72 * i + 20)
        m.bone(f"root{i}", (0.34 * math.cos(a), 0.34 * math.sin(a), H - 0.32), "body")
    m.add(lathe([(-0.42, 0.0), (-0.36, 0.3), (-0.15, 0.62), (0.05, 0.7), (0.1, 0.5), (0.12, 0)], 16, "bark_pale", 45, "z").move(0, 0, H), bone="body")
    m.add([q for i in range(13) for q in petal_ring(i, 13, 0, (0, 0, H - 0.22), 0.42, 1.08, 0.66, 70, -34)], bone="outer")
    m.add([q for i in range(11) for q in petal_ring(i, 11, 14, (0, 0, H - 0.08), 0.36, 0.86, 0.56, 54, -30)], bone="outer")
    m.add(team(whorl((0, 0, H), (0, 0, 1), 9, 0.68, 0.44, 40, bend=-14, r=0.26, thick=0.045, tip=0.6)), bone="inner")
    m.add(whorl((0, 0, H + 0.1), (0, 0, 1), 12, 0.34, 0.1, 36, "sun", 20, 0, 0.12, 0.03, 0.5), bone="inner")
    m.add(lathe([(0.1, 0.24), (0.2, 0.24), (0.28, 0.12), (0.3, 0)], 12, axis="z").move(0, 0, H).glow(HOT, SAP, (0, 0, H + 0.32), 0.24), bone="inner")
    m.add(lathe([(-0.26, 0), (-0.18, 0.17), (-0.04, 0.25), (0.12, 0.2), (0.3, 0.09), (0.5, 0)], 12, axis="z").move(0.05, 0, H + 0.66).glow("#ffffff", "#1272e0", (0.07, -0.12, H + 0.72), 0.27), bone="flame")
    for a, r, z, s in ((0, 0.34, 0.86, 0.075), (130, 0.36, 0.62, 0.06), (245, 0.32, 1.02, 0.055)):
        p = (0.05 + r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), H + z)
        m.add(lathe([(-s, 0), (0, s * 0.8), (s, 0)], 6, axis="z").move(*p).glow("#ffffff", "#46b0ff", p, s * 1.2), bone="flame")
    horn = [(-0.55, 0.4, H - 0.3), (-0.62, 0.95, H - 0.2), (-0.28, 1.38, H + 0.1), (0.35, 1.46, H + 0.45), (0.85, 1.22, H + 0.75), (1.15, 0.8, H + 1.02), (1.22, 0.42, H + 1.12)]
    m.add(both(tube(horn, [0.2, 0.2, 0.19, 0.17, 0.13, 0.08, 0], 9, "bark_pale", ridge=(3, 0.1), twist=16, smooth=45).on("horn.L")))
    for i, u in ((1, (-0.35, 0.5, 0.35)), (2, (-0.2, 0.6, 0.5)), (4, (0.35, 0.45, 0.5))):
        p = np.array(horn[i])
        m.add(both(tube([p, p + np.array(u) * 0.35, p + np.array(u) * 0.75 + (0.05, 0, 0.1)], [0.1, 0.07, 0], 6, "bone").on("horn.L")))
    m.add(both(*[x.on("horn.L") for x in jewel((0.35, 1.45, H + 0.68), 0.2, 0.12, ("#0f4fb4", "#2a8cf0", "#9fe0ff"))]))
    for a, l in ((175, 0.75), (150, 0.62), (200, 0.6)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(both(*[x.on("horn.L") for x in tipped(4, "leaf_dark", "wine", (-0.45, 1.05, H + 0.1), (c, q, 0.1), l, 0.22, 48, thick=0.04)]))
    for i in range(5):
        a = math.radians(72 * i + 20)
        c, q = math.cos(a), math.sin(a)
        l = (0.62, 0.5, 0.56, 0.45, 0.58)[i]
        m.add(tube([(0.34 * c, 0.34 * q, H - 0.28), (0.44 * c, 0.44 * q, H - 0.34 - l * 0.45), (0.36 * c, 0.36 * q, H - 0.34 - l * 0.85)], [0.1, 0.065, 0.025], 6, "bark_dark"), bone=f"root{i}")
        p = (0.36 * c, 0.36 * q, H - 0.34 - l * 0.88)
        m.add(lathe([(-0.06, 0), (0, 0.05), (0.07, 0)], 6, axis="z").move(*p).glow("#ffffff", "#2a8cf0", p, 0.07), bone=f"root{i}")
    m.info["air"] = True

    def sway(t, back=0.0):
        return {f"root{i}": (6 * wave(t, 1, 0.2 * i), back + 6 * wave(t, 1, 0.3 * i), 0) for i in range(5)}

    def idle(t):
        b = wave(t)
        return {**sway(t), "body": dict(p=(0, 0, 0.05 * b), r=(1.2 * wave(t, 1, 0.3), 1.2 * wave(t, 1, 0.1), 0)), "outer": dict(s=1 + 0.02 * b), "inner": dict(r=(0, 0, 5 * wave(t, 1, 0.2)), s=1 + 0.03 * wave(t, 1, 0.3)), "flame": dict(p=(0, 0, 0.04 * wave(t, 2)), s=(1, 1, 1 + 0.1 * wave(t, 3))), "horn.L": (0, 2 * b, 2 * b), "horn.R": (0, 2 * b, -2 * b)}

    def walk(t):
        b = wave(t)
        return {**sway(t, 22), "body": dict(p=(0, 0, 0.04 * b), r=(1.5 * wave(t, 1, 0.25), 6, 0)), "outer": dict(s=1 + 0.015 * b), "flame": dict(p=(-0.05, 0, 0), r=(0, -12, 0), s=(1, 1, 1 + 0.1 * wave(t, 2))), "horn.L": (0, -2 + b, 0), "horn.R": (0, -2 + b, 0)}

    def attack(t):   # the horns close, the flame swells and is thrown
        g = curve(t, (0, 0), (0.3, 1), (0.38, -0.5), (0.7, 0))
        return {**sway(t), "flame": dict(p=(1.0 * curve(t, (0.3, 0), (0.38, 1), (0.385, 0)), 0, 0.12 * max(0, g)), s=max(0.03, curve(t, (0, 1), (0.3, 1.7), (0.38, 1.3), (0.4, 0.03), (0.55, 0.05), (1, 1)))), "inner": dict(s=1 + 0.12 * g), "outer": dict(s=1 - 0.05 * g), "horn.L": (0, -5 * g, -9 * g), "horn.R": (0, -5 * g, 9 * g), "body": dict(p=(-0.12 * max(0, -g * 2), 0, 0), r=(0, -5 * g, 0))}

    def death(t):
        k = t * t
        return {**sway(t, 30 * k), "root": dict(p=(0, 0, -0.6 * k), r=(22 * k, -16 * k, 30 * k)), "flame": dict(s=curve(t, (0, 1), (0.25, 1.9), (0.45, 0.02))), "horn.L": dict(r=(-50 * k, 0, 24 * k), p=(0, 0.4 * k, 0)), "horn.R": dict(r=(40 * k, 0, -30 * k), p=(0, -0.4 * k, 0)), "outer": dict(s=1 + 0.12 * k), "inner": dict(s=1 - 0.3 * k)}
    m.clip("idle", 3.6, idle, True)
    m.clip("walk", 1.8, walk, True)
    m.clip("attack", 1.6, attack, hit=0.6)
    m.clip("death", 1.4, death)
    m.build()


def petal_ring(i, n, start, at, r, l, w, open, bend):
    """One pale petal with a pink edge, of a ring of n."""
    a = math.radians(start + 360 * i / n)
    k, q = math.cos(math.radians(open)), math.sin(math.radians(open))
    o = Vector((math.cos(a), math.sin(a), 0))
    p = Vector(at) + o * r
    d, up = o * q + Vector((0, 0, k)), Vector((0, 0, q)) - o * k
    return [x.set(lift=0.2) for x in tipped(5, "lilac", "petal", p, d, l, w, bend, up, 0.05, 0.55, 6)]


def jewel(at, h, r, tones, n=6, up=(0, 0, 1), low=0.7):
    """A cut stone that shines: a flat colour for each face, dark on one side and white in front."""
    out = []
    ring = [(r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n), 0) for i in range(n)]
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)).normalized()
        k = mid.dot(Vector((0.5, -0.85, 0)))   # the camera looks from -y
        for tip, t in ((h, k * 0.5 + 0.62), (-h * low, k * 0.5 + 0.2)):
            f = [(0, 1, 2)] if tip > 0 else [(1, 0, 2)]
            c = tones[min(len(tones) - 1, max(0, int(t * len(tones))))]
            out.append(Part([a, b, (0, 0, tip)], f).glow(c).aim((1, 0, 0) if up == (0, 0, 1) else Vector(up).orthogonal(), up).move(*at))
    return out


def bee(at, s, yaw=0.0):
    """A drone of the Pollen Mother: a honey pod in stripes, two blue leaves for wings, a white sting in front."""
    b = lathe([(-0.24, 0), (-0.2, 0.08), (-0.1, 0.145), (0.02, 0.155), (0.12, 0.115), (0.17, 0.06), (0.19, 0)], 12, "sun", 45)
    hoops = [lathe([(x - 0.025, r * 0.97), (x - 0.015, r * 1.08), (x + 0.015, r * 1.08), (x + 0.025, r * 0.97)], 12, "bark_dark") for x, r in ((-0.13, 0.125), (-0.03, 0.155), (0.07, 0.14))]
    eye = lathe([(0.1, 0.1), (0.165, 0.075), (0.2, 0.0)], 9).glow(HOT, SAP, (0.2, -0.02, 0.03), 0.12)
    sting = tube([(0.16, 0, -0.03), (0.26, 0, -0.045), (0.36, 0, -0.03)], [0.04, 0.026, 0], 5, "bone")
    wings = both(tuft((-0.02, 0.05, 0.12), (-0.45, 1, 0.45), 0.36, 0.18, "azure", 24, (0, 0, 1), 0.02, 0.6), tuft((-0.08, 0.04, 0.12), (-1, 0.75, 0.4), 0.28, 0.14, "azure", 24, (0, 0, 1), 0.02, 0.6))
    back = [tuft((0.08, 0, 0.13), (-1, 0, 0.1), 0.26, 0.15, "white", 30, (0, 0, 1), 0.02, 0.6).team()]
    body = [b, *hoops, eye, sting, *back]
    for p in body + wings:
        p.scale(s).rot("z", yaw).move(*at)
    return body, wings


def pollen_drone():
    m = Model("pollen_drone", "plants", ground=False)
    m.bone("body", (0, 0, 0.25))
    m.bone("wing.L", (-0.03, 0.05, 0.36), "body")
    m.bone("tip", (0.36, 0, 0.22), "body")
    body, wings = bee((0, 0, 0.25), 1.0)
    m.add(body, bone="body")
    for i, p in enumerate(wings):
        m.add(p, bone="wing.R" if i % 2 else "wing.L")
    m.add(both(tube([(-0.02, 0.06, 0.13), (-0.05, 0.1, 0.08), (-0.12, 0.1, 0.05)], [0.02, 0.016, 0], 4, "bark_dark")), bone="body")
    m.info["air"] = True

    def buzz(t, n, x=0.0):
        a = 24 * wave(t, n)
        return {"wing.L": (a, 0, x), "wing.R": (-a, 0, -x)}
    m.clip("idle", 0.8, lambda t: {**buzz(t, 4), "body": dict(p=(0, 0, 0.03 * wave(t)), r=(4 * wave(t), 0, 0))}, True)
    m.clip("walk", 0.4, lambda t: {**buzz(t, 2, 12), "body": dict(p=(0, 0, 0.015 * wave(t)), r=(0, 18, 0))}, True)
    m.clip("attack", 0.4, lambda t: {**buzz(t, 2), "body": dict(p=(0.12 * curve(t, (0, 0), (0.3, 1), (1, 0)), 0, 0), r=(0, 20 * curve(t, (0, 0), (0.3, 1), (1, 0)), 0))}, hit=0.1)
    m.clip("death", 0.6, lambda t: {"root": dict(p=(0.1 * t, 0, -0.2 * t * t), r=(300 * t, 60 * t, 0)), "body": dict(s=1 - 0.6 * t * t), "wing.L": (60 * t, 0, 0), "wing.R": (30 * t, 0, 0)})
    m.build()


def pollen_mother():
    """One enormous sunflower that lies open to the sky, a disc of dark seeds round a pool of honey, three long leaves behind it, claws of root below, bees about it."""
    m = Model("pollen_mother", "plants", ground=False)
    C = Vector((0.32, 0, 1.02))
    ax = Vector((0.36, 0, 1)).normalized()
    m.bone("body", (0, 0, 0.85))
    m.bone("flower", C, "body")
    m.bone("honey", C, "flower")
    m.bone("tip", C + ax * 0.4, "flower")
    m.bone("leaf0", (-0.62, 0, 0.95), "body")
    m.bone("leaf1.L", (-0.5, 0.28, 0.92), "body")
    m.bone("roots", (-0.2, 0, 0.6), "body")
    m.bone("swarm", (0.25, 0, 1.2), "body")
    for i in range(3):
        a = math.radians(120 * i + 40)
        m.bone(f"bee{i}", (0.25 + 1.2 * math.cos(a), 1.2 * math.sin(a), 1.62), "swarm")
    put = lambda p: p.aim(ax).move(*C)
    # Petals in three rings; the team's lie innermost, round the seeds.
    m.add([q for i in range(17) for q in sun_petal(C - ax * 0.05, ax, 17, i, 0, 0.78, 0.42, 1.02, 86, "honey")], bone="flower")
    m.add([q for i in range(17) for q in sun_petal(C + ax * 0.02, ax, 17, i, 10.6, 0.74, 0.36, 0.86, 78, "sun")], bone="flower")
    m.add(team(whorl(C + ax * 0.1, ax, 15, 0.42, 0.26, 70, bend=16, start=4, r=0.6, thick=0.04, tip=0.55)), bone="flower")
    m.add(put(lathe([(-0.4, 0), (-0.34, 0.3), (-0.16, 0.62), (0.04, 0.72), (0.14, 0.68), (0.18, 0.56), (0.14, 0.4), (0.06, 0.34), (0.06, 0)], 20, "bark_dark", 40)), bone="flower")
    side = ax.orthogonal().normalized()
    other = ax.cross(side)
    for ring, n, s in ((0.64, 18, 0.05), (0.54, 16, 0.045), (0.44, 13, 0.04)):   # seeds
        for k in range(n):
            a = 2 * math.pi * (k + (0.5 if ring == 0.54 else 0)) / n
            p = C + (side * math.cos(a) + other * math.sin(a)) * ring + ax * (0.16 if ring < 0.6 else 0.13)
            m.add(lathe([(0.0, s), (0.06, 0)], 5, "husk" if k % 3 else "sun", 20).aim(ax).move(*p), bone="flower")
    m.add(put(lathe([(0.0, 0.36), (0.12, 0.33), (0.21, 0.2), (0.24, 0)], 16)).glow("#fff8c8", "#f29008", C + ax * 0.24 + Vector((0.05, -0.1, 0)), 0.28), bone="honey")
    # Behind: a green bud, and the leaves.
    m.add(rock((-0.5, 0, 0.86), (0.36, 0.36, 0.32), 3, "moss", 0.04), bone="body")
    m.add(tube([(-0.7, 0, 0.8), (-0.3, 0, 0.72), (0.2, 0, 0.75)], [0.2, 0.3, 0.34], 9, "leaf_dark", smooth=50), bone="body")
    m.add(tipped(7, "leaf", "leaf_dark", (-0.55, 0, 1.05), (-1, 0, 0.42), 1.55, 0.7, 34, thick=0.06, tip=0.6, n=8, rib="sun"), bone="leaf0")
    m.add(both(*[x.on("leaf1.L") for x in tipped(7, "leaf_dark", "leaf", (-0.45, 0.24, 0.98), (-0.86, 0.8, 0.36), 1.4, 0.62, 36, thick=0.06, tip=0.6, n=8, rib="sun")]))
    for d, b, l in (((-1, 0.0, 0.52), "leaf0", 0.8), ((-0.86, 0.8, 0.5), "leaf1.L", 0.66)):
        p = tuft((-0.5, 0.2 if d[1] else 0, 1.09), d, l, 0.42, "white", 30, (0, 0, 1), 0.04, 0.6).team().on(b)
        m.add(both(p) if d[1] else p)
    # Below: a fist of roots.
    for x, y, tx, ty, l in ((-0.35, 0.2, -0.65, 0.35, 0.5), (-0.35, -0.2, -0.65, -0.35, 0.5), (0.0, 0.26, 0.05, 0.5, 0.6), (0.0, -0.26, 0.05, -0.5, 0.6), (-0.15, 0, -0.25, 0, 0.66), (0.3, 0.1, 0.5, 0.22, 0.52), (0.3, -0.1, 0.5, -0.22, 0.52)):
        m.add(limb((x, y, 0.72), ((x + tx) / 2, (y + ty) / 2 * 1.2, 0.72 - l * 0.5), 0.12, 0.08, "bark", 6), tube([((x + tx) / 2, (y + ty) / 2 * 1.2, 0.72 - l * 0.45), (tx, ty, 0.72 - l * 0.8), (tx * 0.9, ty * 0.85, 0.72 - l)], [0.08, 0.055, 0], 6, "bark_dark"), bone="roots")
    for i in range(3):
        a = math.radians(120 * i + 40)
        body, wings = bee((0.25 + 1.2 * math.cos(a), 1.2 * math.sin(a), 1.62), 1.0, 120 * i + 130)
        m.add(body, wings, bone=f"bee{i}")
    m.info["air"] = True

    def swarm(t, turns=1):
        return {"swarm": (0, 0, 120 * t * turns), **{f"bee{i}": dict(p=(0, 0, 0.09 * wave(t, 1, i / 3))) for i in range(3)}}

    def idle(t):
        b = wave(t)
        return {**swarm(t, 3), "body": dict(p=(0, 0, 0.05 * b), r=(1.2 * wave(t, 1, 0.3), 1.2 * wave(t, 1, 0.1), 0)), "flower": dict(r=(0, 1.5 * b, 0), s=1 + 0.01 * b), "honey": dict(s=1 + 0.03 * wave(t, 2)), "leaf0": (0, 5 * wave(t, 1, -0.15), 0), "leaf1.L": (4 * wave(t, 1, -0.2), 4 * wave(t, 1, -0.2), 0), "leaf1.R": (-4 * wave(t, 1, -0.2), 4 * wave(t, 1, -0.2), 0), "roots": (3 * wave(t, 1, 0.2), 4 * b, 0)}

    def walk(t):
        b = wave(t)
        return {**swarm(t, 3), "body": dict(p=(0, 0, 0.04 * b), r=(0, 6, 0)), "leaf0": (0, -4 + 8 * wave(t, 1, -0.15), 0), "leaf1.L": (8 * b, 4 * b, 0), "leaf1.R": (-8 * b, 4 * b, 0), "roots": (0, 16 + 4 * b, 0)}

    def attack(t):   # the flower bows and lets its bees go
        k = curve(t, (0, 0), (0.25, 1), (1, 0))
        d = swarm(t, 1)
        for i in range(3):
            d[f"bee{i}"] = dict(p=(0, 0, 0.12 * k), s=1 + 0.1 * k)
        return {**d, "flower": dict(r=(0, 13 * k, 0), s=1 + 0.05 * k), "honey": dict(s=1 + 0.22 * k), "leaf0": (0, -12 * k, 0), "leaf1.L": (0, -8 * k, 0), "leaf1.R": (0, -8 * k, 0)}

    def death(t):
        k = t * t
        d = swarm(t, 2)
        for i in range(3):
            d[f"bee{i}"] = dict(p=(0, 0, 0.5 * k), s=max(0.02, 1 - 1.1 * k))
        return {**d, "root": dict(p=(0, 0, -0.55 * k), r=(-18 * k, 26 * k, 20 * k)), "flower": dict(r=(0, 20 * k, 0), s=1 - 0.12 * k), "honey": dict(s=1 - 0.9 * k), "leaf0": (0, -40 * k, 0), "leaf1.L": (30 * k, -30 * k, 0), "leaf1.R": (-30 * k, -30 * k, 0), "roots": (0, 20 * k, 0)}
    m.clip("idle", 6.0, idle, True)
    m.clip("walk", 3.0, walk, True)
    m.clip("attack", 1.1, attack, hit=0.25)
    m.clip("death", 1.5, death)
    m.build()


def sun_petal(at, axis, n, i, start, r, w, l, open, ramp):
    """A petal of a sunflower: broad, with a darker tip."""
    return whorl(at, axis, n, l, w, open, ramp, 14, start, r - 0.3, 0.045, 0.55)[i:i + 1]


def canopy_ark():
    """A ship grown from one root, with a whole tree for a sail: green crowns with blossoms, a golden antler with a sun in it on top, a door of light in the trunk, a crystal on the prow, lanterns under the keel."""
    m = Model("canopy_ark", "plants", ground=False)
    m.bone("hull", (0, 0, 0.9))
    m.bone("tree", (-0.15, 0, 1.2), "hull")
    m.bone("crown", (-0.15, 0, 2.3), "tree")
    m.bone("fore", (0.55, 0, 2.1), "tree")
    m.bone("aft", (-0.9, 0, 2.1), "tree")
    m.bone("side.L", (-0.15, 0.7, 2.0), "tree")
    m.bone("antler", (-0.15, 0, 2.95), "crown")
    m.bone("sun", (-0.15, 0, 3.05), "antler")
    m.bone("prow", (2.3, 0, 1.0), "hull")
    m.bone("tip", (2.62, 0, 1.02), "prow")
    m.bone("lamps.L", (0, 0.5, 0.62), "hull")
    m.bone("oars.L", (0, 0.62, 0.9), "hull")
    # Hull: one thick root, hollowed, planks lapped along it, a carved rail.
    keel = [(-2.3, 0, 1.18), (-1.95, 0, 0.98), (-1.4, 0, 0.84), (-0.6, 0, 0.76), (0.3, 0, 0.76), (1.1, 0, 0.84), (1.75, 0, 0.94), (2.3, 0, 1.0), (2.45, 0, 1.0)]
    rad = [(0.14, 0.14), (0.34, 0.24), (0.56, 0.32), (0.72, 0.37), (0.74, 0.37), (0.6, 0.33), (0.4, 0.27), (0.19, 0.18), (0.13, 0.13)]
    m.add(tube(keel, rad, 16, "bark", 2.5, ridge=(6, 0.035), smooth=40), bone="hull")
    for s in (1, -1):
        for dz, k, r, ramp_ in ((0.22, 1.0, 0.1, "husk"), (-0.02, 1.05, 0.07, "bark_dark")):
            path = [(x, s * (w * k), z + dz) for (x, _, z), (w, _) in list(zip(keel, rad))[1:8]]
            m.add(tube([(-2.2, 0, 1.2 + dz * 0.6)] + path, [r * 0.7] + [r] * 6 + [r * 0.7], 5, ramp_, smooth=50), bone="hull")
    m.add(slab([(x, w * 0.92) for (x, _, z), (w, _) in list(zip(keel, rad))[1:8]] + [(x, -w * 0.92) for (x, _, z), (w, _) in list(zip(keel, rad))[7:0:-1]], 0.06, "husk", 0, plane="xy").warp(lambda x, y, z: (x, y, z + 1.09 + 0.045 * x * x * 0.6)).set(lift=-0.05), bone="hull")
    for x, w in ((0.85, 0.58), (1.15, 0.5), (1.45, 0.42), (1.72, 0.34), (-1.62, 0.4), (-1.9, 0.27)):   # planks
        z = 1.125 + 0.027 * x * x
        m.add(box(0.045, w * 2, 0.035, "bark_dark", 0).move(x, 0, z), bone="hull")
    for x, w in ((1.0, 0.0), (1.42, 0.0)):
        z = 1.13 + 0.027 * x * x
        m.add(tuft((x + 0.2, 0, z + 0.05), (-1, 0, 0.02), 0.4, 0.4, "white", 4, (0, 0, 1), 0.03, 0.5, 4).team(), bone="hull")
    # The stern rolls up; the prow is a beak that holds a stone.
    m.add(tube([(-2.1, 0, 1.12), (-2.45, 0, 1.3), (-2.62, 0, 1.62), (-2.5, 0, 1.92), (-2.26, 0, 1.92), (-2.22, 0, 1.74)], [0.2, 0.17, 0.13, 0.1, 0.07, 0.03], 8, "bark", ridge=(3, 0.08), smooth=50), bone="hull")
    m.add(both(tube([(-1.95, 0.2, 1.1), (-2.25, 0.42, 1.25), (-2.4, 0.5, 1.55)], [0.12, 0.08, 0], 6, "bone")), bone="hull")
    for s in (1, -1):
        m.add(tube([(2.05, 0.14 * s, 1.02), (2.35, 0.26 * s, 1.06), (2.58, 0.2 * s, 1.05), (2.7, 0.08 * s, 1.03)], [0.13, 0.11, 0.07, 0.0], 7, "gold", smooth=45), bone="prow")
        m.add(tube([(1.7, 0.2 * s, 1.2), (1.85, 0.3 * s, 1.5), (1.72, 0.36 * s, 1.78)], [0.1, 0.07, 0.0], 6, "gold", smooth=45), bone="hull")
    m.add(tube([(2.1, 0, 1.12), (2.35, 0, 1.3), (2.55, 0, 1.24)], [0.1, 0.075, 0], 6, "gold", smooth=45), bone="prow")
    m.add(jewel((2.52, 0, 1.02), 0.26, 0.13, ("#0d6f9c", "#22b8dc", "#a8f6ff", "#ffffff")), bone="prow")
    for s in (1, -1):    # signs that shine along the side, and the team's leaves as shields
        for x, w in ((-1.15, 0.63), (0.02, 0.79), (1.2, 0.6)):
            m.add(hull([(x, s * w, 0.98), (x + 0.07, s * w, 0.87), (x, s * w, 0.72), (x - 0.07, s * w, 0.87), (x, s * (w - 0.08), 0.87)], bevel=0).glow("#e8ffff", "#28c8e0", (x, s * w, 0.88), 0.13), bone="hull")
        for x, w in ((-1.55, 0.56), (-0.58, 0.8), (0.62, 0.78), (1.65, 0.5)):
            m.add(tuft((x, s * (w - 0.06), 1.14), (0, s, 0.12), 0.52, 0.5, "white", 88, (0, 0, 1), 0.04, 0.55, 4).team(), bone="hull")
        for x in (-1.0, -0.1, 0.8):    # oars of leaf
            m.add(tube([(x, s * 0.6, 0.84), (x - 0.12, s * 0.95, 0.76)], [0.055, 0.035], 5, "bark_dark"), bone="oars.L" if s > 0 else "oars.R")
            m.add(tipped(2, "leaf_dark", "leaf", (x - 0.1, s * 0.9, 0.78), (-0.35, s, -0.1), 0.8, 0.27, 24, tip=0.5, thick=0.035, n=4), bone="oars.L" if s > 0 else "oars.R")
        for x, l in ((-1.3, 0.34), (-0.45, 0.46), (0.5, 0.42), (1.35, 0.3)):    # lanterns
            b = "lamps.L" if s > 0 else "lamps.R"
            m.add(tube([(x, s * 0.42, 0.6), (x, s * 0.44, 0.6 - l * 0.8)], [0.022, 0.018], 4, "bark_dark"), bone=b)
            m.add(lathe([(-0.12, 0), (-0.04, 0.09), (0.04, 0.085), (0.12, 0)], 6, axis="z").move(x, s * 0.44, 0.54 - l * 0.85).glow(HOT, SAP, (x, s * 0.5, 0.56 - l * 0.85), 0.13), bone=b)
    # The trunk, a house with a door of light on both sides and roots that clasp the deck.
    m.add(tube([(-0.15, 0, 1.0), (-0.15, 0, 1.25), (-0.12, 0, 1.6), (-0.15, 0, 1.95), (-0.15, 0, 2.3)], [0.52, 0.4, 0.34, 0.36, 0.5], 14, "bark_dark", ridge=(7, 0.08), twist=6, smooth=40), bone="tree")
    for a in (35, 145, 215, 325):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tube([(-0.15 + 0.34 * c, 0.34 * q, 1.3), (-0.15 + 0.62 * c, 0.5 * q, 1.18), (-0.15 + 0.95 * c, 0.6 * q, 1.12)], [0.13, 0.1, 0.03], 6, "bark_dark"), bone="tree")
    for s in (1, -1):
        arch = [(-0.17, 0), (-0.17, 0.3), (-0.09, 0.44), (0, 0.5), (0.09, 0.44), (0.17, 0.3), (0.17, 0)]
        m.add(slab([(x * 1.4 - 0.15, z * 1.14 + 1.13) for x, z in arch], 0.1, "husk", 0.02).move(0, 0.37 * s, 0).set(lift=0.1), bone="tree")
        m.add(slab([(x - 0.15, z + 1.15) for x, z in arch], 0.13, bevel=0).move(0, 0.375 * s, 0).glow(HOT, "#ffa522", (-0.15, 0.44 * s, 1.34), 0.32), bone="tree")
    for a, z in ((8, 1.75), (172, 1.75), (75, 1.9), (-75, 1.9)):   # boughs
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(tube([(-0.15 + 0.2 * c, 0.2 * q, z), (-0.15 + 0.55 * c, 0.5 * q, z + 0.2), (-0.15 + 0.85 * c, 0.7 * q, z + 0.4)], [0.17, 0.12, 0.08], 5, "bark_dark"), bone="tree")
    # Crowns.
    m.add(dome((-0.15, 0, 2.5), (0.95, 0.9, 0.5), 22, 0.6, ("leaf_dark", "leaf_dark", "leaf"), seed=4), bone="crown")
    m.add(dome((0.72, 0, 2.2), (0.62, 0.66, 0.36), 13, 0.5, ("leaf", "leaf_dark"), seed=7), bone="fore")
    m.add(dome((-1.08, 0, 2.2), (0.66, 0.68, 0.38), 13, 0.52, ("moss", "leaf_dark"), seed=9), bone="aft")
    m.add(both(*[p.on("side.L") for p in dome((-0.15, 0.95, 2.1), (0.74, 0.5, 0.36), 12, 0.52, ("leaf", "moss"), seed=12)]))
    for x, y, z, r, b in ((0.3, 0.42, 2.94, 0.25, "crown"), (0.42, -0.36, 2.92, 0.27, "crown"), (-0.72, 0.4, 2.9, 0.25, "crown"), (-0.66, -0.44, 2.9, 0.27, "crown"), (1.0, 0.1, 2.58, 0.26, "fore"), (0.1, -1.18, 2.42, 0.24, "side.R"), (-0.45, 1.2, 2.42, 0.24, "side.L"), ):
        cx, cz = {"crown": (-0.15, 2.4), "fore": (0.72, 2.1), "aft": (-1.08, 2.1)}.get(b, (-0.15, 2.0))
        m.add(flower((x, y, z), (x - cx, y * 0.7, z - cz + 0.3), r, count=5), bone=b)
    for x, y, l, b in ((0.75, -0.62, 0.5, "fore"), (1.1, 0.4, 0.42, "fore"), (-1.3, -0.55, 0.5, "aft"), (-0.55, -1.38, 0.42, "side.R"), (0.3, -1.36, 0.5, "side.R")):   # hanging vines
        m.add(tube([(x, y, 2.12), (x + 0.03, y, 2.12 - l * 0.5), (x, y, 2.12 - l)], [0.035, 0.03, 0.02], 4, "moss"), bone=b)
        m.add(lathe([(-0.07, 0), (0, 0.055), (0.07, 0)], 6, axis="z").move(x, y, 2.1 - l).glow("#ffffff", "#ffc04a", (x, y - 0.03, 2.12 - l), 0.08), bone=b)
    # The golden antler, spread flat enough to be a star from above.
    for i in range(7):
        a = 2 * math.pi * i / 7 + 0.2
        c, q = math.cos(a), math.sin(a)
        p = [np.array((-0.15 + r * c, r * q, z)) for r, z in ((0.1, 2.92), (0.34, 3.05), (0.56, 3.28), (0.62, 3.6))]
        m.add(tube(p, [0.08, 0.07, 0.052, 0], 5, "gold", smooth=45), bone="antler")
        side = np.array((-q, c, 0))
        for k, s in ((1, 1), (2, -1)):
            m.add(tube([p[k], p[k] + side * 0.13 * s + (0.08 * c, 0.08 * q, 0.1), p[k] + side * 0.16 * s + (0.12 * c, 0.12 * q, 0.28)], [0.05, 0.038, 0], 4, "gold", smooth=45), bone="antler")
    m.add(lathe([(-0.24, 0), (-0.2, 0.12), (-0.08, 0.22), (0.06, 0.23), (0.18, 0.14), (0.24, 0)], 14, axis="z").move(-0.15, 0, 3.14).glow(HOT, "#ff9a0c", (-0.15, -0.12, 3.3), 0.25), bone="sun")
    m.info["air"] = True

    def lean(t, x=0.0, k=1.0):
        return {"crown": (1.2 * k * wave(t, 1, 0.1), x + 1.2 * k * wave(t, 1, -0.1), 0), "fore": (2 * k * wave(t, 1, 0.3), x + 2 * k * wave(t, 1, 0.05), 0), "aft": (2 * k * wave(t, 1, 0.5), x + 2 * k * wave(t, 1, -0.25), 0), "side.L": (2.5 * k * wave(t, 1, 0.2), x, 0), "side.R": (-2.5 * k * wave(t, 1, 0.35), x, 0)}

    def row(t, k, turns=1):
        a, b = wave(t, turns), wave(t, turns, 0.25)
        return {"oars.L": (k * b, 0, 1.2 * k * a), "oars.R": (-k * b, 0, -1.2 * k * a)}

    def idle(t):
        b = wave(t)
        return {**lean(t), **row(t, 5), "hull": dict(p=(0, 0, 0.05 * b), r=(1.2 * wave(t, 1, 0.3), 0.8 * wave(t, 1, 0.1), 0)), "antler": (0, 0, 6 * wave(t, 1, 0.2)), "sun": dict(s=1 + 0.05 * wave(t, 3)), "lamps.L": (5 * wave(t, 1, 0.2), 4 * b, 0), "lamps.R": (5 * wave(t, 1, 0.35), 4 * b, 0), "prow": dict(s=1 + 0.03 * wave(t, 2))}

    def walk(t):
        return {**lean(t, -4, 1.4), **row(t, 13, 2), "hull": dict(p=(0, 0, 0.05 * wave(t)), r=(1.2 * wave(t, 1, 0.3), 2 + 1.2 * wave(t, 1, 0.1), 0)), "sun": dict(s=1 + 0.05 * wave(t, 2)), "lamps.L": (4 * wave(t), 14 + 4 * wave(t, 2), 0), "lamps.R": (4 * wave(t), 14 + 4 * wave(t, 2, 0.2), 0)}

    def attack(t):   # the sun in the antler flares, the stone answers
        k = curve(t, (0, 1), (0.25, 0.9), (0.7, 0), (1, 0))
        return {**lean(t, -3 * k), "sun": dict(s=1 + 0.5 * k), "antler": dict(r=(0, 0, 30 * curve(t, (0, 0), (0.5, 1), (1, 0))), s=1 + 0.08 * k), "prow": dict(s=1 + 0.18 * k), "hull": dict(p=(-0.05 * k, 0, 0), r=(0, -1.5 * k, 0)), **row(t, 5)}

    def death(t):   # breaks and sinks, the crown last
        k = t * t
        return {"hull": dict(p=(0, 0, -0.75 * k), r=(24 * k, 13 * k, 8 * k)), "tree": (10 * k, -14 * k, 0), "crown": dict(p=(0, 0, -0.2 * k), r=(8 * k, 0, 0)), "fore": dict(p=(0.4 * k, 0, -0.4 * k), r=(0, 40 * k, 0)), "aft": dict(p=(-0.4 * k, 0, -0.3 * k), r=(0, -40 * k, 0)), "side.L": dict(p=(0, 0.3 * k, -0.2 * k), r=(-40 * k, 0, 0)), "side.R": dict(p=(0, -0.3 * k, -0.3 * k), r=(40 * k, 0, 0)),
                "sun": dict(s=curve(t, (0, 1), (0.5, 1.5), (0.7, 0.05))), "prow": dict(r=(0, 34 * k, 0)), "oars.L": (40 * k, 0, 0), "oars.R": (-30 * k, 0, 0), "lamps.L": (20 * k, 0, 0), "lamps.R": (20 * k, 0, 0)}
    m.clip("idle", 4.5, idle, True)
    m.clip("walk", 2.4, walk, True)
    m.clip("attack", 1.2, attack, hit=0.0)
    m.clip("death", 2.0, death)
    m.build()
