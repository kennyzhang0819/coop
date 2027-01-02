"""Groups of props that tell something, and where they stand. moor_plan.py calls `place`. Each piece is asked by itself (props.json has its
size): what is higher than one steps over stands only where nobody walks, and hides nobody who stands north of it. What may not stay
is left out and told. A nook is flat ground cut into the rock for a group: no cell of the sim changes."""
import json
import math
import os
import random
import struct

LOW = 0.36  # one steps over it
TAN = 0.6745  # of the camera: metres north hidden by a metre of height (tests/painted_check.gd)
THIN = ("signpost", "banner", "cloth_banner", "lamp_post", "line", "wick")
L, O, S = "painted/leaves/", "painted/old/", "painted/stones/"
# [piece, x, y to the south, turn, size, up]; a name without a path is one of moor_props.py
SCENES = {
    "well": [("well", 0, -0.3, 8), ("fence_a", -0.4, -1.75, 3), ("handcart", 2.45, 0.35, -18), ("barrels", -2.1, -0.2, 0), ("sacks", -1.5, 1.1, 20), ("pots", 1.5, 1.35, 0, 0.9), (L + "fern_a", -3.0, 0.9, 0), (L + "bush_a", 2.2, -1.5, 0)],
    "trader": [("stall", 0, -0.4, 4), ("cloth_awning", 0, -0.4, 4), ("crates", -2.55, -0.3, 15), ("barrels", 2.5, -0.5, 30), ("pots", 2.2, 1.0, 0), ("sacks", -1.9, 1.15, 0), ("crate_open", 0.3, 1.4, -12, 0.9), (L + "bush_b", -2.6, -1.8, 0), ("lamp", 1.75, 0.45, 0)],
    "woodcutter": [("logs", -1.7, -0.9, 6), ("workbench", 1.55, -0.9, -6), ("stump", 0.1, 0.9, 0), ("planks", -1.9, 1.3, 20), ("wheel_lies", 2.1, 1.2, 0), (L + "fern_b", -3.0, 0.2, 0), ("painted/caps/cap_a", 0.1, -1.5, 0)],
    "camp": [("tent", -1.35, -0.6, 18), ("fire", 1.35, 0.5, 0), ("bench", 1.5, -0.9, 10), ("crates", -3.1, 0.6, -20, 0.85), ("sacks", 2.9, -0.2, 0, 0.9), ("barrel_lies", -0.3, 1.5, 25), (L + "bush_a", 2.7, -1.6, 0)],
    "bees": [("hives", -1.4, -0.6, 8), ("hay", 1.3, -0.7, 0), ("scarecrow", -3.0, -0.2, -10), ("fence_b", -0.6, 1.3, 4, 0.9), ("barrel_lies", 2.7, 0.5, -30), (L + "bush_b", 2.7, -1.5, 0), ("painted/posies/bed_a", 0.1, 0.5, 0)],
    "king": [("legs", -1.5, -0.7, 6), ("torso", 1.5, 0.3, -8), ("drums", -3.3, 0.5, 20, 0.85), (L + "fern_a", 0.1, -1.3, 0), (L + "bush_a", 3.3, -0.9, 0), (S + "scree_a", -0.2, 1.2, 0, 0.7), ("milestone", 3.5, 0.9, -12, 0.8)],
    "hand": [("hand", -0.2, -0.6, 10), ("drums", 2.2, 0.0, -10, 0.9), ("milestone", -2.1, 0.5, 14), (L + "fern_b", -1.6, -1.2, 0), (L + "fern_a", 1.2, 1.2, 0), ("painted/caps/cap_b", -1.0, 1.2, 0), (S + "scree_b", 3.0, 1.1, 0, 0.8)],
    "turtle": [("turtle", 0, 0, 0), (L + "bush_a", 0.3, -0.4, 0, 1.0, 1.95), (L + "fern_a", 1.1, 0.3, 40, 0.9, 1.55), (L + "fern_b", -3.6, -0.6, 0), ("painted/caps/cap_a", 3.1, 1.3, 0), (L + "fern_a", -1.0, 2.5, 90, 0.8), ("milestone", 3.7, -0.8, -15, 0.85)],
    "fisher": [("net", -1.6, -0.6, 6), ("traps", 1.2, -0.3, 0), ("barrels", 2.9, -0.5, 0, 0.95), ("barrel_lies", 0.2, 1.1, -20), ("crate_open", 2.6, 0.9, 20, 0.85), ("painted/timber/log", -2.2, 1.3, 10, 0.55)],
    "washing": [("line", -0.9, -0.8, 5), ("cloth_line", -0.9, -0.8, 5), ("crate_open", 1.9, -0.4, 14, 0.9), ("barrels", 3.0, -0.9, 0, 0.9), ("sacks", -0.2, 0.9, 0, 0.9), ("bench", -2.3, 1.1, -14), (L + "bush_b", -3.2, -1.1, 0)],
    "gate": [("banner", -1.9, 0, 0), ("cloth_banner", -1.9, 0, 0), ("banner", 1.9, 0, 0), ("cloth_banner", 1.9, 0, 0), ("milestone", 0, -0.8, 0), (L + "fern_a", -1.0, 0.1, 0, 0.8), (L + "fern_b", 1.0, 0.2, 0, 0.8)],
    "store": [("crates", -0.9, 0, 10), ("barrels", 0.9, 0.1, 0), (L + "fern_b", 0.1, -0.7, 0, 0.8)],
    "post": [("signpost", 0, 0, 0), ("lamp", 0.95, 0.1, 0), ("barrel_lies", -1.0, 0.2, 15, 0.9)],
    "lamp_": [("lamp", 0, 0, 0), (L + "fern_a", -0.5, 0.1, 0, 0.6)],
    "dig": [("low_tools", 0, 0, 0), ("sherds", 1.5, -0.3, 0), ("low_face", -1.9, 0.3, 14)],
    "column": [("low_column", 0, 0, 0), (S + "stone_c", 2.6, -0.6, 30, 0.5, -0.14), ("painted/posies/bed_a", -1.0, 1.3, 0, 0.9)],
    "face": [("low_face", 0, 0, 0), ("painted/posies/bed_b", 1.7, 0.5, 0, 0.9), (S + "stone_b", -1.5, -0.7, 0, 0.5, -0.14)],
    "picnic": [("low_picnic", 0, 0, 0), ("painted/posies/bed_a", -1.7, -0.5, 0, 0.9), ("low_rope", 1.9, 0.9, 20, 0.8)],
    "roots": [("low_roots", 0, 0, 0), ("painted/bells/bed_a", 1.6, 1.0, 0, 0.9), (S + "stone_a", -1.5, 1.2, 0, 0.45, -0.14)],
    "fallen": [("low_cloth", 0, 0, 0), ("wheel_lies", 1.9, 0.7, 0), ("sherds", -1.6, 0.8, 0)],
    "ropes": [("low_rope", 0, 0, 0), ("planks", -1.9, -0.5, 25), ("wheel_lies", 1.2, -1.2, 0)],
    "sitting": [(S + "stone_c", 0, 0, 20, 0.5, -0.12), (S + "stone_a", 1.3, 0.5, 80, 0.42, -0.12), (S + "stone_b", -1.1, 0.7, 10, 0.36, -0.10), ("sherds", 0.2, 1.1, 0, 0.8), (L + "fern_b", -0.3, -0.9, 0, 0.7)],
    "tracks": [("wheel_lies", 0, 0, 12), (S + "stone_b", 1.5, 0.3, 0, 0.35, -0.10), ("painted/bells/bed_b", -1.3, 0.6, 0, 0.9)],
    "post_": [("banner", 0, 0, 0), ("cloth_banner", 0, 0, 0)],
    "broken": [("sherds", -0.5, 0.1, 0), ("wheel_lies", 0.7, -0.2, 30)],
    "boards": [("planks", 0, 0, 0), ("sherds", 1.2, 0.5, 0)],
}
MORE = {"lamp": [("painted/props/lamp_post", 0, 0, 0, 1.0, 0.0), ("painted/lit/wick", 0, 0, 0, 0.95, 2.28)], "fire": [("painted/props/campfire", 0, 0, 0, 1.0, 0.0), ("painted/lit/wick", 0, 0, 0, 1.0, 0.12)]}


