"""The Mechanic: blond under a headset, a pack of leather, a machine arm that reaches over his head, a gauntlet that throws sparks.
From behind: the pack with its roll and buckle, and the arm growing out of it. `work`: he welds."""
from walker import *
from fall import *
import humans

CELL, FOOT = 41, 29


class Mechanic(Look):
    make, kind = humans.build, "mechanic"
    ramps = ("mech_dark", "cloth", "gold", "skin", "cyan", "leather")
    leg = "cloth"
    head_z = 9
    lead = 3.4
    leads = {"back": 4.8, "up": 5.2}
    HEAD = {
        "back": ((3, 7), [
            "...3hh...",
            "..ghhii..",
            ".ggh3hij.",
            ".fgg23ii.",
            ".ffgq32i.",
            "..fgrqgln",
            "...fgglm.",
            "....kkl..",
        ]),
        "up": ((3, 7), [
            "...hh3..",
            "..ghi3i.",
            ".gghi3ij",
            ".fghh3ii",
            "qffggh3q",
            "rqfggghr",
            "..ffggf.",
            "...kll..",
        ]),
        "front": ((3, 7), [
            "...3hh..",
            "..gh3ij.",
            ".gghh3jj",
            ".fgmnmno",
            "qrlW#nW#",
            "rqlWmnWm",
            "..kmmnn.",
            "...llm..",
        ]),
        "down": ((3, 7), [
            "...hh3..",
            "..ghi3i.",
            ".gghi3ij",
            ".gmnnnmj",
            "qmW#n#Wr",
            "rmWnnnWr",
            "..mmnnm.",
            "...lll..",
        ]),
    }
    BODY = {
        "back": ((3, 5), [".bccdd.", "abbccdd", "abbbccd", "fgghhig", ".abbcb."]),
        "up": ((3, 5), [".bccdd.", "abbccdd", "abbbccd", "fgghhig", ".abbcb."]),
        "front": ((3, 5), [".bcvde.", "abcdvde", "abccdvd", "fghhiig", ".abbccb"]),
        "down": ((3, 5), [".bvdve.", "abvdvde", "abvcdvd", "fghiihg", ".abbccb"]),
    }

    def behind(self, sc, at, p, view):
        way = sc.way
        up = way.n > 0
        if up:  # the pack: a roll on top, a strap and a buckle
            x, y = (round(v) for v in way.at(*at(-2.2, 0, 6)))
            sc.add(-9.2, lambda f: f.g(x - 3, y - 3, [".mnoon", "vwwxxw", "vvwhwx", "uvwgwx", "uvvwww", ".uvvv."], "mech_dark", "cloth", "gold", "bone", "cyan", "leather", rim=True))
        else:
            x, y = (round(v) for v in way.at(*at(-2.4, 1.6 if view == "front" else 3.0, 6)))
            sc.add(8, lambda f: f.g(x - 2, y - 2, ["mno", "vwx", "uvw", "uvv"], "mech_dark", "cloth", "gold", "bone", "cyan", "leather"))
        # the machine arm: up from the pack, over the head, the lamp at its end ahead of him
        s = 0.8 * math.sin(2 * math.pi * p.t)
        o = -5.4 if view == "down" else -3.6  # beside his face, not before it
        J = [way.at(*at(f, q, z)) for f, q, z in ((-2.8, -1.4, 7), (-5.4, o, 11 if view == "down" else 13), (-1.0 + s * 0.4, o, 18.2 + s * 0.4), (3.6 + s, o * 0.8, 17.2 + s))]

        def servo(f):
            f.limb(J[:2], "mech_dark", 2, 0); f.limb(J[1:3], "mech", 2, 1); f.limb(J[2:], "mech_dark", 2, 0)
            for q in J[1:3]:
                f.dot("gold", 4, (round(q[0]), round(q[1])))
            X, Y = round(J[3][0]), round(J[3][1])
            f.paint({(X, Y): ("mech", 4), (X + 1, Y): ("cyan", 5), (X, Y + 1): ("mech", 2), (X + 1, Y + 1): ("cyan", 4)})
        sc.add(-9.9 if up else 7, servo)

    def gauntlet(self, sc, h, d, near, spark):
        """A cuff of steel, three prongs, light between them."""
        way = sc.way
        o, e = way.at(*h), way.at(h[0] + d[0] * 3.2, h[1] + d[1] * 3.2, h[2] + d[2] * 3.2)
        L = max(0.6, math.dist(o, e))
        ux, uy = (e[0] - o[0]) / L, (e[1] - o[1]) / L

        def draw(f):
            f.limb([o, e], "mech", 3, 0)
            for v in (-1.6, 0, 1.6):
                a = (e[0] + ux * 1.4 - uy * v, e[1] + uy * 1.4 + ux * v)
                f.dot("mech", 5 if v < 0 else 3, (round(a[0]), round(a[1])))
            c = (round(e[0] + ux * 1.6), round(e[1] + uy * 1.6))
            f.dot("cyan", 5, c); f.dot("cyan", 4, (c[0] + 1, c[1]), (c[0], c[1] - 1), (c[0], c[1] + 1))
            if spark:
                for i in range(5 + spark):
                    r = 2 * math.pi * rnd(i, spark, 3)
                    l = 1.8 + 2.6 * rnd(i, spark, 5)
                    f.dot("cyan" if i % 3 else "gold", 5 if i % 2 else 4, (round(c[0] + ux * 1.4 + l * math.cos(r)), round(c[1] + uy * 1.4 + l * math.sin(r))))
        sc.add(way.far(h[0], h[1]) - near, draw)
        return e[0] + ux * 2, e[1] + uy * 2

    def draw(self, view, p, turn=0.0, spark=0):
        self._g = None
        self.lead = self.leads.get(view, type(self).lead)
        hand_, deg = p.hand, p.deg
        # the gun of the old rig is a gauntlet worn on the arm: drawn here, not as a tool
        self.weapon = None
        base = Look.draw
        arms_, me = self.arms, self

        def arms(sc, sh, h, near, dark):
            if sh[1] > 0:
                f = max(2.0, math.hypot(h[0], h[1]) * 0.9)
                a, e = math.radians(turn), math.radians(deg)
                h = (f * math.cos(a) + me.lead * math.sin(a) * 1.0, me.lead * math.cos(a) - f * math.sin(a), h[2] + (0.8 if sc.way.n > 0 else 0))
                d = (math.cos(e) * math.cos(a), -math.cos(e) * math.sin(a), -math.sin(e))
                near = 20 if sc.way.n > 0 else 6
                me._g = me.gauntlet(sc, h, d, near + 1, spark)
            type(me).arms(me, sc, sh, h, near, dark)
        self.arms = arms
        try:
            q = rig.Pose(feet=p.feet, d=p.d, head=p.head, hand=hand_, hand2=(11.5, 13 + p.d[1]), deg=deg, t=p.t)
            fig = base(self, view, q, turn)
        finally:
            del self.arms
        fig.tip = self._g or fig.tip
        return fig

    def hands(self, sc, at, near, dark):
        if near < 5 or at[1] < 0:
            hand(sc, at, self.glove, near, dark)

    def work(self, view):
        return [self.draw(view, rig.Pose(d=(1, 0 if i % 2 else 1), feet=((6, 0), (10, 0)), hand=(12.5, 11.5 + (i % 2) * 0.6), deg=38 + 5 * math.sin(math.pi * i / 2), t=i / 6), 0.0, 1 + i) for i in range(6)]


