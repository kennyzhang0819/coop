"""The Bone Hedge: box hedge, as round any churchyard, only that it is not box. Thigh bones are its stakes, ribs are woven through them, and what
is clipped round on top are skulls. It fills its 2 by 2 cells on all sides, so that any row of them, along or across, has no gap. Three looks."""
from fort_bits import *


def heart(c):
    """Seen only between the bones: ends of more bones, packed."""
    P = c.P / 0.17
    a = P[:, 0] + P[:, 1]
    b = P[:, 2]
    row = np.floor(b)
    u, v = (a + 0.5 * (row % 2)) % 1 - 0.5, b % 1 - 0.5
    r = np.hypot(u, v)
    k = np.sin(row * 12.9 + np.floor(a + 0.5 * (row % 2)) * 78.2) * 43758.5
    k = k - np.floor(k)
    d = plain(c, mix(tile(c, "#20181f"), tile(c, "#6d6359") * (0.75 + 0.45 * k)[:, None], step(0.46, 0.40, r)), 0.95, edgy=0.2)
    d["col"] = mix(d["col"], tile(c, "#3a2c33"), step(0.20, 0.14, r))
    d["h"] += 0.02 * step(0.48, 0.34, r)
    return d


def hedge(m, look):
    rnd = np.random.default_rng(10 + look)
    b = m.bone
    b("ground", (0, 0, 0))
    b("body", (0, 0, 0), "ground")
    b("low", (0, 0, 0), "body")
    b("midA", (-0.45, 0.1, 0.55), "body")
    b("midB", (0.45, -0.1, 0.55), "body")
    for i, (x, y) in enumerate(((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5))):
        b(f"top{i}", (x, y, 0.95), "body")
    E = 1.0
    out = [box(1.86, 1.86, 0.52, 0.02, heart, top=(0.97, 0.97)).move(0, 0, 0.26).on("low").set(name="heart", dens=0.5)]
    out += [box(0.92, 1.80, 0.42, 0.02, heart).move(s * 0.46, 0, 0.70).on(n).set(name="heart", dens=0.5) for s, n in ((-1, "midA"), (1, "midB"))]
    tone = lambda: old_bone(*(((PALE, SHADE), ("#c0b6a2", "#857b6e"), ("#a39a8b", "#6c645e"))[rnd.integers(3)]))
    # stakes all round, no two as high, and ribs woven through them
    def of(x, y):
        return f"top{(0 if x < 0 else 1) + (0 if y < 0 else 2)}"
    for side in range(4):
        q = side * math.pi / 2
        u, o = V(math.cos(q), math.sin(q), 0), V(math.sin(q), -math.cos(q), 0)
        for i, t in enumerate((-0.84, -0.42, 0.0, 0.42)):
            at = u * (t + rnd.uniform(-0.05, 0.05)) + o * 0.88
            h = rnd.uniform(1.12, 1.46)
            lean = u * rnd.uniform(-0.09, 0.09) + o * rnd.uniform(-0.04, 0.05)
            n = of(*(at + u * 0.01)[:2])
            out.append(femur(at + (0, 0, 0.02), at + lean + (0, 0, h), rnd.uniform(0.072, 0.092), tone(), 5).on(n))
        for k, z in enumerate((0.34, 0.74)):
            s_ = 1 if k else -1
            P = [u * t + o * (0.945 + s_ * 0.06 * math.cos(t * math.pi / 0.42)) + V(0, 0, z + 0.10 * math.sin(t * 2.2 + side)) for t in (-1.0, -0.84, -0.63, -0.42, -0.21, 0.0, 0.21, 0.42, 0.63, 0.84, 1.0)]
            out.append(limb(P, [(0.050, 0.060)] * 11, (4, 10), (20, 110), tone(), up=(0, 0, 1)).on("low").set(name="rib", soft=70, reach=0.04, dens=0.8))
    # the top: skulls, as clipped leaves lie, with one thing a look
    free = {0: None, 1: (-0.55, 0.0), 2: (0.52, 0.45)}[look]
    for y in (-0.56, 0.0, 0.55):
        for x in (-0.56, 0.0, 0.56):
            if free is not None and abs(x - free[0]) < 0.2 and abs(y - free[1]) < 0.2:
                continue
            k = rnd.uniform(0.285, 0.335)
            out.append(skull((x + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.05, 0.05), 0.98 + rnd.uniform(-0.05, 0.07)), k, -90 + rnd.uniform(-60, 60), rnd.uniform(-18, -2), rnd.uniform(-14, 14)).on(of(x, y)))
    if look == 0:      # the growth comes through
        out.append(spur([(-0.25, 0.35, 0.5), (-0.28, 0.25, 1.35), (0.10, -0.1, 1.52), (0.28, -0.55, 1.30), (0.27, -0.98, 0.95), (0.22, -1.0, 0.45)], [0.10, 0.10, 0.09, 0.075, 0.05, 0.01], cane(2.3), (6, 8), (22, 70)).on("midB").set(name="root", dens=0.8))
    if look == 1:      # whoever clipped it left his shears in it
        for s in (1, -1):
            o = V(-0.50, 0.02, 1.02)
            out.append(slab([(-0.05, -0.1), (0.05, -0.1), (0.055, 0.30), (0.0, 0.34), (-0.05, 0.30)], 0.03, 0.006, iron(col="#6a6d78", rusty=0.5)).rot("y", 20 * s).rot("z", 20).move(*o).on("top0").set(name="shears", dens=0.8))
            q = o + V(math.cos(math.radians(20)), math.sin(math.radians(20)), 0) * 0.10 * s + (0, 0, 0.30)
            out.append(limb([q, q + V(0.10 * s, 0.03 * s, 0.34)], [0.042, 0.050], (6, 2), (20, 30), beam).on("top0").set(name="grip", dens=0.7))
    if look == 2:      # somebody hung up his hat
        out += [p.on("top3") for p in hat((0.52, 0.40, 1.16))]
    return out


