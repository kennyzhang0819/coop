#!/usr/bin/env python3
"""All sprites of the pixel look in one texture: python3 tools/pixel3d/atlas.py  (about a minute; needs numpy and Pillow)
Writes art3d/pixel3d/color.webp, normal.webp and atlas.json from art/kinds, art/views, art/fx and props.py. Never edit those.
color: alpha 255 is the body, 128 its outline, which the shader paints in the owner's colour. normal: x, y, and 255 where it glows or 102 where it is dyed in the owner's colour."""
import json, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
import landmarks, props, scenes

WIDE = 4096
FX = """boom_s boom_m boom_l muzzle_s muzzle_l shot shot_beasts shot_beasts_air shot_humans_air shot_humans_new shot_plants shot_plants_air
spin_beasts spin_beasts_air spin_plants_new cut_beasts cut_plants slash_s slash_l storm_plants drone_plants pop puff puff_s star nuke_cloud fungus""".split()


def shift(a, dy, dx, fill=0):
    out = np.full_like(a, fill)
    h, w = a.shape[:2]
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = a[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def blur(a, turns):
    for _ in range(turns):
        a = (shift(a, 0, 1) + shift(a, 0, -1) + 2 * a) / 4
        a = (shift(a, 1, 0) + shift(a, -1, 0) + 2 * a) / 4
    return a


def double(a):
    """Scale2x: twice the pixels, corners rounded, no new colours."""
    e = a.view(np.uint32)[..., 0]
    p = np.pad(e, 1, mode="edge")
    b, d, f, h = p[:-2, 1:-1], p[1:-1, :-2], p[1:-1, 2:], p[2:, 1:-1]
    ok = (b != h) & (d != f)
    out = np.empty((e.shape[0] * 2, e.shape[1] * 2), np.uint32)
    out[::2, ::2] = np.where(ok & (d == b), d, e)
    out[::2, 1::2] = np.where(ok & (b == f), f, e)
    out[1::2, ::2] = np.where(ok & (d == h), d, e)
    out[1::2, 1::2] = np.where(ok & (h == f), f, e)
    return np.ascontiguousarray(out)[..., None].view(np.uint8).reshape(out.shape + (4,))


def grown(a, k):
    """The same drawing with k times as many pixels, so that a big building has the texels of everybody else."""
    if abs(k - 1) < 0.01:
        return a
    big = np.ascontiguousarray(double(double(np.ascontiguousarray(a))))
    n = round(a.shape[0] * k), round(a.shape[1] * k)
    y = ((np.arange(n[0]) + 0.5) * big.shape[0] / n[0]).astype(int)
    x = ((np.arange(n[1]) + 0.5) * big.shape[1] / n[1]).astype(int)
    return big[y][:, x]


def normals(rgba):
    """What a drawing would be as a relief: round at its rim, and lighter is nearer."""
    on = rgba[..., 3] > 127
    d = np.zeros(on.shape)
    left = on.copy()
    for i in range(9):
        d += left
        if i % 2:
            left = left & shift(left, 0, 1) & shift(left, 0, -1) & shift(left, 1, 0) & shift(left, -1, 0)
        else:
            left = left & shift(left, 0, 1) & shift(left, 0, -1) & shift(left, 1, 0) & shift(left, -1, 0) & shift(left, 1, 1) & shift(left, -1, -1) & shift(left, 1, -1) & shift(left, -1, 1)
        if not left.any():
            break
    body = np.sqrt(d) * 2.6
    lum = rgba[..., :3].astype(float) @ (0.3, 0.55, 0.15) / 255
    mask = on.astype(float)
    soft = blur(lum * mask, 1) / np.maximum(blur(mask, 1), 0.2)
    h = blur(body, 1) + soft * 4.0
    gx = np.where(shift(on, 0, -1) & shift(on, 0, 1), (shift(h, 0, -1) - shift(h, 0, 1)) / 2, np.where(shift(on, 0, -1), shift(h, 0, -1) - h, h - shift(h, 0, 1)))
    gy = np.where(shift(on, -1, 0) & shift(on, 1, 0), (shift(h, -1, 0) - shift(h, 1, 0)) / 2, np.where(shift(on, -1, 0), shift(h, -1, 0) - h, h - shift(h, 1, 0)))
    n = np.stack([-gx, gy, np.full(h.shape, 1.0)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def glow(rgba):
    """Lights: bright, clean cyan, fire, gold or purple."""
    c = rgba[..., :3].astype(float) / 255
    top, low = c.max(-1), c.min(-1)
    clean = (top - low) / np.maximum(top, 0.01)
    cold = (c[..., 2] > 0.85) & (c[..., 1] > 0.6) & (clean > 0.25)
    hot = (c[..., 0] > 0.93) & (clean > 0.6) & (c[..., 1] > 0.35)
    return np.where(cold | hot, 1.0, 0.0)


def frames_of(job):
    """name, file, cell, rows, k, lit -> name, [(colour, normal, x, y)] trimmed, x and y from the cell's middle."""
    name, file, cell, rows, k, lit = job
    img = np.array(Image.open(file).convert("RGBA"))
    img[img[..., 3] < 128] = 0
    img[img[..., 3] >= 128, 3] = 255
    out = []
    for r in range(rows):
        for c in range(img.shape[1] // cell):
            a = np.ascontiguousarray(img[r * cell:(r + 1) * cell, c * cell:(c + 1) * cell])
            out.append(trimmed(grown(a, k), None, lit, cell * k / 2.0, cell * k / 2.0))
    return name, out


def trimmed(a, n, lit, cx, cy):
    a = np.pad(a, ((2, 2), (2, 2), (0, 0)))
    on = a[..., 3] > 0
    if not on.any():
        return None
    n = normals(a) if n is None else np.pad(n, ((2, 2), (2, 2), (0, 0)))
    e = np.ones(on.shape) if lit == "all" else (glow(a) if lit else np.zeros(on.shape))
    if lit == "dyed":  # red cloth and paint, which the shader gives the owner's colour
        r, g, b = (a[..., i].astype(float) for i in range(3))
        red = (r > 70) & (r > g * 1.9) & (r > b * 1.5)
        near = red | shift(red, 0, 1) | shift(red, 0, -1) | shift(red, 1, 0) | shift(red, -1, 0)
        red |= near & (r > 110) & (r > g * 1.35) & (r > b * 1.2)  # its lighter folds
        e = np.where(red, 0.4, e)
    if lit == "fx":
        e = np.clip(a[..., :3].max(-1) / 255.0 * 1.4 - 0.4, 0, 1)
    c = a.copy()
    if lit != "fx":
        ring = ~on & (shift(on, 0, 1) | shift(on, 0, -1) | shift(on, 1, 0) | shift(on, -1, 0))
        c[ring] = (0, 0, 0, 128)
    y, x = np.nonzero(c[..., 3])
    y0, y1, x0, x1 = y.min(), y.max() + 1, x.min(), x.max() + 1
    out = np.zeros(c.shape, np.uint8)
    out[..., 0] = np.clip(np.round(n[..., 0] * 15) * 8 + 128, 0, 255)
    out[..., 1] = np.clip(np.round(n[..., 1] * 15) * 8 + 128, 0, 255)
    out[..., 2] = e * 255
    out[..., 3] = 255
    out[c[..., 3] == 0] = (128, 128, 0, 255)
    return c[y0:y1, x0:x1], out[y0:y1, x0:x1], float(x0 - 2 - cx), float(y0 - 2 - cy)


def marks():
    """What lies on the ground, in a picture of its own: it is only read while a map opens."""
    out, x, y, tall = {}, 0, 0, 0
    sheet = np.zeros((1400, 1024, 4), np.uint8)
    for name, frames in scenes.lying().items():
        for c in frames:
            h, w = c.shape[:2]
            if x + w > 1024:
                x, y, tall = 0, y + tall, 0
            sheet[y:y + h, x:x + w] = c
            out.setdefault(name, []).append([x, y, w, h])
            x, tall = x + w, max(tall, h)
    Image.fromarray(sheet[:y + tall]).save(f"{ROOT}/art3d/pixel3d/marks.webp", lossless=True, method=4)
    json.dump(out, open(f"{ROOT}/art3d/pixel3d/marks.json", "w"), separators=(",", ":"))


def main():
    kinds = json.load(open(f"{ROOT}/art/kinds.json"))
    fx = json.load(open(f"{ROOT}/art/fx.json"))
    units = json.load(open(f"{ROOT}/data/units.json"))
    sizes = {k: {1.0} for k in kinds}
    for k, u in units.items():
        base = units.get(u.get("like", ""), {})
        sizes[u.get("art", base.get("art", u.get("like", k)))].add(float(u.get("scale", base.get("scale", 1.0))))
    drawn = {u.get("art", u.get("like", k)) for k, u in units.items() if u.get("scale", units.get(u.get("like", ""), {}).get("scale", 1.0)) == 1.0}
    dyed = {u.get("art", u.get("like", k)) for k, u in units.items() if u.get("race", units.get(u.get("like", ""), {}).get("race")) == "humans"}
    jobs = []
    for k in kinds:
        for s in sorted(sizes[k]):
            if s == 1.0 and len(sizes[k]) > 1 and k not in drawn:
                continue
            jobs.append((f"{k}*{s:g}", f"{ROOT}/art/kinds/{k}_sheet.png", kinds[k]["cell"], 1, s, "dyed" if k in dyed else "body"))
    views = json.load(open(f"{ROOT}/art/views/index.json")) if os.path.exists(f"{ROOT}/art/views/index.json") else {}
    for k, vs in views.items():  # docs/art-views.md
        for v, i in vs.items():
            jobs.append((f"{k}/{v}*1", f"{ROOT}/art/views/{k}_{v}.png", i["cell"], 1, 1.0, "dyed" if k in dyed else "body"))
    for f in FX:
        jobs.append(("fx/" + f, f"{ROOT}/art/fx/{f}.png", fx[f]["cell"], fx[f]["rows"], 1.0, "fx"))
    with Pool(4) as pool:
        made = dict(pool.map(frames_of, jobs, chunksize=2))
    big = landmarks.landmarks() | scenes.standing()
    for name, frames in (props.all_props() | big).items():
        made["prop/" + name] = [trimmed(c, n, name in ("ore", "vent", "lamp", "mushroom") or name in big, c.shape[1] / 2.0, float(c.shape[0])) for c, n in frames]

    seen, order = {}, []
    for name, frames in made.items():
        for f in frames:
            if f is not None and (key := (f[0].shape, f[0].tobytes())) not in seen:
                seen[key] = None
                order.append((key, f))
    order.sort(key=lambda q: (-q[0][0][0], -q[0][0][1]))
    x = y = tall = 0
    for key, f in order:  # shelves
        h, w = f[0].shape[:2]
        if x + w + 1 > WIDE:
            x, y, tall = 0, y + tall + 1, 0
        seen[key] = (x, y)
        x += w + 1
        tall = max(tall, h)
    high = (y + tall + 4) // 4 * 4
    color, normal = np.zeros((high, WIDE, 4), np.uint8), np.zeros((high, WIDE, 4), np.uint8)
    normal[...] = (128, 128, 0, 255)
    for key, f in order:
        x, y = seen[key]
        h, w = f[0].shape[:2]
        color[y:y + h, x:x + w] = f[0]
        normal[y:y + h, x:x + w] = f[1]
    out = {}
    for name, frames in made.items():
        rows = []
        for f in frames:
            if f is None:
                rows.append([0, 0, 0, 0, 0, 0])
            else:
                rows.append([*seen[(f[0].shape, f[0].tobytes())], f[0].shape[1], f[0].shape[0], f[2], f[3]])
        out[name] = rows
    os.makedirs(f"{ROOT}/art3d/pixel3d", exist_ok=True)
    Image.fromarray(color).save(f"{ROOT}/art3d/pixel3d/color.webp", lossless=True, exact=True, method=4)
    Image.fromarray(normal[..., :3]).save(f"{ROOT}/art3d/pixel3d/normal.webp", lossless=True, method=4)
    json.dump(out, open(f"{ROOT}/art3d/pixel3d/atlas.json", "w"), separators=(",", ":"))
    marks()
    print(f"{len(made)} sheets, {len(order)} frames, {WIDE}x{high}")


if __name__ == "__main__":
    main()
