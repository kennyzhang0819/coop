"""Out of a painted unit as it is, without baking anything, the picture by which a commander's colours go on it (docs/schemes.md).
python3.13 tools/scheme_masks.py wolf great_den ...   ->   art3d/units_painted/<art>_s.dds   (out=<folder>: as .png there, to look at)
red: light and shade, 128 is the colour itself. green: how much of it is the second colour. blue: the light. alpha: 255 less the player's accent.
Light and accent both full: cut away, for cloth and flags that nobody here wears.
Each unit needs a few words of its own (RULES): which bones, tones and places are the second colour, the light, the accent; the rest is the first."""
import json
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image
from scipy import ndimage

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def pale(t, v=0.56, sat=0.34):
    """Bone, horn, teeth."""
    return step(v - 0.05, v + 0.03, t.v) * step(sat + 0.05, sat - 0.05, t.sat)


def gum(t):
    return t.hue(0, 0.09) * (t.sat > 0.30)


def wolf(t):
    """Hide black; ribs, throat and the points of the mane red, a red bridge that splits over the brows; eyes and fangs the light; the end of the tail the accent."""
    y, face = np.abs(t.y), t.bone("head")
    bridge = step(0.030, 0.022, np.abs(y - 0.010 - 0.16 * np.clip(0.66 - t.x, 0, 1))) * step(0.700, 0.715, t.z) * step(0.47, 0.50, t.x)
    lip = step(0.700, 0.690, t.z + 0.10 * (t.x - 0.60)) * step(0.030, 0.045, y) * step(0.50, 0.54, t.x)
    fang = step(0.78, 0.83, t.v) * step(0.30, 0.22, t.sat) * t.bone("head", "jaw")
    return dict(second=[t.cloth * step(0.50, 0.66, t.v), t.bone("rib"), gum(t) * t.bone("head", "jaw"), face * bridge, face * lip, t.bone("paw") * step(0.55, 0.65, t.v)],
                light=[t.emit, fang], accent=t.bone("tail3", "tail2") * step(-0.56, -0.60, t.x), dim=0.12 * t.bone("leg", "fore", "shin", "paw"))


def snapper(t):
    """A black shell whose plates have red in the middle, as coals lie in ash; horns red with a glowing point; a red stripe down the beak."""
    horn = pale(t) * t.bone("shell", "tail", "neck", "head", "jaw") * np.maximum(t.z > 0.56, 1 - t.bone("shell"))
    rim = pale(t, 0.52, 0.30) * t.bone("shell") * (t.z < 0.40)
    beak = t.bone("head") * step(0.88, 0.92, t.x)
    stripe = beak * step(0.045, 0.030, np.abs(t.y))
    return dict(second=[t.cloth, horn * (1 - beak), rim, stripe, gum(t) * t.bone("head", "jaw"), pale(t, 0.5) * t.bone("paw")],
                light=[t.emit, horn * step(0.74, 0.80, t.z) * t.bone("shell")], accent=t.bone("tail2") * step(-0.86, -0.90, t.x), dim=0.10 * t.bone("leg", "fore", "shin", "paw"))


def quillback(t):
    """Quills black at the root, then red, the very points the light. Its skull is a red mask."""
    quill = t.bone("fan", "shot")
    skull = pale(t, 0.52, 0.38) * t.bone("head")
    end = quill * t.cloth * step(0.46, 0.62, t.v)
    return dict(second=[quill * t.cloth, quill * pale(t, 0.62, 0.30) * 0.9, skull, gum(t) * t.bone("jaw") * 0.7, pale(t, 0.5) * t.bone("paw")],
                light=[t.emit, end * step(0.58, 0.70, t.v) * 0.6], accent=t.bone("ear") * step(0.72, 0.75, t.z), dim=0.10 * t.bone("leg", "fore", "shin", "paw"))


def croc(t):
    """Black hide, a back of red plates, and ribs that glow toward their points like iron drawn out of a fire."""
    rib = t.bone("rib")
    tooth = pale(t, 0.62, 0.30) * t.bone("head", "jaw")
    brow = t.bone("head") * step(0.030, 0.020, np.abs(np.abs(t.y) - 0.055 - 0.10 * np.clip(1.20 - t.x, 0, 1) ** 2)) * step(0.40, 0.43, t.z)
    return dict(second=[t.cloth, rib, pale(t) * t.bone("body", "chest", "tail", "paw", "neck"), gum(t) * t.bone("head", "jaw") * (t.v > 0.4), brow],
                light=[t.emit, tooth, rib * step(0.74, 0.92, t.z)], accent=t.bone("tail3"), deep=[rib * step(0.70, 0.45, t.z)], dim=0.10 * t.bone("leg", "fore", "shin", "paw"))


