"""An experiment (docs/schemes.md): out of a painted unit as it is, without baking anything, the picture by which any commander can colour it.
python3.13 tools/scheme_masks.py <out folder> wolf mothling ...   ->   <out>/<art>_s.png
red: light and shade, 128 is the colour itself. green: how much of it is the second colour. blue: the light. alpha: 255 less the player's accent.
Each unit needs a few words of its own (RULES): which bones, tones and places are the second colour, the light, the accent; the rest is the first."""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def rules_wolf(t):
    """Hide black; ribs, throat and the points of the mane red; eyes and fangs the light; the end of the tail the accent."""
    rib = t.bone("rib")
    mouth = t.hue(0, 0.09) * (t.sat > 0.30) * t.bone("head", "jaw")
    mane = t.cloth * step(0.50, 0.66, t.v)                                                        # its roots stay black
    fang = step(0.78, 0.83, t.v) * step(0.30, 0.22, t.sat) * t.bone("head", "jaw")
    return dict(second=np.max([mane, rib, mouth], 0), light=np.maximum(t.emit, fang), accent=t.bone("tail3", "tail2") * step(-0.56, -0.60, t.x))


def rules_mothling(t):
    """Fur and wings white; bands, socks, feelers, rims and the bow teal; eyes and the rings on the wings the light; the band round the neck the accent."""
    dark = step(0.43, 0.36, t.v)
    return dict(second=np.max([dark, t.cloth, t.bone("feel"), t.hue(0.02, 0.09) * (t.sat > 0.55) * 1.0], 0), light=t.emit, accent=t.cloth * step(0.345, 0.335, t.z))


def marks_wolf(t, r):
    """Drawn by place: a red bridge that splits over the brows, lips, and heat under the belly and on the claws."""
    y, face = np.abs(t.y), t.bone("head")
    bridge = step(0.030, 0.022, np.abs(y - 0.010 - 0.16 * np.clip(0.66 - t.x, 0, 1))) * step(0.700, 0.715, t.z) * step(0.47, 0.50, t.x)
    lip = step(0.700, 0.690, t.z + 0.10 * (t.x - 0.60)) * step(0.030, 0.045, y) * step(0.50, 0.54, t.x)
    claw = t.bone("paw") * step(0.55, 0.65, t.v)
    r["second"] = np.max([r["second"], face * bridge, face * lip, claw], 0)
    r["dim"] = 0.12 * t.bone("leg", "fore", "shin", "paw")
    return r


def marks_mothling(t, r):
    """Clean bands round the belly, and dark round the eyes."""
    back = t.bone("belly", "body") * step(-0.07, -0.09, t.x) * (1 - t.cloth)
    band = step(0.44, 0.34, np.abs(((t.x / 0.085) % 1) - 0.5) * 2)
    lid = t.bone("head") * step(0.074, 0.066, np.sqrt((t.x - 0.250) ** 2 + (np.abs(t.y) - 0.088) ** 2 + (t.z - 0.275) ** 2)) * (1 - t.emit)
    r["second"] = np.maximum(r["second"] * (1 - back), np.max([back * band, lid], 0))
    return r


RULES = {"wolf": rules_wolf, "mothling": rules_mothling}
MARKS = {"wolf": marks_wolf, "mothling": marks_mothling}