def side():
    a = was("mechanic", 0)
    out = [stamp(Fig(), pale(shift(a, -1, 0))), stamp(Fig(), shift(tilt(a, (0, 0), -18), -1, 0)), stamp(Fig(), rest_on(tilt(a, (0, 0), -48, (-1, 0)), 1)),
           stamp(Fig(), rest_on(tilt(a, (0, 0), -78, (-1, 0)), 1))]
    low = rest_on(squash(tilt(a, (0, 0), -90, (-1, 0)), 0.66), 1)
    for i in range(3):
        f = stamp(Fig(), {q: (("mech_dark", 3) if isinstance(c, tuple) and c[0] == "cyan" and c[1] > 1 and i else c) for q, c in low.items()})
        for j in range(5 - 2 * i):
            f.dot("cyan", 4 - i, (4 + j * 2 - i, -7 - (j * 5) % 4 + i * 2))
        out.append(f)
    # at work: the old side, sparks where the gauntlet points
    h = []
    for i in range(6):
        f = stamp(Fig(), shift(was("mechanic", (0, 1, 2, 1, 0, 1)[i], "hit@3"), 0, i % 2 and 1 or 0))
        tip = max((q for q, c in f.px.items() if isinstance(c, tuple) and c[0] == "cyan" and c[1] > 2 and q[1] > -13), key=lambda q: q[0] + q[1])
        for j in range(6 + i % 3):
            r, l = 2 * math.pi * rnd(j, i, 3), 1.6 + 3.0 * rnd(j, i, 5)
            f.paint({(round(tip[0] + 1.4 + l * math.cos(r)), round(tip[1] + 1 + l * math.sin(r))): ("cyan" if j % 3 else "gold", 5 if j % 2 else 4)}, False)
        h.append(f)
    old = KINDS["mechanic"]  # the old frames too, so that the side is whole on one sheet
    c = {n: [stamp(Fig(), was("mechanic", i, n)) for i in range(m)] for n, (_, m) in old["anims"].items()}
    low = Image.open(f"{ROOT}/art/kinds/mechanic_sheet.png").convert("RGBA").crop((0, 0, old["cell"], old["cell"])).getbbox()[3] - 2
    aims = [(x, y + old["cell"] / 2 - 0.5 - low) for x, y in old["aims"]]
    return {"clips": {**c, "death": out, "work": h}, "cell": 53, "foot": 36, "whole": True, "turns": [60, 30, 0, -30, -60], "aims": aims, "tip": aims[2]}


def views():
    me = Mechanic()
    out = {"side": side()}
    for v, t in (("back", (22, 45, 67)), ("front", (-22, -45, -67)), ("up", (90,)), ("down", (-90,))):
        out[v] = me.aimed(v, t)
        out[v]["clips"]["work"] = me.work(v)
    return out