def sizes(root):
    """Of every baked piece: [x0, y0, x1, y1, height], y to the south, from the files themselves."""
    out = {}
    for folder, _, files in os.walk(root):
        for f in files:
            if f.endswith(".glb"):
                raw = open(os.path.join(folder, f), "rb").read()
                j = json.loads(raw[20:20 + struct.unpack("<I", raw[12:16])[0]])
                name = os.path.relpath(os.path.join(folder, f[:-4]), root).replace(os.sep, "/")
                for n in j["nodes"]:
                    if "mesh" in n:
                        q = [j["accessors"][p["attributes"]["POSITION"]] for p in j["meshes"][n["mesh"]]["primitives"]]
                        lo, hi = [min(a["min"][k] for a in q) for k in range(3)], [max(a["max"][k] for a in q) for k in range(3)]
                        out[name + "/" + n["name"]] = [round(v, 2) for v in (lo[0], lo[2], hi[0], hi[2], hi[1])]
    return out


SIZES = sizes(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "art3d", "hd"))
for k_, v_ in list(SIZES.items()):  # the foundry's pieces come in layers of one name, listed as brick
    if k_.startswith(("painted_foundry/iron/", "painted_foundry/brass/", "painted_foundry/lit/")) and not k_.endswith("crane"):
        b_ = "painted_foundry/brick/" + k_.split("/")[-1]
        o_ = SIZES.get(b_, v_)
        SIZES[b_] = [min(o_[0], v_[0]), min(o_[1], v_[1]), max(o_[2], v_[2]), max(o_[3], v_[3]), max(o_[4], v_[4])]