def rhino(t):
    """A black hill with one burning horn. The plates have red edges, the mane is soot with red points; flag and pole are gone."""
    horn = t.bone("horn")
    plate, slate = t.bone("side"), t.bone("slate")
    pole = t.bone("slate2") * (t.z > 1.48) * (t.x > -0.50) * (np.abs(t.y) < 0.075) * (1 - pale(t, 0.60, 0.20) * (t.x < -0.44))
    brow = t.bone("head") * pale(t)
    return dict(second=[horn * step(1.30, 1.44, t.x), t.cloth * t.bone("mane") * step(0.44, 0.58, t.v), plate * pale(t, 0.52), slate * pale(t), brow, t.bone("tail2", "paw") * pale(t, 0.5), gum(t) * t.bone("jaw")],
                light=[t.emit, horn * step(1.45, 1.95, t.z)], accent=t.bone("ear") * step(1.28, 1.32, t.z), deep=[horn * step(1.60, 1.35, t.x)], cut=[t.bone("flag"), pole], dim=0.10 * t.bone("leg", "fore", "shin", "paw"))


def pack_alpha(t):
    return dict(second=[t.cloth], light=[t.emit], accent=0 * t.z)


def great_den(t):
    """A heap of burnt stone with its tusks red to the point; eggs, eyes and throat glow. No cloth on it but the two ribbons."""
    tusk = t.bone("tusk", "ribs", "post")
    band = tusk * (t.sat > 0.55) * (1 - t.cloth)
    hide = t.bone("flap", "pelt")
    return dict(second=[tusk * (1 - band), t.bone("fringe"), hide * t.cloth],
                light=[t.emit, tusk * step(2.55, 3.35, t.z), band * 0.8], accent=t.bone("tusk") * t.cloth, deep=[tusk * step(1.9, 0.9, t.z)], dim=0.06 * t.bone("rocks"))


def kennel(t):
    """Thatched with the quills of what it ate: black, red, a point of light. The awning is gone."""
    bone = pale(t, 0.60, 0.33) * t.bone("hut")
    quill = t.bone("thatch", "tail", "tail2")
    lightband = quill * step(0.52, 0.60, t.v) * step(0.56, 0.48, t.sat)
    return dict(second=[bone, lightband, t.bone("guest", "jaw") * (t.sat > 0.4) * 0.8], light=[t.emit], accent=t.bone("hut") * (t.z > 1.28) * (np.abs(t.x) < 0.11) * (1 - bone), cut=[t.bone("awning")])


def bone_altar(t):
    """A black skull with red horns over a fire; its brows and teeth red."""
    skull = t.bone("skull")
    tooth = skull * pale(t, 0.62) * (t.z < 1.02)
    horn = t.bone("horn")
    brow = skull * step(0.08, 0.04, np.abs(np.abs(t.x) - 0.30)) * step(1.35, 1.42, t.z) * (t.y < 0.25)
    nose = skull * step(0.060, 0.040, np.abs(t.x)) * (t.y < 0.1)
    return dict(second=[horn * step(0.36, 0.50, np.abs(t.x)), tooth, brow, nose, t.bone("jaw") * pale(t, 0.5), t.bone("base") * pale(t, 0.62)],
                light=[t.emit, horn * step(1.15, 1.42, np.abs(t.x))], accent=t.bone("apron"), deep=[horn * step(0.9, 0.4, np.abs(t.x))], cut=[t.bone("strip")])


def gnawer(t):
    """A black beetle with a red line where its shell parts; its trunk is banded, the drill glows."""
    band = t.bone("nose", "nose2", "body") * step(0.58, 0.64, t.v)
    return dict(second=[t.cloth * 1.0, band, t.bone("horn"), t.bone("feet") * step(0.50, 0.58, t.v)], light=[t.emit, t.bone("bit") * step(0.60, 0.70, t.v), t.bone("horn") * step(1.10, 1.13, t.z)],
                accent=t.bone("lid"))


def bile_pump(t):
    """A black heart whose veins glow, and what it pumps glows too; the tusks that hold it are red. Flag, apron and bandages are gone or dark."""
    tusk = t.bone("cage")
    vein = t.bone("heart", "lobe", "vein") * t.hue(0.13, 0.22) * (t.sat > 0.5)
    liquid = np.maximum(t.bone("bag") * t.hue(0.15, 0.25) * (t.sat > 0.5), t.emit)
    pool = t.bone("pool") * step(0.62, 0.72, t.v)
    ring = t.bone("heart", "vein") * step(0.47, 0.52, t.v) * (1 - vein)
    return dict(second=[tusk * (1 - t.cloth), t.bone("pool"), ring], light=[vein, liquid, pool, t.bone("bubble"), tusk * (1 - t.cloth) * step(1.55, 1.85, t.z)],
                accent=t.bone("bag") * t.cloth, deep=[tusk * step(1.1, 0.4, t.z)], cut=[t.bone("flag", "apron"), tusk * (np.abs(t.x + 0.71) < 0.07) * (np.abs(t.y - 0.34) < 0.10) * (t.z > 0.3) * (1 - t.cloth) * (t.sat > 0.30)])


