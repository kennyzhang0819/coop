"""The Flue: the earth breathes out here, warm, and what wants to fly hangs itself round it to dry. One is too young to sleep: it has found
out that one can lie on the draught. The wind-sock is the owner's, and the scarf of the small one."""
import math

import flue_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, ivory, low, ring_of, rock, wood
from brush import *

TOP = 2.28
KID = np.array((0.02, 0.0, 2.78))
SLEEP = ((0.58, 0.46, 1.62, 0.95), (0.70, 0.66, 1.64, 0.80), (0.50, -0.62, 1.34, 1.0), (0.62, -0.80, 1.36, 0.85), (-0.40, 0.72, 1.30, 0.95))      # place of the feet, size


def flue(textures=True):
    from beasts_kit import Clay, Facing, horn
    from shapes import ball, limb, loft
    m = Facing("flue", "beasts")
    b = m.bone
    b("base", (0, 0, 0))
    b("stack", (0, 0, 0.9), "base")
    b("steam", (0, 0, TOP + 0.05), "stack")
    b("glow", (0.50, 0, 0.36), "base")
    b("sock", (-0.42, 0.10, 2.72), "stack")
    b("sock2", (-0.44, 0.46, 2.66), "sock")
    b("kid", tuple(KID), "base")
    b("kwing.L", tuple(KID + (0, 0.085, 0.03)), "kid")
    b("ktip.L", tuple(KID + (-0.01, 0.30, 0.07)), "kwing.L")
    b("khead", tuple(KID + (0.11, 0, 0.05)), "kid")
    b("tip", (0, 0, TOP), "base")
    for i, (x, y, z, k) in enumerate(SLEEP):
        b(f"hang{i}", (x, y, z), "stack")

    # the stack, as termites would build it
    PROF = np.array([(0.90, 0.0), (0.82, 0.22), (0.66, 0.62), (0.55, 1.10), (0.44, 1.62), (0.36, 2.02), (0.37, 2.18), (0.42, TOP), (0.33, TOP + 0.02), (0.25, 2.12), (0.22, 1.80), (0.004, 1.70)])

    def wall(u, v):
        q = spline(np.column_stack([PROF, np.zeros(len(PROF))]), v)
        a = 2 * np.pi * u
        z = q[..., 1]
        out = step(0.82, 0.70, v)
        rib = 0.5 + 0.5 * np.cos(7 * a + 1.3 * z + 0.5 * np.sin(3 * a))
        r = np.maximum(q[..., 0], 0.003) * (1 + out * (0.15 * rib ** 1.5 - 0.05)) + out * 0.03 * np.sin(5 * a + z * 6)
        return np.stack([r * np.cos(a) + 0.05 * np.sin(z * 1.9) * out, r * np.sin(a) + 0.04 * np.sin(z * 2.6 + 1) * out, z + 0.05 * np.sin(3 * a + 1) * step(1.9, 2.2, z) * out], -1)
    HOLES = ((0.0, 0.40, 0.17), (0.85, 0.72, 0.10), (-0.95, 0.95, 0.10), (2.4, 0.60, 0.11), (-2.3, 1.10, 0.09), (0.35, 1.34, 0.085), (3.1, 1.55, 0.08))

    def clay(t):
        x, y, z = t.P.T
        a_ = np.arctan2(y, x)
        r = np.hypot(x, y)
        T = lambda k: tile(k, t.n)
        rib = np.cos(7 * a_ + 1.3 * z + 0.5 * np.sin(3 * a_))
        n = paint.noise(t.P, 0.25, 2, 6)
        a = mix(T("#3e2b22"), T("#6b4a36"), step(-0.35, -0.05, rib + 0.4 * (n - 0.5)))
        a = mix(a, T("#8c6a4c"), step(0.45, 0.65, rib + 0.5 * (n - 0.5)))
        a = mix(a, T("#4c3a2e"), step(0.20, 0.05, z + 0.1 * (n - 0.5)))
        a = mix(a, T("#454a2a"), step(0.60, 0.65, paint.noise(t.P, 0.30, 2, 9)) * step(0.55, 0.35, z))
        a = mix(a, T("#a9906c"), step(2.10, 2.18, z) * step(0.30, 0.34, r))
        soot = step(1.95, 2.15, z + 0.12 * np.sin(a_ * 5)) * step(0.42, 0.38, r)
        a = mix(a, T("#1e1715"), np.maximum(step(0.315, 0.285, r) * step(1.6, 1.7, z), soot * 0.0))
        e = np.zeros(t.n)
        for ha, hz, hr in HOLES:
            d = np.hypot((a_ - ha + np.pi) % (2 * np.pi) * 1.0 - np.pi, 0) * r
            k = np.hypot(d, (z - hz) * 0.85) / hr
            a = mix(a, T("#a88a64"), step(1.45, 1.30, k))
            a = mix(a, T("#3a1a10"), step(1.06, 0.96, k))
            fire = step(0.80, 0.45, k + 0.25 * (z - hz) / hr)
            a = mix(a, T("#c4601e"), fire)
            a = mix(a, T("#f2b25a"), step(0.50, 0.25, k + 0.3 * (z - hz) / hr))
            e = np.maximum(e, fire * 0.8)
        d_ = paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.6)
        d_["emit"] = e.astype(np.float32)
        return d_
    m.add(loft(wall, (28, 16), (200, 170), clay).on("stack").set(soft=60, dens=1.1))
    c = Clay(0.018)
    for k, (x, y, s, h) in enumerate(((0.72, 0.46, 0.20, 0.17), (0.34, 0.78, 0.22, 0.20), (-0.22, 0.80, 0.20, 0.16), (-0.66, 0.50, 0.24, 0.24), (-0.84, 0.10, 0.14, 0.16))):
        c.stone((x, y, h * 0.35), (s, s, h), 150 + k, k=0.015, bone="base", tag="s", sides=True)
    c.fire()
    m.add(both(c.part(520, [rock(4)], off=0.004, regions=c.cuts).warp(low)))

    # poles through it, to hang on
    for p, q in (((-0.10, 0.16, 1.60), (0.84, 0.72, 1.68)), ((0.0, -0.20, 1.32), (0.74, -0.96, 1.40)), ((-0.10, 0.10, 1.28), (-0.50, 0.90, 1.34))):
        p, q = np.array(p), np.array(q)
        m.add(limb([p, (p + q) / 2 + (0, 0, 0.01), q], [0.040, 0.036, 0.028], (6, 4), (18, 40), wood(), up=(0, 0, 1)).on("stack"))

    # those who sleep: each rolled up in its own wings
    def rolled(t):
        s = t.q[:, 1]
        seam = np.abs(np.sin(t.q[:, 0] * 2.0 + 1.4 * np.sin(t.P[:, 2] * 9)))
        a = mix(tile("#3a2a26", t.n), tile("#6a4838", t.n), step(-0.2, 0.3, t.N[:, 0] + 0.5 * t.N[:, 2]))
        a = mix(a, tile("#2a1e1c", t.n), step(0.14, 0.07, seam))
        a = mix(a, tile("#8c6248", t.n), step(0.90, 0.97, seam))
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.4)

    def fur(t):
        a = mix(tile("#4e372c", t.n), tile("#86664e", t.n), step(-0.1, 0.2, t.N[:, 2] + 0.2 * np.sin(t.P[:, 1] * 50)))
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.3)
    dark = lambda t: paint.plain(t, tile("#1a1213", t.n), 0.5, 0.0, 0.0, edgy=0.0)
    for i, (x, y, z, k) in enumerate(SLEEP):
        A = lambda *p: np.array((x, y, z)) + np.array(p) * k
        m.add(globe((0.120 * k, 0.110 * k, 0.215 * k), (10, 8), (34, 40), rolled).move(*A(0, 0, -0.25)).on(f"hang{i}").set(ghost=True, dens=1.3))
        for s in (1, -1):
            m.add(limb([A(0, 0.045 * s, -0.07), A(0, 0.05 * s, 0.0), A(0.03, 0.05 * s, 0.045), A(-0.01, 0.05 * s, 0.060)], [0.016 * k] * 4, (4, 5), (12, 22), dark).on(f"hang{i}"))
            m.add(horn([A(0.02, 0.05 * s, -0.53), A(0.0, 0.10 * s, -0.63), A(0.0, 0.13 * s, -0.69)], 0.050 * k, fur, (5, 4), (18, 18), flat=0.45).on(f"hang{i}"))
            m.add(limb([A(0.082, 0.02 * s, -0.505), A(0.090, 0.045 * s, -0.495), A(0.075, 0.070 * s, -0.505)], [0.007 * k] * 3, (4, 4), (10, 14), dark).on(f"hang{i}"))
        m.add(globe((0.092 * k, 0.090 * k, 0.085 * k), (10, 7), (30, 24), fur).move(*A(0.02, 0, -0.495)).on(f"hang{i}").set(ghost=True, dens=1.3))
        m.add(horn([A(0.08, 0, -0.475), A(0.14, 0, -0.455)], 0.040 * k, fur, (6, 3), (18, 14), blunt=4.0).on(f"hang{i}"))

    # the one who does not
    K = lambda *p: KID + np.array(p)
    m.add(globe((0.145, 0.105, 0.095), (11, 8), (36, 28), fur).move(*KID).on("kid").set(ghost=True, dens=1.5))
    m.add(globe((0.100, 0.098, 0.090), (11, 8), (36, 28), fur).move(*K(0.165, 0, 0.065)).on("khead").set(ghost=True, dens=1.6))
    m.add(horn([K(0.23, 0, 0.045), K(0.30, 0, 0.030)], 0.044, fur, (6, 3), (20, 14), blunt=4.0).on("khead"), globe((0.018, 0.022, 0.016), (6, 4), (16, 12), dark).move(*K(0.305, 0, 0.040)).on("khead"))
    for s in (1, -1):
        m.add(horn([K(0.14, 0.055 * s, 0.13), K(0.11, 0.10 * s, 0.24), K(0.07, 0.13 * s, 0.30)], 0.060, fur, (6, 4), (22, 20), flat=0.45).on("khead"))
        at = K(0.235, 0.046 * s, 0.095)

        def eye(t, at=at):
            q = (t.P - at) / 0.034
            a = mix(tile("#d89a30", t.n), tile("#1a1213", t.n), step(0.62, 0.52, np.hypot(q[:, 1], q[:, 2])))
            a = mix(a, tile("#fff6e0", t.n), step(0.30, 0.20, np.hypot(q[:, 1] - 0.25, q[:, 2] - 0.35)))
            d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
            d["emit"][:] = 0.2
            return d
        m.add(globe((0.034, 0.034, 0.034), (8, 6), (24, 18), eye).move(*at).on("khead").set(ghost=True, dens=2.2))
        m.add(limb([K(-0.12, 0.04 * s, -0.02), K(-0.19, 0.05 * s, -0.05), K(-0.22, 0.05 * s, -0.03)], [0.018, 0.014, 0.012], (4, 4), (12, 16), dark).on("kid"))

    def skin_(u, v):
        """Arm in front, three fingers that hold the hem out."""
        lead = spline(np.array([(0.070, 0.07, 0.030), (0.085, 0.20, 0.090), (0.045, 0.33, 0.100), (-0.060, 0.53, 0.030)]), v)
        trail = spline(np.array([(-0.110, 0.06, 0.000), (-0.170, 0.18, 0.020), (-0.185, 0.33, 0.030), (-0.080, 0.53, 0.025)]), v)
        p = lead + (trail - lead) * u[..., None]
        p[..., 0] += 0.045 * np.abs(np.sin(np.pi * v * 3)) * u ** 2
        p[..., 2] -= 0.030 * np.sin(np.pi * u) * np.sin(np.pi * np.clip(v, 0, 1))
        return p + KID

    def leather(t):
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        a = mix(tile("#7a4c34", t.n), tile("#a8714c", t.n), step(0.15, 0.55, u))
        bone_ = np.maximum(step(0.08, 0.05, u), step(0.030, 0.018, np.abs(v - 0.36 - 0.30 * u)))
        bone_ = np.maximum(bone_, step(0.030, 0.018, np.abs(v - 0.66 + 0.02 * u)))
        a = mix(a, tile("#4a3026", t.n), bone_)
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.2)
    w = sheet(lambda u, v: skin_(u, v), (5, 9), (50, 90), 0.008, leather)

    def joint(P):
        k = step(0.22, 0.36, np.abs(P[:, 1]))
        return {"kwing.L": 1 - k, "ktip.L": k}
    w.bone = joint
    m.add(both(w.set(ghost=True, through=0.35, dens=1.4)))
    m.add(limb(ring_of(K(0.095, 0, 0.030), 0.088, 13, out=(1, 0, 0.35)), [0.026] * 13, (5, 12), (16, 50), dyed(), up=(1, 0, 0)).on("kid").set(ghost=True))

    def end(u, v):
        return K(0.06, 0, 0.11) + np.stack([-0.24 * v, 0.03 + 0.05 * np.sin(v * 5) + (u - 0.5) * 2 * (0.030 + 0.022 * v), 0.015 + 0.03 * np.sin(v * 7)], -1)
    m.add(sheet(lambda u, v: end(1 - u, v), (2, 5), (18, 40), 0.010, dyed()).on("kid").set(ghost=True))

    # the sock that says where the wind is
    m.add(limb([(-0.30, 0.02, 1.75), (-0.40, 0.06, 2.30), (-0.42, 0.10, 2.92)], [0.040, 0.034, 0.026], (6, 4), (18, 50), wood(), up=(1, 0, 0)).on("stack"))

    def sock(u, v):
        a = 2 * np.pi * u
        r = (0.185 - 0.085 * v) * (1 + 0.05 * np.sin(v * 16))
        y = 0.13 + 0.72 * v
        return np.stack([-0.43 + r * np.cos(a), y, 2.72 - 0.16 * v ** 1.6 + r * np.sin(a)], -1)

    def joint2(P):
        k = step(0.38, 0.54, P[:, 1])
        return {"sock": 1 - k, "sock2": k}
    q = sheet(lambda u, v: sock(1 - u, v), (11, 9), (70, 110), 0.012, dyed(0.24))
    q.bone = joint2
    m.add(q.set(ghost=True), limb(ring_of((-0.43, 0.13, 2.72), 0.187, 13, out=(0, 1, 0)), [0.018] * 13, (4, 12), (12, 50), wood(), up=(0, 1, 0)).on("sock"))
    V = np.linspace(0, 1, 400)
    up = np.interp((1.62, 1.90), spline(np.column_stack([PROF, np.zeros(len(PROF))]), V)[:220, 1], V[:220])

    def band(u, v):
        p = wall(u, up[0] + (up[1] - up[0]) * v)
        a = 2 * np.pi * u
        tooth = 0.10 * np.abs(((u * 9) % 1) - 0.5) * 2 * step(0.25, 0.0, v)
        return p + np.stack([np.cos(a) * 0.035, np.sin(a) * 0.035, -tooth], -1)
    m.add(sheet(band, (28, 3), (170, 40), 0.016, dyed()).on("stack").set(ghost=True))
    flue_moves.clips(m)
    m.build(textures)
    return m