def hat(at):
    at = V(*at)
    felt = lambda c: plain(c, mix(tile(c, "#2c2830"), tile(c, "#4a4450"), step(0.3, 0.7, c.noise(0.2, 2, 3))), 0.9, edge="#8a8292", edgy=0.5)
    out = [lathe([(0.0, 0.0), (0.0, 0.33), (0.035, 0.33), (0.045, 0.19), (0.36, 0.205), (0.38, 0.185), (0.38, 0.0)], 12, 50, felt, 0.01, "z").rot("x", 12).rot("y", -16).move(*at).set(name="hat", dens=0.8)]
    out.append(lathe([(0.05, 0.0), (0.05, 0.20), (0.14, 0.205), (0.14, 0.0)], 12, 50, dyed(), 0.004, "z").rot("x", 12).rot("y", -16).move(*at).set(name="band", dens=0.7))
    return out


def make(name, look, textures):
    m = Model(name, "blight", size=512)
    m.zoom = 0.96
    m.info["quarters"] = True
    m.add(hedge(m, look))
    clips(m)
    m.build(textures)
    return m


def clips(m):
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    WAY = {"top0": (-0.25, -0.50), "top1": (0.30, -0.45), "top2": (-0.35, 0.25), "top3": (0.30, 0.30)}

    def falls(p, n, k, seed):
        """A corner of it slides off and lies against its foot."""
        x, y = WAY[n]
        p.move(n, x * k, y * k, 0.25 * math.sin(math.pi * min(k, 1)) * (k < 1) - 0.78 * k * k)
        p.turn(n, x=-y * 130 * k, y=x * 130 * k, z=(20 + 9 * seed) * k)
        p.size(n, 1 - 0.35 * k)

    def idle(p, t):
        for i in range(4):
            p.turn(f"top{i}", x=0.7 * noisy(t, 3 + i), y=0.7 * noisy(t, 8 + i))

    def ruin(p, t):
        """Not played: shown at the share of its health that is lost (view/units3d.gd). Whole, a corner gone, half of it gone."""
        a, b = ease(t, (0.28, 0), (0.33, 1, "in")), ease(t, (0.61, 0), (0.67, 1, "in"))
        falls(p, "top1", a, 1)
        p.turn("top0", y=-7 * a).turn("midB", y=5 * a, x=-3 * a).move("midB", 0.02 * a, 0, -0.05 * a)
        falls(p, "top0", b, 2)
        falls(p, "top3", b, 3)
        p.move("midB", 0.04 * b, -0.10 * b, -0.36 * b).turn("midB", y=7 * b, x=5 * b)
        p.turn("midA", y=-5 * b).move("midA", 0, 0, -0.06 * b)

    def death(p, t):
        ruin(p, 1)
        s = t * 1.4
        k = ease(s, (0, 0), (0.55, 1, "in"))
        j = settle(s, 0.55, 1, 5, 9) if s > 0.55 else 0
        falls(p, "top2", k, 4)
        p.move("midA", -0.10 * k, -0.14 * k, -0.42 * k).turn("midA", y=-12 * k + 2 * j, x=6 * k)
        p.move("midB", 0.05 * k, 0, -0.10 * k)
        p.size("low", (1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.55 * k))
        p.size("body", (1, 1, 1 - 0.25 * k))

    def rise(p, t):
        p.move("low", 0, 0, -0.60 * (1 - ease(t, (0, 0), (0.45, 1, "out"))))
        for i, n in enumerate(("midA", "midB", "top0", "top1", "top2", "top3")):
            k = ease(t, (0.22 + 0.09 * i, 0), (0.50 + 0.10 * i, 1.0, "out"))
            p.move(n, 0, 0, -1.55 * (1 - k)).turn(n, z=25 * (1 - k), x=12 * (1 - k))
    m.clip("idle", 6.0, idle, True)
    m.clip("ruin", 3.0, ruin, False)
    m.clip("rise", 2.0, rise, False)
    m.clip("death", 1.4, death, False)


def bone_hedge(textures=True):
    return make("bone_hedge", 0, textures)
