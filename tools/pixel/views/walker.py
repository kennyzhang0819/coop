"""Everybody on two legs whose side view stands on the old rig (../rich/rig.py): the poses of his clips are recorded there and
staged in space here, so that he steps, strikes and rests to the same beat in every view. What he looks like from each side
is a sheet of his own: a `Look`."""
from people import *
import rig


def recorded(make, kind, *classes):
    """clip -> the rig.Pose of each frame. `make()` registers the kind as the old build does."""
    was = [(c, c.__dict__["draw"]) for c in (rig.Human,) + classes if "draw" in c.__dict__]
    add, got = core.PACK.add, {}
    for c, _ in was:
        c.draw = lambda self, p: p
    try:
        core.PACK.add = lambda k, n, cell, anims, *a, **kw: got.setdefault(k, anims)
        make()
    finally:
        core.PACK.add = add
        for c, d in was:
            c.draw = d
    return got[kind]


def pointed(way, hand, rows, ramps, grip, d, tip=None):
    """A held thing drawn pointing right, turned to the direction `d` (f, s, z) and as short as it looks from there."""
    x, y = way.at(*d)
    k = max(0.3, min(1.0, math.hypot(x, y) / (math.sqrt(sum(v * v for v in d)) or 1)))
    w = max(len(r) for r in rows)
    n = max(3, round(w * k))
    cols = [min(w - 1, int((i + 0.5) * w / n)) for i in range(n)]
    small = ["".join(r.ljust(w)[c] for c in cols) for r in rows]
    t = Tool(small, list(ramps), ((grip[0] + 0.5) * n / w - 0.5, grip[1]))
    deg = math.degrees(math.atan2(y, x))
    p = t.turn(((tip or (w, grip[1]))[0] * n / w, (tip or (w, grip[1]))[1]), hand, deg)
    return t.at(hand, deg), p


