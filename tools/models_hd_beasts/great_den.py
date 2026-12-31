"""The Great Den: a mountain of boulders with a throat. Something lives in it that has never been seen whole; its eyes follow
whoever comes near. Tusks for gateposts, ribs through the roof, the pack's hides over all."""
import math

import numpy as np

import great_den_moves
from beasts_kit import Clay, Facing, bone, fur, hide, horn, lock, v3
from paint import mix, noise, plain, rgb, step
from shapes import Part, around, ball, both, limb, norm, sheet, spline, strap

GREY, WARM, DEEP, PALE = rgb("#5f5c66"), rgb("#6b5e54"), rgb("#2b272c"), rgb("#a39d98")
MOSS, EARTH, BLOOD = rgb("#5a5c32"), rgb("#4c3a2b"), rgb("#5a1418")


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def boulders():
    """(middle, half sizes, bone) of the left half and the middle line."""
    r = np.random.default_rng(21)
    j = lambda s: r.uniform(-s, s)
    out = []
    for a, R, z, s in ((40, 1.72, 0.42, 0.80), (75, 1.70, 0.40, 0.84), (110, 1.62, 0.46, 0.86), (146, 1.68, 0.40, 0.82), (180, 1.66, 0.46, 0.84)):
        t = math.radians(a + j(4) * (a < 180))
        out.append(((R * math.cos(t), R * math.sin(t) * (a < 180), z), (s * (1 + j(0.08)), s * (0.98 + j(0.08)), s * (0.92 + j(0.1))), "rocks"))
    for a, R, z, s in ((30, 1.22, 1.52, 0.62), (72, 1.12, 1.46, 0.74), (118, 1.14, 1.42, 0.72), (165, 1.10, 1.46, 0.72)):
        t = math.radians(a + j(5))
        out.append(((R * math.cos(t), R * math.sin(t), z + j(0.06)), (s * (1 + j(0.1)), s * (1 + j(0.1)), s * 0.80), "rocks2"))
    out += [((-0.10, 0.30, 2.02), (0.95, 0.80, 0.56), "cap"), ((0.72, 0.0, 2.10), (0.62, 0.72, 0.44), "cap"), ((-0.72, 0.16, 2.02), (0.60, 0.62, 0.46), "cap"), ((0.05, 0, 2.45), (0.58, 0.52, 0.34), "cap")]
    return out


def mound():
    c = Clay(0.028)
    c.ball((-0.1, 0, 0.6), (1.45, 1.42, 1.0), k=0.1, bone="rocks", tag="low")
    c.ball((-0.1, 0, 1.6), (0.9, 0.9, 0.8), k=0.1, bone="rocks2", tag="mid")
    for i, (at, s, b) in enumerate(boulders()):
        c.stone(at, np.array(s) * 1.03, 30 + i, bone=b, sides=at[1] > 0.01, tag={"rocks": "low", "rocks2": "mid", "cap": "top"}[b])
    # the brow over the gate
    c.stone((1.62, 1.02, 0.55), (0.46, 0.36, 0.72), 61, bone="rocks", sides=True, tag="low")
    c.stone((1.58, 0.90, 1.38), (0.44, 0.40, 0.42), 62, bone="rocks2", sides=True, tag="mid")
    c.stone((1.62, 0.36, 1.86), (0.46, 0.50, 0.34), 67, bone="rocks2", sides=True, tag="mid")
    # the throat
    c.tube([(2.7, 0, 0.62), (1.7, 0, 0.72), (0.8, 0, 0.72), (0.35, 0, 0.70)], [(0.80, 0.90), (0.76, 0.86), (0.60, 0.70), (0.30, 0.34)], k=0.05, bone="rocks", cut=True)
    # hollows with brood in them
    for at in PITS:
        o = norm(np.array([[at[0] + 0.1, at[1], (at[2] - 0.9) * 0.8]]))[0]
        c.ball(np.array(at) + o * 0.10, 0.24, k=0.07, bone="rocks", cut=True, sides=True)
    return c


PITS = ((0.95, 1.92, 0.62), (-0.55, 2.18, 0.75), (-1.80, 1.12, 0.80), (0.18, 1.66, 1.62))


