"""Beasts: hides melted into one skin, plates of shell, bone for all that hurts, dyed hair in the team's colour."""
import math

from kit import *

EYE, EMBER = "#fff6b0", "#ff9a1e"


def eye(at, size, d=(1, 0.6, 0.1), hot=EYE, cold=EMBER):
    a, b = size
    return hull([(0, a, 0), (0, -a, 0), (0, 0, b), (0, a * 0.4, b * 0.8), (0, 0, -b), (b * 0.7, a * 0.2, 0), (-b * 0.5, 0, 0)], bevel=0).aim(d).move(*at).glow(hot, cold, at, a * 1.6)


def horn(path, r, ramp="bone", n=7):
    """A tusk or claw along a path, thinning to a point."""
    k = len(path) - 1
    return tube(path, [r * (1 - (i / k) ** 1.6) if i < k else 0 for i in range(k + 1)], n, ramp, smooth=50)


def claws(x, y, size, bone, count=3, ramp="bone"):
    out = []
    for i in range(count):
        a = (i - (count - 1) / 2) * size * 0.62
        out.append(tube([(x, y + a, size * 0.42), (x + size * 0.5, y + a * 1.15, size * 0.36), (x + size * 0.95, y + a * 1.2, 0.0)], [size * 0.26, size * 0.22, 0], 5, ramp).on(bone))
    return out


def legs4(t, stride, lift, order=(0.0, 0.5, 0.5, 0.0), stand=0.5):
    """Front left, front right, hind left, hind right: a trot, or as `order` says."""
    d = {}
    for name, ph in zip(("legF.L", "legF.R", "legB.L", "legB.R"), order):
        a, k = step(t, ph, stride, lift, stand)
        d[name] = (0, a, 0)
        d[name.replace("leg", "shin")] = (0, k if "F" in name else k * 0.8, 0)
    return d


