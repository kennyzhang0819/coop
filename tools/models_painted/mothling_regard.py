"""An experiment (docs/schemes.md): the Mothling painted anew by hand in the colours of the Regard: white as ivory, teal where it is hinged or
looks. No ribbon round its neck but a collar. The body, the bones and the clips are the Mothling's."""
import numpy as np

import brush
import paint
from beasts_brush import painted, strands, tile
from brush import mix, norm, step

WHITE, WARM, COOL, TEAL, DEEP, LIGHT = "#f4f6f2", "#efe6d2", "#c3d6d4", "#0fa89a", "#0a5a58", "#7ffff0"
fold = lambda P: P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def mothling_regard(textures=True):
    brush.TONES[:] = [0.10, 0.90]
    m = painted("mothling")
    eye0 = np.array((0.250, 0.088, 0.275))

    def fluff(old):
        def skin(t):
            d = old(t)                                                        # its scales stay, as light and shade
            x, y, z = fold(t.P).T
            T = lambda c: tile(c, t.n)
            l = d["col"] @ np.array((0.3, 0.59, 0.11), np.float32)
            H = step(0.135, 0.15, x + 0.2 * (z - 0.25))
            back = step(-0.08, -0.10, x)
            base = mix(T(COOL), T(WHITE), step(0.17, 0.26, z))
            base = mix(base, T(WARM), step(0.30, 0.36, z) * 0.6)
            ring = np.abs(((x / 0.085) % 1) - 0.5) * 2
            band = back * step(0.50, 0.36, ring)
            a = mix(base, mix(T(DEEP), T(TEAL), step(0.16, 0.25, z)), band)
            a = mix(a, T(TEAL), H * step(0.028, 0.018, y) * step(0.26, 0.28, z))
            a = mix(a, T(DEEP), H * step(0.205, 0.195, z))
            lid = np.linalg.norm(fold(t.P) - eye0, axis=1)
            a = mix(a, T(DEEP), H * step(0.072, 0.064, lid))
            k = np.clip(l / np.maximum(np.where(band > 0.5, 0.27, 0.52), 0.05), 0.55, 1.22)
            d["col"] = np.clip(a * (1 + (k - 1) * (1 - H) * 0.75)[:, None], 0, 1)
            return d
        return skin

    def eye(t):
        q = norm(fold(t.P) - eye0)
        front = q @ norm(np.array([[0.72, 0.62, 0.10]]))[0]
        up = q @ norm(np.array([[0.45, 0.4, 0.8]]))[0]
        ray = 0.5 + 0.5 * np.sin(np.arctan2(q[:, 2], q[:, 0] - q[:, 1]) * 18)
        a = mix(tile("#072a2e", t.n), mix(tile(DEEP, t.n), tile(TEAL, t.n), ray), step(0.45, 0.62, front))
        slit = step(0.16, 0.10, np.abs(q @ norm(np.array([[-0.62, 0.72, 0.0]]))[0])) * step(0.60, 0.72, front)
        a = mix(a, tile("#d9fffa", t.n), slit)
        a = mix(a, tile("#ffffff", t.n), step(0.95, 0.97, up) * (1 - slit))
        d = paint.plain(t, a, 0.3, edgy=0.0, dirt=0.0)
        d["emit"] = np.maximum(slit, 0.35 * step(0.45, 0.62, front) * ray).astype(np.float32)
        return d

    def banner(t):
        """A wing is a lid: ivory ribs, a teal hem, and an eye that looks."""
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        T = lambda c: tile(c, t.n)
        hem = np.maximum(step(0.88, 0.91, v + 0.02 * np.sin(u * 20)), np.maximum(step(0.07, 0.04, u), step(0.93, 0.96, u)))
        e = np.hypot((u - 0.50) * 0.9, v - 0.58)
        a = mix(T(COOL), T(WHITE), step(0.10, 0.40, v))
        rib = np.abs((((u - 0.5) / (0.35 + 0.65 * v) * 5) % 1) - 0.5) * 2
        a = mix(a, T("#a9c2c0"), step(0.86, 0.97, rib) * step(0.235, 0.26, e) * 0.8)
        a = mix(a, T(WARM), step(0.25, 0.9, u) * step(0.5, 0.9, v) * 0.5)
        a = mix(a, mix(T(DEEP), T(TEAL), step(0.3, 0.8, v)), hem)
        a = mix(a, T(DEEP), step(0.215, 0.20, e))
        ring = step(0.17, 0.155, e)
        a = mix(a, mix(T(TEAL), T(LIGHT), step(0.15, 0.07, e)), ring)
        slit = step(0.030, 0.020, np.abs(u - 0.50)) * step(0.125, 0.110, np.abs(v - 0.58))
        a = mix(a, T("#062226"), slit)
        d = paint.plain(t, a, 0.9, edgy=0.2)
        d["emit"] = (0.6 * ring * (1 - slit)).astype(np.float32)
        return d

    def leg(t):
        z = t.P[:, 2]
        a = mix(tile(WHITE, t.n), tile(COOL, t.n), step(0.17, 0.12, z))
        a = mix(a, tile(DEEP, t.n), step(0.075, 0.055, z))
        a = mix(a, tile(TEAL, t.n), step(0.012, 0.006, np.abs(z - 0.085)))
        return paint.plain(t, a, 0.9, edgy=0.4)
    jaw = lambda t: paint.plain(t, mix(tile(DEEP, t.n), tile(LIGHT, t.n), step(0.03, 0.09, t.q[:, 0])), 0.6, edgy=0.5)
    feel = lambda t: paint.plain(t, mix(mix(tile(TEAL, t.n), tile(LIGHT, t.n), step(0.10, 0.20, np.abs(t.P[:, 0] - 0.25))), tile(DEEP, t.n), step(0.012, 0.006, np.abs(t.q[:, 0]))), 0.9, edgy=0.3)
    plate = lambda t: paint.plain(t, mix(tile(TEAL, t.n), tile("#3fd0c0", t.n), step(0.2, 0.9, np.sin(t.q[:, 0] * 130))), 0.7, edge=LIGHT, edgy=0.6)

    def band(t):
        d = paint.plain(t, tile((0.55, 0.55, 0.55), t.n), 0.8, edgy=0.4)
        d["team"][:] = 1.0
        return d
    keep = []
    for k, p in enumerate(m.parts):
        b = p.bone if isinstance(p.bone, str) else ""
        silk = p.name != "ruff" and p.ghost and b == "body"
        if silk and p.lo.v[:, 2].max() > 0.40:                                  # the bow and its ends
            continue
        if p.name == "ruff":
            p.skins = [strands("#e6ebe6", tip=1.08, root=0.62)]
        elif silk:
            p.skins = [band] * len(p.skins)
        elif b.startswith("wing"):
            p.skins = [banner] * len(p.skins)
        elif b.startswith("feel"):
            p.skins = [feel] * len(p.skins)
        elif b.startswith("jaw"):
            p.skins = [jaw] * len(p.skins)
        elif b.startswith(("hip", "knee")):
            p.skins = [leg] * len(p.skins)
        elif b == "head" and p.ghost:
            p.skins = [eye] * len(p.skins)
        elif k < 2:
            p.skins = [fluff(s) for s in p.skins]
        keep.append(p)
    m.parts = keep
    m.name = "mothling_regard"
    m.build(textures)
    return m