def stone(P, N):
    """Chipped faces, split seams, and grooves where claws have gone up and down for years."""
    q = fold(P)
    a = noise(q, 0.42, 1, 3) - 0.5
    f = np.abs(noise(q, 0.30, 2, 4) - 0.5) * 2
    out = 0.05 * a - 0.040 * step(0.05, 0.0, f)
    s = noise(q @ np.array([[0.9, 0.1, 0.5], [0, 1, 0.2], [-0.5, 0, 0.9]]), 0.24, 1, 6)
    out += 0.030 * np.round(s * 4) / 4
    out += 0.012 * (noise(q, 0.09, 2, 7) - 0.5)
    gate = np.linalg.norm(q - (1.75, 1.05, 0.75), axis=1)
    claws = np.abs(((q[:, 0] - q[:, 1]) * 0.75 + 0.05 * q[:, 2]) / 0.10 % 1 - 0.5) * 2
    out -= 0.034 * step(0.35, 0.0, claws) * step(0.50, 0.25, gate)
    return np.where(q[:, 2] < 0.05, 0, out)


def rock_skin(c_):
    P = fold(c_.P)
    n = c_.noise(0.55, 3, 11)
    f = c_.noise(0.06, 3, 12)
    a = mix(np.tile(GREY, (c_.n, 1)), np.tile(WARM, (c_.n, 1)), step(0.35, 0.7, n))
    a = mix(a, np.tile(PALE, (c_.n, 1)), step(0.2, 0.9, c_.N[:, 2]) * 0.45)
    a = a * (0.80 + 0.22 * f)[:, None]
    a = mix(a, np.tile(EARTH, (c_.n, 1)), step(0.45, 0.05, P[:, 2] + 0.25 * (n - 0.5)) * 0.8)
    moss = step(0.50, 0.66, c_.noise(0.30, 3, 13)) * step(0.35, 0.75, c_.N[:, 2])
    a = mix(a, np.tile(MOSS, (c_.n, 1)) * (0.7 + 0.6 * f)[:, None], moss * 0.8)
    lichen = step(0.70, 0.74, c_.noise(0.10, 2, 14)) * (1 - moss) * step(0.0, 0.4, c_.N[:, 2])
    a = mix(a, np.tile(rgb("#b9a873"), (c_.n, 1)), lichen * 0.18)
    # the throat goes from raw red to nothing
    r = np.hypot(P[:, 1] / 0.86, (P[:, 2] - 0.70) / 0.98)
    inside = step(1.10, 0.96, r) * step(0.2, 0.35, P[:, 0])
    red = mix(np.tile(BLOOD, (c_.n, 1)), np.tile(rgb("#0a0407"), (c_.n, 1)), step(1.98, 1.50, P[:, 0]))
    a = mix(a, red, inside * 0.96)
    d = plain(c_, np.clip(a, 0, 1), 0.86 - 0.25 * inside, 0.0, 0.35, edge=np.clip(a * 1.35 + 0.08, 0, 1), edgy=0.45 * (1 - 0.9 * inside), dirt=0.9 * (1 - 0.6 * inside), seamy=0.9)
    d["h"] += 0.010 * f + 0.02 * moss * c_.noise(0.03, 2, 15) + 0.02 * inside * np.abs(np.sin(P[:, 0] * 22 + 2 * n))
    return d