def wolf():
    m = Model("wolf", "beasts")
    m.bone("body", (-0.1, 0, 0.46))
    m.bone("chest", (0.12, 0, 0.5), "body")
    m.bone("neck", (0.24, 0, 0.56), "chest")
    m.bone("head", (0.38, 0, 0.66), "neck")
    m.bone("jaw", (0.42, 0, 0.58), "head")
    m.bone("tail", (-0.36, 0, 0.52), "body")
    m.bone("tail2", (-0.55, 0, 0.55), "tail")
    m.bone("legF.L", (0.18, 0.15, 0.42), "chest")
    m.bone("shinF.L", (0.13, 0.17, 0.22), "legF.L")
    m.bone("legB.L", (-0.27, 0.13, 0.42), "body")
    m.bone("shinB.L", (-0.33, 0.15, 0.22), "legB.L")

    g = "hide_grey"
    skin = fuse([
        tube([(0.32, 0, 0.55), (0.2, 0, 0.5), (0.05, 0, 0.47)], [(0.1, 0.12), (0.17, 0.2), (0.13, 0.16)], 10, g).on("chest"),
        tube([(0.08, 0, 0.48), (-0.12, 0, 0.5), (-0.28, 0, 0.49), (-0.38, 0, 0.5)], [(0.12, 0.15), (0.1, 0.12), (0.14, 0.15), (0.06, 0.07)], 10, g).on("body"),
        tube([(0.18, 0, 0.55), (0.3, 0, 0.64), (0.42, 0, 0.67)], [(0.14, 0.16), (0.12, 0.14), (0.09, 0.1)], 9, g).on("neck"),
        *both(tube([(0.19, 0.13, 0.52), (0.17, 0.17, 0.38), (0.12, 0.18, 0.21)], [(0.085, 0.12), (0.075, 0.09), (0.05, 0.05)], 8, g).on("legF.L"),
              tube([(0.12, 0.18, 0.24), (0.17, 0.18, 0.1), (0.21, 0.18, 0.04)], [0.052, 0.045, (0.07, 0.045)], 8, g).on("shinF.L"),
              tube([(-0.26, 0.1, 0.52), (-0.24, 0.15, 0.36), (-0.35, 0.16, 0.22)], [(0.1, 0.14), (0.08, 0.11), (0.05, 0.05)], 8, g).on("legB.L"),
              tube([(-0.36, 0.16, 0.24), (-0.3, 0.16, 0.1), (-0.25, 0.16, 0.04)], [0.048, 0.042, (0.065, 0.042)], 8, g).on("shinB.L"))], 0.026, 1000, 3)
    skin.paint = lambda p, n: (g, 0.10 if n.z < -0.3 and p[2] > 0.3 else (-0.12 if p[2] < 0.16 else 0))
    m.add(skin)
    for s, x in (("F", 0.22), ("B", -0.24)):
        m.add(both(*claws(x, 0.17, 0.085, f"shin{s}.L")))
    # Head: a wedge with a heavy brow, big for the body.
    m.add(hull([(0.36, 0.1, 0.58), (0.35, 0.12, 0.72), (0.4, 0.08, 0.83), (0.53, 0.115, 0.74), (0.52, 0.06, 0.82), (0.5, 0.115, 0.62), (0.58, 0.07, 0.61), (0.58, 0.07, 0.75)], g, 0.016, both=True).set(lift=0.1), bone="head")
    m.add(hull([(0.54, 0.075, 0.6), (0.54, 0.075, 0.74), (0.78, 0.05, 0.63), (0.77, 0.045, 0.71), (0.8, 0.02, 0.7), (0.8, 0.03, 0.64)], "hide_grey", 0.014, both=True).set(lift=0.22), bone="head")
    m.add(hull([(0.76, 0.03, 0.68), (0.76, 0.03, 0.73), (0.825, 0.025, 0.68), (0.81, 0.02, 0.73)], "ink", 0, both=True), bone="head")
    m.add(both(hull([(0.5, 0.045, 0.81), (0.62, 0.05, 0.755), (0.5, 0.13, 0.765), (0.6, 0.1, 0.72), (0.52, 0.09, 0.82)], g, 0.01).set(lift=-0.12)), bone="head")
    m.add(both(eye((0.595, 0.083, 0.71), (0.04, 0.026))), bone="head")
    m.add(both(hull([(0.38, 0.05, 0.8), (0.46, 0.06, 0.81), (0.4, 0.13, 0.76), (0.36, 0.11, 1.0), (0.45, 0.12, 0.78)], g, 0.01)), bone="head")
    m.add(hull([(0.46, 0.07, 0.6), (0.46, 0.06, 0.54), (0.74, 0.035, 0.605), (0.72, 0.03, 0.57), (0.6, 0.06, 0.54)], g, 0.01, both=True).set(lift=-0.05), bone="jaw")
    m.add(both(horn([(0.74, 0.042, 0.645), (0.75, 0.05, 0.6), (0.745, 0.05, 0.545)], 0.022, n=5)), bone="head")
    m.add(both(horn([(0.7, 0.036, 0.58), (0.715, 0.042, 0.64), (0.71, 0.042, 0.67)], 0.018, n=5)), bone="jaw")
    # Dyed hackles from the brow to the shoulders, bone spines behind them.
    r = [((0.33, 0, 0.8), 0.24, 0.17, "neck"), ((0.24, 0, 0.76), 0.27, 0.2, "neck"), ((0.13, 0, 0.7), 0.26, 0.18, "chest")]
    for at, l, w, b in r:
        m.add(tuft(at, (-0.75, 0, 0.5), l, w, "white", 35).team(), bone=b)
        m.add(both(tuft((at[0], 0.07, at[2] - 0.05), (-0.7, 0.55, 0.12), l * 0.95, w, "white", 45, (0, 0.6, 1)).team()), bone=b)
        m.add(both(tuft((at[0] - 0.01, 0.12, at[2] - 0.14), (-0.62, 0.5, -0.35), l * 0.9, w, g, 30, (0, 1, 0.3)).set(lift=0.12)), bone=b)
    for x, h in ((0.0, 0.2), (-0.12, 0.24), (-0.24, 0.18)):
        m.add(horn([(x + 0.03, 0, 0.58), (x - 0.03, 0, 0.58 + h * 0.6), (x - 0.12, 0, 0.6 + h)], 0.042, n=5), bone="body")
    # Brush of a tail.
    m.add(tube([(-0.34, 0, 0.53), (-0.45, 0, 0.53), (-0.58, 0, 0.56)], [0.045, 0.065, 0.07], 7, g), bone="tail")
    m.add(tube([(-0.54, 0, 0.55), (-0.68, 0, 0.6), (-0.86, 0, 0.62)], [0.075, 0.08, 0], 7, g).set(lift=0.12), bone="tail2")
    # Shorter and heavier than drawn above, and a head to be known by.
    for p in m.parts:
        p.warp(lambda x, y, z, h=p.bone in ("head", "jaw"): ((0.4 + (x - 0.4) * 1.1) * 0.84, y * (1.25 if h else 1.18), 0.62 + (z - 0.62) * 1.12 if h else z) if h else (x * 0.84, y * 1.18, z))
    m.bones = {n: ((x * 0.84, y * 1.18, z), up) for n, ((x, y, z), up) in m.bones.items()}
    drawn = skin.bone
    skin.bone = lambda q: drawn((q[0] / 0.84, q[1] / 1.18, q[2]))
    m.info["stride"] = 1.55

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.006 * b)), "chest": (0, 1.2 * b, 0), "neck": (0, 3 * wave(t, 1, -0.1), 0), "head": (0, -3 * wave(t, 1, -0.15), 10 * wave(t, 1, 0.3)), "jaw": (0, 5 + 4 * wave(t, 2), 0), "tail": (0, 6 * b, 10 * wave(t, 1, 0.2)), "tail2": (0, 0, 14 * wave(t, 1, 0.05))}

    def walk(t):   # a gallop: hind legs together, front legs together
        d = legs4(t, 40, 60, (0.0, 0.1, 0.5, 0.6), 0.45)
        a = wave(t, 1, 0.1)
        d.update({"body": dict(p=(0, 0, 0.05 * a), r=(0, -8 * wave(t, 1, 0.3), 0)), "chest": (0, 11 * wave(t, 1, 0.3), 0), "neck": (0, 12 - 6 * wave(t, 1, 0.3), 0), "head": (0, -8, 0), "jaw": (0, 14, 0), "tail": (0, 10 * a, 0), "tail2": (0, 12 * wave(t, 1, -0.1), 0)})
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.18, -1), (0.36, 1), (0.55, 0.9), (1, 0))
        up, bite = max(0, k), curve(t, (0, 0), (0.18, 1), (0.3, 1), (0.4, 0))
        return {"body": dict(p=(0.16 * k, 0, 0.09 * up - 0.03 * max(0, -k)), r=(0, -12 * k, 0)), "neck": (0, 16 * k, 0), "head": (0, -20 * bite + 10 * up, 14 * up), "jaw": (0, 38 * bite, 0),
                "legF.L": (0, -42 * up, 0), "shinF.L": (0, 24 * up, 0), "legF.R": (0, -58 * up, 0), "shinF.R": (0, 10 * up, 0), "legB.L": (0, 26 * up - 8, 0), "legB.R": (0, 20 * up - 8, 0), "tail": (0, -14 * k, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (0.75, 0.94), (1, 1))
        return {"root": dict(r=(-88 * k, 0, 12 * k), p=(0, 0.1 * k, 0.15 * k)), "neck": (0, 24 * k, 0), "head": (0, 14 * k, 0), "jaw": (0, 22 * k, 0), "legF.L": (0, -26 * k, 0), "legF.R": (0, -44 * k, 0), "shinF.R": (0, 40 * k, 0),
                "legB.L": (0, 24 * k, 0), "legB.R": (0, 40 * k, 0), "tail": (0, 20 * k, 0)}
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 0.38, walk, True)
    m.clip("attack", 0.5, attack, hit=0.17)
    m.clip("death", 0.8, death)
    m.build()


