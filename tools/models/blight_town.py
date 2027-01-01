"""What the missions are about: the Blight's own buildings and the Old Bell. Buildings look at -y here (+Z in Godot)."""
import math

from kit import *
from blight_units import ACID, AMBER, CORE, FIRE, HEX, HOT, PUS, RED, boil, eye, gash, horn, shard

RAMPS.update({
    "basalt": ["#121016", "#25222c", "#403b48", "#645e6c", "#9a93a0"],
    "plank": ["#24150f", "#472a1b", "#74482b", "#a06f42", "#d4a56a"],
    "egg": ["#4a4438", "#827864", "#bfb393", "#e2d8b8", "#fffbe6"],
    "marble": ["#4a4556", "#787285", "#aaa4b2", "#d2cdd6", "#f6f3f6"],
    "worm": ["#4a3436", "#86645c", "#c8a68e", "#ead2b4", "#fff4dc"],
})
LIN.update({k: np.array([lin(h) for h in v]) for k, v in RAMPS.items()})
TEAM["neutral"], SURFACE["neutral"] = "#9a9a9a", (0.5, 0.05)


def polar(a, r, z=0.0):
    return Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z))


def pole(m, at, h, bone, w=0.4, l=0.62, lean=(0, 0, 1), turn=0.0):
    """A crooked stake with a rag in the team's colour."""
    a, d = Vector(at), Vector(lean).normalized()
    top = a + d * h
    m.add(tube([a, a + d * h * 0.5 + Vector((0.03, 0.02, 0)), top + d * 0.12], [0.055, 0.045, 0.03], 5, "old_bone"), bone=bone)
    rag = slab([(-w / 2, 0), (w / 2, 0.02), (w * 0.58, -l * 0.7), (w * 0.2, -l * 0.55), (0, -l), (-w * 0.25, -l * 0.62), (-w * 0.55, -l * 0.85)], 0.035, bevel=0).rot("x", -16).rot("z", turn)
    m.add(tube([Vector((-w * 0.62, 0, 0)), Vector((w * 0.62, 0, 0))], [0.03, 0.03], 5, "old_bone").rot("z", turn).move(*(top - d * 0.02)), bone=bone)
    m.add(rag.move(*(top - d * 0.03 + Vector((0, 0, 0)))).team(), bone=bone)


def put_in(p, k):
    """Draws a part in toward the middle, so that all of it fits its plot."""
    p.scale(k, k, 1)
    if p.mat == "glow":
        old = p.flat_glow
        p.flat_glow = lambda q: old((q[0] / k, q[1] / k, q[2]))


def fit(m, k):
    for p in m.parts:
        put_in(p, k)
    m.bones = {n: ((x * k, y * k, z), up) for n, ((x, y, z), up) in m.bones.items()}


def facing(parts):
    """What looks at -y, with its image on the other side (x to -x), as `both` does for what looks at +x."""
    out = []
    for p in parts:
        q = p.copy().scale(-1, 1, 1)
        if p.bone.endswith(".L"):
            q.bone = p.bone[:-2] + ".R"
        if p.mat == "glow":
            q.flat_glow = lambda v, old=p.flat_glow: old((-v[0], v[1], v[2]))
        out += [p, q]
    return out