class Texels:
    """Each texel of a unit's picture: whose bone it is, where it lies, its colour."""

    def __init__(self, art):
        d = "art3d/units_painted/" + art
        a = np.asarray(Image.open(d + "_a.dds").convert("RGBA"), np.float32) / 255
        m = np.asarray(Image.open(d + "_m.dds").convert("RGBA").resize(a.shape[1::-1], Image.BILINEAR), np.float32) / 255
        b = open(d + ".glb", "rb").read()
        n = struct.unpack("<I", b[12:16])[0]
        j = json.loads(b[20:20 + n])
        blob = b[28 + n:]

        def read(i):
            x = j["accessors"][i]
            v = j["bufferViews"][x["bufferView"]]
            kind = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[x["componentType"]]
            w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[x["type"]]
            return np.frombuffer(blob, kind, x["count"] * w, v.get("byteOffset", 0) + x.get("byteOffset", 0)).reshape(-1, w)
        p = j["meshes"][0]["primitives"][0]
        at, uv, J, W = (read(p["attributes"][k]) for k in ("POSITION", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"))
        names = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
        own = J[np.arange(len(J)), W.argmax(1)]
        h, w = a.shape[:2]
        where = np.full((h, w), -1, np.int32)
        pos = np.zeros((h, w, 3), np.float32)
        for f in read(p["indices"]).reshape(-1, 3):
            q = uv[f] * (w, h) - 0.5
            lo, hi = np.maximum(np.floor(q.min(0)).astype(int), 0), np.minimum(np.ceil(q.max(0)).astype(int), (w - 1, h - 1))
            if (hi < lo).any():
                continue
            X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            (x0, y0), (x1, y1), (x2, y2) = q
            det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(det) < 1e-9:
                continue
            l0 = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / det
            l1 = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / det
            ok = (l0 > -0.02) & (l1 > -0.02) & (l0 + l1 < 1.02)
            L = np.stack([l0, l1, 1 - l0 - l1], -1)[ok]
            where[Y[ok], X[ok]] = own[f[L.argmax(1)]]
            pos[Y[ok], X[ok]] = L @ at[f]
        i = ndimage.distance_transform_edt(where < 0, return_distances=False, return_indices=True)   # the gaps take on what lies beside them
        self.own, pos = where[tuple(i)], pos[tuple(i)]
        self.names, self.rgb, self.cloth, self.emit = names, a[..., :3], step(0.3, 0.7, a[..., 3]), step(0.1, 0.4, m[..., 3])
        self.x, self.y, self.z = pos[..., 0], -pos[..., 2], pos[..., 1]
        self.v, low = self.rgb.max(-1), self.rgb.min(-1)
        self.sat = (self.v - low) / np.maximum(self.v, 1e-3)
        r, g, b_ = np.moveaxis(self.rgb, -1, 0)
        c = np.maximum(self.v - low, 1e-4)
        self.h = np.select([self.v == r, self.v == g], [((g - b_) / c) % 6, (b_ - r) / c + 2], (r - g) / c + 4) / 6

    def bone(self, *starts):
        ids = [i for i, n in enumerate(self.names) if n.startswith(starts)]
        return np.isin(self.own, ids).astype(np.float32)

    def hue(self, a, b):
        return ((self.h >= a) & (self.h <= b)).astype(np.float32)


def shade(t, zones, keep=0.35, wide=42):
    """The brush strokes without the colour: each place measured against what lies round it in the same zone. Of the difference
    between one old colour and the next a part stays (keep), or a body that was dark above and pale below would turn flat."""
    l = np.maximum(t.rgb @ (0.3, 0.59, 0.11), 0.02)
    out = np.zeros_like(l)
    for z in zones:
        z = np.maximum(z, 1e-4)
        near = ndimage.gaussian_filter(np.log(l) * z, wide) / ndimage.gaussian_filter(z, wide)
        all_ = (np.log(l) * z).sum() / z.sum()
        out += z * (np.log(l) - near + keep * (near - all_))
    return np.clip(0.5 + 0.42 * out / sum(np.maximum(z, 1e-4) for z in zones), 0, 1)


def picture(t, r):
    r = {k: np.clip(np.asarray(v, np.float32), 0, 1) for k, v in r.items()}
    r["second"] = r["second"] * (1 - r["light"])
    first = np.clip(1 - r["second"] - r["light"], 0, 1)
    s = np.clip(shade(t, [first, r["second"], r["light"]]) - r.get("dim", 0), 0, 1)
    return Image.fromarray((np.stack([s, r["second"], r["light"], 1 - r["accent"]], -1) * 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    for art in sys.argv[2:]:
        t = Texels(art)
        picture(t, RULES[art](t)).save(f"{sys.argv[1]}/{art}_s.png")
        picture(t, MARKS[art](t, RULES[art](t))).save(f"{sys.argv[1]}/{art}_marked_s.png")
        print(art)