def mothling(t):
    """Of the experiment: fur and wings the first; bands, socks, feelers, rims and the bow the second; eyes and rings the light; the neckband the accent."""
    back = t.bone("belly", "body") * step(-0.07, -0.09, t.x) * (1 - t.cloth)
    band = step(0.44, 0.34, np.abs(((t.x / 0.085) % 1) - 0.5) * 2)
    lid = t.bone("head") * step(0.074, 0.066, np.sqrt((t.x - 0.250) ** 2 + (np.abs(t.y) - 0.088) ** 2 + (t.z - 0.275) ** 2)) * (1 - t.emit)
    return dict(second=[step(0.43, 0.36, t.v) * (1 - back), t.cloth, t.bone("feel"), t.hue(0.02, 0.09) * (t.sat > 0.55), back * band, lid], light=[t.emit], accent=t.cloth * step(0.345, 0.335, t.z))


def whip_worm(t):
    """A black worm, red in the mouth and on the rings of its belly."""
    return dict(second=[t.bone("jaw", "tongue"), pale(t) * t.bone("low", "mid", "neck", "bib")], light=[t.emit, pale(t, 0.70, 0.5) * t.bone("jaw")],
                accent=t.bone("bib") * t.cloth * (t.z < 0.95), dim=0.08 * t.bone("base"))


def drill_nest(t):
    """A black shell, its needles red, the two eyes on their stalks a glow."""
    return dict(second=[t.bone("pipes") * step(0.50, 0.60, t.v), t.bone("shell") * pale(t), t.bone("horn", "fl"), t.bone("eye") * step(0.35, 0.5, t.v), pale(t) * t.bone("foot", "head")],
                light=[t.emit, t.bone("eye") * step(0.66, 0.78, t.v)], accent=t.bone("neck", "ends") * t.cloth, dim=0.08 * t.bone("base"))


RULES = {f.__name__: f for f in (wolf, snapper, quillback, croc, rhino, great_den, kennel, bone_altar, gnawer, bile_pump, mothling, whip_worm, drill_nest)}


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
        self.names, self.rgb, self.cloth = names, a[..., :3], step(0.3, 0.7, a[..., 3])
        self.emit = step(0.1, 0.4, m[..., 3]) * step(0.34, 0.50, a[..., :3].max(-1))     # a pupil in a burning eye stays dark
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
    top = lambda k: np.clip(np.max([np.asarray(x, np.float32) for x in r[k]], 0), 0, 1) if k in r else np.zeros_like(t.v)
    cut, accent = top("cut"), np.clip(np.asarray(r["accent"], np.float32), 0, 1)
    light = top("light") * (1 - accent)
    second = top("second") * (1 - light) * (1 - accent)
    first = np.clip(1 - second - light - accent, 0, 1)
    s = np.clip(shade(t, [first, second, light, accent]) - r.get("dim", 0) - 0.22 * top("deep") * second, 0, 1)
    gone = cut > 0.5
    im = np.stack([s, second, np.where(gone, 1, light), np.where(gone, 0, 1 - accent)], -1)
    return Image.fromarray((im * 255).astype(np.uint8), "RGBA")


if __name__ == "__main__":
    out = ([a[4:] for a in sys.argv if a.startswith("out=")] + [""])[0]
    arts = [a for a in sys.argv[1:] if not a.startswith("out=")]
    with tempfile.TemporaryDirectory() as tmp:
        for art in arts:
            t = Texels(art)
            im = picture(t, RULES[art](t))
            im.save(f"{out or tmp}/{art}_s.png")
            a = np.asarray(im, np.float32) / 255
            keep = ~((a[..., 2] > 0.9) & (a[..., 3] < 0.1))
            print("%-11s second %.2f light %.2f accent %.3f cut %.2f" % (art, a[keep][:, 1].mean(), a[keep][:, 2].mean(), 1 - a[keep][:, 3].mean(), 1 - keep.mean()))
        if not out:
            subprocess.run(["godot", "--headless", "--path", ".", "-s", "tools/scheme_pack.gd", "--", tmp, *arts], check=True, stdout=subprocess.DEVNULL)