def quillback():
    m = Model("quillback", "beasts")
    m.bone("body", (-0.1, 0, 0.42))
    m.bone("head", (0.38, 0, 0.5), "body")
    m.bone("jaw", (0.5, 0, 0.36), "head")
    for i, x in enumerate((0.16, -0.1, -0.36)):
        m.bone(f"fan{i}", (x, 0, 0.62 - 0.05 * i), "body")
    m.bone("legF.L", (0.28, 0.24, 0.36), "body")
    m.bone("shinF.L", (0.3, 0.29, 0.18), "legF.L")
    m.bone("legB.L", (-0.38, 0.25, 0.34), "body")
    m.bone("shinB.L", (-0.4, 0.3, 0.17), "legB.L")
    m.bone("tip", (0.2, 0, 1.0), "body")
    g = "hide_gold"
    skin = fuse([
        tube([(0.4, 0, 0.48), (0.2, 0, 0.47), (-0.12, 0, 0.47), (-0.4, 0, 0.42), (-0.62, 0, 0.34)], [(0.16, 0.17), (0.27, 0.27), (0.31, 0.3), (0.26, 0.24), (0.08, 0.08)], 12, g).on("body"),
        tube([(0.34, 0, 0.5), (0.5, 0, 0.5), (0.62, 0, 0.44)], [(0.2, 0.2), (0.19, 0.18), (0.1, 0.1)], 10, g).on("head"),
        *both(tube([(0.26, 0.2, 0.46), (0.3, 0.29, 0.3), (0.31, 0.31, 0.16)], [(0.13, 0.15), 0.12, 0.09], 8, g).on("legF.L"),
              tube([(0.31, 0.31, 0.2), (0.34, 0.31, 0.1), (0.4, 0.31, 0.055)], [0.1, 0.095, (0.11, 0.06)], 8, g).on("shinF.L"),
              tube([(-0.36, 0.2, 0.42), (-0.36, 0.3, 0.28), (-0.41, 0.31, 0.15)], [(0.17, 0.18), 0.15, 0.09], 8, g).on("legB.L"),
              tube([(-0.41, 0.31, 0.17), (-0.38, 0.31, 0.09), (-0.3, 0.31, 0.055)], [0.09, 0.09, (0.105, 0.06)], 8, g).on("shinB.L"))], 0.034, 1100, 3)
    skin.paint = lambda p, n: (g, (-0.2 if p[2] < 0.3 and n.z < 0 else 0.0) + (0.1 if p[0] > 0.4 else 0))
    m.add(skin)
    for s, x in (("F", 0.42), ("B", -0.28)):
        m.add(both(*claws(x, 0.31, 0.13, f"shin{s}.L")))
    # Long snout under a mask of bone, a small red eye.
    m.add(hull([(0.52, 0.12, 0.44), (0.5, 0.13, 0.56), (0.5, 0.06, 0.67), (0.7, 0.085, 0.4), (0.72, 0.07, 0.52), (0.94, 0.045, 0.37), (0.96, 0.03, 0.43), (0.92, 0.03, 0.46)], "bone", 0.018, both=True).set(lift=-0.1), bone="head")
    m.add(hull([(0.92, 0.03, 0.41), (0.92, 0.025, 0.47), (1.0, 0.03, 0.41), (0.98, 0.02, 0.46)], "ink", 0, both=True), bone="head")
    m.add(both(eye((0.6, 0.118, 0.555), (0.045, 0.035), (0.35, 1, 0.3), "#ffd2a0", "#ff3a1e")), bone="head")
    m.add(both(hull([(0.48, 0.09, 0.66), (0.66, 0.07, 0.6), (0.48, 0.17, 0.57), (0.64, 0.12, 0.585), (0.5, 0.14, 0.67)], g, 0.012).set(lift=-0.05)), bone="head")
    m.add(both(hull([(0.36, 0.12, 0.62), (0.44, 0.15, 0.62), (0.38, 0.19, 0.55), (0.34, 0.22, 0.72)], g, 0.01).set(lift=0.1)), bone="head")
    m.add(hull([(0.46, 0.09, 0.4), (0.48, 0.08, 0.32), (0.86, 0.03, 0.36), (0.84, 0.025, 0.32)], g, 0.012, both=True).set(lift=-0.12), bone="jaw")
    m.add(both(horn([(0.78, 0.045, 0.34), (0.8, 0.075, 0.4), (0.79, 0.08, 0.47)], 0.024, n=5)), bone="jaw")
    # The fan: rows of quills, bone below, the team's colour at the points.
    rnd = random.Random(5)
    for i, (x, z, lean, size, rows) in enumerate(((0.2, 0.6, 12, 0.5, 7), (0.02, 0.66, 28, 0.6, 8), (-0.16, 0.64, 44, 0.64, 9), (-0.33, 0.58, 58, 0.6, 8), (-0.48, 0.47, 72, 0.48, 6))):
        for k in range(rows):
            a = (k - (rows - 1) / 2) / ((rows - 1) / 2) * 78
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            b, d = math.cos(math.radians(lean)), math.sin(math.radians(lean))
            dr = Vector((-d - 0.15 * abs(q), q * 0.95, c * b + 0.1)).normalized()
            l = size * (1 - 0.3 * abs(q)) * rnd.uniform(0.9, 1.08)
            at = Vector((x, q * 0.22, z - 0.24 * (1 - c)))
            bend = Vector((-0.12, 0, -0.03)) * l
            p = [at, at + dr * l * 0.45 + bend * 0.3, at + dr * l * 0.72 + bend * 0.7, at + dr * l + bend]
            bone = f"fan{min(2, i // 2 if i < 4 else 2)}"
            quill = tube(p[:3], [0.042, 0.047, 0.034], 5, "bone", smooth=60).set(lift=-0.06)
            m.add(quill, tube([p[2] - (p[2] - p[1]) * 0.08, p[2] + (p[3] - p[2]) * 0.15, p[3]], [0.044, 0.045, 0], 5, smooth=60).team(), bone=bone)
    m.info["stride"] = 1.0

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.012 * b)), "head": (0, 4 * wave(t, 1, 0.15), 8 * wave(t, 1, 0.4)), "jaw": (0, 3 + 3 * wave(t, 2), 0), **{f"fan{i}": (0, 4 * wave(t, 1, -0.1 * i), 0) for i in range(3)}}

    def walk(t):
        d = legs4(t, 36, 45)
        d.update({"body": dict(p=(0, 0, 0.03 * wave(t, 2, 0.1)), r=(5 * wave(t, 1, 0.2), 0, 4 * wave(t, 1, 0.1))), "head": (0, 5 * wave(t, 2), -6 * wave(t, 1, 0.1)), **{f"fan{i}": (0, -8 + 6 * wave(t, 2, -0.12 * i), 0) for i in range(3)}})
        return d

    def attack(t):
        # The fan snaps forward and throws, then bristles again.
        snap = curve(t, (0, 0), (0.1, 1), (0.35, 0.85), (0.7, -0.35), (1, 0))
        return {"body": dict(p=(-0.05 * snap, 0, -0.05 * snap), r=(0, 9 * snap, 0)), "head": (0, 14 * snap, 0), "jaw": (0, 20 * abs(snap), 0), **{f"fan{i}": dict(r=(0, (30 + 13 * i) * snap, 0), s=1 - 0.18 * max(0, snap)) for i in range(3)},
                "legF.L": (0, -10 * snap, 0), "legF.R": (0, -10 * snap, 0), "legB.L": (0, 9 * snap, 0), "legB.R": (0, 9 * snap, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.55, 1), (0.7, 0.93), (1, 1))
        return {"root": dict(r=(78 * k, 0, -8 * k), p=(0, -0.05 * k, 0.12 * k)), "head": (0, 20 * k, -16 * k), "jaw": (0, 24 * k, 0), **{f"fan{i}": (0, -14 * k * (i + 1), 0) for i in range(3)},
                "legF.L": (0, -34 * k, 0), "legF.R": (0, 20 * k, 0), "legB.L": (0, 34 * k, 0), "legB.R": (0, -16 * k, 0), "shinF.L": (0, 30 * k, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 0.45, walk, True)
    m.clip("attack", 0.59, attack, hit=0.05)
    m.clip("death", 0.9, death)
    m.build()


def rhino():
    m = Model("rhino", "beasts")
    m.bone("body", (-0.2, 0, 0.85))
    m.bone("chest", (0.25, 0, 0.9), "body")
    m.bone("head", (0.72, 0, 0.88), "chest")
    m.bone("jaw", (0.85, 0, 0.64), "head")
    m.bone("tail", (-0.92, 0, 0.8), "body")
    m.bone("club", (-1.18, 0, 0.62), "tail")
    m.bone("flag", (-0.28, 0, 1.62), "body")
    m.bone("flag2", (-0.62, 0, 1.94), "flag")
    m.bone("legF.L", (0.4, 0.38, 0.72), "chest")
    m.bone("shinF.L", (0.44, 0.44, 0.34), "legF.L")
    m.bone("legB.L", (-0.58, 0.36, 0.7), "body")
    m.bone("shinB.L", (-0.62, 0.42, 0.34), "legB.L")
    m.bone("tip", (1.6, 0, 1.3), "head")
    g = "hide_brown"
    skin = fuse([
        tube([(0.7, 0, 0.88), (0.45, 0, 0.94), (0.15, 0, 0.92)], [(0.33, 0.34), (0.5, 0.5), (0.48, 0.46)], 12, g).on("chest"),
        tube([(0.2, 0, 0.92), (-0.2, 0, 0.9), (-0.6, 0, 0.88), (-0.95, 0, 0.8)], [(0.48, 0.46), (0.46, 0.42), (0.44, 0.4), (0.16, 0.16)], 12, g).on("body"),
        tube([(0.62, 0, 0.88), (0.88, 0, 0.8), (1.1, 0, 0.68), (1.22, 0, 0.6)], [(0.32, 0.32), (0.26, 0.27), (0.17, 0.17), (0.13, 0.11)], 10, g).on("head"),
        *both(tube([(0.38, 0.3, 0.9), (0.42, 0.44, 0.6), (0.44, 0.46, 0.3)], [(0.2, 0.27), (0.18, 0.22), 0.16], 9, g).on("legF.L"),
              tube([(0.44, 0.46, 0.36), (0.45, 0.46, 0.18), (0.46, 0.46, 0.02)], [0.16, 0.16, 0.19], 9, g).on("shinF.L"),
              tube([(-0.55, 0.28, 0.85), (-0.55, 0.42, 0.55), (-0.62, 0.43, 0.3)], [(0.22, 0.28), (0.2, 0.23), 0.15], 9, g).on("legB.L"),
              tube([(-0.62, 0.43, 0.36), (-0.6, 0.43, 0.18), (-0.59, 0.43, 0.02)], [0.15, 0.15, 0.18], 9, g).on("shinB.L"))], 0.05, 1700, 3)
    skin.paint = lambda p, n: (g, (-0.14 if p[2] < 0.55 and n.z < 0.2 else 0.02) + 0.05 * math.sin(p[0] * 34 + p[2] * 9))
    m.add(skin)
    for s, x in (("F", 0.46), ("B", -0.59)):
        for a in (-42, 0, 42):
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            y = 0.46 if s == "F" else 0.43
            m.add(both(hull([(0.1, -0.055, 0), (0.1, 0.055, 0), (0.24, -0.045, 0), (0.24, 0.045, 0), (0.11, -0.045, 0.12), (0.11, 0.045, 0.12), (0.2, 0, 0.09)], "bone", 0.012).rot("z", a).move(x, y, 0).on(f"shin{s}.L")))
    rnd = random.Random(8)
    # Shell: three rows of slabs lapped to the rear, a spike on the middle ones.
    for i, (x, w, z) in enumerate(((0.36, 0.3, 1.41), (0.02, 0.31, 1.42), (-0.32, 0.3, 1.38), (-0.64, 0.27, 1.27))):
        bone = "chest" if i == 0 else "body"
        slope = (-6, 3, 9, 24)[i]
        mid = hull([(0.2, w * 0.75, 0.0), (0.24, 0.0, 0.03), (-0.2, w * 0.95, 0.03), (-0.3, 0.0, 0.08), (0.14, w * 0.6, 0.1), (-0.2, w * 0.7, 0.14), (0.12, 0, 0.13), (-0.25, 0, 0.2)], "shell", 0.025, both=True)
        side = hull([(0.2, 0.0, 0.0), (-0.22, -0.02, 0.03), (0.16, 0.3, -0.18), (-0.24, 0.34, -0.17), (0.14, 0.04, 0.09), (-0.18, 0.04, 0.13), (0.1, 0.28, -0.08), (-0.2, 0.31, -0.06), (-0.29, 0.17, 0.0)], "shell", 0.022).set(lift=-0.15)
        low = hull([(0.17, 0.0, 0.0), (-0.2, 0.0, 0.0), (0.1, 0.1, -0.24), (-0.17, 0.12, -0.25), (0.13, 0.06, 0.02), (-0.16, 0.08, 0.03), (0.06, 0.16, -0.2), (-0.13, 0.17, -0.2)], "shell", 0.02).set(lift=-0.27)
        for j, p in enumerate((mid, side, low)):   # no two alike: a hide, not a roof
            p.scale(rnd.uniform(0.95, 1.2), rnd.uniform(0.92, 1.12), rnd.uniform(0.9, 1.35)).rot("y", slope + rnd.uniform(-5, 7))
            p.rot("z", rnd.uniform(-9, 9) if j else 0)
            p.lift += rnd.uniform(-0.09, 0.05)
        m.add(mid.move(x, 0, z - 0.03), bone=bone)
        m.add(both(side.move(x - 0.02, w * 0.78, z - 0.07), low.move(x - 0.03, w * 0.78 + 0.27, z - 0.27)), bone=bone)
        m.add(horn([(x - 0.08, 0, z + 0.08), (x - 0.15, 0, z + 0.26), (x - 0.28, 0, z + 0.38)], (0.075, 0.085, 0.08, 0.065)[i], n=6), bone=bone)
        m.add(both(horn([(x - 0.1, w + 0.14, z - 0.06), (x - 0.17, w + 0.26, z + 0.05), (x - 0.29, w + 0.33, z + 0.1)], 0.05, n=5)), bone=bone)
    # Mane: a collar of dyed locks.
    for row, (x, z, l) in enumerate(((0.72, 0.0, 0.4), (0.56, 0.02, 0.46))):
        for k in range(9):
            a = math.radians((k - 4) * 31 + (8 if row else 0))
            c, q = math.cos(a), math.sin(a)
            ry, rz = (0.32, 0.36) if row == 0 else (0.42, 0.45)
            m.add(tuft((x, q * ry, 0.92 + z + c * rz * 0.95), (-0.55, q * 0.75, c * 0.6 - 0.25), l, 0.25, "white", 45, (0.1, q, c), 0.05).team(), bone="chest")
    # Head: bone brow, the great horn, a small one behind it.
    m.add(hull([(0.82, 0.16, 1.06), (0.78, 0.24, 0.92), (1.04, 0.17, 0.9), (1.02, 0.1, 1.02), (1.3, 0.1, 0.72), (1.26, 0.07, 0.82), (1.32, 0.0, 0.78), (0.84, 0.0, 1.13), (1.0, 0.2, 0.84)], "shell", 0.022, both=True).set(lift=-0.05), bone="head")
    m.add(tube([(1.12, 0, 0.76), (1.36, 0, 0.8), (1.58, 0, 0.98), (1.68, 0, 1.26), (1.62, 0, 1.56), (1.48, 0, 1.78)], [(0.13, 0.17), (0.135, 0.17), (0.115, 0.14), (0.085, 0.1), (0.045, 0.055), 0], 8, "bone", smooth=45), bone="head")
    for i, x in enumerate(((1.26, 0.77), (1.4, 0.83))):
        m.add(tube([(x[0] - 0.03, 0, x[1]), (x[0] + 0.03, 0, x[1] + 0.02)], [(0.155, 0.19), (0.15, 0.185)], 8, "shell", smooth=30).bevel(0.012).set(lift=-0.2), bone="head")
    m.add(horn([(1.0, 0, 0.98), (1.08, 0, 1.17), (1.05, 0, 1.38)], 0.085, n=6), bone="head")
    m.add(both(eye((1.03, 0.2, 0.845), (0.055, 0.04), (0.5, 1, 0.25))), bone="head")
    m.add(both(hull([(0.78, 0.22, 1.02), (0.86, 0.25, 1.0), (0.76, 0.3, 0.98), (0.7, 0.36, 1.22), (0.78, 0.33, 1.05)], g, 0.012)), bone="head")
    m.add(both(horn([(1.12, 0.13, 0.62), (1.24, 0.21, 0.64), (1.34, 0.22, 0.78)], 0.05, n=5)), bone="jaw")
    m.add(hull([(0.8, 0.17, 0.66), (0.82, 0.14, 0.54), (1.2, 0.1, 0.56), (1.18, 0.07, 0.49), (1.24, 0.0, 0.55)], g, 0.02, both=True).set(lift=-0.1), bone="jaw")
    # Tail with a club of bone.
    m.add(tube([(-0.88, 0, 0.84), (-1.04, 0, 0.76), (-1.2, 0, 0.62)], [0.13, 0.095, 0.075], 8, g), bone="tail")
    m.add(rock((-1.28, 0, 0.56), (0.17, 0.16, 0.14), 4, "bone", 0.02, 10).set(lift=-0.05), bone="club")
    for d in ((-0.9, 0, 0.3), (-0.2, 0.9, 0.2), (-0.2, -0.9, 0.2), (0, 0, 1)):
        a = Vector((-1.28, 0, 0.56))
        d = Vector(d).normalized()
        m.add(horn([a + d * 0.08, a + d * 0.18, a + d * 0.3], 0.06, n=5), bone="club")
    # A torn pennant on a bone.
    m.add(tube([(-0.25, 0.0, 1.4), (-0.28, 0.0, 1.75), (-0.24, 0.0, 2.08)], [0.035, 0.03, 0.02], 5, "bone"), bone="body")
    m.add(slab([(-0.26, 1.98), (-0.45, 2.02), (-0.66, 1.92), (-0.64, 1.64), (-0.42, 1.72), (-0.28, 1.64)], 0.03, bevel=0).team(), bone="flag")
    m.add(slab([(-0.64, 1.925), (-0.86, 1.98), (-1.08, 1.84), (-0.88, 1.82), (-1.0, 1.66), (-0.8, 1.7), (-0.63, 1.63)], 0.03, bevel=0).team(), bone="flag2")
    m.info["stride"] = 1.7

    def flag(t):
        return {"flag": (0, 0, 12 * wave(t, 2)), "flag2": (0, 0, 22 * wave(t, 2, -0.2))}

    def idle(t):
        b = wave(t)
        return {**flag(t), "body": dict(p=(0, 0, 0.012 * b)), "chest": (0, 1.2 * b, 0), "head": (0, 3 * wave(t, 1, 0.2), 6 * wave(t, 1, 0.45)), "tail": (0, 0, 14 * wave(t, 1, 0.1)), "club": (0, 0, 16 * wave(t, 1, -0.1)), "jaw": (0, 3 * wave(t, 1), 0)}

    def walk(t):
        d = legs4(t, 32, 42)
        d.update({**flag(t), "body": dict(p=(0, 0, 0.045 * wave(t, 2, 0.1)), r=(3.5 * wave(t, 1, 0.2), 2 * wave(t, 2), 0)), "chest": (0, 3 * wave(t, 2, 0.3), 3 * wave(t, 1)), "head": (0, 8 + 4 * wave(t, 2, 0.2), -3 * wave(t, 1)), "tail": (0, -14, 16 * wave(t, 1, 0.1)), "club": (0, -10, 14 * wave(t, 1, -0.05))})
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.2, -1), (0.42, 1), (0.6, 0.85), (1, 0))
        up, lo = max(0, k), max(0, -k)
        return {**flag(t), "body": dict(p=(0.2 * k, 0, 0.02 * up - 0.05 * lo), r=(0, 4 * lo - 13 * up, 0)), "chest": (0, 8 * lo - 9 * up, 10 * k), "head": (0, 30 * lo - 34 * up, 14 * k), "jaw": (0, 14 * up, 0),
                "legF.L": (0, -30 * up - 6 * lo, 0), "shinF.L": (0, 40 * up, 0), "legF.R": (0, -20 * up - 6 * lo, 0), "shinF.R": (0, 26 * up, 0), "legB.L": (0, 24 * up - 6 * lo, 0), "legB.R": (0, 24 * up - 6 * lo, 0), "tail": (0, 30 * up, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.3, 0.12), (0.62, 1), (0.74, 0.95), (1, 1))
        kn = curve(t, (0, 0), (0.3, 1), (0.6, 0.6))
        return {"root": dict(r=(80 * k, 0, -10 * k), p=(0, -0.1 * k, 0.28 * k)), "chest": (0, 12 * kn, 0), "head": (0, 22 * k, -8 * k), "jaw": (0, 18 * k, 0), "legF.L": (0, -24 * kn, 0), "shinF.L": (0, 50 * kn, 0),
                "legF.R": (0, -40 * kn, 0), "shinF.R": (0, 60 * kn, 0), "legB.L": (0, 22 * k, 0), "legB.R": (0, 10 * k, 0), "tail": (0, 0, -20 * k)}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 0.6, walk, True)
    m.clip("attack", 0.6, attack, hit=0.22)
    m.clip("death", 1.3, death)
    m.build()