def great_den(textures=True):
    m = Facing("great_den", "beasts", size=2048)
    b = m.bone
    b("rocks", (0, 0, 0))
    b("rocks2", (0, 0, 1.0), "rocks")
    b("cap", (0, 0, 1.8), "rocks2")
    b("eyes", (1.55, 0, 0.62), "rocks")
    b("lid", (1.80, 0, 0.60), "eyes")
    b("post.L", (1.95, 1.10, 0.05), "rocks")
    b("tusk.L", (1.10, 1.30, 1.75), "rocks2")
    b("ribs", (-0.80, 0, 1.70), "rocks2")
    b("fringe", (1.95, 0, 1.75), "rocks2")
    b("pelt", (0.05, 0, 2.70), "cap")
    for i in range(3):
        b(f"flap{i}.L", (1.10 * math.cos(FLAPS[i]), 1.10 * math.sin(FLAPS[i]), 2.45 - 0.05 * i), "cap")
    b("flapB", (-1.10, 0, 2.30), "cap")
    b("glow", (0, 0, 0.8), "rocks")
    b("tip", (2.2, 0, 1.0), "rocks")

    c = mound()
    c.fire()
    m.add(both(c.part(6500, [rock_skin], None, stone, off=0.006, soft=0.12, regions=lambda P, N: c.cuts(P, N) * 4 + 2 * (N[:, 2] > 0.6) + (N[:, 0] > 0.15), reach=0.12).warp(lambda v: np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], 0)]))))

    # the eyes, and the lids that close over them
    def burn(at):
        def skin(c_):
            q = (c_.P - at) / (1, 0.26, 0.165)
            d = np.hypot(q[:, 1], q[:, 2])
            a = mix(np.tile(rgb("#fff4b8"), (c_.n, 1)), np.tile(rgb("#ff7d12"), (c_.n, 1)), step(0.15, 0.85, d))
            slit = step(0.95, 0.70, np.hypot(q[:, 1] / 0.20, q[:, 2] / 0.90))
            a = mix(a, np.tile(rgb("#1a0505"), (c_.n, 1)), slit)
            k = plain(c_, a, 0.15, dirt=0, edgy=0)
            k["emit"] = (1 - slit).astype(np.float32)
            return k
        return skin
    at = v3(1.80, 0.34, 0.60)
    m.add(both(ball(1.0, 10, 30, burn(at)).scale(0.12, 0.24, 0.165).rot("x", 16).rot("y", -38).move(*at).on("lid").set(dens=1.1, ghost=True)))

    # nothing to see but the dark, and a trodden sill before it
    def pitch(c_):
        x = c_.P[:, 0]
        n_ = c_.noise(0.10, 3, 91)
        a = mix(np.tile(rgb("#070305"), (c_.n, 1)), np.tile(rgb("#3b1a16"), (c_.n, 1)), step(1.55, 2.15, x + 0.2 * (n_ - 0.5)))
        return plain(c_, a * (0.8 + 0.4 * n_)[:, None], 0.95, edgy=0.1, dirt=0.0)
    def floor(u, v):
        x = 0.45 + 1.75 * v
        w = 0.80 * np.minimum(1, 0.75 + 0.4 * v) * (1 - np.clip((v - 0.9) / 0.1, 0, 1) ** 2 * 0.35)
        return np.stack([x, (u - 0.5) * 2 * w, 0.018 + 0.05 * np.abs(u - 0.5) ** 2 + 0.25 * np.clip(0.25 - v, 0, 1)], -1)
    m.add(sheet(floor, (5, 6), (40, 50), 0.012, pitch, bump=lambda u, v: 0.008 * np.sin(u * 23) * np.sin(v * 31)).on("rocks").set(dens=0.4, ghost=True))

    # gateposts: tusks that nearly meet
    old = lambda l, d=0.36: bone("#d6c39a", "#5a4130", "#f7ecd0", l, 0.45, cracks=1.0, dark=d)
    m.add(both(horn([(1.22, 0.80, 1.74), (1.96, 1.18, 1.20), (2.18, 1.02, 0.42), (2.32, 0.52, 0.16), (2.36, 0.12, 0.26)], 0.265, old(2.6), (12, 14), (54, 140), rings=0.022, flat=0.95, blunt=2.2).on("post.L").set(dens=0.8)))
    m.add(both(horn([(1.10, 1.02, 1.55), (1.28, 1.52, 1.80), (1.34, 1.94, 2.35), (1.24, 1.98, 3.10), (1.02, 1.62, 3.80)], 0.285, old(2.9), (12, 14), (54, 150), rings=0.022, flat=0.95, blunt=2.1).on("tusk.L").set(dens=0.8)))
    tie = hide("#5b3820", 0.8, dirt=0.6)
    gold = hide("#a87a34", 0.45)
    for path, bn, spots, r in (([(1.10, 1.02, 1.55), (1.28, 1.52, 1.80), (1.34, 1.94, 2.35), (1.24, 1.98, 3.10), (1.02, 1.62, 3.80)], "tusk.L", ((0.36, 0.10, tie), (0.41, 0.055, gold), (0.70, 0.07, tie)), 0.29), ([(1.22, 0.80, 1.74), (1.96, 1.18, 1.20), (2.18, 1.02, 0.42), (2.32, 0.52, 0.16), (2.36, 0.12, 0.26)], "post.L", ((0.27, 0.12, tie), (0.33, 0.055, gold)), 0.27)):
        for t, w, sk in spots:
            p, q = spline(path, np.array([t]))[0], spline(path, np.array([t + 0.01]))[0]
            R = r * (1 - t ** 2.15) + 0.012
            d = norm((q - p)[None])[0]
            s = norm(np.cross((1.0, 0.1, 0), d)[None])[0]
            u = np.cross(d, s)
            an = np.arange(12) / 12 * 2 * math.pi
            O = s * np.cos(an)[:, None] + u * np.sin(an)[:, None]
            m.add(both(strap(p + O * R, O, w, 0.030, sk, True, 12, 60).on(bn).set(dens=0.6)))
    # ribs through the roof behind, the largest in the middle
    for i, (x, out, h, r) in enumerate(((-0.55, 0.62, 1.55, 0.170), (-1.05, 0.66, 1.42, 0.160), (-1.52, 0.52, 1.10, 0.135))):
        z = (2.05, 1.92, 1.62)[i]
        y = 0.72
        m.add(both(horn([(x, y, z - 0.25), (x - 0.08, y + out * 0.85, z + h * 0.35), (x - 0.20, y + out, z + h * 0.72), (x - 0.38, y + out * 0.45, z + h)], r, old(1.8), (9, 9), (40, 90), rings=0.014, flat=0.75, blunt=2.3).on("ribs").set(dens=0.7)))

    # the pelt: hides sewn together, over the top of everything
    from scipy import ndimage
    zs = c.lo[2] + np.arange(c.n[2]) * c.cell
    solid = c.F < 0
    high = np.where(solid.any(2), zs[c.n[2] - 1 - solid[:, :, ::-1].argmax(2)], 0.0)
    high = ndimage.grey_dilation(high, 5)
    high = np.maximum(ndimage.gaussian_filter(high, 4), high)
    high = ndimage.gaussian_filter(high, 2.0)

    def height(x, y):
        return ndimage.map_coordinates(high, np.stack([((x - c.lo[0]) / c.cell).ravel(), ((y - c.lo[1]) / c.cell).ravel()]), order=1, mode="nearest").reshape(x.shape)

    def pelt(u, v):
        a = u * 2 * math.pi
        lobe = 0.5 + 0.5 * np.cos(a * 7)
        R = 1.16 + 0.34 * lobe ** 0.7 + 0.05 * np.sin(a * 3 + 1)
        r = 0.02 + R * v
        x, y = 0.02 + r * np.cos(a), r * np.sin(a)
        z = height(x, y)
        z = np.maximum(z, 2.02 - 0.55 * np.maximum(v - 0.72, 0)) + 0.095 + 0.018 * np.sin(a * 14) * v
        return np.stack([x, y, z], -1)

    def dyed_hide(c_):
        a = np.arctan2(c_.P[:, 1], c_.P[:, 0] - 0.02)
        r = np.hypot(c_.P[:, 1], c_.P[:, 0] - 0.02)
        n = c_.noise(0.30, 3, 31)
        f = c_.noise(0.05, 3, 32)
        lobe = np.abs((a / (2 * math.pi) * 7 + 0.5) % 1 - 0.5) * 2      # 1 between two hides
        col = np.tile(np.array((0.66, 0.63, 0.64), np.float32), (c_.n, 1)) * (0.66 + 0.45 * n + 0.18 * f)[:, None]
        fade = step(1.02, 1.30, r + 0.12 * (n - 0.5))
        col = mix(col, np.tile(rgb("#6b5238"), (c_.n, 1)) * (0.8 + 0.5 * f)[:, None], fade)
        seam = step(0.94, 0.98, lobe)
        near = np.abs(lobe - 0.90) < 0.07
        st = near & (np.sin(r * 85) > 0.1) & (r > 0.25)
        d = plain(c_, col, 0.92, edgy=0.4, dirt=0.7, seamy=0.6)
        d["team"] = (1 - fade).astype(np.float32)
        d["h"] += 0.010 * f - 0.03 * seam + 0.02 * st
        d["col"] = mix(d["col"], np.tile(rgb("#d9c49a"), (c_.n, 1)), st * 0.8)
        d["team"] = d["team"] * (1 - st * 0.9)
        # a paw, burnt in, on the front hides
        for sgn in (1,):
            x, y = c_.P[:, 0] - 0.78, c_.P[:, 1]
            k = step(0.21, 0.18, np.hypot((x + 0.10) / 0.85, y / 1.15))
            for yy, xx in ((-0.24, 0.10), (-0.085, 0.20), (0.085, 0.20), (0.24, 0.10)):
                k = np.maximum(k, step(0.082, 0.062, np.hypot((x - xx) / 1.35, y - yy)))
            d["col"] = mix(d["col"], np.tile(rgb("#ead9b4"), (c_.n, 1)), k * 0.92)
            d["team"] = d["team"] * (1 - k)
        return d
    s = sheet(pelt, (43, 8), (280, 60), 0.030, dyed_hide)
    # the sheet's seam would show as an edge: both ends lie on one another

    def pelt_bones(P):
        a, r = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1])
        out = np.clip((r - 0.80) / 0.45, 0, 1)
        W = {"pelt": 1 - out}
        names = [(f"flap{i}.L", FLAPS[i]) for i in range(3)] + [(f"flap{i}.R", -FLAPS[i]) for i in range(3)] + [("flapB", math.pi)]
        K = np.stack([np.exp(-((((a - t) + math.pi) % (2 * math.pi) - math.pi) / 0.35) ** 2) for _, t in names], 1) + 1e-6
        K = np.where(K >= np.sort(K, 1)[:, -2][:, None], K, 0)
        K /= K.sum(1, keepdims=True)
        for (n, _), k in zip(names, K.T):
            W[n] = out * k
        return W
    for i, (f_, u_) in enumerate(zip(s.lo.f, s.lo.uv)):      # laid flat from above, or the middle is drawn to threads
        back = s.lo.q[list(f_), 2].mean() < -0.5
        s.lo.uv[i] = [(float(s.lo.v[k][0]) * (0.5 if back else 1) + (50 if back else 0), float(s.lo.v[k][1]) * (-0.5 if back else 1)) for k in f_]
    s.bone = pelt_bones
    m.add(s.set(dens=1.0, reach=0.10))
    # bone pegs that hold it, and long hair at its rim
    shag = fur(lambda P: np.tile(rgb("#6b4f36"), (len(P), 1)), tip=1.5, root=0.5, vary=0.35, calm=0.4)
    red = fur("#8a8080", tip=1.2, root=0.35, team=1.0, vary=0.35, calm=0.4)
    n = 0
    rnd = np.random.default_rng(5)
    names = [(f"flap{i}.L", FLAPS[i]) for i in range(3)] + [("flapB", math.pi)]
    for k in range(14):
        a = (k + 0.5) / 14 * math.pi
        R = 1.16 + 0.34 * (0.5 + 0.5 * math.cos(a * 7)) ** 0.7 + 0.05 * math.sin(a * 3 + 1)
        p = pelt(np.array([[a / (2 * math.pi)]]), np.array([[0.93]]))[0, 0]
        o = v3(math.cos(a), math.sin(a), 0.6)
        d = v3(math.cos(a), math.sin(a), -0.75)
        L = rnd.uniform(0.26, 0.40)
        bn = min(names, key=lambda q: abs(q[1] - a))[0]
        m.add(both(lock([p - (0, 0, 0.02), p + d * L * 0.5 + (0, 0, 0.06), p + d * L], 0.25, o, 0.35, shag, (4, 4), (28, 28), seed=n).on(bn).set(dens=0.55)))
        n += 1
    # hair over the gate, in the owner's colour
    for row, (cnt, z0, L) in enumerate(((7, 1.80, 0.32), (6, 1.92, 0.32))):
        for k in range(cnt):
            y = (k + (0.5 if row else 0)) * 0.150
            z = z0 - 0.42 * (y / 1.0) ** 2.2
            p0 = v3(2.06 - 0.10 * row - 0.16 * y ** 2, y, z)
            l = L * rnd.uniform(0.8, 1.15)
            q = lock([p0 - (0.10, 0, -0.08), p0 + (0.07, 0.02 * y, -l * 0.40), p0 + (0.02, 0.05 * y, -l)], 0.24, (1, 0.25 * y, 0.35), 0.34, red, (4, 5), (30, 34), seed=n, root=0.8).on("fringe").set(dens=0.75, ghost=True)
            n += 1
            m.add(q if y == 0 else both(q))

    # the brood in its hollows
    def amber(c_):
        n_ = c_.noise(0.10, 2, 81)
        look = np.clip(np.abs(c_.N[:, 2]) * 0.5 + 0.6 * n_, 0, 1)
        a = mix(np.tile(rgb("#ffcf55"), (c_.n, 1)), np.tile(rgb("#c94c0c"), (c_.n, 1)), look)
        curl = step(0.60, 0.70, c_.noise(0.09, 2, 82))
        a = mix(a, np.tile(rgb("#6a1f08"), (c_.n, 1)), curl * 0.8)
        k = plain(c_, a, 0.2, dirt=0, edgy=0.2)
        k["emit"] = (0.85 * (1 - 0.6 * curl)).astype(np.float32)
        return k
    for i, at in enumerate(PITS):
        o = norm(np.array([[at[0] + 0.1, at[1], (at[2] - 0.9) * 0.8]]))[0]
        for k, (du, dz, r) in enumerate(((0.0, 0.03, 0.150), (0.13, -0.07, 0.105), (-0.13, -0.06, 0.100))):
            side = norm(np.cross((0, 0, 1.0), o)[None])[0]
            p = c.onto((np.array(at) + o * 0.05 + side * du + (0, 0, dz))[None], 0.03, 4)[0]
            m.add(both(ball(1.0, 7, 26, amber).scale(r, r, r * 1.25).move(*p).on("glow").set(dens=0.6, ghost=True)))
    # what was carried home, trodden earth
    old_b = bone("#cdbb94", "#7a6246", None, 0.6, 0.6, cracks=0.9)
    for x, y, a, l in ((2.05, 1.62, 40, 0.62), (2.30, 1.30, -25, 0.42), (-2.00, 1.55, 100, 0.55), (0.55, 2.30, 15, 0.50), (-1.05, -2.22, 160, 0.60), (2.12, -1.72, -60, 0.55)):
        t = math.radians(a)
        d = v3(math.cos(t), math.sin(t), 0) * l / 2
        z = 0.075
        p = limb([v3(x, y, z) - d, v3(x, y, z + 0.015) - d * 0.75, v3(x, y, z + 0.02), v3(x, y, z + 0.015) + d * 0.75, v3(x, y, z) + d], [0.072, 0.045, 0.036, 0.045, 0.075], (6, 6), (24, 40), old_b, up=(0, 0, 1))
        m.add(p.on("rocks").set(dens=0.5))
    skull = Clay(0.016)
    skull.ball((0, 0, 0.17), (0.20, 0.155, 0.15), k=0.04, bone="rocks", tag="s")
    skull.tube([(0.10, 0, 0.13), (0.36, 0, 0.08)], [(0.10, 0.09), (0.06, 0.05)], k=0.05, bone="rocks", tag="s")
    skull.ball((0.13, 0.095, 0.17), 0.050, k=0.02, bone="rocks", cut=True, sides=True)
    skull.fire()
    for x, y, a, sc in ((2.22, 1.98 - 0.12, -30, 1.0), (-1.75, -1.95, 200, 0.9)):
        q = skull.part(150, [bone("#d4c39c", "#8a7050", None, 0.02, 0.55, dark=0.2)], None, off=0.0)
        g = both(q)
        for p in g:
            vn = q.vn * ((1, -1, 1) if p is not q else 1)
            p.scale(sc).rot("z", a).move(x, y, 0)
            p.bone = "rocks"
            R = np.array(Matrix.Rotation(math.radians(a), 3, "Z"))
            p.own = vn @ R.T
        m.add(g)
    great_den_moves.clips(m)
    m.build(textures)


from mathutils import Matrix  # noqa: E402

FLAPS = (math.radians(12), math.radians(62), math.radians(118))