def tiles(m, bone, corners, rows, cols, ramp=None, holes=(), seed=1):
    """A roof's face laid with tiles: corners are its eave from left to right, then its top from left to right."""
    a, b, c, d = [Vector(p) for p in corners]
    n = (b - a).cross(c - a).normalized()
    rnd = random.Random(seed)
    m.add(hull([p - n * k for p in (a, b, c, d) for k in (0.02, 0.1)], "plank", 0).set(lift=-0.25), bone=bone)
    for r in range(rows):
        v0, v1 = r / rows, min(1.02, (r + 1.3) / rows)
        l0, r0, l1, r1 = a.lerp(c, v0), b.lerp(d, v0), a.lerp(c, v1), b.lerp(d, v1)
        k = max(1, round(cols * (r0 - l0).length / (b - a).length))
        off = 0.5 / k if r % 2 else 0.0
        for i in range(k + (1 if r % 2 else 0)):
            u0, u1 = max(0, i / k - off), min(1, (i + 1) / k - off)
            if (r, i) in holes or u1 - u0 < 0.02:
                continue
            g = 0.012
            low, top = n * rnd.uniform(0.055, 0.1), n * 0.015
            q = [l0.lerp(r0, u0 + g) + low, l0.lerp(r0, u1 - g) + low, l1.lerp(r1, u0 + g) + top, l1.lerp(r1, u1 - g) + top]
            down = (a - c).normalized() * rnd.uniform(-0.02, 0.05)
            q[0] += down
            q[1] += down
            p = Part([x[:] for x in q] + [(x - n * 0.06)[:] for x in q], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (0, 2, 6, 4), (1, 5, 7, 3)], ramp or "white", 20)
            p.set(lift=rnd.uniform(-0.12, 0.08), noise=0.03)
            m.add(p if ramp else p.team(), bone=bone)


def pane(at, w, h, n, boards=2, seed=1, hot=PUS, cold=ACID):
    """A window with sickly light behind boards."""
    rnd = random.Random(seed)
    turn = math.degrees(math.atan2(n[1], n[0])) + 90
    parts = [box(w + 0.12, 0.07, h + 0.12, "plank", 0.012).move(0, 0, -0.06).set(lift=-0.15), box(w, 0.1, h, bevel=0).glow(hot, cold, (*at[:2], at[2] + h / 2), w * 0.8)]
    parts += [box(w * 1.25, 0.05, 0.075, "plank", 0.01).rot("y", rnd.uniform(-24, 24)).move(0, -0.075, h * (0.25 + 0.5 * k)).set(lift=0.1) for k in range(boards)]
    return [p.rot("z", turn).move(*at) for p in parts]


def root_(path, r, bone="house"):
    """Violet growth creeping over a wall."""
    k = len(path)
    return tube(path, [r * (1 - 0.8 * i / (k - 1)) for i in range(k - 1)] + [0], 6, "violet", smooth=45).set(lift=0.05).on(bone)


def fall(more):
    """A house coming down: the walls sink, the roof slides off them."""
    def death(t):
        k = curve(t, (0, 0), (0.75, 1), (0.82, 0.97), (1, 1))
        s = curve(t, (0, 0), (0.15, 1), (0.3, 0.4), (1, 0)) * wave(t, 9)
        return {"house": dict(p=(0.03 * s, 0, -0.35 * k), s=(1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.55 * k), r=(1.2 * s, -4 * k, 0)), "roof": dict(r=(9 * k, -13 * k, 5 * k), p=(0.12 * k, -0.12 * k, -0.1 * k)), "grow": dict(s=max(0.05, curve(t, (0, 1), (0.3, 1.35), (0.7, 0.4)))),
                **{b: tuple(k * x for x in r) for b, r in more.items()}}
    return death


def gear(r, teeth, thick, ramp="brass", hole=0.3):
    """A toothed wheel or a saw in x and z."""
    o = []
    for k in range(teeth):
        for d, q in ((0, 0.8), (0.3, 1.0), (0.55, 1.0), (0.8, 0.8)):
            a = 2 * math.pi * (k + d) / teeth
            o.append((r * q * math.cos(a), r * q * math.sin(a)))
    return slab(o, thick, ramp, 0.012)


