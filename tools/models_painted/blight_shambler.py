"""The Shambler, painted, in three looks: a big drooping head, big hands and feet, the light before him. Outlines and head tell them
apart: hair and shawl; a pale sack on a high stalk; a split skull with the growth out of it and the stalk broken."""
from blight_brush import *


def cane(c):
    """The stalk: violet, lighter to the light, a few soft rings; no scabs, which made a zebra of it."""
    t = np.clip(c.q[:, 0] / 1.0, 0, 1)
    ring = step(0.30, 0.0, np.abs(np.sin(c.q[:, 0] * 21)))
    a = mix(tile(c, "#3a1d78"), tile(c, "#8048d4"), step(0.05, 0.9, t))
    return plain(c, a * (1 - 0.30 * ring)[:, None], 0.5, edge="#b890f4", edgy=0.6)


def louder(skin, eye):
    """He is small: the owner's cloth lighter, the eyes nearly white in the middle."""
    def f(c):
        d = skin(c)
        d["col"] = np.clip(d["col"] * (1 + 0.45 * np.clip(d["team"], 0, 1))[:, None], 0, 1)
        if eye:
            d["col"] = mix(tile(c, "#ff3c0a"), tile(c, "#ffc060"), step(0.45, 0.95, d["col"].mean(1)))
            d["emit"][:] = 1.0
        return d
    return f


def hided(old, base, much=0.9, dark=1.0):
    """His hide in another colour and as dark as wished; what is red, violet, bone or the owner's stays."""
    def f(c):
        d = old(c)
        g = d["col"].mean(1, keepdims=True)
        green = step(-0.04, 0.01, d["col"][:, 1] - np.maximum(d["col"][:, 0], d["col"][:, 2])) * step(0.60, 0.48, g[:, 0]) * (d["emit"] < 0.1)
        d["col"] = mix(d["col"], tile(c, base) * (g / rgb(base).mean()) * dark, green * much)
        return d
    return f


def dimmed(old, k, tint=(1, 1, 1)):
    def f(c):
        d = old(c)
        d["col"] = np.where((d["emit"] > 0.1)[:, None], d["col"], np.clip(d["col"] * k * np.array(tint, np.float32), 0, 1))
        return d
    return f


def shambler(name, k, textures=True):
    m = take(name)
    without(m, "splinter", "thorn", "stump splinter") if k != 2 else without(m, "splinter", "thorn")
    base = ("#66763f", "#74695a", "#55686e")[k]
    for p in m.parts:
        if p.name in ("arch", "thread"):
            p.skins = [cane]
            continue
        p.skins = [louder(s, p.name == "eye") for s in p.skins]
        if p.name in ("teeth",):
            p.skins = [pale(s) for s in p.skins]
        if p.name == "spike":
            p.skins = [fang("#c6bda8")]
        if p.name == "head":
            p.skins = [pale(s) for s in p.skins]
        if p.name in ("flesh", "finger", "thumb", "toe", "head", "jaw"):                # limbs dark, the face light: he is small
            p.skins = [hided(s, base, dark=1.25 if p.name in ("head", "jaw") else 0.42) for s in p.skins]
        if p.name in ("hair", "lock"):
            p.skins = [dimmed(s, 1.0, (1.06, 1.0, 0.76)) for s in p.skins]
        if p.name == "rags":                                                       # shorter, so that one sees legs under him
            top = p.hi.v[:, 2].max()
            p.warp(lambda v, top=top: np.column_stack([v[:, 0], v[:, 1], top - (top - v[:, 2]) * 0.70]))
        if p.name == "sack":
            p.skins = [dimmed(s, 1.35) for s in p.skins]
    grow(m, {"lamp": 1.12, "spike": (1.35, 1.9, 1.9), "skull splinter": (1.5, 1.5, 1.35), "stump splinter": 1.3})
    swell(m, {"head": 1.14, "jaw": (1.14, "head"), "hand.L": 1.34, "hand.R": 1.34, "foot.L": 1.22, "foot.R": 1.22})
    grow(m, {"eye": 1.45})
    m.zoom = 1.12
    m.build(textures)
    return m