class Look:
    """Overwrite what differs. Lengths are art pixels at the size in the game."""
    make = kind = None
    classes = ()
    geo, k = rig.SMALL, 0.84
    ramps = ()
    head_z, head_f, body_z, hip_z, hip_s, sh_z, sh_s = 9, 0.3, 3, 4, 1.6, 7.5, 2.7
    HEAD, BODY = {}, {}
    leg, leg_w, boot, sleeve, arm_w, glove = "leather", 2, "leather", "cloth", 2, "skin"
    slope = SLOPE
    weapon = None  # (rows, ramps, grip, tip)
    lead = 0.0  # how far aside a blade is carried
    leads = {}  # where a view needs it farther out, or it would hide him
    spread = 1.0  # feet apart on the picture, where the view would hide one behind the other
    away_near = 9
    face_near, gun_near = 3, 5  # over the arms, over the shoulder plates
    mouth = None  # (rows, ramps, grip): the end of a barrel that points at us

    # --- hooks ---
    def boots(self, sc, f, s, z, near, dark):
        boot(sc, f, s, z, self.boot, 3, near, dark)

    def legs(self, sc, hip, foot, near, dark):
        sc.limb([hip, ((hip[0] + foot[0]) / 2 + 0.5 + foot[2] * 0.3, (hip[1] + foot[1]) / 2, (hip[2] + foot[2]) / 2 + 0.5), (foot[0], foot[1], foot[2] + 1.6)], self.leg, self.leg_w, dark, near)

    def hands(self, sc, at, near, dark):
        hand(sc, at, self.glove, near, dark)

    def arms(self, sc, sh, h, near, dark):
        L = math.dist(sh, h)
        sag = max(0.0, 4.6 - L) * 0.5
        sc.limb([sh, ((sh[0] + h[0]) / 2 - sag * 0.4, (sh[1] + h[1]) / 2 + (0.6 if h[1] >= 0 else -0.6), (sh[2] + h[2]) / 2 - sag), h], self.sleeve, self.arm_w, dark, near)

    def behind(self, sc, at, p, view): pass
    def over(self, sc, at, p, view): pass
    def head_over(self, sc, at, p, view): pass

    def tool(self, p):
        return self.weapon

    # --- a frame ---
    def draw(self, view, p, turn=0.0, facing=None):
        """`turn`: degrees arms and weapon are turned from where the unit faces (left is up the screen)."""
        g, k = self.geo, self.k
        self.lead = self.leads.get(view, type(self).lead)
        way = Way(FACING[view], self.slope)
        sc = Scene(way)
        behind = way.n > 0
        mid = g["n"] / 2.0
        df, dz = p.d[0] * k, -p.d[1] * k
        at = lambda f, s, z: (f + df, s, z + dz)
        a = math.radians(turn)
        ca, sa = math.cos(a), math.sin(a)
        spin = lambda f, s: (f * ca + s * sa, -f * sa + s * ca)  # to the left, which is s below zero
        # legs
        feet = p.feet or ((g["stand"][0], 0), (g["stand"][1], 0))
        for i, s in ((0, self.hip_s), (1, -self.hip_s)):
            f = (feet[i][0] - g["hip"][i] + 0.5) * k
            if view == "back":
                f = f * 0.85 + (self.spread if i == 0 else -self.spread * 1.2)
            z = feet[i][1] * k
            dark = 1 if way.far(0, s) > 0.3 else 0
            self.legs(sc, at(0, s * 0.8, self.hip_z), (f, s, z), 3 if behind else 1, dark)
            self.boots(sc, f, s, z, 3.5 if behind else 1.5, dark)
        # trunk and head
        grip, rows = self.BODY[view]
        x, y = way.at(*at(0, 0, self.body_z))
        q = (math.floor(x + 0.5) - grip[0], math.floor(y + 0.5) - grip[1])
        sc.add(-8 if behind else 0, lambda f, q=q, rows=rows: f.g(*q, rows, *self.ramps, rim=True))
        self.behind(sc, at, p, view)
        self.over(sc, at, p, view)
        grip, rows = self.HEAD[view][1 if p.kw.get("jaw") and len(self.HEAD[view]) > 2 else 0:][:1][0] if isinstance(self.HEAD[view], list) else self.HEAD[view]
        x, y = way.at(*at(self.head_f + p.head[0] * k, 0, self.head_z - p.head[1] * k))
        h = (math.floor(x + 0.5) - grip[0], math.floor(y + 0.5) - grip[1])
        sc.add(-9.5 if behind else -self.face_near, lambda f, rows=rows: f.g(*h, rows, *self.ramps, rim=True))
        self.head_over(sc, h, p, view)
        # arms: hands are where the old pose has them, seen from their own shoulder
        out = {}
        for name, s, sx in (("hand", self.sh_s, g["near"][0]), ("hand2", -self.sh_s, g["far"][0])):
            v = getattr(p, name)
            if not v:
                continue
            f, z = (v[0] - sx) * k - df, (g["foot"] - v[1]) * k - dz
            two = p.hand and p.hand2 and name == "hand2" and self.weapon and self.two
            if two:  # both on the one weapon
                u = (v[0] - g["near"][0]) * k - df
                f, s1 = spin(u, self.lead)
            else:
                f, s1 = spin(f, (self.lead if name == "hand" and self.weapon else s * 1.05) if f > 2 or self.weapon and name == "hand" else s * 1.15)
            h1 = at(f, s1, z)
            sh = at(0, s, self.sh_z)
            back = way.far(h1[0], h1[1]) > 0
            near = ((10 if name == "hand" and self.weapon else 0) if back else self.away_near) if behind else (2 if two else self.gun_near - 1 if s1 > 0 or f > 2 else 2)
            dark = 1 if way.far(0, s) > 0.3 else 0
            out[name] = (h1, near, dark, sh)
        tip = None
        if "hand" in out and p.show:
            h1, near, dark, sh = out["hand"]
            w = self.tool(p)
            if w:
                d = math.radians(p.deg)
                u, v = spin(math.cos(d), getattr(self, "cant", 0.0))
                cells, tip = pointed(way, way.at(*h1), w[0], w[1], w[2], (u, v, -math.sin(d)), w[3] if len(w) > 3 else None)
                far = way.far(u, v) > 0.15
                sc.add(way.far(h1[0], h1[1]) - (-6 if far and behind and self.lead < 2 else 20 if behind else (self.gun_near if not far and not p.behind else -8)), lambda f: f.paint(cells))
                if self.mouth and not behind and way.far(u, v) < -0.6:
                    r, m, (gx, gy) = self.mouth
                    tx, ty = round(tip[0]) - gx, round(tip[1]) - gy
                    sc.add(way.far(h1[0], h1[1]) - self.gun_near - 0.5, lambda f: f.g(tx, ty, r, *m, rim=True))
        for name, (h1, near, dark, sh) in out.items():
            self.arms(sc, sh, h1, near, dark)
            self.hands(sc, h1, near + (12 if behind and self.weapon and near and name == "hand" else 5 if behind else 0.5 if name == "hand2" else 1.5), dark)
        fig = sc.fig()
        fig.tip = tip or way.at(6, 0, self.sh_z)
        return fig

    two = False

    def poses(self):
        return recorded(type(self).make, self.kind, *self.classes)

    def view(self, v):
        clips = {n: [self.draw(v, p) for p in ps] for n, ps in self.poses().items()}
        return {"clips": clips, "tip": clips["hit"][1].tip}

    def aimed(self, v, turns):
        """For guns: the level aim of the old rig, turned about."""
        P = self.poses()
        c = {n: [self.draw(v, p) for p in ps] for n, ps in P.items() if "@" not in n}
        tips = []
        for i, t in enumerate(turns):
            for n in {n.split("@")[0] for n in P if "@" in n}:
                c["%s@%d" % (n, i)] = [self.draw(v, p, t - FACING[v]) for p in P[n + "@2"]]
            tips.append(c["hold@%d" % i][0].tip)
        return {"clips": c, "turns": list(turns), "aims": tips, "tip": tips[len(tips) // 2]}
