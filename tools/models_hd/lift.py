"""python3.13 tools/models_hd/lift.py <name> ..., then pack.gd on art3d/units_hd/lifted: an experiment. Takes a unit of tools/models/ as it is, shapes, bones and
clips, and gives it this kit's surface: uv, normal map, soft shade, wear, dirt. Nothing is modelled anew. The ramp a part was
painted with says what it is made of."""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(os.path.dirname(HERE), "models"))

import kit
import numpy as np
from mathutils import Euler, Matrix, Vector

import model
import paint
from paint import *
from shapes import Geo, Part


def hide(col):
    def skin(c):
        n, f = c.noise(0.2, 4, 3), c.noise(0.035, 3, 4)
        folds = np.abs(c.noise(0.09, 2, 5, (0.45, 1, 1)) - 0.5) * 2
        d = plain(c, np.tile(rgb(col), (c.n, 1)) * (0.7 + 0.45 * n + 0.15 * f)[:, None], 0.8, 0.0, edgy=0.5)
        d["h"] += 0.006 * step(0, 0.35, folds) + 0.004 * f
        d["col"] *= (0.72 + 0.28 * step(0, 0.3, folds))[:, None]
        return d
    return skin


def horn(col):
    """Shell, horn, claw: grown in layers."""
    def skin(c):
        n = c.noise(0.12, 3, 6)
        g = c.noise(0.05, 3, 7, (0.5, 1, 2.4))
        cut = step(0.76, 0.82, c.noise(0.05, 2, 8, (0.3, 1, 2.5)))
        d = plain(c, np.tile(rgb(col), (c.n, 1)) * (0.62 + 0.4 * n + 0.22 * g)[:, None], 0.55, 0.0, 0.6, edge=np.clip(rgb(col) * 1.4 + 0.1, 0, 1), edgy=0.75)
        d["h"] += 0.004 * g - 0.003 * cut
        d["col"] *= (1 - 0.3 * cut)[:, None]
        return d
    return skin


def bark(col):
    def skin(c):
        r = np.abs(c.noise(0.05, 3, 9, (1, 1, 5)) - 0.5) * 2
        d = plain(c, np.tile(rgb(col), (c.n, 1)) * (0.6 + 0.5 * step(0, 0.5, r) + 0.2 * (c.noise(0.15, 3, 10) - 0.5))[:, None], 0.85, 0.0, edgy=0.6)
        d["h"] += 0.012 * step(0, 0.45, r)
        return d
    return skin


def leafy(col):
    def skin(c):
        n = c.noise(0.05, 3, 11)
        d = plain(c, np.tile(rgb(col), (c.n, 1)) * (0.8 + 0.4 * n)[:, None], 0.55, 0.0, edgy=0.8, dirt=0.4)
        d["h"] += 0.003 * n
        return d
    return skin


STUFF = {"mech": steel, "gold": lambda c: gold(c), "cloth": lambda c: cloth(c), "leather": lambda c: leather(c), "ink": lambda c: ink(c), "parchment": lambda c: cloth(c), "hide": hide, "mane": hide,
         "shell": horn, "bone": horn, "rock": bark, "bark": bark, "leaf": leafy, "moss": hide, "petal": leafy, "white": steel}


def skin_of(p):
    """What an old part looks like, at every texel."""
    def skin(c):
        if p.mat == "glow":
            near = c.P if len(c.P) else c.P
            keep, back = np.unique(np.round(near, 2), axis=0, return_inverse=True)
            lin = np.array([p.flat_glow(q) for q in keep])[back.ravel()]
            d = plain(c, np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.maximum(lin, 0) ** (1 / 2.4) - 0.055).astype(np.float32), 0.4, dirt=0.0, edgy=0.0)
            d["emit"][:] = 1
            return d
        if p.paint:
            key = np.round(np.column_stack([c.P, c.N * 0.2]), 2)
            keep, back = np.unique(key, axis=0, return_inverse=True)
            got = [p.paint(k[:3], Vector(k[3:] * 5)) for k in keep]
            got = [g if isinstance(g, tuple) else (g, p.lift) for g in got]
            ramps, lifts = np.array([g[0] for g in got])[back.ravel()], np.array([g[1] for g in got], np.float32)[back.ravel()]
        else:
            ramps, lifts = np.full(c.n, p.ramp), np.full(c.n, p.lift, np.float32)
        out = None
        for r in np.unique(ramps):
            d = STUFF[r.split("_")[0]](kit.RAMPS[r][2])(c)
            out = d if out is None else lay(out, d, (ramps == r).astype(np.float32))
        out["col"] = np.clip(out["col"] * (1 + 1.2 * lifts)[:, None], 0, 1)
        if p.mat == "team":
            out["team"][:] = 1
        return out
    return skin


class Lifted(model.Model):
    def __init__(self, name, faction, ground=True):
        super().__init__(name, faction, ground)
        self.old = []

    def add(self, *parts, bone=None):
        for p in parts:
            if isinstance(p, (list, tuple)):
                self.add(*p, bone=bone)
                continue
            if bone:
                p.bone = bone
            self.old.append(p)
        return parts[0] if len(parts) == 1 else parts

    def clip(self, name, seconds, fn, loop=False, **info):
        def pose(p, t):
            for b, x in fn(t).items():
                x = {"r": x} if isinstance(x, tuple) else x
                p.r[b] = Euler([math.radians(a) for a in x.get("r", (0, 0, 0))]).to_matrix()
                p.p[b] = Vector(x.get("p", (0, 0, 0)))
                p.size(b, x.get("s", 1.0))
        super().clip(name, seconds, pose, loop, None, **info)

    def build(self, textures=True):
        for p in self.old:
            g = Geo(p.v, p.f)
            q = Part(g, g.copy(), skin_of(p))
            q.soft = p.smooth
            q.reach = 0.01
            if isinstance(p.bone, str):
                q.bone = p.bone
            else:
                def many(v, f=p.bone):
                    rows = [f(x) for x in v]
                    return {b: np.array([r.get(b, 0.0) for r in rows]) for b in {k for r in rows for k in r}}
                q.bone = many
            self.parts.append(q)
        super().build(textures)


if __name__ == "__main__":
    model.OUT = os.path.join(model.OUT, "lifted")
    kit.Model = Lifted
    for name in sys.argv[1:]:
        for place in ("humans", "beasts", "plants"):
            mod = importlib.import_module(place)
            mod.Model = Lifted
            if hasattr(mod, name):
                getattr(mod, name)()