def great_den():
    m = Model("great_den", "beasts")
    m.bone("rocks", (0, 0, 0))
    m.bone("eyes", (0, -2.05, 0.8))
    m.bone("cloth", (0, 0, 2.6))
    flaps = ((-1.0, -0.55), (1.0, -0.55), (1.0, 1.0), (-1.0, 1.0))
    for i, (x, y) in enumerate(flaps):
        m.bone(f"flap{i}", (x * 0.95, y, 2.28))
    rnd = random.Random(11)
    # The mound: a ring of boulders, a second on it, a cap.
    for k in range(13):
        a = 360 / 13 * k - 90
        if abs((a + 90 + 180) % 360 - 180) < 26:
            continue
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        s = rnd.uniform(0.62, 0.78)
        m.add(rock((1.78 * c, 1.78 * q, 0.5), (s, s, 0.72 + rnd.uniform(-0.1, 0.18)), k + 1).set(lift=-0.05), bone="rocks")
    for k in range(8):
        a = 45 * k - 67.5
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(rock((1.12 * c, 1.12 * q, 1.42), (0.72, 0.72, 0.6), k + 30).set(lift=0.02), bone="rocks")
    m.add(rock((0, 0.15, 1.95), (1.15, 1.05, 0.62), 77, bevel=0.07).set(lift=0.1), bone="rocks")
    m.add(rock((0.0, -0.75, 2.25), (0.72, 0.5, 0.42), 78, bevel=0.06).set(lift=0.16), bone="rocks")
    # The mouth: dark, warm at the rim, two pairs of eyes.
    mouth = [(-0.78, 0.0), (-0.86, 0.7), (-0.6, 1.3), (0, 1.55), (0.6, 1.3), (0.86, 0.7), (0.78, 0.0)]
    m.add(slab([(x * 1.32, z * 1.2) for x, z in mouth], 0.7, "rock", 0.08).move(0, -1.55, 0), bone="rocks")
    m.add(slab(mouth, 0.8, "mane", 0).move(0, -1.56, 0).set(lift=-0.32), bone="rocks")
    m.add(slab([(x * 0.86, z * 0.9) for x, z in mouth], 0.86, "ink", 0).move(0, -1.565, 0), bone="rocks")
    for x in (-0.3, 0.3):
        m.add(eye((x, -2.05, 0.8), (0.21, 0.13), (0.0, -1, 0)), bone="eyes")
        m.add(hull([(x - 0.035, -2.16, 0.71), (x + 0.035, -2.16, 0.71), (x, -2.19, 0.9), (x, -2.05, 0.8)], "ink", 0), bone="eyes")
    # Tusks: two as doorposts, two that stand up over everything, ribs behind.
    for q in (-1, 1):
        m.add(tube([(1.0 * q, -2.0, 1.65), (1.16 * q, -2.08, 1.05), (1.02 * q, -2.2, 0.5), (0.62 * q, -2.34, 0.17), (0.16 * q, -2.36, 0.14)], [0.15, 0.24, 0.24, 0.16, 0], 8, "bone", smooth=45), bone="rocks")
        m.add(tube([(1.0 * q, -1.05, 1.75), (1.6 * q, -1.2, 2.05), (1.98 * q, -1.22, 2.6), (1.98 * q, -1.1, 3.25), (1.72 * q, -0.95, 3.95)], [0.26, 0.27, 0.22, 0.14, 0], 8, "bone", smooth=45), bone="rocks")
        m.add(ring_of((1.58 * q, -1.195, 2.03), (0.6 * q, -0.15, 0.32), 0.3), bone="rocks")
        for i, (y, h) in enumerate(((0.35, 3.1), (1.35, 2.7))):
            m.add(tube([(1.2 * q, y, 1.7), (1.72 * q, y + 0.05, 2.0), (1.75 * q, y + 0.1, 2.5), (1.4 * q, y + 0.15, h)], [0.19, 0.2, 0.14, 0], 7, "bone", smooth=45).set(lift=-0.06), bone="rocks")
    # Fur over the mouth and hides in the team's colour thrown over the top.
    for k in range(9):
        x = (k - 4) * 0.21
        m.add(tuft((x, -1.96, 1.66 - 0.09 * abs(k - 4) ** 1.3), (x * 0.35, -0.75, -1), 0.36, 0.27, "mane", 10, (0, -1, 0.3), 0.05).set(lift=0.1), bone="rocks")
    top = tube([(0, 0.15, 2.72), (0, 0.15, 2.62), (0, 0.15, 2.2)], [0, 0.55, 1.18], 14, smooth=25)
    top.warp(lambda x, y, z: (x * (1 + 0.1 * math.sin(5 * math.atan2(y, x + 1e-6))), y, z + (0.18 * math.sin(7 * math.atan2(y, x + 1e-6)) if z < 2.4 else 0)))
    m.add(top.set(noise=0.1).team(), bone="cloth")
    m.add(rock((0, 0.15, 2.7), (0.34, 0.34, 0.2), 9, "rock", 0.03), bone="cloth")
    for i, (x, y) in enumerate(flaps):
        d = Vector((x, y - 0.15, 0)).normalized()
        m.add(tuft((x * 0.95, y, 2.28), d + Vector((0, 0, -0.45)), 0.95, 0.62, "white", 45, (0, 0, 1), 0.05, 0.5).team(), bone=f"flap{i}")
    # What was carried home.
    for a, r in ((-52, 2.2), (-128, 2.25), (12, 2.3), (170, 2.3), (100, 2.28)):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(rock((c * r, q * r * 0.98, 0.1), (0.2, 0.17, 0.15), int(a) + 200, "shell", 0.025, 10), bone="rocks")

    def idle(t):
        blink = curve(t, (0.6, 1), (0.63, 0.05), (0.66, 1), (0.7, 1), (0.73, 0.05), (0.76, 1))
        return {"eyes": dict(p=(0.12 * wave(t), 0, 0), s=(1, 1, blink)), "cloth": dict(s=(1, 1, 1 + 0.012 * wave(t, 2))), **{f"flap{i}": (4 * wave(t, 2, i * 0.2), 5 * wave(t, 2, i * 0.3), 0) for i in range(4)}}

    def death(t):
        k = curve(t, (0, 0), (1, 1)) ** 1.3
        return {"rocks": dict(p=(0, 0, -1.5 * k), r=(4 * k, -4 * k, 6 * k), s=(1 + 0.06 * k, 1 + 0.06 * k, 1 - 0.35 * k)), "eyes": dict(s=0.01), "cloth": dict(p=(0, 0, -1.75 * k), s=(1 + 0.3 * k, 1 + 0.3 * k, 1 - 0.6 * k)),
                **{f"flap{i}": dict(p=(0, 0, -1.7 * k), r=(0, 30 * k, 0)) for i in range(4)}}
    m.clip("idle", 6, idle, True)
    m.clip("death", 1.8, death)
    m.build()


def ring_of(at, d, r, ramp="mane"):
    p = lathe([(-0.09, r * 0.85), (-0.06, r), (0.06, r), (0.09, r * 0.85)], 8, ramp)
    return p.aim(d).move(*at)