P_, T_ = "painted/props/", "painted/timber/"
SHORES = ([(P_ + "jetty", 0, 1.9, 0, 1.0, 0.0), (T_ + "boat", 2.6, 2.3, 15, 1.0, -0.62), (P_ + "traps", -2.0, 0.9, 0, 1.0, -0.4)],
          [(P_ + "net", 0, 1.4, 6, 1.0, -0.5), (P_ + "traps", 2.3, 1.1, 0, 0.9, -0.45)],
          [(T_ + "boat", 0, 1.9, 72, 1.0, -0.62), (T_ + "log", -2.8, 1.8, 10, 0.7, -0.75)])


class Places:
    def __init__(self, cells):
        self.list, self.C, self.listed, self.nooks, self.lamps, self.out, self.rooms, self.taken = cells.tolist(), cells, [], [], [], [], [], []

    def cell(self, x, y):
        h, w = self.C.shape
        return int(self.C[min(h - 1, max(0, math.floor(y))), min(w - 1, max(0, math.floor(x)))])

    def may(self, piece, x, y, turn, size, foot):
        """"" or why not."""
        x0, y0, x1, y1, h = (v * size for v in SIZES.get(piece, [-0.6, -0.5, 0.6, 0.5, 0.8]))
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        at = lambda u, v: (x + u * c + v * s, y - u * s + v * c)  # as Godot turns
        n = 5
        pts = [at(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n) for i in range(n + 1) for j in range(n + 1)]
        name = piece.split("/")[-1]
        if h > LOW:
            core = [at((x0 + (x1 - x0) * i / 4) * 0.86, (y0 + (y1 - y0) * j / 4) * 0.86) for i in range(5) for j in range(5)] if name not in THIN else [at(0, 0)]
            if any(self.cell(*p) for p in core):
                return "stands where one walks"
        else:
            return "" if "fern" in name or all(self.cell(*p) == self.cell(x, y) for p in pts) else "lies over an edge"
        if name in THIN:
            return ""
        hit = set()
        for px, py in pts:
            z = 0.9
            while z <= h * 0.92:
                for level in (0.0, 2.0):
                    up = foot + z - level - 0.8
                    if up > 0:
                        q = py - up * TAN
                        k = self.cell(px, q)
                        if k and (2.0 if k == 2 else 0.0) == level:
                            hit.add((round(px * 2), round(q * 2)))
                z += 0.25
        return "hides %.1f cells" % (len(hit) / 4) if len(hit) / 4 > 0.4 else ""

    def put(self, piece, x, y, turn, size, foot):
        if piece in MORE:
            for p, _, _, t, s, up in MORE[piece]:
                if p.endswith("wick") and not (self.listed and self.listed[-1]["at"][:2] == [round(x, 2), round(y, 2)]):
                    return
                self.one(p, x, y, turn + t, size * s, foot + up * size, foot)
                if p.endswith("wick"):
                    self.lamps.append([round(x, 2), round(y + 0.3, 2), 3.0 if piece == "lamp" else 2.6, "#d09a34", foot + 0.05])
            return
        self.one(piece if "/" in piece else "painted/props/" + piece, x, y, turn, size, foot, foot)

    def one(self, piece, x, y, turn, size, up, foot):
        why = "" if piece.endswith("wick") or up > foot + 1 else self.may(piece, x, y, turn, size, foot)
        if why:
            self.out.append("%s at %.1f,%.1f %s" % (piece.split("/")[-1], x, y, why))
            return
        self.listed.append({"piece": piece, "at": [round(x, 2), round(y, 2), round(up, 2)], "size": round(size, 2), "turn": round(turn) % 360, "tip": 0})

    def scene(self, name, x, y, turn=0, foot=0.0, room=None, flip=False):
        """`room`: [wide, deep] of a nook for it."""
        if room:
            w, h = room
            box = [round(x - w / 2, 2), round(y - h / 2, 2), round(x + w / 2, 2), round(y + h / 2, 2)]
            self.nooks.append(box + [2 if foot > 1 else 0])
            self.rooms.append([x, y, max(w, h) / 2 + 1.2])
        self.taken.append((x, y))
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for piece, u, v, t, *more in SCENES[name]:
            u, t = (-u, -t) if flip else (u, t)
            size, up = (more + [1.0, 0.0][len(more):])[:2] if len(more) < 2 else more
            self.put(piece, x + u * c + v * s, y - u * s + v * c, t + turn, size, foot + up)

    def fill(self, seed, islands, themes, apart=6.6):
        """Scenes on blocked islands (`islands` of rules.py), several on a wide one, the same never twice side by side. themes: f(x, y) -> names."""
        r = random.Random(seed)
        last, made = [], 0
        for x0, y0, x1, y1, tier, size in islands:
            w, h = x1 - x0, y1 - y0
            if min(w, h) < 4:
                self.scene("lamp_", (x0 + x1) / 2, (y0 + y1) / 2, 0, float(tier))
                made += 1
                continue
            nx, ny = max(1, round(w / apart)), max(1, round(h / (apart * 0.85)))
            for j in range(ny):
                for i in range(nx):
                    x, y = x0 + w * (i + 0.5) / nx, y0 + h * (j + 0.5) / ny
                    if self.cell(x, y) or any(math.hypot(x - a, y - b) < 5 for a, b in self.taken):
                        continue
                    names = [n for n in themes(x, y) if n not in last] or list(themes(x, y))
                    name = r.choice(names)
                    last = (last + [name])[-3:]
                    self.scene(name, x, y, r.uniform(-18, 18), float(tier), (min(6.6, w), min(5.2, h)), r.random() < 0.5)
                    made += 1
        return made

    def shores(self, seed, water, apart, sets):
        """Things at the water where it lies south of the land, so that one sees them: sets of [piece, x, y, turn, size, up] from the edge."""
        r = random.Random(seed)
        got = []
        spots = []
        for x0, y0, x1, y1 in water:
            for x in range(max(3, x0 + 2), min(self.C.shape[1] - 3, x1 - 2)):
                for y in range(max(2, y0), min(self.C.shape[0] - 5, y1 - 4)):
                    if self.C[y - 1, x] == 1 and not self.C[y:y + 5, x - 2:x + 3].any():
                        spots.append((x + 0.5, float(y)))
        r.shuffle(spots)
        for x, y in spots:
            if any(math.hypot(x - a, y - b) < apart for a, b in got):
                continue
            for piece, u, v, turn, size, up in sets[len(got) % len(sets)]:
                self.one(piece, x + u, y + v, turn, size, up, 0.0)
            got.append((x, y))
        return len(got)

    def feet(self, seed, apart):
        """At the foot of cliffs, on the last cells nobody walks on: fallen rock, ferns, mushrooms, a stump, in clumps with gaps between, so
        that no cliff runs out in a straight line."""
        r = random.Random(seed)
        h, w = self.C.shape
        kinds = ((S + "scree_a", 0.8, 1.1), (S + "scree_b", 0.7, 1.0), (S + "stone_a", 0.8, 1.2), (L + "fern_a", 0.7, 1.0), (L + "fern_b", 0.7, 1.0), ("painted/caps/cap_a", 0.8, 1.1), (L + "bush_a", 0.7, 0.9), ("stump", 0.7, 0.9))
        spots = [(x, y, a, b) for y in range(3, h - 3) for x in range(3, w - 3) if not self.C[y, x] for a, b in ((0, 1), (1, 0), (-1, 0))
                 if self.cell(x + a, y + b) == 1 and any(self.cell(x - a * q, y - b * q) == 2 for q in range(1, 6))]
        r.shuffle(spots)
        got = []
        for x, y, a, b in spots:
            if any(math.hypot(x - u, y - v) < apart for u, v in got) or any(math.hypot(x - u, y - v) < 3.5 for u, v in self.taken):
                continue
            got.append((x, y))
            for i in range(r.randint(2, 4)):  # along the cliff, the first the largest
                kind, lo, hi = r.choice(kinds[:3] if i == 0 else kinds)
                t = (i - 1) * r.uniform(0.9, 1.4)
                self.put(kind, x + 0.5 + b * t - a * r.uniform(0.0, 0.5), y + 0.5 + a * t - b * r.uniform(0.0, 0.5), r.randrange(360), r.uniform(lo, hi) * (1.1 if i == 0 else 0.8), 0.0)
        return len(got)

    def strips(self, seed, apart):
        """Lamps and banners on the narrow rock beside ramps and along cliffs, where nothing wider has room."""
        r = random.Random(seed)
        h, w = self.C.shape
        spots = [(x + 0.5, y + 0.5) for y in range(2, h - 2) for x in range(2, w - 2)
                 if not self.C[y, x] and any(self.C[y + b, x + a] for a, b in ((1, 0), (-1, 0), (0, 1))) and sum(1 for a in range(-2, 3) for b in range(-2, 3) if self.C[y + b, x + a]) > 8]
        ramps = [p for p in spots if any(self.cell(p[0] + a, p[1] + b) == 3 for a, b in ((1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5)))]
        r.shuffle(spots)
        r.shuffle(ramps)
        got = []
        for x, y in ramps + spots:
            q = apart * (0.5 if (x, y) in ramps else 1.0)
            if any(math.hypot(x - a, y - b) < q for a, b in got) or any(math.hypot(x - a, y - b) < 4 for a, b in self.taken):
                continue
            got.append((x, y))
            up = 2.0 if self.cell(x, y + 1.5) == 2 or self.cell(x, y + 1.5) != 1 and self.cell(x - 1.5, y) == 2 else 0.0
            self.scene("post_" if len(got) % 4 == 0 else "lamp_", x, y, 0, up)
        return len(got)

    def low(self, seed, apart, keep_off, roads, strew):
        """Groups one steps over, beside the ways and in the corners of wide places."""
        r, got = random.Random(seed), 0
        h, w = self.C.shape
        names = ["dig", "column", "face", "picnic", "roots", "ropes", "broken", "boards", "fallen", "sitting", "tracks"]
        many, last = {"fallen": 3, "picnic": 5}, {}
        for _ in range(20000):
            x, y = r.uniform(6, w - 6), r.uniform(8, h - 8)
            d = strew.to_road(roads, x, y)
            if not strew.open_(self.list, x, y, 2.0) or d < 1.6 or d > 11 or any(math.hypot(x - a, y - b) < c for a, b, c in keep_off) or any(math.hypot(x - a, y - b) < apart for a, b in self.taken):
                continue
            free = [n for n in names if len(last.get(n, [])) < many.get(n, 99) and all(math.hypot(x - a, y - b) > 50 for a, b in last.get(n, []))]
            if not free:
                continue
            name = min(free, key=lambda n: (len(last.get(n, [])), r.random()))
            last.setdefault(name, []).append((x, y))
            self.scene(name, x, y, r.uniform(-40, 40), 2.0 if self.cell(x, y) == 2 else 0.0, None, r.random() < 0.5)
            got += 1
        return got

    def rim(self, seed, apart, themes, but=()):
        """Nooks all along the edge of what one walks on, `apart` from each other, none in the boxes `but`. themes: f(x, y, side) -> names."""
        r = random.Random(seed)
        H, W = self.C.shape
        spots = []
        for y in range(2, H - 2):
            for x in range(2, W - 2):
                if self.C[y, x]:
                    for side, dx, dy in (("north", 0, -1), ("west", -1, 0), ("east", 1, 0)):
                        if not self.cell(x + dx, y + dy):
                            spots.append((side, x, y))
        r.shuffle(spots)
        made = 0
        for side, x, y in spots:
            w, h = (6.6, 4.2) if side == "north" else (5.4, 5.4)
            cx, cy = (x + 0.5, y - h / 2 + 0.2) if side == "north" else ((x - w / 2 + 0.2) if side == "west" else (x + 1 + w / 2 - 0.2), y + 0.5)
            if any(a - 3 < cx < c + 3 and b - 3 < cy < d + 3 for a, b, c, d in but):
                continue
            if any(math.hypot(cx - a, cy - b) < apart for a, b in self.taken) or cx < -6 or cx > W + 6 or cy < -6:
                continue
            inside = [self.C[v, u] if 0 <= v < H and 0 <= u < W else 0 for v in range(math.floor(cy - h / 2), math.ceil(cy + h / 2)) for u in range(math.floor(cx - w / 2), math.ceil(cx + w / 2))]
            if sum(1 for k in inside if k) > 0.14 * len(inside):
                continue
            names = themes(cx, cy, side)
            if not names:
                continue
            self.scene(r.choice(names), cx, cy, {"north": 0, "west": 25, "east": -25}[side], 2.0 if self.C[y, x] == 2 else 0.0, (w, h), r.random() < 0.5)
            made += 1
        return made


