#!/usr/bin/env python3
"""Writes the views of the units: python3 tools/pixel/views/build.py [kind ...]  Never edit art/views/.
Each unit is a module here with KIND, CELL and `views()`: view -> {"clips": {name: [Fig]}, "tips": {...}, ...}. docs/art-views.md"""
import importlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import space
from PIL import Image

OUT = os.path.join(HERE, "..", "..", "..", "art", "views")
UNITS = [f[5:-3] for f in sorted(os.listdir(HERE)) if f.startswith("unit_") and f.endswith(".py")]
SPACE = {"side": 0, "back": 45, "up": 90, "front": -45, "down": -90}


def render(fig, cell, foot):
    """The figure's (0, 0) is the ground under it: the middle column, row `foot` of the cell."""
    f = space.Fig()
    f._px = space.core.Px(f, {(x + cell // 2, y + foot): c for (x, y), c in fig.px.items()})
    out = [q for q in f._px if not (0 < q[0] < cell - 1 and 0 < q[1] < cell - 1)]
    assert not out, "outside its cell of %d: %s" % (cell, sorted(out)[:4])
    return f.render(cell, 0)


def build(kind):
    m = importlib.import_module("unit_" + kind)
    index = {}
    for view, v in m.views().items():
        cell, foot = v.get("cell", m.CELL), v.get("foot", m.FOOT)
        frames, clips = [], {}
        for name, figs in v["clips"].items():
            ims = [render(f, cell, foot) for f in figs]
            clips[name] = [len(frames), len(ims)]
            frames += ims
        sheet = Image.new("RGBA", (cell * len(frames), cell))
        for i, im in enumerate(frames):
            sheet.paste(im, (i * cell, 0))
        sheet.save(os.path.join(OUT, f"{kind}_{view}.png"), optimize=True)
        info = {"cell": cell, "foot": foot + 2 - cell / 2, "facing": SPACE[view], "anims": clips}
        for k, a in v.items():
            if k not in ("clips", "cell", "foot"):
                info[k] = a
        for k in [k for k in info if k.endswith("tip")]:
            info[k] = middle(info[k], cell, foot)
        if "aims" in info:
            info["aims"] = [middle(p, cell, foot) for p in info["aims"]]
        index[view] = info
        print(f"{kind}_{view}: {len(frames)} frames of {cell}")
    return index


def middle(p, cell, foot):
    """From the ground under the unit to the middle of the cell, as in art/kinds.json."""
    return [round(p[0] + 0.5 - (cell % 2) / 2, 1), round(p[1] + foot + 0.5 - cell / 2, 1)]


def main():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, ".gdignore"), "w").close()
    path = os.path.join(OUT, "index.json")
    index = json.load(open(path)) if os.path.exists(path) else {}
    for k in sys.argv[1:] or UNITS:
        index[k] = build(k)
    with open(path, "w") as f:
        f.write("{\n" + ",\n".join(json.dumps(k) + ": {\n" + ",\n".join("  " + json.dumps(v) + ": " + json.dumps(i, separators=(",", ":")) for v, i in index[k].items()) + "\n}" for k in sorted(index)) + "\n}\n")


if __name__ == "__main__":
    main()
