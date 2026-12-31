"""The Zombie: a mop of dusk hair, a purple shirt. From behind: the boil on his back and the feeler that grows out of it."""
from walker import *
from fall import *
import structures

CELL, FOOT = 31, 23


class Basic(Look):
    make, kind = structures.zombies, "basic"
    geo, k = dict(rig.SMALL, step=2.6), 0.86
    ramps = ("purple", "rot", "dusk", "red")
    leg, boot, sleeve, glove = "dusk", "rot", "purple", "rot"
    head_z = 9
    HEAD = {
        "back": [((3, 7), [
            "..h..i.i.",
            "f.ghhii.i",
            ".fghhiiiF",
            "fgghhhihi",
            "fgghhghhd",
            "fgfghhgWn",
            ".fgghgbcd",
            ".f.fg.bb.",
        ])],
        "up": [((3, 7), [
            "..h..i.i",
            "f.ghhii.",
            ".fghhiiF",
            "fgghhhih",
            "fgghhghi",
            "nffghhgn",
            "cfgghghc",
            ".f.fg.g.",
        ])],
        "front": [((3, 7), [
            "..h.i.i..",
            "f.ghFiFi.",
            "ffgFhiihi",
            "ffgAAAAAF",
            "ffcWmcWmA",
            ".bcWlcWlA",
            ".abccdddA",
            "..a00cb..",
        ])],
        "down": [((3, 7), [
            "..h.i.i.",
            "f.gFhFih",
            "ffghFiih",
            "fgAAAAAh",
            "fcWmdWmd",
            ".cWlcWlc",
            ".abcddb.",
            "..a00b..",
        ])],
    }
    BODY = {
        "back": ((3, 5), [".23344.", "0233344", "0223334", "0122#33", ".12232.", ".0.02.0"]),
        "up": ((3, 5), [".23344.", "0233344", "0223334", "0122#34", ".12232.", ".02.0.0"]),
        "front": ((3, 5), [".13344.", "0233kl4", "012#334", "0122330", ".1#232.", ".0.02.0"]),
        "down": ((3, 5), [".23344.", "023kl44", "0223#34", "0122334", ".12#32.", ".0.2.0."]),
    }

    def legs(self, sc, hip, foot, near, dark):
        sc.limb([hip, (foot[0], foot[1], foot[2] + 1.6)], self.leg, 2, 1, near)

    def over(self, sc, at, p, view):
        s = math.sin(2 * math.pi * p.t)
        x, y = sc.way.at(*at(-2.6, 0, 7.6))
        up = sc.way.n > 0
        q = [sc.way.at(*at(f, r, z)) for f, r, z in ((-3, 0, 8), (-5, -1.4, 11 - s), (-4 + s, -1.8, 14), (-1 + 1.6 * s, -1.4, 16.4))]

        def draw(f):
            f.limb(q, "purple", 1, 0)
            f.dot("bone", 5, (round(q[-1][0]), round(q[-1][1])))
            f.ball(x, y, 2.1, 2.2, "purple", hi=4)
            f.dot("leaf", 5, (round(x), round(y))); f.dot("leaf", 3, (round(x) + 1, round(y) + 1))
        sc.add(-9.8 if up else 8, draw)


def side():
    """He folds at the knees, the head goes back, and lies as he lay before."""
    a, b, c = was("basic", 1, "wind"), was("basic", 0, "wind"), was("basic", 1)
    out = [stamp(Fig(), pale(shift(a, -1, 0))), stamp(Fig(), shift(tilt(a, (0, 0), -16), -1, 0)), stamp(Fig(), rest_on(tilt(b, (0, 0), -46), 0)), stamp(Fig(), rest_on(tilt(c, (0, 0), -72), 1))]
    low = {q: v for q, v in rest_on(squash(tilt(c, (0, 0), -90), 0.62), 1).items()}
    for i in range(3):
        f = stamp(Fig(), low)
        if i < 2:
            for j in range(5 - 2 * i):
                f.dot("rot", 3 - i, (-14 + j * 4 + i, -9 - (j * 7) % 5 - 2 * i))
        out.append(f)
    return {"clips": {"death": out}, "cell": 53, "foot": 33}


def views():
    me = Basic()
    return {"side": side(), **{v: me.view(v) for v in ("back", "front", "up", "down")}}
