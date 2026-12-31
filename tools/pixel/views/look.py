#!/usr/bin/env python3
"""A sheet to judge by: the original's clips beside the new views, enlarged.
python3 tools/pixel/views/look.py out.png kind [zoom] [clip,clip] [view,view] [gif]"""
import json, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
KINDS = json.load(open(ROOT + "/art/kinds.json"))
VIEWS = json.load(open(ROOT + "/art/views/index.json"))


def frames(kind, view):
    """name -> pictures cut so that all stand on the same row."""
    out = {}
    def cut(file, i, foot):
        im = Image.open(file).convert("RGBA")
        c = i["cell"]
        return {n: [(im.crop(((a + k) * c, 0, (a + k + 1) * c, c)), c / 2 + foot) for k in range(m)] for n, (a, m) in i["anims"].items()}
    if view == "side":
        i = KINDS[kind]
        c = i["cell"]
        im = Image.open(f"{ROOT}/art/kinds/{kind}_sheet.png").convert("RGBA").crop((0, 0, c, c))
        out.update(cut(f"{ROOT}/art/kinds/{kind}_sheet.png", i, im.getbbox()[3] - c / 2 - 1))
    if view in VIEWS.get(kind, {}):
        i = VIEWS[kind][view]
        out.update(cut(f"{ROOT}/art/views/{kind}_{view}.png", i, i["foot"] - 1))
    return out


def sheet(path, kind, z=6, clips=None, views=None, cols=16, bg=(74, 80, 92)):
    rows = []
    for v in views or ["side"] + [v for v in VIEWS[kind] if v != "side"]:
        fs = frames(kind, v)
        pics = [(n, k, p) for n in fs if clips is None or n.split("@")[0] in clips or n in clips for k, p in enumerate(fs[n])]
        for j in range(0, len(pics), cols):
            rows.append((v if j == 0 else "", pics[j:j + cols]))
    box = [(p[0].getbbox(), p[0].width, p[1]) for _, r in rows for _, _, p in r if p[0].getbbox()]
    l, r = max(w / 2 - b[0] for b, w, _ in box), max(b[2] - w / 2 for b, w, _ in box)
    u, d = max(f - b[1] for b, _, f in box), max(b[3] - f for b, _, f in box)
    W, H = int(l + r + 2), int(u + d + 2)
    im = Image.new("RGB", (cols * W * z if any(len(r) == cols for _, r in rows) else max(len(r) for _, r in rows) * W * z, len(rows) * (H * z + 12)), bg)
    d = ImageDraw.Draw(im)
    for y, (v, row) in enumerate(rows):
        for x, (n, k, (p, f)) in enumerate(row):
            q = p.resize((p.width * z, p.height * z), 0)
            im.paste(q, (int((x * W + l + 1 - p.width / 2) * z), int((u + 1 - f) * z) + y * (H * z + 12) + 12), q)
            if k == 0 or x == 0:
                d.text((x * W * z + 2, y * (H * z + 12)), (v + " " if x == 0 else "") + n, fill=(230, 230, 235))
    im.save(path)


if __name__ == "__main__":
    a = sys.argv[1:]
    sheet(a[0], a[1], int(a[2]) if len(a) > 2 else 6, a[3].split(",") if len(a) > 3 and a[3] else None, a[4].split(",") if len(a) > 4 and a[4] else None)