def fits(props, placed, names, box, foot, folder, full=(), last=(), turns=(-6, 0, 5), worth=0.62):
    """The group out of `names`, and its place in `box`, of which most may stand: [score, name, x, y, turn, size], or None. `placed` is
    that of the artist's groups, `full` what stands there already ([x, y, r]), `last` the groups nobody wants to see again at once."""
    x0, y0, x1, y1 = box
    best = None
    spots = [(x0 + (x1 - x0) * i / 8, y0 + (y1 - y0) * j / 8) for i in range(1, 8) for j in range(1, 8)]
    for name in names:
        for size in (1.0, 0.88):
            for turn in turns:
                for x, y in spots:
                    if props.cell(x, y) or any(math.hypot(x - a, y - b) < c + 1.2 for a, b, c in full):
                        continue
                    ok = room = 0.0
                    for piece, a, b, t, q, up in placed(name, x, y, turn, size):
                        p = folder + piece
                        z = SIZES.get(p, [-0.5, -0.5, 0.5, 0.5, 0.5])
                        area = (z[2] - z[0]) * (z[3] - z[1]) * max(0.5, z[4])
                        room += area
                        if up < 1 and not any(math.hypot(a - u, b - v) < w for u, v, w in full) and not props.may(p, a, b, t, q, foot):
                            ok += area
                        elif up >= 1:
                            room -= area
                    got = ok / room + 0.02 * math.sqrt(ok) - 0.03 * (math.hypot(x - (x0 + x1) / 2, y - (y0 + y1) / 2)) - (0.5 if name in last else 0.0) + (0.02 if size == 1.0 else 0)
                    if ok / room >= worth and (best is None or got > best[0]):
                        best = [got, name, x, y, turn, size]
    return best