def last_bell():
    m = Model("last_bell", "neutral")
    m.bone("stone", (0, 0, 0))
    m.bone("yoke", (0, 0, 3.55), "stone")
    m.bone("bell", (0, 0, 3.5), "yoke")
    m.bone("clapper", (0, 0, 2.6), "bell")
    m.bone("ring", (0, 0, 1.6))
    m.bone("pennant.L", (0, 1.62, 2.55), "stone")
    # Steps, eight-sided, with a rim of gold let in.
    for z, h, r, l in ((0, 0.2, 2.62, -0.12), (0.18, 0.2, 2.25, -0.04), (0.36, 0.18, 1.86, 0.04)):
        m.add(lathe([(z, r), (z + h, r * 0.985), (z + h, 0)], 8, "marble", 25, "z", 0.5).bevel(0.035).set(lift=l), bone="stone")
    for z, r in ((0.2, 2.42), (0.38, 2.05)):
        m.add(lathe([(z - 0.02, r - 0.05), (z + 0.015, r - 0.05), (z + 0.015, r + 0.03), (z - 0.02, r + 0.03)], 8, "gold", 25, "z", 0.5), bone="stone")
    m.add(lathe([(0.53, 1.3), (0.555, 1.3), (0.555, 1.16), (0.53, 1.16)], 24, "gold", 25, "z"), bone="stone")
    for k in range(8):   # a star in the floor that answers the bell
        a = 45 * k
        s = 1.08 if k % 2 == 0 else 0.7
        m.add(Part([polar(a, s, 0.56)[:], polar(a + 14, 0.34, 0.56)[:], polar(a, 0.2, 0.56)[:], polar(a - 14, 0.34, 0.56)[:]], [(0, 1, 2, 3)]).glow("#e8ffff", "#58cfe0", (0, 0, 0.56), 1.0), bone="stone")
    # Pillars.
    for q in (1, -1):
        x = 1.62 * q
        shaft = [box(0.92, 0.92, 0.24, "gold", 0.05).move(x, 0, 0.5), box(0.74, 0.74, 0.16, "marble", 0.04).move(x, 0, 0.72),
                 tube([(x, 0, 0.8), (x, 0, 2.0), (x, 0, 3.1)], [0.33, 0.31, 0.29], 8, "marble", 6, up=(0, 1, 0), smooth=25).rot("z", 0, (x, 0, 0)),
                 box(0.76, 0.76, 0.2, "gold", 0.045).move(x, 0, 1.9), box(0.72, 0.72, 0.13, "marble", 0.035).move(x, 0, 3.02), box(0.82, 0.82, 0.14, "gold", 0.04).move(x, 0, 3.13)]
        m.add(*shaft, bone="stone")
        for s in (1, -1):
            m.add(gem_((x, s * 0.38, 2.0), 0.1, (0, s, 0)), bone="stone")
        m.add(tube([(x + 0.1 * q, 0, 3.2), (x + 0.36 * q, 0, 3.42), (x + 0.5 * q, 0, 3.75), (x + 0.42 * q, 0, 4.2)], [(0.2, 0.15), (0.19, 0.13), (0.13, 0.1), 0], 6, "gold", up=(0, 1, 0), smooth=30), bone="yoke")
        m.add(tube([(x, 0, 3.24), (1.25 * q, 0, 3.72), (0.7 * q, 0, 3.98), (0.18 * q, 0, 4.0)], [(0.2, 0.17), (0.2, 0.16), (0.18, 0.14), (0.15, 0.11)], 6, "gold", up=(0, 1, 0), smooth=30).bevel(0.015, 40), bone="yoke")
    m.add(hull([(0.32, 0.0, 4.02), (0.0, 0.2, 4.0), (0.0, 0.0, 4.5), (0.0, 0.0, 3.72), (0.16, 0.16, 4.16), (0.2, 0.12, 3.86)], "gold", 0.02, both=True), hull([(-0.32, 0.0, 4.02), (0.0, 0.2, 4.0), (0.0, 0.0, 4.5), (0.0, 0.0, 3.72), (-0.16, 0.16, 4.16), (-0.2, 0.12, 3.86)], "gold", 0.02, both=True), bone="yoke")
    # The bell: white, with bands of gold and lights in it.
    body = lathe([(1.36, 1.0), (1.5, 0.97), (1.8, 0.8), (2.3, 0.68), (2.95, 0.6), (3.2, 0.44), (3.3, 0.2), (3.3, 0.0)], 16, "marble", 35, "z").set(lift=0.17, noise=0.02)
    lip = lathe([(1.22, 1.02), (1.2, 1.2), (1.3, 1.24), (1.5, 1.05), (1.58, 0.9), (1.4, 0.8), (1.25, 0.86)], 16, "gold", 25, "z").bevel(0.012, 45)
    m.add(body, lip, bone="bell")
    m.add(lathe([(1.4, 0.9), (1.9, 0.62), (2.7, 0.48)], 14, "ink", 60, "z"), bone="bell")
    for z, r in ((2.86, 0.64), (2.98, 0.62)):
        m.add(lathe([(z - 0.045, r - 0.05), (z - 0.03, r + 0.02), (z + 0.03, r + 0.01), (z + 0.045, r - 0.06)], 16, "gold", 25, "z"), bone="bell")
    m.add(lathe([(3.24, 0.3), (3.34, 0.32), (3.42, 0.22), (3.6, 0.13)], 8, "gold", 25, "z"), bone="bell")
    for k in range(8):
        a = 45 * k + 22.5
        c = (("#f4ffff", "#48d4e4"), ("#fff2ff", "#f07ad8"))[k % 2]
        p = hull([(0.05, 0, -0.17), (0.05, 0.085, 0), (0.05, -0.085, 0), (0.05, 0, 0.17), (-0.05, 0, 0)], bevel=0)
        q = polar(a, 0.735, 2.12)
        m.add(p.rot("y", -13).rot("z", a).move(*q).glow(*c, q[:], 0.16), bone="bell")
    m.add(tube([(0, 0, 2.7), (0, 0, 1.3)], [0.05, 0.06], 6, "gold"), bone="clapper")
    m.add(rock((0, 0, 0.98), (0.27, 0.27, 0.27), 5, bevel=0, n=22).set(noise=0), bone="clapper")
    ball = m.parts[-1]
    ball.glow("#ffffff", "#ffffff").flat_glow = lambda q: lin("#5fe0ea") * (1 - k_(q)) + lin("#ff86dc") * k_(q)
    m.add(lathe([(1.2, 0.2), (1.24, 0.29), (1.32, 0.24), (1.34, 0.1)], 10, "gold", 25, "z"), bone="clapper")
    # Four lanterns on the steps, one to a corner; pennants in the team's colour on both pillars.
    for a in (45, 135, 225, 315):
        x, y, _ = polar(a, 2.3)
        m.add(box(0.36, 0.36, 0.5, "marble", 0.035, (0.8, 0.8)).move(x, y, 0.12), box(0.4, 0.4, 0.1, "gold", 0.025).move(x, y, 0.6), hull([(0.13, 0, 0.7), (0, 0.13, 0.7), (-0.13, 0, 0.7), (0, -0.13, 0.7), (0.17, 0.0, 0.88), (0, 0.17, 0.88), (-0.17, 0, 0.88), (0, -0.17, 0.88), (0, 0, 1.2)], bevel=0).move(x, y, 0).glow("#ffffff", "#5fdcec", (x, y, 0.95), 0.3), bone="stone")
    for q in (1, -1):
        for s in (1, -1):
            flag = slab([(-0.24, 0.0), (0.24, 0.0), (0.24, -1.0), (0.0, -1.22), (-0.24, -1.0)], 0.05, bevel=0.01).team()
            m.add(flag.rot("x", s * 5).move(1.62 * q, s * 0.43, 1.86), box(0.58, 0.07, 0.07, "gold", 0.015).move(1.62 * q, s * 0.42, 1.82), bone="stone")
    for x in (-1, 1):   # and a runner down the steps
        for s in (1, -1):
            m.add(hull([(-0.3, s * 1.2, 0.57), (0.3, s * 1.2, 0.57), (-0.3, s * 1.75, 0.57), (0.3, s * 1.75, 0.57), (-0.3, s * 1.2, 0.54), (0.3, s * 1.75, 0.5), (0.3, s * 1.2, 0.54), (-0.3, s * 1.75, 0.5)], bevel=0).team(), bone="stone") if x > 0 else None
    for s in (1, -1):
        m.add(hull([(-0.3, s * 1.73, 0.57), (0.3, s * 1.73, 0.57), (-0.3, s * 1.8, 0.4), (0.3, s * 1.8, 0.4), (-0.3, s * 1.66, 0.4), (0.3, s * 1.66, 0.4)], bevel=0).team(),
              hull([(-0.3, s * 1.76, 0.41), (0.3, s * 1.76, 0.41), (-0.3, s * 2.1, 0.41), (0.3, s * 2.1, 0.41), (0.0, s * 2.25, 0.41), (-0.3, s * 1.76, 0.36), (0.3, s * 1.76, 0.36), (0.0, s * 2.25, 0.37)], bevel=0).team(), bone="stone")
    del m.bones["pennant.L"], m.bones["pennant.R"]
    # The sound, seen: two hoops, hidden until it rings.
    hoop = [lathe([(-0.05, r - w), (0.03, r - w * 0.4), (0.03, r), (-0.05, r + 0.02)], 28, axis="z").move(0, 0, 1.6 + z).glow(a, b, (0, 0, 1.6), 1.6) for r, w, z, a, b in ((1.0, 0.14, 0, "#f2ffff", "#66dfee"), (0.78, 0.08, 0.02, "#ffffff", "#ff9ae4"))]
    m.add(*hoop, bone="ring")

    def idle(t):
        return {"bell": (2.2 * wave(t), 0, 0), "clapper": (3.5 * wave(t, 1, -0.12), 0, 0), "ring": dict(s=0.001)}

    def ring(t):   # three strokes, each with its wave
        f = curve(t, (0, 0), (0.1, 1), (0.75, 0.9), (1, 0))
        a = math.sin(2 * math.pi * 3 * t)
        k = (t * 3 - 0.25) % 1.0
        on = 0.08 < t < 0.98 and (t * 3 - 0.25) >= 0 and k < 0.8
        return {"bell": (27 * f * a, 0, 0), "clapper": (-34 * f * math.sin(2 * math.pi * (3 * t - 0.1)), 0, 0), "yoke": dict(p=(0, 0.02 * f * a, 0)), "ring": dict(s=(1 + 1.4 * k, 1 + 1.4 * k, 1 - k) if on else 0.001, p=(0, 0, 0.0))}

    def death(t):
        k = curve(t, (0.25, 0), (0.6, 1), (0.68, 0.94), (0.76, 1))
        y = curve(t, (0.1, 0), (0.8, 1))
        return {"bell": dict(p=(0.15 * k, -0.35 * k, -0.72 * k), r=(-8 * wave(t, 3) * (1 - t) + 34 * k, 16 * k, 0)), "clapper": (-34 * k, 0, 0), "yoke": dict(p=(0, 0.1 * y, -0.7 * curve(t, (0.35, 0), (0.8, 1))), r=(-18 * y, 14 * y, 0)), "stone": dict(p=(0, 0, -0.15 * y), s=(1, 1, 1 - 0.18 * y), r=(1.5 * y, -2 * y, 0)), "ring": dict(s=0.001)}
    m.clip("idle", 4, idle, True)
    m.clip("ring", 3.0, ring, hit=0.25)
    m.clip("death", 2.2, death)
    m.build()


def k_(q):
    """From cyan on one side of the clapper to pink on the other."""
    return min(1.0, max(0.0, 0.5 + q[0] * 1.6 + (q[2] - 1.08) * 0.8))


def gem_(at, r, d):
    p = hull([(r * 0.8, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r * 1.3), (0, 0, -r * 1.3), (-r * 0.4, 0, 0)], bevel=0)
    return p.aim(d).move(*at).glow("#f2ffff", "#48d4e4", at, r * 1.4)