DOTS = {}


def dots(piece):
    """Where a piece is, seen from above, and how high there: of all its layers, from its own points, to a hand's breadth."""
    import numpy as np
    if piece not in DOTS:
        root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "art3d", "hd")
        folder, name = piece.rsplit("/", 1)
        raw = open(os.path.join(root, folder + ".glb"), "rb").read()
        n = struct.unpack("<I", raw[12:16])[0]
        j, blob = json.loads(raw[20:20 + n]), raw[28 + n:]
        got = []
        for q in j["nodes"]:
            if q.get("name") == name and "mesh" in q:
                for p in j["meshes"][q["mesh"]]["primitives"]:
                    a = j["accessors"][p["attributes"]["POSITION"]]
                    v = j["bufferViews"][a["bufferView"]]
                    assert a["componentType"] == 5126 and v.get("byteStride", 12) == 12
                    got.append(np.frombuffer(blob, "<f4", a["count"] * 3, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 3))
        DOTS[piece] = np.unique(np.round(np.concatenate(got), 2), axis=0)
    return DOTS[piece]


def settle(props, near, known=(), low=0.34, step=0.12, most=1.3):
    """The last word, as strict as tests/land_check.gd: what is higher than one steps over and leans over a cell one walks on moves away
    from it, a little or as far as `most`, and with it what lies in the lists `near` at the same place; what cannot is taken out. `known`:
    [x, y, r] where low things may be higher. Gives what went."""
    import numpy as np
    C = props.C
    H_, W_ = C.shape

    def over(q, x, y):
        size = q["size"] if isinstance(q["size"], list) else [q["size"]] * 3
        v = dots(q["piece"]) * size
        c, s, ct, st = math.cos(math.radians(q["turn"])), math.sin(math.radians(q["turn"])), math.cos(math.radians(q["tip"])), math.sin(math.radians(q["tip"]))
        v = np.stack([v[:, 0], v[:, 1] * ct - v[:, 2] * st, v[:, 1] * st + v[:, 2] * ct], 1)  # tipped first, then turned, as Godot does
        u, w, h = x + v[:, 0] * c + v[:, 2] * s, y - v[:, 0] * s + v[:, 2] * c, v[:, 1] + q["at"][2]
        i, j = np.floor(w).astype(int), np.floor(u).astype(int)
        ok = (i >= 0) & (i < H_) & (j >= 0) & (j < W_)
        k = np.where(ok, C[np.clip(i, 0, H_ - 1), np.clip(j, 0, W_ - 1)], 0)
        deep = np.minimum(np.minimum(u - j, j + 1 - u), np.minimum(w - i, i + 1 - w))
        lift = 0.9 if any(math.hypot(x - a, y - b) < r for a, b, r in known) else low
        return int(((k != 0) & (k != 3) & (h > np.where(k == 2, 2.0, 0.0) + lift) & (deep > 0.10)).sum())
    went, moved = [], {}
    ways = sorted(((math.hypot(a, b) * step, a * step, b * step) for a in range(-11, 12) for b in range(-11, 12)), key=lambda q: (round(q[0], 2), q[2]))
    keep = []
    for q in props.listed:
        if q["at"][2] is None or q["at"][2] < -0.9:
            keep.append(q)
            continue
        x, y = q["at"][:2]
        d = (0.0, 0.0) if over(q, x, y) == 0 else None
        if d is None and (x, y) in moved and over(q, x + moved[x, y][0], y + moved[x, y][1]) == 0:
            d = moved[x, y]
        if d is None:
            d = next(((a, b) for far, a, b in ways if far <= most and over(q, x + a, y + b) == 0), None)
        elif d == (0.0, 0.0) and (x, y) in moved:  # what stands on it goes along
            d = moved[x, y]
        if d is None:
            went.append("%s at %.1f,%.1f" % (q["piece"].split("/")[-1], x, y))
            continue
        if d != (0.0, 0.0):
            moved[x, y] = d
            if "/tombs/front" in q["piece"]:
                moved[x, round(y + 0.12, 2)] = d  # its door
        q["at"] = [round(x + d[0], 2), round(y + d[1], 2), q["at"][2]]
        keep.append(q)
    props.listed[:] = keep
    for some in near:
        for e in some:
            if (d := moved.get((e[0], e[1]))):
                e[0], e[1] = round(e[0] + d[0], 2), round(e[1] + d[1], 2)
    return ["%d moved" % len(moved)] + went
